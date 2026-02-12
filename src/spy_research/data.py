from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf


@dataclass
class PriceDataRequest:
    symbol: str = "SPY"
    years: int = 5
    interval: str = "1h"
    source: str = "yfinance"
    csv_path: Path | None = None


def load_price_data(request: PriceDataRequest) -> pd.DataFrame:
    source = request.source.lower()
    if source == "yfinance":
        return _load_from_yfinance(request)
    if source == "csv":
        if request.csv_path is None:
            raise ValueError("csv_path is required when source='csv'.")
        return _load_from_csv(request.csv_path)
    raise ValueError(f"Unsupported source '{request.source}'. Use 'yfinance' or 'csv'.")


def _load_from_yfinance(request: PriceDataRequest) -> pd.DataFrame:
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=365 * request.years)

    df = yf.download(
        request.symbol,
        start=start,
        end=end,
        interval=request.interval,
        auto_adjust=False,
        progress=False,
    )
    if df.empty:
        raise ValueError("No price data returned from yfinance.")

    df = df.rename(columns=str.lower)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0].lower() for c in df.columns]

    return _normalize_price_columns(df)


def _load_from_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    if "timestamp" not in df.columns:
        raise ValueError("CSV must contain a 'timestamp' column.")

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.set_index("timestamp").sort_index()
    df = df.rename(columns=str.lower)
    return _normalize_price_columns(df)


def _normalize_price_columns(df: pd.DataFrame) -> pd.DataFrame:
    needed = ["open", "high", "low", "close", "volume"]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return df[needed].dropna()


def to_4h_bars(df_1h: pd.DataFrame) -> pd.DataFrame:
    df_4h = (
        df_1h.resample("4h")
        .agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
                "volume": "sum",
            }
        )
        .dropna()
    )
    return df_4h


def load_event_tags(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)
