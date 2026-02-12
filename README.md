# SPY 4H Bollinger Event Research Toolkit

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

```bash
python -m spy_research.gui
```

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
