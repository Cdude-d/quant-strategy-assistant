# Quant Strategy Assistant (Streamlit MVP)

## What it does
A lightweight assistant that converts a strategy idea into:
- A structured `StrategySpec` (YAML)
- Basic research guardrails (warnings about leakage, costs, overfitting)
- A runnable scaffold project (`run.py`, placeholders for data, README)

## What this demonstrates
- Productizing a quant research workflow into a reproducible generator
- Translating hypotheses into structured specs and research checklists
- Clean Python modules + templates suitable for extension

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
