from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .analysis import conditional_probabilities, probability_summary
from .context import AutoContextConfig, build_auto_event_tags, load_auto_context
from .data import PriceDataRequest, load_event_tags, load_price_data, to_4h_bars
from .events import build_event_outcomes, detect_lower_band_breaks
from .indicators import bollinger_bands
from .strategy import HybridOptionsConfig, run_strategy_sweep


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="SPY 4H Bollinger event analysis")
    p.add_argument("--symbol", default="SPY")
    p.add_argument("--years", type=int, default=5)
    p.add_argument("--data-source", choices=["yfinance", "csv"], default="yfinance")
    p.add_argument("--input-csv", default=None)
    p.add_argument("--bb-window", type=int, default=20)
    p.add_argument("--bb-std", type=float, default=2.0)
    p.add_argument("--forward-bars", type=int, default=18)
    p.add_argument("--tags-csv", default="data/event_tags.csv")
    p.add_argument("--auto-enrich", action="store_true")
    p.add_argument("--output-dir", default="outputs")
    p.add_argument("--option-symbol", choices=["XSP", "SPX"], default="XSP")
    p.add_argument("--dte-list", default="7,14")
    p.add_argument("--entry-delay-bars", default="0,1")
    p.add_argument("--spx-proxy-ratio", type=float, default=10.0)
    return p.parse_args()


def _parse_int_list(csv_text: str) -> list[int]:
    return [int(x.strip()) for x in csv_text.split(",") if x.strip()]


def main() -> None:
    args = parse_args()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    raw = load_price_data(
        PriceDataRequest(
            symbol=args.symbol,
            years=args.years,
            source=args.data_source,
            csv_path=None if args.input_csv is None else Path(args.input_csv),
        )
    )
    bars = to_4h_bars(raw)
    bb = bollinger_bands(bars["close"], window=args.bb_window, std_mult=args.bb_std)
    dataset = pd.concat([bars, bb], axis=1).dropna()

    events = detect_lower_band_breaks(dataset)
    outcomes = build_event_outcomes(dataset, events, forward_bars=args.forward_bars)
    probs = probability_summary(outcomes)

    manual_tags = load_event_tags(Path(args.tags_csv))
    auto_tags = pd.DataFrame()
    if args.auto_enrich:
        auto_context = load_auto_context(AutoContextConfig(years=args.years, interval="1h"))
        auto_tags = build_auto_event_tags(events, bars, auto_context)

    tags = manual_tags
    if not auto_tags.empty and tags.empty:
        tags = auto_tags
    elif not auto_tags.empty and not tags.empty:
        tags = auto_tags.merge(tags, on="event_id", how="left", suffixes=("", "_manual"))
        if "cause_bucket_manual" in tags.columns:
            tags["cause_bucket"] = tags["cause_bucket_manual"].fillna(tags["cause_bucket"])
            tags = tags.drop(columns=["cause_bucket_manual"])

    cond = conditional_probabilities(outcomes, tags)

    configs: list[HybridOptionsConfig] = []
    for dte in _parse_int_list(args.dte_list):
        for delay in _parse_int_list(args.entry_delay_bars):
            configs.append(
                HybridOptionsConfig(
                    option_symbol=args.option_symbol,
                    dte=dte,
                    entry_delay_bars=delay,
                    spx_proxy_ratio=args.spx_proxy_ratio,
                )
            )

    strat = run_strategy_sweep(outcomes, configs)

    events.to_csv(out_dir / "events.csv", index=False)
    outcomes.to_csv(out_dir / "event_outcomes.csv", index=False)
    strat.to_csv(out_dir / "strategy_results.csv", index=False)
    if not tags.empty:
        tags.to_csv(out_dir / "event_tags_enriched.csv", index=False)
    if not cond.empty:
        cond.to_csv(out_dir / "conditional_probabilities.csv", index=False)

    strategy_summary = {}
    if not strat.empty:
        summary = (
            strat.groupby(["option_symbol", "dte", "entry_delay_bars"])["net_strategy_pl_dollars"]
            .agg(["count", "mean", "median"])
            .reset_index()
        )
        summary.to_csv(out_dir / "strategy_summary.csv", index=False)
        strategy_summary = {"rows": len(summary)}

    with open(out_dir / "probabilities.json", "w", encoding="utf-8") as f:
        json.dump(probs, f, indent=2)

    print(
        json.dumps(
            {
                "events": len(events),
                "outcomes": len(outcomes),
                "summary": probs,
                "strategy_summary": strategy_summary,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
