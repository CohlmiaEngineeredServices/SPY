# SPY 4H Bollinger Event Research Toolkit

codex/develop-stock-market-analysis-program-kvk4eg
Educational research toolkit for analyzing SPY 4-hour Bollinger downside crosses, auto-enriching market context, and evaluating XSP/SPX option strategy probabilities.

> **Legal notice**
> - For educational/research use only.
> - Not financial advice.
> - Options and markets involve substantial risk.

## GUI-first usage (recommended)

This app runs fully from the GUI. You do **not** need to run CLI commands or manage output files for normal use.

## Cross-platform setup

### Windows (`py` launcher)

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

### Linux/macOS (`python` launcher)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Launch GUI

### Windows

```bash
py -m spy_research.gui
```

### Linux/macOS
=======
Educational research toolkit for analyzing SPY 4-hour Bollinger Band downside crosses, automatically enriching each event with macro/sector context, and evaluating rebound + XSP/SPX options strategy outcomes.

> **Important legal/disclaimer notice**
> - This project is **for education and research only**.
> - It is **not financial advice**, investment advice, or a solicitation to trade.
> - Markets and options involve substantial risk, including total loss.
> - Backtests are hypothetical and subject to survivorship bias, data quality issues, execution slippage, and regime changes.

## Minimal-manual-processing workflow

This repo now supports a near-zero manual workflow:
1. Pull SPY prices directly from yfinance.
2. Auto-fetch context proxies (USD, bonds, VIX, sectors) from yfinance.
3. Auto-fetch FRED macro rates (when available).
4. Auto-generate event tags and `cause_bucket` heuristics.
5. Run XSP/SPX strategy scenario sweeps.

No manual tagging file is required unless you want to override/extend auto tags.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest

python -m spy_research.cli \
  --symbol SPY \
  --years 5 \
  --data-source yfinance \
  --auto-enrich \
  --option-symbol XSP \
  --dte-list 7,14,21 \
  --entry-delay-bars 0,1,2 \
  --output-dir outputs
```

## GUI
main

```bash
python -m spy_research.gui
```

 codex/develop-stock-market-analysis-program-kvk4eg
## Use the app in GUI

1. Set symbol/year/source (default: SPY + yfinance).
2. Keep **Auto-enrich context** enabled for minimal manual processing.
3. Choose option symbol (XSP/SPX), DTE list, and entry-delay list.
4. Click **Run Analysis**.
5. Review results in GUI tabs:
   - `events`
   - `outcomes`
   - `strategy_summary`
   - `conditional`
   - `tags`

## Clean transfer checklist (new machine)

1. Copy/clone repo.
2. Create and activate a virtual environment (commands above).
3. Install dependencies.
4. Launch GUI.
5. Run a smoke test with defaults and confirm result tabs populate.

## Optional CLI (advanced only)

CLI remains available for export workflows:

### Windows

```bash
py -m spy_research.cli --symbol SPY --years 5 --data-source yfinance --auto-enrich --option-symbol XSP --output-dir outputs
```

### Linux/macOS

```bash
python -m spy_research.cli --symbol SPY --years 5 --data-source yfinance --auto-enrich --option-symbol XSP --output-dir outputs
```

## Testing

### Windows

```bash
py -m pytest -q
```

### Linux/macOS

```bash
python -m pytest -q
```

GUI includes an **Auto-enrich context** toggle so you can run everything from one screen.

## Data sources

### Direct (built-in)
- SPY OHLCV: Yahoo Finance via `yfinance`.
- Context proxies: `UUP`, `TLT`, `^VIX`, `XLK`, `XLF` via `yfinance`.
- Macro rates: FRED series (`DGS10`, `DFF`) via CSV endpoint.

### Optional external linkage
If you later want better options-history depth (SPX/XSP chains, Greeks, IV surface, OI history), link a provider and ingest via CSV/export pipeline.

## Commands you will use most

### Unit tests
```bash
python -m pytest -q
```

### CLI from your own CSV (if preferred)
```bash
python -m spy_research.cli \
  --data-source csv \
  --input-csv data/spy_1h.csv \
  --auto-enrich \
  --option-symbol SPX \
  --output-dir outputs
```

## Outputs

- `events.csv`
- `event_outcomes.csv`
- `probabilities.json`
- `strategy_results.csv`
- `strategy_summary.csv`
- `event_tags_enriched.csv` (auto/manual merged tags)
- `conditional_probabilities.csv` (if `cause_bucket` available)

## Optional manual override

If you provide `data/event_tags.csv`, manual `cause_bucket` values override auto-generated buckets for matching `event_id`.
 main
