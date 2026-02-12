import pandas as pd

from spy_research.analysis import probability_summary
from spy_research.events import build_event_outcomes, detect_lower_band_breaks
from spy_research.indicators import bollinger_bands
from spy_research.strategy import HybridOptionsConfig, run_strategy_sweep, simulate_hybrid_options_strategy


def sample_df() -> pd.DataFrame:
    idx = pd.date_range("2024-01-01", periods=30, freq="4h", tz="UTC")
    close = pd.Series([100 + ((i % 5) - 2) * 0.7 for i in range(30)], index=idx)
    base = pd.DataFrame(
        {
            "open": close,
            "high": close + 0.5,
            "low": close - 0.5,
            "close": close,
            "volume": 1000,
        }
    )
    bb = bollinger_bands(base["close"], window=5, std_mult=1.0)
    df = pd.concat([base, bb], axis=1).dropna()
    return df


def test_event_detection_and_outcomes():
    df = sample_df()
    events = detect_lower_band_breaks(df)
    outcomes = build_event_outcomes(df, events, forward_bars=4)

    assert "event_id" in events.columns
    assert set(["max_upside", "horizon_return", "entry_close"]).issubset(outcomes.columns)


def test_probability_and_strategy_xsp_spx():
    outcomes = pd.DataFrame(
        {
            "event_id": ["EVT_00001", "EVT_00002"],
            "entry_close": [500.0, 505.0],
            "reentered_within_horizon": [True, False],
            "bars_to_reentry": [2, None],
            "max_drawdown": [-0.01, -0.03],
            "max_upside": [0.02, 0.005],
            "horizon_return": [0.01, -0.015],
        }
    )
    summary = probability_summary(outcomes)
    assert summary["event_count"] == 2

    xsp_result = simulate_hybrid_options_strategy(outcomes, HybridOptionsConfig(option_symbol="XSP"))
    spx_result = simulate_hybrid_options_strategy(outcomes, HybridOptionsConfig(option_symbol="SPX"))

    assert len(xsp_result) == 2
    assert len(spx_result) == 2
    assert "net_strategy_pl_dollars" in xsp_result.columns
    assert (spx_result["option_underlying_entry"] > xsp_result["option_underlying_entry"]).all()


def test_strategy_sweep():
    outcomes = pd.DataFrame(
        {
            "event_id": ["EVT_00001"],
            "entry_close": [500.0],
            "horizon_return": [0.01],
            "reentered_within_horizon": [True],
            "bars_to_reentry": [1],
            "max_drawdown": [-0.01],
            "max_upside": [0.02],
        }
    )
    result = run_strategy_sweep(
        outcomes,
        [
            HybridOptionsConfig(option_symbol="XSP", dte=7, entry_delay_bars=0),
            HybridOptionsConfig(option_symbol="XSP", dte=14, entry_delay_bars=1),
        ],
    )
    assert len(result) == 2
