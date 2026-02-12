import pandas as pd

from spy_research.context import build_auto_event_tags


def test_build_auto_event_tags_generates_bucket_and_features():
    idx = pd.date_range("2024-01-01", periods=8, freq="4h", tz="UTC")
    bars = pd.DataFrame({"close": [500, 499, 497, 496, 498, 501, 503, 504]}, index=idx)

    events = pd.DataFrame(
        {
            "event_id": ["EVT_00001", "EVT_00002"],
            "timestamp": [idx[2], idx[5]],
            "close": [497, 501],
            "bb_lower": [498, 500],
            "volume": [1_000_000, 1_200_000],
        }
    )

    ctx = pd.DataFrame(
        {
            "dollar_proxy": [29.0, 29.3, 29.8, 30.2, 30.4, 30.3, 30.2, 30.1],
            "bond_proxy": [100, 99.8, 99.4, 98.9, 98.5, 98.6, 98.7, 98.8],
            "vix": [18, 20, 23, 28, 26, 22, 21, 19],
            "tech_sector": [200, 198, 196, 194, 195, 197, 198, 199],
            "financial_sector": [40, 39.8, 39.6, 39.2, 39.1, 39.3, 39.4, 39.5],
        },
        index=idx,
    )

    tags = build_auto_event_tags(events, bars, ctx)

    assert "event_id" in tags.columns
    assert "cause_bucket" in tags.columns
    assert "vix" in tags.columns
    assert "spy_close_chg_1d" in tags.columns
    assert len(tags) == 2
