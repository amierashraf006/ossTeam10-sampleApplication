import tkinter as tk
from tkinter import font, messagebox, ttk

from src.ui.results import ResultsWindow


BACKGROUND = "#f2f6f2"
SURFACE = "#fcfdfa"
UPLOAD_CARD = "#ffffff"
UPLOAD_ZONE = "#f4f9f5"
UPLOAD_BORDER = "#91ad9a"
HEADER = "#e4efe5"
BORDER = "#cbdacf"
TEXT = "#223a2f"
MUTED = "#4e6658"
ACCENT = "#4a705b"
SELECTED = "#dbeadd"
BODY_FONT = ("Segoe UI", 10)


class Dashboard:
    """Build and manage the main ReceiptSort application interface."""

    def __init__(self, parent, api_key, status, callbacks, categories):
        self.parent = parent
        self.api_key = api_key
        self.status = status
        self.callbacks = callbacks
        self.categories = categories.copy()
        self.records = []
        self.preview = None

        self.style = ttk.Style(parent)
        self._configure_styles()

        self.outer = ttk.Frame(parent, style="App.TFrame", padding=24)
        self.outer.pack(fill="both", expand=True)
        self._build_header()

        workspace = ttk.Frame(self.outer, style="App.TFrame")
        workspace.pack(fill="both", expand=True)
        workspace.columnconfigure(0, weight=1, uniform="workspace")
        workspace.columnconfigure(1, weight=1, uniform="workspace")
        workspace.rowconfigure(0, weight=1)

        left = ttk.Frame(workspace, style="App.TFrame")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        right = ttk.Frame(workspace, style="App.TFrame")
        right.grid(row=0, column=1, sticky="new", padx=(16, 0))
        right.columnconfigure(0, weight=1)
        # Let the upload card shrink before the status text.
        right.rowconfigure(0, weight=1)

        self._build_actions(workspace)
        self._build_configuration(left)
        self._build_categories(left)
        self._build_file_selection(right)
        ttk.Label(
            right, textvariable=self.status, style="Status.TLabel",
            wraplength=320, justify="left"
        ).grid(row=1, column=0, sticky="w")

    def _configure_styles(self):
        self.style.theme_use("clam")
        self.style.configure("App.TFrame", background=BACKGROUND)
        self.style.configure("TFrame", background=SURFACE)
        self.style.configure("Header.TFrame", background=HEADER)
        self.style.configure("TLabel", background=SURFACE, foreground=TEXT, font=BODY_FONT)
        self.style.configure("App.TLabel", background=BACKGROUND)
        self.style.configure("Hint.App.TLabel", foreground=MUTED)
        self.style.configure("Section.App.TLabel", font=("Segoe UI", 13, "bold"))
        self.style.configure("Status.TLabel", background=BACKGROUND, foreground=MUTED)
        self.style.configure(
            "Title.TLabel", background=HEADER, foreground=TEXT, font=("Georgia", 30, "bold")
        )
        self.style.configure(
            "Subtitle.TLabel", background=HEADER, foreground=MUTED, font=("Trebuchet MS", 12)
        )
        self.style.configure("UploadCard.TFrame", background=UPLOAD_CARD)
        self.style.configure("UploadZone.TFrame", background=UPLOAD_ZONE)
        self.style.configure(
            "UploadTitle.TLabel", background=UPLOAD_ZONE, font=("Segoe UI", 15, "bold")
        )
        self.style.configure("UploadHint.TLabel", background=UPLOAD_ZONE, foreground=MUTED)
        self.style.configure("FileCount.TLabel", background=UPLOAD_CARD, foreground=MUTED)
        self.style.configure(
            "TEntry", fieldbackground=UPLOAD_CARD, foreground=TEXT,
            bordercolor=BORDER, padding=(6, 4)
        )
        self.style.map("TEntry", bordercolor=[("focus", ACCENT)])
        self.style.configure(
            "TCombobox", background=HEADER, bordercolor=BORDER, arrowcolor=ACCENT, padding=(6, 4)
        )
        self.style.map(
            "TCombobox", fieldbackground=[("readonly", UPLOAD_CARD)],
            foreground=[("readonly", TEXT)], bordercolor=[("focus", ACCENT)]
        )

        self.style.configure(
            "TButton", font=BODY_FONT, padding=(10, 6), foreground=TEXT,
            background=HEADER, bordercolor=BORDER, lightcolor=HEADER, darkcolor=HEADER
        )
        self.style.map(
            "TButton",
            background=[("disabled", BACKGROUND), ("pressed", "#c7ddcc"), ("active", SELECTED)],
            foreground=[("disabled", MUTED)],
            bordercolor=[("focus", ACCENT)],
        )
        self.style.configure(
            "Primary.TButton", foreground="#ffffff", background=ACCENT,
            bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT
        )
        self.style.map(
            "Primary.TButton",
            background=[("disabled", BACKGROUND), ("pressed", "#365343"), ("active", "#3f614e")],
            foreground=[("disabled", MUTED)],
            bordercolor=[("focus", TEXT)],
        )
        self.style.configure(
            "Treeview", background=SURFACE, fieldbackground=SURFACE, foreground=TEXT,
            font=BODY_FONT, bordercolor=BORDER,
            rowheight=font.Font(root=self.parent, font=BODY_FONT).metrics("linespace") + 8
        )
        self.style.configure(
            "Treeview.Heading", background=HEADER, foreground=TEXT, bordercolor=BORDER,
            font=("Segoe UI", 10, "bold"), padding=(6, 5)
        )
        self.style.map("Treeview.Heading", background=[("active", SELECTED)])
        self.style.map("Treeview", background=[("selected", SELECTED)], foreground=[("selected", TEXT)])
        for orientation in ("Horizontal", "Vertical"):
            self.style.configure(
                f"{orientation}.TScrollbar", background=HEADER, troughcolor=BACKGROUND,
                bordercolor=BORDER, arrowcolor=MUTED
            )

    def _build_header(self):
        header = ttk.Frame(self.outer, style="Header.TFrame", padding=(16, 22))
        header.pack(fill="x", pady=(0, 34))
        ttk.Label(header, text="ReceiptSort", style="Title.TLabel").pack()
        ttk.Label(
            header,
            text="AI-powered receipt extraction and expense data export",
            style="Subtitle.TLabel",
        ).pack(pady=(6, 0))

    def _build_configuration(self, parent):
        settings = ttk.Frame(parent, style="App.TFrame")
        settings.pack(fill="x", pady=(0, 12))
        ttk.Label(settings, text="Configuration", style="Section.App.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        ttk.Label(settings, text="Gemini API key", style="App.TLabel").pack(anchor="w")
        self.api_entry = ttk.Entry(settings, textvariable=self.api_key, show="\u2022")
        self.api_entry.pack(fill="x", pady=(5, 4))
        ttk.Label(
            settings, text="Kept in this session only.", style="Hint.App.TLabel"
        ).pack(anchor="w")

    @staticmethod
    def _build_category_divider(parent):
        divider = tk.Canvas(
            parent, width=1, height=20, background=BACKGROUND, highlightthickness=0
        )
        divider.pack(fill="x", pady=(0, 5))

        def redraw(event):
            divider.delete("all")
            center = event.width // 2
            middle = event.height // 2
            if center <= 15:
                return

            # Keep a small botanical motif centered between the two rules.
            divider.create_line(0, middle, center - 15, middle, fill=BORDER)
            divider.create_line(center + 15, middle, event.width, middle, fill=BORDER)
            divider.create_line(
                center - 3, middle + 7, center + 2, middle + 1, center + 7, middle - 4,
                fill=ACCENT, smooth=True
            )
            divider.create_polygon(
                center + 1, middle + 2, center + 1, middle - 4, center + 6, middle - 7,
                center + 10, middle - 7, center + 10, middle - 7, center + 9, middle - 2,
                center + 6, middle + 1, center + 1, middle + 2,
                fill=ACCENT, smooth=True
            )
            divider.create_polygon(
                center + 1, middle + 3, center - 4, middle + 3, center - 8, middle,
                center - 10, middle - 4, center - 10, middle - 4, center - 5, middle - 3,
                center - 1, middle - 1, center + 1, middle + 3,
                fill=UPLOAD_BORDER, smooth=True
            )

        divider.bind("<Configure>", redraw)

    def _build_categories(self, parent):
        self._build_category_divider(parent)
        panel = ttk.Frame(parent, style="App.TFrame")
        panel.pack(fill="x")
        ttk.Label(panel, text="Category Management", style="Section.App.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        selector = ttk.Frame(panel, style="App.TFrame")
        selector.pack(fill="x", pady=(0, 12))
        ttk.Label(selector, text="Saved categories", style="App.TLabel").pack(
            side="left", padx=(0, 8)
        )
        # The native pop-up scrolls when there are more than six categories.
        self.category_picker = ttk.Combobox(
            selector, state="readonly", height=6, font=BODY_FONT, exportselection=False
        )
        self.category_picker.pack(side="left", fill="x", expand=True)
        self._refresh_categories()

        ttk.Label(panel, text="New category", style="App.TLabel").pack(anchor="w")
        self.new_category_entry = ttk.Entry(panel)
        self.new_category_entry.pack(fill="x", pady=(4, 8))

        controls = ttk.Frame(panel, style="App.TFrame")
        controls.pack(fill="x")
        ttk.Button(controls, text="Add category", command=self._add_category).pack(side="left")
        ttk.Button(
            controls, text="Remove selected", command=self._remove_category
        ).pack(side="left", padx=(8, 0))

    def _refresh_categories(self, selected=""):
        self.category_picker.configure(values=self.categories)
        self.category_picker.set(selected)

    def _add_category(self):
        category = self.new_category_entry.get().strip()
        try:
            self.categories = self.callbacks["add_category"](self.categories, category)
            self._refresh_categories(selected=category)
            self.new_category_entry.delete(0, tk.END)
        except ValueError as exc:
            messagebox.showwarning("Invalid category", str(exc), parent=self.parent)

    def _remove_category(self):
        if self.category_picker.current() == -1:
            messagebox.showwarning(
                "No selection", "Please select a category to remove.", parent=self.parent
            )
            return

        category = self.category_picker.get()
        try:
            self.categories = self.callbacks["remove_category"](self.categories, category)
            self._refresh_categories()
        except ValueError as exc:
            messagebox.showwarning("Cannot remove category", str(exc), parent=self.parent)

    def _build_file_selection(self, parent):
        card = ttk.Frame(parent, style="App.TFrame")
        card.grid(row=0, column=0, sticky="nsew", pady=(0, 14))
        self._draw_rounded_background(
            card, background=BACKGROUND, fill=UPLOAD_CARD, outline=BORDER, radius=14
        )

        content = ttk.Frame(card, style="UploadCard.TFrame")
        content.pack(fill="both", expand=True, padx=12, pady=12)

        zone = ttk.Frame(content, style="UploadCard.TFrame")
        zone.pack(fill="x", pady=(0, 8))
        self._draw_rounded_background(
            zone, background=UPLOAD_CARD, fill=UPLOAD_ZONE, outline=UPLOAD_BORDER,
            radius=10, dash=(6, 4)
        )

        upload = ttk.Frame(zone, style="UploadZone.TFrame")
        upload.pack(pady=16)
        icon = tk.Canvas(upload, width=28, height=24, background=UPLOAD_ZONE, highlightthickness=0)
        icon.pack(pady=(0, 2))
        icon.create_line(14, 17, 14, 3, fill=ACCENT, width=2, capstyle=tk.ROUND)
        icon.create_line(9, 8, 14, 3, 19, 8, fill=ACCENT, width=2, joinstyle=tk.ROUND)
        icon.create_line(
            5, 15, 5, 22, 23, 22, 23, 15, fill=ACCENT, width=2, joinstyle=tk.ROUND
        )
        ttk.Label(upload, text="Upload receipt files", style="UploadTitle.TLabel").pack()
        ttk.Label(
            upload, text="Select receipt images or a ZIP archive", style="UploadHint.TLabel"
        ).pack(pady=(1, 8))

        controls = ttk.Frame(upload, style="UploadZone.TFrame")
        controls.pack()
        ttk.Button(
            controls, text="+ Add Files", style="Primary.TButton",
            command=self.callbacks["add_files"]
        ).pack(side="left")
        ttk.Button(
            controls, text="Add ZIP", command=self.callbacks["add_zip"]
        ).pack(side="left", padx=(8, 0))

        selection = ttk.Frame(content, style="UploadCard.TFrame")
        selection.pack(fill="x", pady=(0, 6))
        self.file_count = ttk.Label(selection, text="0 files selected", style="FileCount.TLabel")
        self.file_count.pack(side="left")
        ttk.Button(
            selection, text="Clear selection", command=self.callbacks["clear_selection"]
        ).pack(side="right")

        self._build_selected_files(content)

    @staticmethod
    def _draw_rounded_background(parent, *, background, fill, outline, radius, dash=()):
        canvas = tk.Canvas(parent, background=background, borderwidth=0, highlightthickness=0)
        canvas.place(x=0, y=0, relwidth=1, relheight=1)

        def redraw(event):
            canvas.delete("background")
            inset = 2
            right, bottom = event.width - inset, event.height - inset
            corner = min(radius, (right - inset) / 2, (bottom - inset) / 2)
            if corner <= 0:
                return

            # The straight segments meet quadratic curves at each corner.
            canvas.create_polygon(
                inset + corner, inset, right - corner, inset, right, inset,
                right, inset + corner, right, bottom - corner, right, bottom,
                right - corner, bottom, inset + corner, bottom, inset, bottom,
                inset, bottom - corner, inset, inset + corner, inset, inset,
                smooth=True, splinesteps=12, fill=fill, outline=outline, dash=dash,
                tags="background",
            )

        canvas.bind("<Configure>", redraw)

    def _build_selected_files(self, parent):
        container = ttk.Frame(parent, style="UploadCard.TFrame")
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        # Request four rows and let the list shrink when space is tight.
        self.file_list = self._create_listbox(container, height=4, background=UPLOAD_CARD)
        self.file_list.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(container, orient="vertical", command=self.file_list.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        self.file_list.configure(yscrollcommand=vertical.set)

        horizontal = ttk.Scrollbar(container, orient="horizontal", command=self.file_list.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        horizontal.grid_remove()

        def update_horizontal_scrollbar(first, last):
            horizontal.set(first, last)
            if float(first) == 0 and float(last) == 1:
                horizontal.grid_remove()
            else:
                horizontal.grid()

        self.file_list.configure(xscrollcommand=update_horizontal_scrollbar)

    @staticmethod
    def _create_listbox(parent, *, height, background):
        return tk.Listbox(
            parent, height=height, width=1, selectmode=tk.SINGLE, activestyle="none",
            exportselection=False, font=BODY_FONT, background=background, foreground=TEXT,
            selectbackground=SELECTED, selectforeground=TEXT, relief="flat", borderwidth=0,
            highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT,
        )

    def _build_actions(self, parent):
        controls = ttk.Frame(parent, style="App.TFrame")
        controls.grid(row=1, column=0, columnspan=2, pady=(10, 0))

        self.process_button = ttk.Button(
            controls, text="Process with AI", style="Primary.TButton",
            command=self.callbacks["process"]
        )
        self.process_button.pack(side="left")
        self.preview_button = ttk.Button(
            controls, text="Preview results", command=self._open_preview, state="disabled"
        )
        self.preview_button.pack(side="left", padx=(8, 0))

    def update_file_list(self, paths):
        self.file_list.delete(0, tk.END)
        for path in paths:
            self.file_list.insert(tk.END, path.name)

        count = len(paths)
        unit = "file" if count == 1 else "files"
        self.file_count.config(text=f"{count} {unit} selected")

    def display_records(self, records):
        self.records = records
        if records:
            self._open_preview()
        elif self.preview is not None and self.preview.winfo_exists():
            self.preview.destroy()
            self.preview = None

    def _open_preview(self):
        if not self.records:
            return

        # Reuse an open preview so it always shows the latest results.
        if self.preview is None or not self.preview.winfo_exists():
            self.preview = ResultsWindow(self.parent, self.callbacks["export"])

        self.preview.display_records(self.records)
        self.preview.deiconify()
        self.preview.lift()

    def set_processing(self, processing):
        self.process_button.config(state="disabled" if processing else "normal")

    def set_export_enabled(self, enabled):
        # The controller signals when there are records to preview and export.
        self.preview_button.config(state="normal" if enabled else "disabled")
