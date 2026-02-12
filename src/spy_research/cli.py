from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pipeline import PipelineConfig, run_pipeline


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


def main() -> None:
    args = parse_args()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    result = run_pipeline(
        PipelineConfig(
            symbol=args.symbol,
            years=args.years,
            data_source=args.data_source,
            input_csv=args.input_csv,
            bb_window=args.bb_window,
            bb_std=args.bb_std,
            forward_bars=args.forward_bars,
            tags_csv=args.tags_csv,
            auto_enrich=args.auto_enrich,
            option_symbol=args.option_symbol,
            dte_list=args.dte_list,
            entry_delay_bars=args.entry_delay_bars,
            spx_proxy_ratio=args.spx_proxy_ratio,
        )
    )

    result["events"].to_csv(out_dir / "events.csv", index=False)
    result["outcomes"].to_csv(out_dir / "event_outcomes.csv", index=False)
    result["strategy_results"].to_csv(out_dir / "strategy_results.csv", index=False)
    if not result["tags"].empty:
        result["tags"].to_csv(out_dir / "event_tags_enriched.csv", index=False)
    if not result["conditional"].empty:
        result["conditional"].to_csv(out_dir / "conditional_probabilities.csv", index=False)
    if not result["strategy_summary"].empty:
        result["strategy_summary"].to_csv(out_dir / "strategy_summary.csv", index=False)

    with open(out_dir / "probabilities.json", "w", encoding="utf-8") as f:
        json.dump(result["probabilities"], f, indent=2)

    print(
        json.dumps(
            {
                "events": len(result["events"]),
                "outcomes": len(result["outcomes"]),
                "summary": result["probabilities"],
                "strategy_summary_rows": len(result["strategy_summary"]),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
