from __future__ import annotations

import pandas as pd


def detect_lower_band_breaks(df: pd.DataFrame) -> pd.DataFrame:
    crossed = (df["close"] < df["bb_lower"]) & (df["close"].shift(1) >= df["bb_lower"].shift(1))
    events = df.loc[crossed].copy().reset_index()
    ts_col = events.columns[0]
    events = events.rename(columns={ts_col: "timestamp"})
    events["event_id"] = [f"EVT_{i:05d}" for i in range(1, len(events) + 1)]
    return events[["event_id", "timestamp", "close", "bb_lower", "volume"]]


def build_event_outcomes(df: pd.DataFrame, events: pd.DataFrame, forward_bars: int = 18) -> pd.DataFrame:
    records: list[dict] = []
    for row in events.itertuples(index=False):
        ts = row.timestamp
        if ts not in df.index:
            continue
        i = df.index.get_loc(ts)
        start_close = float(df.iloc[i]["close"])
        forward = df.iloc[i + 1 : i + 1 + forward_bars]
        if forward.empty:
            continue

        re_entry_hits = forward[forward["close"] >= forward["bb_lower"]]
        bars_to_reentry = None if re_entry_hits.empty else int(df.index.get_loc(re_entry_hits.index[0]) - i)

        max_up = float((forward["high"].max() / start_close) - 1.0)
        max_down = float((forward["low"].min() / start_close) - 1.0)
        end_ret = float((forward.iloc[-1]["close"] / start_close) - 1.0)

        records.append(
            {
                "event_id": row.event_id,
                "timestamp": ts,
                "entry_close": start_close,
                "bars_to_reentry": bars_to_reentry,
                "reentered_within_horizon": bars_to_reentry is not None,
                "max_upside": max_up,
                "max_drawdown": max_down,
                "horizon_return": end_ret,
            }
        )

    return pd.DataFrame.from_records(records)
