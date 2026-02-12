from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import pandas as pd
import yfinance as yf


@dataclass
class AutoContextConfig:
    years: int = 5
    interval: str = "1h"
    include_fred: bool = True


YF_CONTEXT_TICKERS = {
    "dollar_proxy": "UUP",
    "bond_proxy": "TLT",
    "vix": "^VIX",
    "tech_sector": "XLK",
    "financial_sector": "XLF",
}

FRED_SERIES = {
    "us10y_yield": "DGS10",
    "fed_funds": "DFF",
}


def _load_yfinance_context(years: int, interval: str) -> pd.DataFrame:
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=365 * years)

    frames: list[pd.DataFrame] = []
    for name, ticker in YF_CONTEXT_TICKERS.items():
        data = yf.download(ticker, start=start, end=end, interval=interval, progress=False, auto_adjust=False)
        if data.empty:
            continue
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [c[0] for c in data.columns]
        close = data[["Close"]].rename(columns={"Close": name})
        close.index = pd.to_datetime(close.index, utc=True)
        frames.append(close)

    if not frames:
        return pd.DataFrame()

    df = pd.concat(frames, axis=1).sort_index()
    return df


def _load_fred_series(series_id: str) -> pd.Series:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    df = pd.read_csv(url)
    df["DATE"] = pd.to_datetime(df["DATE"], utc=True)
    df[series_id] = pd.to_numeric(df[series_id], errors="coerce")
    return df.set_index("DATE")[series_id].dropna()


def _load_fred_context() -> pd.DataFrame:
    frames: list[pd.Series] = []
    for name, series_id in FRED_SERIES.items():
        try:
            series = _load_fred_series(series_id).rename(name)
            frames.append(series)
        except Exception:
            continue

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, axis=1).sort_index()


def load_auto_context(config: AutoContextConfig) -> pd.DataFrame:
    yf_ctx = _load_yfinance_context(years=config.years, interval=config.interval)
    fred_ctx = _load_fred_context() if config.include_fred else pd.DataFrame()

    if yf_ctx.empty and fred_ctx.empty:
        return pd.DataFrame()

    if yf_ctx.empty:
        return fred_ctx
    if fred_ctx.empty:
        return yf_ctx

    return pd.concat([yf_ctx, fred_ctx], axis=1).sort_index()


def build_auto_event_tags(
    events: pd.DataFrame,
    bars_4h: pd.DataFrame,
    context_df: pd.DataFrame,
) -> pd.DataFrame:
    if events.empty:
        return pd.DataFrame(columns=["event_id", "cause_bucket"])

    tags = events[["event_id", "timestamp"]].copy()
    tags["timestamp"] = pd.to_datetime(tags["timestamp"], utc=True)

    if not context_df.empty:
        ctx = context_df.copy()
        ctx.index = pd.to_datetime(ctx.index, utc=True)
        ctx = ctx.sort_index().ffill()

        tags = pd.merge_asof(
            tags.sort_values("timestamp"),
            ctx.reset_index().rename(columns={ctx.index.name or "index": "timestamp"}).sort_values("timestamp"),
            on="timestamp",
            direction="backward",
        )

    bars = bars_4h[["close"]].copy().rename(columns={"close": "spy_close"}).reset_index().rename(columns={bars_4h.index.name or "index": "timestamp"})
    bars["timestamp"] = pd.to_datetime(bars["timestamp"], utc=True)
    bars = bars.sort_values("timestamp")

    tags = pd.merge_asof(tags.sort_values("timestamp"), bars, on="timestamp", direction="backward")

    for col in ["dollar_proxy", "bond_proxy", "vix", "tech_sector", "financial_sector", "spy_close"]:
        if col in tags.columns:
            tags[f"{col}_chg_1d"] = tags[col].pct_change(periods=1)

    tags["cause_bucket"] = tags.apply(_heuristic_bucket, axis=1)
    return tags.drop(columns=["timestamp"])


def _heuristic_bucket(row: pd.Series) -> str:
    vix = float(row.get("vix", 0.0) or 0.0)
    dxy = float(row.get("dollar_proxy_chg_1d", 0.0) or 0.0)
    bond = float(row.get("bond_proxy_chg_1d", 0.0) or 0.0)
    tech = float(row.get("tech_sector_chg_1d", 0.0) or 0.0)
    fin = float(row.get("financial_sector_chg_1d", 0.0) or 0.0)

    if vix >= 25:
        return "liquidity_vol_spike"
    if dxy >= 0.01 and bond <= -0.01:
        return "macro_rates_shock"
    if tech <= -0.015 and tech < fin:
        return "earnings_tech_drag"
    if fin <= -0.015 and fin < tech:
        return "financials_stress"
    return "unknown"
