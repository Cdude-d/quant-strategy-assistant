from __future__ import annotations
from typing import List
from .schema import StrategySpec


def validate_spec(spec: StrategySpec) -> List[str]:
    warnings: List[str] = []

    # Basic sanity checks
    if spec.universe.history_bars < 500:
        warnings.append("History bars < 500 may be too short for robust evaluation.")

    if spec.risk.gross_leverage <= 0:
        warnings.append("gross_leverage should be > 0.")

    if spec.risk.max_gross_leverage < spec.risk.gross_leverage:
        warnings.append("max_gross_leverage < gross_leverage; cap may bind immediately.")

    if spec.costs.fee_bps < 0 or spec.costs.slippage_bps < 0:
        warnings.append("Costs cannot be negative.")

    # Overfitting heuristics
    if len(spec.signal.features) > 25:
        warnings.append("Feature list is large (>25). Consider pruning to reduce overfitting risk.")

    # Data leakage reminders
    warnings.append("Reminder: ensure all features are computed using information available at time t (no lookahead).")
    warnings.append("Reminder: include realistic costs and avoid using close-to-close fills if signal is generated at close.")

    # Trade count sanity
    if spec.backtest.min_trades < 10:
        warnings.append("min_trades < 10 is usually too low to conclude anything statistically.")

    return warnings
