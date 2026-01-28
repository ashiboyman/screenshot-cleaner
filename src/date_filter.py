"""
Date Filter Component
Provides date range selection buttons and custom date picker.
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from typing import Callable, Optional, Tuple


class DateRangeDialog(ctk.CTkToplevel):
    """Dialog for selecting a custom date range with dark theme support."""

    def __init__(self, parent, callback: Callable[[datetime, datetime], None]):
        super().__init__(parent)
        self.callback = callback
        self.result = None

        self.title("Select Date Range")
        self.geometry("300x280")
        self.resizable(False, False)

        # Make dialog modal
        self.transient(parent)
        self.grab_set()

        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 300) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 220) // 2
        self.geometry(f"+{x}+{y}")

        self._create_widgets()

    def _create_widgets(self):
        # Main frame
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        today = datetime.now()

        # Start date
        ctk.CTkLabel(frame, text="Start Date", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 5)
        )

        # Start date inputs
        self.start_year = ctk.CTkEntry(frame, width=70, placeholder_text="YYYY")
        self.start_year.grid(row=1, column=0, padx=(0, 5))
        self.start_year.insert(0, str(today.year))

        self.start_month = ctk.CTkEntry(frame, width=50, placeholder_text="MM")
        self.start_month.grid(row=1, column=1, padx=(0, 5))
        self.start_month.insert(0, f"{today.month:02d}")

        self.start_day = ctk.CTkEntry(frame, width=50, placeholder_text="DD")
        self.start_day.grid(row=1, column=2)
        self.start_day.insert(0, f"{today.day:02d}")

        # End date
        ctk.CTkLabel(frame, text="End Date", font=("Segoe UI", 12, "bold")).grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(15, 5)
        )

        # End date inputs
        self.end_year = ctk.CTkEntry(frame, width=70, placeholder_text="YYYY")
        self.end_year.grid(row=3, column=0, padx=(0, 5))
        self.end_year.insert(0, str(today.year))

        self.end_month = ctk.CTkEntry(frame, width=50, placeholder_text="MM")
        self.end_month.grid(row=3, column=1, padx=(0, 5))
        self.end_month.insert(0, f"{today.month:02d}")

        self.end_day = ctk.CTkEntry(frame, width=50, placeholder_text="DD")
        self.end_day.grid(row=3, column=2)
        self.end_day.insert(0, f"{today.day:02d}")

        # Error label
        self.error_label = ctk.CTkLabel(
            frame, text="", font=("Segoe UI", 10), text_color="#FF6B6B"
        )
        self.error_label.grid(row=4, column=0, columnspan=3, pady=(10, 0))

        # Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=5, column=0, columnspan=3, pady=(15, 0))

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=80,
            fg_color="gray50",
            hover_color="gray40",
            command=self.destroy
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_frame,
            text="Apply",
            width=80,
            command=self._apply
        ).pack(side="left")

    def _parse_date(self, year_entry, month_entry, day_entry) -> Optional[datetime]:
        """Parse date from entry fields."""
        try:
            year = int(year_entry.get())
            month = int(month_entry.get())
            day = int(day_entry.get())
            return datetime(year, month, day)
        except (ValueError, TypeError):
            return None

    def _apply(self):
        start = self._parse_date(self.start_year, self.start_month, self.start_day)
        end = self._parse_date(self.end_year, self.end_month, self.end_day)

        if start is None or end is None:
            self.error_label.configure(text="Invalid date format")
            return

        # Ensure start <= end
        if start > end:
            start, end = end, start

        self.callback(start, end)
        self.destroy()


class DateFilter(ctk.CTkFrame):
    """Date filter component with preset buttons and custom range option."""

    FILTER_TODAY = "today"
    FILTER_3_DAYS = "3days"
    FILTER_WEEK = "week"
    FILTER_CUSTOM = "custom"

    def __init__(self, parent, on_filter_change: Callable[[str, Optional[Tuple[datetime, datetime]]], None]):
        super().__init__(parent, fg_color="transparent")
        self.on_filter_change = on_filter_change
        self.current_filter = self.FILTER_TODAY
        self.custom_range: Optional[Tuple[datetime, datetime]] = None
        self.buttons = {}

        self._create_widgets()
        self._update_button_states()

    def _create_widgets(self):
        # Button container
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", pady=10, padx=10)

        # Filter buttons
        button_configs = [
            (self.FILTER_TODAY, "Today"),
            (self.FILTER_3_DAYS, "Last 3 Days"),
            (self.FILTER_WEEK, "Last Week"),
            (self.FILTER_CUSTOM, "Custom..."),
        ]

        for filter_id, text in button_configs:
            btn = ctk.CTkButton(
                btn_frame,
                text=text,
                width=100,
                height=32,
                font=("Segoe UI", 12),
                command=lambda f=filter_id: self._on_button_click(f)
            )
            btn.pack(side="left", padx=(0, 10))
            self.buttons[filter_id] = btn

    def _on_button_click(self, filter_id: str):
        if filter_id == self.FILTER_CUSTOM:
            self._show_custom_dialog()
        else:
            self.current_filter = filter_id
            self.custom_range = None
            self._update_button_states()
            self.on_filter_change(filter_id, None)

    def _show_custom_dialog(self):
        def on_range_selected(start: datetime, end: datetime):
            self.current_filter = self.FILTER_CUSTOM
            self.custom_range = (start, end)
            self._update_button_states()
            self.on_filter_change(self.FILTER_CUSTOM, self.custom_range)

        DateRangeDialog(self.winfo_toplevel(), on_range_selected)

    def _update_button_states(self):
        """Update button appearance based on current selection."""
        for filter_id, btn in self.buttons.items():
            if filter_id == self.current_filter:
                btn.configure(fg_color=("#3B8ED0", "#1F6AA5"))
            else:
                btn.configure(fg_color=("gray70", "gray30"))

    def get_current_filter(self) -> Tuple[str, Optional[Tuple[datetime, datetime]]]:
        """Return current filter selection."""
        return self.current_filter, self.custom_range
