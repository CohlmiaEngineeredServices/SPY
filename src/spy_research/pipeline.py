from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from .analysis import conditional_probabilities, probability_summary
from .context import AutoContextConfig, build_auto_event_tags, load_auto_context
from .data import PriceDataRequest, load_event_tags, load_price_data, to_4h_bars
from .events import build_event_outcomes, detect_lower_band_breaks
from .indicators import bollinger_bands
from .strategy import HybridOptionsConfig, run_strategy_sweep


@dataclass
class PipelineConfig:
    symbol: str = "SPY"
    years: int = 5
    data_source: str = "yfinance"
    input_csv: str | None = None
    bb_window: int = 20
    bb_std: float = 2.0
    forward_bars: int = 18
    tags_csv: str = "data/event_tags.csv"
    auto_enrich: bool = True
    option_symbol: str = "XSP"
    dte_list: str = "7,14"
    entry_delay_bars: str = "0,1"
    spx_proxy_ratio: float = 10.0


def _parse_int_list(csv_text: str) -> list[int]:
    return [int(x.strip()) for x in csv_text.split(",") if x.strip()]


def run_pipeline(config: PipelineConfig) -> dict[str, Any]:
    raw = load_price_data(
        PriceDataRequest(
            symbol=config.symbol,
            years=config.years,
            source=config.data_source,
            csv_path=None if config.input_csv is None else Path(config.input_csv),
        )
    )
    bars = to_4h_bars(raw)
    bb = bollinger_bands(bars["close"], window=config.bb_window, std_mult=config.bb_std)
    dataset = pd.concat([bars, bb], axis=1).dropna()

    events = detect_lower_band_breaks(dataset)
    outcomes = build_event_outcomes(dataset, events, forward_bars=config.forward_bars)
    probs = probability_summary(outcomes)

    manual_tags = load_event_tags(Path(config.tags_csv))
    auto_tags = pd.DataFrame()
    if config.auto_enrich:
        auto_context = load_auto_context(AutoContextConfig(years=config.years, interval="1h"))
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
    for dte in _parse_int_list(config.dte_list):
        for delay in _parse_int_list(config.entry_delay_bars):
            configs.append(
                HybridOptionsConfig(
                    option_symbol=config.option_symbol,
                    dte=dte,
                    entry_delay_bars=delay,
                    spx_proxy_ratio=config.spx_proxy_ratio,
                )
            )

    strat = run_strategy_sweep(outcomes, configs)

    strategy_summary = pd.DataFrame()
    if not strat.empty:
        strategy_summary = (
            strat.groupby(["option_symbol", "dte", "entry_delay_bars"])["net_strategy_pl_dollars"]
            .agg(["count", "mean", "median"])
            .reset_index()
        )

    return {
        "events": events,
        "outcomes": outcomes,
        "tags": tags,
        "conditional": cond,
        "strategy_results": strat,
        "strategy_summary": strategy_summary,
        "probabilities": probs,
    }
