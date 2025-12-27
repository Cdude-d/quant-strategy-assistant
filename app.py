from __future__ import annotations
from pathlib import Path
import streamlit as st

from quant_assistant.schema import (
    StrategySpec, UniverseSpec, SignalSpec, RiskSpec, CostSpec, BacktestSpec
)
from quant_assistant.generator import generate_project
from quant_assistant.validators import validate_spec


st.set_page_config(page_title="Quant Strategy Assistant", layout="wide")

st.title("Quant Strategy Assistant (MVP)")
st.caption("Generate a structured strategy spec + a runnable scaffold project you can extend.")

with st.sidebar:
    st.header("Project Output")
    out_dir = st.text_input("Output folder", value="generated_projects")
    st.write("Projects will be created under this folder (gitignored by default).")

col1, col2 = st.columns(2)

with col1:
    st.subheader("1) Define your strategy")

    name = st.text_input("Strategy name", value="BTC-ETH Cointegration Mean Reversion")

    asset_class = st.selectbox("Asset class", ["crypto", "equities", "fx", "rates", "commodities"], index=0)
    data_source = st.selectbox("Data source", ["ccxt", "csv", "yfinance", "other"], index=0)
    venue = st.text_input("Venue (optional)", value="kraken")

    frequency = st.selectbox("Frequency", ["1m", "5m", "15m", "1h", "4h", "1d"], index=3)
    history_bars = st.number_input("History bars", min_value=300, max_value=200000, value=2000, step=100)

    symbols_raw = st.text_input("Symbols (comma-separated)", value="BTC/USDT, ETH/USDT")
    symbols = [s.strip() for s in symbols_raw.split(",") if s.strip()]

    strategy_type = st.selectbox(
        "Strategy type",
        ["mean_reversion", "trend_following", "carry", "stat_arb", "volatility"],
        index=0,
    )

    hypothesis = st.text_area(
        "Hypothesis",
        value="BTC and ETH share common risk drivers and exhibit periods of mean-reverting relative mispricing; deviations from an estimated equilibrium relationship revert under cointegrated regimes.",
        height=120,
    )

    features_raw = st.text_input(
        "Features (comma-separated)",
        value="log_spread, zscore_spread, rolling_beta, cointegration_pvalue",
    )
    features = [f.strip() for f in features_raw.split(",") if f.strip()]

    entry_rule = st.text_area(
        "Entry rule",
        value="Enter long/short spread when |zscore_spread| exceeds entry threshold AND rolling cointegration p-value < 0.05.",
        height=80,
    )
    exit_rule = st.text_area(
        "Exit rule",
        value="Exit when |zscore_spread| falls below exit threshold, or after max holding period.",
        height=80,
    )
    position_sizing = st.text_area(
        "Position sizing",
        value="Market-neutral sizing using rolling hedge ratio; optional volatility targeting on spread changes; cap gross exposure.",
        height=80,
    )

with col2:
    st.subheader("2) Risk, costs, and backtest protocol")

    fee_bps = st.number_input("Fee (bps)", min_value=0.0, max_value=200.0, value=4.0, step=0.5)
    slippage_bps = st.number_input("Slippage (bps)", min_value=0.0, max_value=200.0, value=2.0, step=0.5)

    gross_lev = st.number_input("Gross leverage", min_value=0.1, max_value=10.0, value=1.0, step=0.1)
    max_gross_lev = st.number_input("Max gross leverage", min_value=0.1, max_value=10.0, value=2.0, step=0.1)
    max_dd = st.number_input("Max drawdown stop (fraction)", min_value=0.01, max_value=0.99, value=0.20, step=0.01)
    cap_per_symbol = st.number_input("Position cap per symbol (fraction)", min_value=0.05, max_value=1.0, value=0.60, step=0.05)

    train_frac = st.slider("Train fraction", min_value=0.50, max_value=0.95, value=0.70, step=0.05)
    walk_forward = st.checkbox("Walk-forward evaluation", value=True)
    embargo_bars = st.number_input("Embargo bars", min_value=0, max_value=10000, value=0, step=1)
    min_trades = st.number_input("Minimum trades threshold", min_value=1, max_value=100000, value=20, step=1)

    st.subheader("3) Generate")
    if st.button("Generate strategy spec + scaffold", type="primary"):
        spec = StrategySpec(
            name=name,
            universe=UniverseSpec(
                asset_class=asset_class,
                symbols=symbols,
                venue=venue.strip() or None,
                data_source=data_source,
                frequency=frequency,
                history_bars=int(history_bars),
            ),
            signal=SignalSpec(
                strategy_type=strategy_type,
                hypothesis=hypothesis.strip(),
                features=features,
                entry_rule=entry_rule.strip(),
                exit_rule=exit_rule.strip(),
                position_sizing=position_sizing.strip(),
                target="signal_only",
            ),
            risk=RiskSpec(
                gross_leverage=float(gross_lev),
                max_gross_leverage=float(max_gross_lev),
                max_drawdown_stop=float(max_dd),
                position_cap_per_symbol=float(cap_per_symbol),
            ),
            costs=CostSpec(
                fee_bps=float(fee_bps),
                slippage_bps=float(slippage_bps),
            ),
            backtest=BacktestSpec(
                train_fraction=float(train_frac),
                walk_forward=bool(walk_forward),
                embargo_bars=int(embargo_bars),
                min_trades=int(min_trades),
            ),
            notes=[],
        )

        warnings = validate_spec(spec)
        result = generate_project(spec, Path(out_dir))

        st.success(f"Generated: {result['project_name']}")
        st.code(result["project_dir"])

        with st.expander("Warnings / checks"):
            for w in warnings:
                st.write(f"- {w}")

        with st.expander("Strategy YAML (generated)"):
            st.code((Path(result["project_dir"]) / "strategy.yaml").read_text(encoding="utf-8"), language="yaml")

        with st.expander("README (generated)"):
            st.code((Path(result["project_dir"]) / "README.md").read_text(encoding="utf-8"), language="markdown")
