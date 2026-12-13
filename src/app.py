"""
ReceiptSort - Tkinter Demo
A small desktop interface for showcasing the receiptsort Python library.

Run:
    python -m pip install receiptsort==0.2.0
    python -m pip install pandas openpyxl
    python app.py

The library handles receipt extraction, AI parsing, and Excel export.
This app only handles file selection and displaying results.
"""

from __future__ import annotations

import os
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import pandas as pd

try:
    from receiptsort import extract_zip, parse_document, export_to_excel
except ImportError:
    # Supports installations where the functions are exposed from core.py.
    from receiptsort.core import extract_zip, parse_document, export_to_excel


APP_TITLE = "ReceiptSort | AI Receipt Analyzer"
SUPPORTED_FILES = {".jpeg", ".jpg", ".png", ".pdf", ".csv", ".xlsx"}
COLUMNS = [
    "Date", "Time", "Receipt_Number", "Type", "Vendor", "Category",
    "Sub_Category", "Subtotal", "Tax", "Total_Amount", "Currency",
    "Payment_Method", "AI_Inferred",
]
DEFAULT_CATEGORIES = [
    "Transportation", "Food & Dining", "Utilities", "Office & Supplies",
    "IT & Hardware", "Banking & Finance", "Accommodation", "Other",
]


class ReceiptSortApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1180x760")
        self.minsize(900, 580)

        self.selected_paths: list[Path] = []
        self.records: list[dict] = []
        self.api_key = tk.StringVar()
        self.status = tk.StringVar(value="Select receipt files or a ZIP archive to begin.")
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10))
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        outer = ttk.Frame(self, padding=18)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 14))
        ttk.Label(header, text="ReceiptSort", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="AI-powered receipt extraction and expense data export",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        settings = ttk.LabelFrame(outer, text="Configuration", padding=10)
        settings.pack(fill="x", pady=(0, 12))
        ttk.Label(settings, text="Gemini API key:").pack(side="left")
        self.api_entry = ttk.Entry(settings, textvariable=self.api_key, show="•", width=48)
        self.api_entry.pack(side="left", padx=8)
        ttk.Label(settings, text="(kept in this session only)").pack(side="left")

        actions = ttk.LabelFrame(outer, text="1. Choose input", padding=10)
        actions.pack(fill="x", pady=(0, 12))
        ttk.Button(actions, text="Add receipt files", command=self.add_files).pack(side="left")
        ttk.Button(actions, text="Add ZIP archive", command=self.add_zip).pack(side="left", padx=8)
        ttk.Button(actions, text="Clear selection", command=self.clear_selection).pack(side="left")
        self.file_count = ttk.Label(actions, text="No files selected")
        self.file_count.pack(side="right")

        self.file_list = tk.Listbox(outer, height=4, activestyle="none")
        self.file_list.pack(fill="x", pady=(0, 12))

        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=(0, 12))
        self.process_button = ttk.Button(
            controls, text="2. Process with AI", command=self.process_receipts
        )
        self.process_button.pack(side="left")
        self.export_button = ttk.Button(
            controls, text="3. Export to Excel", command=self.export_excel, state="disabled"
        )
        self.export_button.pack(side="left", padx=8)
        ttk.Label(controls, textvariable=self.status).pack(side="left", padx=12)

        results_frame = ttk.LabelFrame(outer, text="Extracted receipt data", padding=8)
        results_frame.pack(fill="both", expand=True)

        table_wrap = ttk.Frame(results_frame)
        table_wrap.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table_wrap, columns=COLUMNS, show="headings")
        y_scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        widths = {
            "Date": 90, "Time": 75, "Receipt_Number": 120, "Type": 145,
            "Vendor": 150, "Category": 140, "Sub_Category": 130,
            "Subtotal": 90, "Tax": 75, "Total_Amount": 105, "Currency": 75,
            "Payment_Method": 115, "AI_Inferred": 90,
        }
        for col in COLUMNS:
            self.tree.heading(col, text=col.replace("_", " "))
            self.tree.column(col, width=widths.get(col, 100), minwidth=65, stretch=False)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_wrap.rowconfigure(0, weight=1)
        table_wrap.columnconfigure(0, weight=1)

        footer = ttk.Label(
            outer,
            text="Tip: The AI parsing and Excel generation are performed by the receiptsort library.",
            style="Subtitle.TLabel",
        )
        footer.pack(anchor="w", pady=(10, 0))

    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Select receipt files",
            filetypes=[
                ("Supported receipts", "*.jpg *.jpeg *.png *.pdf *.csv *.xlsx"),
                ("All files", "*.*"),
            ],
        )
        self._add_paths([Path(p) for p in paths])

    def add_zip(self):
        path = filedialog.askopenfilename(
            title="Select ZIP archive",
            filetypes=[("ZIP archives", "*.zip"), ("All files", "*.*")],
        )
        if path:
            self._add_paths([Path(path)])

    def _add_paths(self, paths: list[Path]):
        existing = {str(p) for p in self.selected_paths}
        for path in paths:
            if path.suffix.lower() == ".zip" or path.suffix.lower() in SUPPORTED_FILES:
                if str(path) not in existing:
                    self.selected_paths.append(path)
                    existing.add(str(path))
            else:
                messagebox.showwarning("Unsupported file", f"Skipped: {path.name}")
        self._refresh_file_list()

    def _refresh_file_list(self):
        self.file_list.delete(0, tk.END)
        for path in self.selected_paths:
            self.file_list.insert(tk.END, str(path))
        count = len(self.selected_paths)
        self.file_count.config(text=f"{count} item(s) selected")

    def clear_selection(self):
        self.selected_paths.clear()
        self._refresh_file_list()
        self.status.set("Selection cleared.")

    def process_receipts(self):
        if not self.selected_paths:
            messagebox.showinfo("No files", "Please add receipt files or a ZIP archive first.")
            return

        self.process_button.config(state="disabled")
        self.status.set("Processing... please wait.")
        self.update_idletasks()

        all_records = []
        errors = []

        try:
            with tempfile.TemporaryDirectory(prefix="receiptsort_") as temp_dir:
                temp_root = Path(temp_dir)

                for index, source in enumerate(self.selected_paths, start=1):
                    try:
                        if source.suffix.lower() == ".zip":
                            extract_dir = temp_root / f"zip_{index}"
                            extract_dir.mkdir(parents=True, exist_ok=True)
                            extracted = extract_zip(str(source), str(extract_dir))
                            documents = [Path(p) for p in extracted]
                        else:
                            documents = [source]

                        for document in documents:
                            if document.suffix.lower() not in SUPPORTED_FILES:
                                continue
                            try:
                                kwargs = {}
                                key = self.api_key.get().strip()
                                if key:
                                    kwargs["api_key"] = key
                                parsed = parse_document(str(document), **kwargs)
                                if isinstance(parsed, dict):
                                    parsed = [parsed]
                                if parsed:
                                    all_records.extend(parsed)
                            except Exception as exc:
                                errors.append(f"{document.name}: {exc}")
                    except Exception as exc:
                        errors.append(f"{source.name}: {exc}")

            self.records = all_records
            self._show_records()
            self.export_button.config(state="normal" if self.records else "disabled")
            self.status.set(f"Finished: {len(self.records)} record(s), {len(errors)} error(s).")

            if errors:
                messagebox.showwarning(
                    "Some files could not be processed",
                    "\n".join(errors[:10]) + (
                        f"\n... and {len(errors) - 10} more" if len(errors) > 10 else ""
                    ),
                )
            elif not self.records:
                messagebox.showinfo("No results", "No receipt records were returned by the library.")
        finally:
            self.process_button.config(state="normal")

    def _show_records(self):
        self.tree.delete(*self.tree.get_children())
        for record in self.records:
            values = []
            for col in COLUMNS:
                value = record.get(col, "")
                if value is None:
                    value = ""
                values.append(str(value))
            self.tree.insert("", tk.END, values=values)

    def export_excel(self):
        if not self.records:
            return
        output = filedialog.asksaveasfilename(
            title="Save Excel workbook",
            defaultextension=".xlsx",
            initialfile="receiptsort_results.xlsx",
            filetypes=[("Excel workbook", "*.xlsx")],
        )
        if not output:
            return
        try:
            export_to_excel(self.records, output)
            messagebox.showinfo("Export complete", f"Excel file saved to:\n{output}")
            self.status.set(f"Exported {len(self.records)} record(s).")
        except Exception as exc:
            messagebox.showerror("Export failed", str(exc))


if __name__ == "__main__":
    ReceiptSortApp().mainloop()
