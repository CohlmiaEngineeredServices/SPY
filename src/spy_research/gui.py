from __future__ import annotations

import json
codex/develop-stock-market-analysis-program-kvk4eg
import threading
import tkinter as tk
from tkinter import ttk

import pandas as pd

from .pipeline import PipelineConfig, run_pipeline

import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
main


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("SPY 4H Bollinger Research GUI")
codex/develop-stock-market-analysis-program-kvk4eg
        self.geometry("1080x760")

        self.geometry("820x560")
main

        self.symbol = tk.StringVar(value="SPY")
        self.years = tk.StringVar(value="5")
        self.data_source = tk.StringVar(value="yfinance")
        self.input_csv = tk.StringVar(value="")
        self.option_symbol = tk.StringVar(value="XSP")
codex/develop-stock-market-analysis-program-kvk4eg
        self.bb_window = tk.StringVar(value="20")
        self.bb_std = tk.StringVar(value="2.0")
        self.forward_bars = tk.StringVar(value="18")
        self.dte_list = tk.StringVar(value="7,14")
        self.entry_delay_bars = tk.StringVar(value="0,1")

        self.output_dir = tk.StringVar(value="outputs")
main
        self.auto_enrich = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value="Ready")

        self._build()

    def _build(self) -> None:
codex/develop-stock-market-analysis-program-kvk4eg
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill=tk.BOTH, expand=True)

        controls = ttk.LabelFrame(frm, text="Run Settings", padding=8)
        controls.pack(fill=tk.X)

        fields = [
            ("Symbol", self.symbol),
            ("Years", self.years),
            ("Data Source (yfinance/csv)", self.data_source),
            ("Input CSV (optional)", self.input_csv),
            ("Option Symbol (XSP/SPX)", self.option_symbol),
            ("BB Window", self.bb_window),
            ("BB Std", self.bb_std),
            ("Forward Bars", self.forward_bars),
            ("DTE list", self.dte_list),
            ("Entry delay bars", self.entry_delay_bars),
        ]

        for i, (label, var) in enumerate(fields):
            ttk.Label(controls, text=label).grid(row=i // 2, column=(i % 2) * 2, sticky="w", padx=4, pady=3)
            ttk.Entry(controls, textvariable=var, width=26).grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="ew", padx=4, pady=3)

        controls.columnconfigure(1, weight=1)
        controls.columnconfigure(3, weight=1)

        options_row = ttk.Frame(frm)
        options_row.pack(fill=tk.X, pady=8)
        ttk.Checkbutton(options_row, text="Auto-enrich context (yfinance/FRED)", variable=self.auto_enrich).pack(side=tk.LEFT)
        ttk.Button(options_row, text="Run Analysis", command=self._run_analysis).pack(side=tk.LEFT, padx=12)
        ttk.Label(options_row, textvariable=self.status).pack(side=tk.LEFT)

        self.summary = tk.Text(frm, height=8)
        self.summary.pack(fill=tk.X, pady=6)

        self.tabs = ttk.Notebook(frm)
        self.tabs.pack(fill=tk.BOTH, expand=True)

        self.table_frames: dict[str, ttk.Treeview] = {}
        for name in ["events", "outcomes", "strategy_summary", "conditional", "tags"]:
            frame = ttk.Frame(self.tabs)
            self.tabs.add(frame, text=name)
            tree = ttk.Treeview(frame, show="headings")
            tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
            yscroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
            yscroll.pack(side=tk.RIGHT, fill=tk.Y)
            tree.configure(yscrollcommand=yscroll.set)
            self.table_frames[name] = tree

    def _render_df(self, name: str, df: pd.DataFrame, max_rows: int = 300) -> None:
        tree = self.table_frames[name]
        tree.delete(*tree.get_children())

        if df.empty:
            tree["columns"] = ["info"]
            tree.heading("info", text="info")
            tree.column("info", width=400)
            tree.insert("", tk.END, values=("No rows",))
            return

        shown = df.head(max_rows).copy()
        cols = list(shown.columns)
        tree["columns"] = cols
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="w")

        for _, row in shown.iterrows():
            tree.insert("", tk.END, values=[str(row[c]) for c in cols])

    def _run_analysis(self) -> None:
        self.status.set("Running...")
        self.summary.delete("1.0", tk.END)

        def task() -> None:
            try:
                result = run_pipeline(
                    PipelineConfig(
                        symbol=self.symbol.get().strip(),
                        years=int(self.years.get().strip()),
                        data_source=self.data_source.get().strip(),
                        input_csv=self.input_csv.get().strip() or None,
                        bb_window=int(self.bb_window.get().strip()),
                        bb_std=float(self.bb_std.get().strip()),
                        forward_bars=int(self.forward_bars.get().strip()),
                        auto_enrich=bool(self.auto_enrich.get()),
                        option_symbol=self.option_symbol.get().strip(),
                        dte_list=self.dte_list.get().strip(),
                        entry_delay_bars=self.entry_delay_bars.get().strip(),
                    )
                )

                def on_success() -> None:
                    self.summary.insert(
                        "1.0",
                        json.dumps(
                            {
                                "events": len(result["events"]),
                                "outcomes": len(result["outcomes"]),
                                "strategy_rows": len(result["strategy_results"]),
                                "probabilities": result["probabilities"],
                            },
                            indent=2,
                        ),
                    )
                    self._render_df("events", result["events"])
                    self._render_df("outcomes", result["outcomes"])
                    self._render_df("strategy_summary", result["strategy_summary"])
                    self._render_df("conditional", result["conditional"])
                    self._render_df("tags", result["tags"])
                    self.status.set("Done")

                self.after(0, on_success)
            except Exception as exc:
                self.after(0, lambda: (self.summary.insert("1.0", f"Error:\n{exc}"), self.status.set("Failed")))

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        row = 0
        for label, var in [
            ("Symbol", self.symbol),
            ("Years", self.years),
            ("Data Source (yfinance/csv)", self.data_source),
            ("Input CSV (if source=csv)", self.input_csv),
            ("Option Symbol (XSP/SPX)", self.option_symbol),
            ("Output Directory", self.output_dir),
        ]:
            ttk.Label(frm, text=label).grid(row=row, column=0, sticky="w", pady=4)
            ttk.Entry(frm, textvariable=var, width=60).grid(row=row, column=1, sticky="ew", pady=4)
            row += 1

        ttk.Button(frm, text="Browse CSV", command=self._browse_csv).grid(row=3, column=2, padx=8)
        ttk.Checkbutton(frm, text="Auto-enrich context (yfinance/FRED)", variable=self.auto_enrich).grid(row=row, column=0, sticky="w", pady=4)
        row += 1

        ttk.Button(frm, text="Run Analysis", command=self._run_analysis).grid(row=row, column=0, pady=8)
        ttk.Label(frm, textvariable=self.status).grid(row=row, column=1, sticky="w")

        row += 1
        self.output = tk.Text(frm, height=20)
        self.output.grid(row=row, column=0, columnspan=3, sticky="nsew", pady=8)

        frm.columnconfigure(1, weight=1)
        frm.rowconfigure(row, weight=1)

    def _browse_csv(self) -> None:
        path = filedialog.askopenfilename(title="Select OHLCV CSV")
        if path:
            self.input_csv.set(path)

    def _run_analysis(self) -> None:
        self.status.set("Running...")
        self.output.delete("1.0", tk.END)

        def task() -> None:
            cmd = [
                "python",
                "-m",
                "spy_research.cli",
                "--symbol",
                self.symbol.get(),
                "--years",
                self.years.get(),
                "--data-source",
                self.data_source.get(),
                "--option-symbol",
                self.option_symbol.get(),
                "--output-dir",
                self.output_dir.get(),
            ]
            if self.data_source.get() == "csv" and self.input_csv.get().strip():
                cmd.extend(["--input-csv", self.input_csv.get().strip()])
            if self.auto_enrich.get():
                cmd.append("--auto-enrich")

            proc = subprocess.run(cmd, capture_output=True, text=True)
            text = proc.stdout + "\n" + proc.stderr
            self.output.insert("1.0", text)

            probs_path = Path(self.output_dir.get()) / "probabilities.json"
            if probs_path.exists():
                try:
                    probs = json.loads(probs_path.read_text(encoding="utf-8"))
                    self.output.insert("1.0", f"Summary:\n{json.dumps(probs, indent=2)}\n\n")
                except Exception:
                    pass

            self.status.set("Done" if proc.returncode == 0 else "Failed")
main

        threading.Thread(target=task, daemon=True).start()


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
