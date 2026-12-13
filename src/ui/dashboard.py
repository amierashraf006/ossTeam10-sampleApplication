
import tkinter as tk
from tkinter import ttk

from src.ui.results import ResultsTable


class Dashboard:
    """Build and manage the main ReceiptSort application interface."""

    def __init__(self, parent, api_key, status, callbacks, categories):
        # Keep a reference to the main application window.
        self.parent = parent

        # Store the shared application variables.
        self.api_key = api_key
        self.status = status

        # Store functions provided by the main application.
        self.callbacks = callbacks

        # Store the categories loaded from the JSON file.
        self.categories = categories.copy()

        # Configure the interface appearance.
        self.style = ttk.Style(parent)

        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        # Define reusable text styles.
        self.style.configure(
            "Title.TLabel",
            font=("Segoe UI", 20, "bold")
        )

        self.style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 10)
        )

        # Create the main container.
        self.outer = ttk.Frame(parent, padding=18)
        self.outer.pack(fill="both", expand=True)

        # Build each section of the dashboard.
        self._build_header()
        self._build_configuration()
        self._build_categories()
        self._build_file_selection()
        self._build_actions()
        self._build_results()
        self._build_footer()

    def _build_header(self):
        """Create the application title and description."""

        header = ttk.Frame(self.outer)
        header.pack(fill="x", pady=(0, 14))

        ttk.Label(
            header,
            text="ReceiptSort",
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text="AI-powered receipt extraction and expense data export",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(3, 0))

    def _build_configuration(self):
        """Create the Gemini API key input section."""

        settings = ttk.LabelFrame(
            self.outer,
            text="Configuration",
            padding=10
        )
        settings.pack(fill="x", pady=(0, 12))

        ttk.Label(
            settings,
            text="Gemini API key:"
        ).pack(side="left")

        self.api_entry = ttk.Entry(
            settings,
            textvariable=self.api_key,
            show="•",
            width=48
        )
        self.api_entry.pack(side="left", padx=8)

        ttk.Label(
            settings,
            text="(kept in this session only)"
        ).pack(side="left")

    
    def _build_categories(self):
        """Create the category management section."""

        # Create a separate section for managing receipt categories.
        category_frame = ttk.LabelFrame(
            self.outer,
            text="Category Management",
            padding=10
        )
        category_frame.pack(fill="x", pady=(0, 12))

        # Explain how categories are used by the AI.
        ttk.Label(
            category_frame,
            text="Choose the main categories used by AI when classifying receipts:"
        ).pack(anchor="w", pady=(0, 8))

        # Display all currently saved categories.
        self.category_list = tk.Listbox(
            category_frame,
            height=5,
            selectmode=tk.SINGLE,
            activestyle="none"
        )
        self.category_list.pack(fill="x", pady=(0, 8))

        # Add input and management buttons.
        controls = ttk.Frame(category_frame)
        controls.pack(fill="x")

        self.new_category_entry = ttk.Entry(controls, width=30)
        self.new_category_entry.pack(side="left", padx=(0, 8))

        ttk.Button(
            controls,
            text="Add category",
            command=self._add_category
        ).pack(side="left")

        ttk.Button(
            controls,
            text="Remove selected",
            command=self._remove_category
        ).pack(side="left", padx=8)

        # Display the initial category list.
        self._refresh_categories()

    def _refresh_categories(self):
        """Refresh the category list displayed in the dashboard."""

        self.category_list.delete(0, tk.END)

        for category in self.categories:
            self.category_list.insert(tk.END, category)

    def _add_category(self):
        """Add a new category using the category service."""

        category = self.new_category_entry.get().strip()

        try:
            # Use the category service to validate and save the new category.
            self.categories = self.callbacks["add_category"](
                self.categories,
                category
            )

            # Refresh the list after adding the category.
            self._refresh_categories()

            # Clear the input field.
            self.new_category_entry.delete(0, tk.END)

        except ValueError as exc:
            from tkinter import messagebox
            messagebox.showwarning("Invalid category", str(exc))

    def _remove_category(self):
        """Remove the selected category using the category service."""

        # Get the currently selected category from the list.
        selection = self.category_list.curselection()

        if not selection:
            from tkinter import messagebox
            messagebox.showwarning(
                "No selection",
                "Please select a category to remove."
            )
            return

        category = self.category_list.get(selection[0])

        try:
            # Ask the category service to remove and save the category.
            self.categories = self.callbacks["remove_category"](
                self.categories,
                category
            )

            # Refresh the displayed category list.
            self._refresh_categories()

        except ValueError as exc:
            from tkinter import messagebox
            messagebox.showwarning("Cannot remove category", str(exc))

    def _build_file_selection(self):
        """Create file selection buttons and the selected-file list."""

        actions = ttk.LabelFrame(
            self.outer,
            text="1. Choose input",
            padding=10
        )
        actions.pack(fill="x", pady=(0, 12))

        # Connect buttons to functions provided by the main application.
        ttk.Button(
            actions,
            text="Add receipt files",
            command=self.callbacks["add_files"]
        ).pack(side="left")

        ttk.Button(
            actions,
            text="Add ZIP archive",
            command=self.callbacks["add_zip"]
        ).pack(side="left", padx=8)

        ttk.Button(
            actions,
            text="Clear selection",
            command=self.callbacks["clear_selection"]
        ).pack(side="left")

        # Display the number of selected files.
        self.file_count = ttk.Label(
            actions,
            text="No files selected"
        )
        self.file_count.pack(side="right")

        # Display the selected file paths.
        self.file_list = tk.Listbox(
            self.outer,
            height=4,
            activestyle="none"
        )
        self.file_list.pack(fill="x", pady=(0, 12))

    def _build_actions(self):
        """Create processing, export, and status controls."""

        controls = ttk.Frame(self.outer)
        controls.pack(fill="x", pady=(0, 12))

        self.process_button = ttk.Button(
            controls,
            text="2. Process with AI",
            command=self.callbacks["process"]
        )
        self.process_button.pack(side="left")

        self.export_button = ttk.Button(
            controls,
            text="3. Export to Excel",
            command=self.callbacks["export"],
            state="disabled"
        )
        self.export_button.pack(side="left", padx=8)

        ttk.Label(
            controls,
            textvariable=self.status
        ).pack(side="left", padx=12)

    def _build_results(self):
        """Create the receipt results section."""

        results_frame = ttk.LabelFrame(
            self.outer,
            text="Extracted receipt data",
            padding=8
        )
        results_frame.pack(fill="both", expand=True)

        self.results_table = ResultsTable(results_frame)

        self.results_table.pack(
            fill="both",
            expand=True
        )

    def _build_footer(self):
        """Create the application footer."""

        ttk.Label(
            self.outer,
            text=(
                "Tip: AI parsing and Excel generation are "
                "performed by the receiptsort library."
            ),
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(10, 0))

    def update_file_list(self, paths):
        """Refresh the displayed list of selected files."""

        self.file_list.delete(0, tk.END)

        for path in paths:
            self.file_list.insert(tk.END, str(path))

        count = len(paths)

        self.file_count.config(
            text=f"{count} file(s) selected"
        )

    def display_records(self, records):
        """Display processed records in the results table."""

        self.results_table.display_records(records)

    def set_processing(self, processing):
        """Enable or disable the processing button."""

        self.process_button.config(
            state="disabled" if processing else "normal"
        )

    def set_export_enabled(self, enabled):
        """Enable or disable the Excel export button."""

        self.export_button.config(
            state="normal" if enabled else "disabled"
        )
