from __future__ import annotations

import pandas as pd


def bollinger_bands(close: pd.Series, window: int = 20, std_mult: float = 2.0) -> pd.DataFrame:
    mid = close.rolling(window=window).mean()
    std = close.rolling(window=window).std(ddof=0)
    upper = mid + std_mult * std
    lower = mid - std_mult * std
    return pd.DataFrame({"bb_mid": mid, "bb_upper": upper, "bb_lower": lower})
