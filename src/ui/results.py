import tkinter as tk
from tkinter import ttk


class ResultsWindow(tk.Toplevel):
    """Show the extracted receipts and Excel export in a separate window."""

    def __init__(self, parent, export):
        super().__init__(parent)
        self.title("ReceiptSort | Results preview")
        self.transient(parent)
        self.geometry("1000x520")
        self.minsize(440, 300)
        self.bind("<Escape>", lambda event: self.destroy())

        content = ttk.Frame(self, style="App.TFrame", padding=18)
        content.pack(fill="both", expand=True)

        ttk.Label(
            content, text="Extracted receipt data", style="Status.TLabel",
            font=("Georgia", 18, "bold")
        ).pack(anchor="w", pady=(0, 12))

        # Reserve the bottom row so the export button stays visible when resized.
        footer = ttk.Frame(content, style="App.TFrame")
        footer.pack(side="bottom", fill="x", pady=(12, 0))
        self.record_count = ttk.Label(footer, style="Status.TLabel")
        self.record_count.pack(side="left")
        self.export_button = ttk.Button(
            footer, text="Export to Excel", style="Primary.TButton", command=export
        )
        self.export_button.pack(side="right")
        ttk.Button(footer, text="Close", command=self.destroy).pack(side="right", padx=(0, 8))

        self.results_table = ResultsTable(content)
        self.results_table.pack(fill="both", expand=True)

    def display_records(self, records):
        self.results_table.display_records(records)
        count = len(records)
        self.record_count.configure(text=f"{count} record" if count == 1 else f"{count} records")


class ResultsTable:
    """Manage the receipt results table."""

    def __init__(self, parent):
        self.frame = ttk.Frame(parent)
        self.columns = (
            "Date",
            "Time",
            "Receipt_Number",
            "Type",
            "Vendor",
            "Category",
            "Sub_Category",
            "Subtotal",
            "Tax",
            "Total_Amount",
            "Currency",
            "Payment_Method",
            "AI_Inferred",
        )

        self.table = ttk.Treeview(self.frame, columns=self.columns, show="headings")
        for column in self.columns:
            self.table.heading(column, text=column.replace("_", " "))
            self.table.column(column, width=120, minwidth=80, anchor="center")
        self.table.tag_configure("alternate", background="#eff5ef")

        scrollbar_y = ttk.Scrollbar(self.frame, orient="vertical", command=self.table.yview)
        scrollbar_x = ttk.Scrollbar(self.frame, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")
        self.frame.rowconfigure(0, weight=1)
        self.frame.columnconfigure(0, weight=1)

    def display_records(self, records):
        self.clear()
        for index, record in enumerate(records):
            values = [record.get(column, "") for column in self.columns]
            tags = ("alternate",) if index % 2 else ()
            self.table.insert("", tk.END, values=values, tags=tags)

    def clear(self):
        for item in self.table.get_children():
            self.table.delete(item)

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def grid(self, **kwargs):
        self.frame.grid(**kwargs)
