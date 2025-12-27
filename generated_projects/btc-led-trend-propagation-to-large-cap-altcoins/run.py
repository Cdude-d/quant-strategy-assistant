from pathlib import Path
import pandas as pd
import numpy as np

def main():
    # Expected CSV format: ts, open, high, low, close, volume
    data_path = Path("data") / "prices.csv"
    if not data_path.exists():
        raise FileNotFoundError(
            f"Missing {data_path}. Put a CSV there with columns: ts, open, high, low, close, volume."
        )

    df = pd.read_csv(data_path)
    if "ts" in df.columns:
        df["ts"] = pd.to_datetime(df["ts"], utc=True)
        df = df.set_index("ts").sort_index()

    if "close" not in df.columns:
        raise ValueError("CSV must include a 'close' column.")

    # Placeholder signal: zero exposure (replace with strategy logic)
    df["ret"] = np.log(df["close"]).diff().fillna(0.0)
    df["pos"] = 0.0
    df["pnl"] = df["pos"].shift(1).fillna(0.0) * df["ret"]
    equity = (1.0 + df["pnl"]).cumprod()

    print("Generated scaffold for:", "BTC-Led Trend Propagation to Large-Cap Altcoins")
    print("Final equity:", float(equity.iloc[-1]))

if __name__ == "__main__":
    main()
