
import tkinter as tk
from tkinter import ttk


class ResultsTable:
    """Manage the receipt results table."""

    def __init__(self, parent):
        # Create a frame to contain the results table.
        self.frame = ttk.Frame(parent)

        # Define the columns used to display receipt information.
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

        # Create the table using Tkinter's Treeview widget.
        self.table = ttk.Treeview(
            self.frame,
            columns=self.columns,
            show="headings",
        )

        # Configure the heading and width of each column.
        for column in self.columns:
            self.table.heading(
                column,
                text=column.replace("_", " ")
            )

            self.table.column(
                column,
                width=120,
                minwidth=80,
                anchor="center"
            )

        # Add a vertical scrollbar to the table.
        scrollbar_y = ttk.Scrollbar(
            self.frame,
            orient="vertical",
            command=self.table.yview
        )

        # Add a horizontal scrollbar for wide tables.
        scrollbar_x = ttk.Scrollbar(
            self.frame,
            orient="horizontal",
            command=self.table.xview
        )

        # Connect the scrollbars to the table.
        self.table.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        # Arrange the table and scrollbars inside the frame.
        self.table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scrollbar_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        # Allow the table to expand when the window is resized.
        self.frame.rowconfigure(0, weight=1)
        self.frame.columnconfigure(0, weight=1)

    def display_records(self, records):
        """Clear the table and display new receipt records."""

        # Remove previously displayed rows.
        self.clear()

        # Insert each receipt record into the table.
        for record in records:
            values = [
                record.get(column, "")
                for column in self.columns
            ]

            self.table.insert(
                "",
                tk.END,
                values=values
            )

    def clear(self):
        """Remove all rows from the results table."""

        for item in self.table.get_children():
            self.table.delete(item)

    def pack(self, **kwargs):
        """Allow the results frame to be arranged using pack()."""
        self.frame.pack(**kwargs)

    def grid(self, **kwargs):
        """Allow the results frame to be arranged using grid()."""
        self.frame.grid(**kwargs)
