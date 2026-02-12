from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


OPTION_SYMBOLS = {"XSP", "SPX"}


@dataclass
class HybridOptionsConfig:
    option_symbol: str = "XSP"
    dte: int = 7
    entry_delay_bars: int = 0
    spread_width_pct_of_underlying: float = 0.01
    short_put_otm_pct: float = 0.005
    put_spread_credit_pct: float = 0.0025
    call_strike_otm_pct: float = 0.005
    call_premium_pct: float = 0.003
    contract_multiplier: int = 100
    spx_proxy_ratio: float = 10.0


def _validate_symbol(symbol: str) -> str:
    s = symbol.upper()
    if s not in OPTION_SYMBOLS:
        raise ValueError(f"Unsupported option_symbol '{symbol}'. Use one of {sorted(OPTION_SYMBOLS)}")
    return s


def _option_underlying_from_spy(spy_price: float, option_symbol: str, spx_proxy_ratio: float) -> float:
    symbol = _validate_symbol(option_symbol)
    if symbol == "XSP":
        return spy_price
    return spy_price * spx_proxy_ratio


def simulate_hybrid_options_strategy(outcomes: pd.DataFrame, cfg: HybridOptionsConfig) -> pd.DataFrame:
    if outcomes.empty:
        return pd.DataFrame()

    option_symbol = _validate_symbol(cfg.option_symbol)
    rows: list[dict] = []

    for row in outcomes.itertuples(index=False):
        spy_entry = float(row.entry_close)
        option_underlying_entry = _option_underlying_from_spy(spy_entry, option_symbol, cfg.spx_proxy_ratio)

        terminal_ret = float(row.horizon_return)
        option_terminal = option_underlying_entry * (1.0 + terminal_ret)

        short_put = option_underlying_entry * (1.0 - cfg.short_put_otm_pct)
        long_put = short_put * (1.0 - cfg.spread_width_pct_of_underlying)
        call_strike = option_underlying_entry * (1.0 + cfg.call_strike_otm_pct)

        put_intrinsic_loss = max(short_put - option_terminal, 0.0) - max(long_put - option_terminal, 0.0)
        put_spread_max_credit = cfg.put_spread_credit_pct * option_underlying_entry
        put_spread_pl_dollars = put_spread_max_credit - put_intrinsic_loss

        call_intrinsic = max(option_terminal - call_strike, 0.0)
        call_cost = cfg.call_premium_pct * option_underlying_entry
        call_pl_dollars = call_intrinsic - call_cost

        net_pl_dollars = (put_spread_pl_dollars + call_pl_dollars) * cfg.contract_multiplier

        rows.append(
            {
                "event_id": row.event_id,
                "option_symbol": option_symbol,
                "dte": cfg.dte,
                "entry_delay_bars": cfg.entry_delay_bars,
                "spy_entry": spy_entry,
                "option_underlying_entry": option_underlying_entry,
                "option_underlying_terminal": option_terminal,
                "put_spread_pl_dollars": put_spread_pl_dollars * cfg.contract_multiplier,
                "long_call_pl_dollars": call_pl_dollars * cfg.contract_multiplier,
                "net_strategy_pl_dollars": net_pl_dollars,
            }
        )

    return pd.DataFrame(rows)


def run_strategy_sweep(outcomes: pd.DataFrame, configs: list[HybridOptionsConfig]) -> pd.DataFrame:
    all_results: list[pd.DataFrame] = []
    for cfg in configs:
        result = simulate_hybrid_options_strategy(outcomes, cfg)
        if not result.empty:
            all_results.append(result)

    if not all_results:
        return pd.DataFrame()

    return pd.concat(all_results, ignore_index=True)
