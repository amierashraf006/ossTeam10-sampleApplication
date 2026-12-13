"""
ReceiptSort - Tkinter Demo
A small desktop interface for showcasing the receiptsort Python library.

Run:
    python -m pip install receiptsort==0.2.0
    python -m pip install pandas openpyxl
    python app.py

The receiptsort library handles receipt extraction, AI parsing,
and Excel export. The application controller connects the UI with the library services.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from src.services.receipt_service import (
    process_documents,
    export_records,
    SUPPORTED_FILES,
)
from src.ui.dashboard import Dashboard
from src.services.category_service import (
    load_categories,
    add_category,
    remove_category,
)

APP_TITLE = "ReceiptSort | AI Receipt Analyzer"

class ReceiptSortApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1180x760")
        self.minsize(900, 580)

        self.selected_paths: list[Path] = []
        self.records: list[dict] = []
        self.categories = load_categories()
        self.api_key = tk.StringVar()
        self.status = tk.StringVar(value="Select receipt files or a ZIP archive to begin.")
        self._build_ui()


    
    def _build_ui(self):
        """Initialize the dashboard and connect application functions."""

        # Provide the dashboard with functions from the main application.
        # The dashboard uses these functions when users click its buttons.
        callbacks = {
            "add_files": self.add_files,
            "add_zip": self.add_zip,
            "clear_selection": self.clear_selection,
            "process": self.process_receipts,
            "export": self.export_excel,
            "add_category": self.add_category,
            "remove_category": self.remove_category,
        }

        # Create the dashboard and pass the shared application variables.
        self.dashboard = Dashboard(
            parent=self,
            api_key=self.api_key,
            status=self.status,
            callbacks=callbacks,
            categories=self.categories
        )

    
    def add_files(self):
        """Open a file dialog to select receipt documents."""

        # Allow users to select multiple supported receipt files.
        paths = filedialog.askopenfilenames(
            title="Select receipt files",
            filetypes=[
                (
                    "Supported receipts",
                    "*.jpg *.jpeg *.png *.pdf *.csv *.xlsx"
                ),
                ("All files", "*.*"),
            ],
        )

        # Convert selected file paths into Path objects
        # and pass them to the existing file-selection method.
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
        """Refresh the selected-file list in the dashboard."""

        # Delegate the UI update to the dashboard.
        self.dashboard.update_file_list(self.selected_paths)

    def clear_selection(self):
        self.selected_paths.clear()
        self._refresh_file_list()
        self.status.set("Selection cleared.")

    def add_category(self, categories, category):
        """Add a category and update the application's category list."""

        self.categories = add_category(categories, category)
        return self.categories


    def remove_category(self, categories, category):
        """Remove a category and update the application's category list."""

        self.categories = remove_category(categories, category)
        return self.categories

    def process_receipts(self):
        """Handle receipt processing and update the application UI."""

        # Check whether the user has selected any files.
        if not self.selected_paths:
            messagebox.showinfo(
                "No files",
                "Please add receipt files or a ZIP archive first."
            )
            return

        self.dashboard.set_processing(True)

        self.status.set("Processing... please wait.")
        self.update_idletasks()

        try:
            # Delegate receipt extraction and AI parsing to the service module.
            self.records, errors = process_documents(
                self.selected_paths,
                self.api_key.get().strip(),
                self.categories
            )

            # Refresh the table with the newly processed records.
            self._show_records()

            # Enable Excel export only when records are available.
            self.dashboard.set_export_enabled(bool(self.records))

            # Display a summary of the processing results.
            self.status.set(
                f"Finished: {len(self.records)} record(s), "
                f"{len(errors)} error(s)."
            )

            # Show any errors without interrupting successful processing.
            if errors:
                messagebox.showwarning(
                    "Some files could not be processed",
                    "\n".join(errors[:10]) + (
                        f"\n... and {len(errors) - 10} more"
                        if len(errors) > 10 else ""
                    )
                )

            elif not self.records:
                messagebox.showinfo(
                    "No results",
                    "No receipt records were returned by the library."
                )

        except Exception as exc:
            # Display unexpected errors that occur during processing.
            messagebox.showerror("Processing failed", str(exc))

        finally:
            self.dashboard.set_processing(False)

    def _show_records(self):
        """Display processed records through the dashboard."""

        # Delegate record display to the dashboard.
        self.dashboard.display_records(self.records)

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
            export_records(self.records, output)
            messagebox.showinfo("Export complete", f"Excel file saved to:\n{output}")
            self.status.set(f"Exported {len(self.records)} record(s).")
        except Exception as exc:
            messagebox.showerror("Export failed", str(exc))


if __name__ == "__main__":
    ReceiptSortApp().mainloop()
