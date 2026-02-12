from __future__ import annotations

from typing import Any

import pandas as pd


def probability_summary(outcomes: pd.DataFrame) -> dict[str, Any]:
    if outcomes.empty:
        return {"event_count": 0}

    event_count = len(outcomes)
    reentry_rate = float(outcomes["reentered_within_horizon"].mean())
    downside_rate = float((outcomes["max_drawdown"] <= -0.02).mean())
    rebound_rate = float((outcomes["max_upside"] >= 0.01).mean())

    reentry_non_null = outcomes["bars_to_reentry"].dropna()
    median_bars = None if reentry_non_null.empty else float(reentry_non_null.median())

    return {
        "event_count": event_count,
        "reentry_within_horizon_probability": reentry_rate,
        "max_drawdown_leq_-2pct_probability": downside_rate,
        "max_upside_geq_1pct_probability": rebound_rate,
        "median_bars_to_reentry": median_bars,
    }


def conditional_probabilities(outcomes: pd.DataFrame, tags: pd.DataFrame) -> pd.DataFrame:
    if outcomes.empty or tags.empty or "event_id" not in tags.columns or "cause_bucket" not in tags.columns:
        return pd.DataFrame()

    merged = outcomes.merge(tags, on="event_id", how="inner")
    if merged.empty:
        return pd.DataFrame()

    grouped = merged.groupby("cause_bucket", dropna=False)
    table = grouped.agg(
        events=("event_id", "count"),
        reentry_prob=("reentered_within_horizon", "mean"),
        rebound_prob=("max_upside", lambda s: (s >= 0.01).mean()),
        downside_prob=("max_drawdown", lambda s: (s <= -0.02).mean()),
        median_horizon_return=("horizon_return", "median"),
    )
    return table.reset_index().sort_values("events", ascending=False)
