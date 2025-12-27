from __future__ import annotations
from typing import List, Literal, Optional
from pydantic import BaseModel, Field


AssetClass = Literal["crypto", "equities", "fx", "rates", "commodities"]
StrategyType = Literal["mean_reversion", "trend_following", "carry", "stat_arb", "volatility"]
Frequency = Literal["1m", "5m", "15m", "1h", "4h", "1d"]
DataSource = Literal["ccxt", "csv", "yfinance", "other"]
TargetType = Literal["classification", "regression", "forecast_vol", "signal_only"]


class UniverseSpec(BaseModel):
    asset_class: AssetClass
    symbols: List[str] = Field(default_factory=list, description="e.g. ['BTC/USDT','ETH/USDT']")
    venue: Optional[str] = Field(default=None, description="e.g. kraken, coinbase, binanceus")
    data_source: DataSource
    frequency: Frequency
    history_bars: int = 2000


class CostSpec(BaseModel):
    fee_bps: float = 4.0
    slippage_bps: float = 2.0


class RiskSpec(BaseModel):
    gross_leverage: float = 1.0
    max_gross_leverage: float = 2.0
    max_drawdown_stop: float = 0.20
    vol_target_annual: Optional[float] = Field(default=None, description="e.g. 0.10 for 10% annual")
    position_cap_per_symbol: float = 0.60


class BacktestSpec(BaseModel):
    train_fraction: float = 0.70
    walk_forward: bool = True
    embargo_bars: int = 0
    min_trades: int = 20


class SignalSpec(BaseModel):
    strategy_type: StrategyType
    hypothesis: str
    features: List[str] = Field(default_factory=list)
    entry_rule: str
    exit_rule: str
    position_sizing: str
    target: TargetType = "signal_only"


class StrategySpec(BaseModel):
    name: str
    universe: UniverseSpec
    signal: SignalSpec
    risk: RiskSpec
    costs: CostSpec
    backtest: BacktestSpec
    notes: List[str] = Field(default_factory=list)
