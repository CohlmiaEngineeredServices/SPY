from __future__ import annotations

import json
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("SPY 4H Bollinger Research GUI")
        self.geometry("820x560")

        self.symbol = tk.StringVar(value="SPY")
        self.years = tk.StringVar(value="5")
        self.data_source = tk.StringVar(value="yfinance")
        self.input_csv = tk.StringVar(value="")
        self.option_symbol = tk.StringVar(value="XSP")
        self.output_dir = tk.StringVar(value="outputs")
        self.auto_enrich = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value="Ready")

        self._build()

    def _build(self) -> None:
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

        threading.Thread(target=task, daemon=True).start()


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
