"""
Main Application Window
Coordinates all components of the Screenshot Viewer & Cleaner.
"""

import customtkinter as ctk
from tkinter import messagebox
from typing import Optional, Tuple
from datetime import datetime

from .screenshot_browser import ScreenshotBrowser
from .date_filter import DateFilter
from .gallery_view import GalleryView


class App(ctk.CTk):
    """Main application window."""

    def __init__(self):
        super().__init__()

        # Configure window
        self.title("Screenshot Cleaner")
        self.geometry("800x600")
        self.minsize(600, 400)

        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Initialize browser
        self.browser = ScreenshotBrowser()
        self.all_screenshots = []

        # Create UI
        self._create_widgets()

        # Load initial data
        self._refresh_screenshots()

    def _create_widgets(self):
        """Create all UI components."""
        # Main container
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Date filter (top)
        self.date_filter = DateFilter(
            self.main_frame,
            on_filter_change=self._on_filter_change
        )
        self.date_filter.pack(fill="x")

        # Header bar (below filter)
        self._create_header()

        # Gallery view (main area)
        self.gallery = GalleryView(
            self.main_frame,
            on_selection_change=self._on_selection_change
        )
        self.gallery.pack(fill="both", expand=True, pady=(10, 0))

    def _create_header(self):
        """Create header bar with count and action buttons."""
        self.header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(10, 0))

        # Screenshot count label
        self.count_label = ctk.CTkLabel(
            self.header_frame,
            text="0 screenshots",
            font=("Segoe UI", 14)
        )
        self.count_label.pack(side="left")

        # Buttons frame (right side)
        btn_frame = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        btn_frame.pack(side="right")

        # Refresh button
        self.refresh_btn = ctk.CTkButton(
            btn_frame,
            text="Refresh",
            width=80,
            height=32,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            command=self._refresh_screenshots
        )
        self.refresh_btn.pack(side="left", padx=(0, 10))

        # Select All button
        self.select_all_btn = ctk.CTkButton(
            btn_frame,
            text="Select All",
            width=90,
            height=32,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            command=self._toggle_select_all
        )
        self.select_all_btn.pack(side="left", padx=(0, 10))

        # Delete button
        self.delete_btn = ctk.CTkButton(
            btn_frame,
            text="Delete (0)",
            width=100,
            height=32,
            fg_color=("#D32F2F", "#B71C1C"),
            hover_color=("#B71C1C", "#8B0000"),
            state="disabled",
            command=self._delete_selected
        )
        self.delete_btn.pack(side="left")

    def _refresh_screenshots(self):
        """Refresh the screenshot list from disk."""
        if not self.browser.folder_exists():
            messagebox.showerror(
                "Folder Not Found",
                f"Screenshot folder not found:\n{self.browser.folder_path}\n\n"
                "Please check that the folder exists."
            )
            self.all_screenshots = []
        else:
            self.all_screenshots = self.browser.get_all_screenshots()

        self._apply_current_filter()

    def _apply_current_filter(self):
        """Apply the current date filter to screenshots."""
        filter_type, custom_range = self.date_filter.get_current_filter()
        filtered = self._filter_screenshots(filter_type, custom_range)
        self.gallery.load_screenshots(filtered)
        self._update_count_label(len(filtered))

    def _filter_screenshots(
        self,
        filter_type: str,
        custom_range: Optional[Tuple[datetime, datetime]]
    ):
        """Filter screenshots based on filter type."""
        if filter_type == DateFilter.FILTER_TODAY:
            return self.browser.get_today(self.all_screenshots)
        elif filter_type == DateFilter.FILTER_3_DAYS:
            return self.browser.get_last_3_days(self.all_screenshots)
        elif filter_type == DateFilter.FILTER_WEEK:
            return self.browser.get_last_week(self.all_screenshots)
        elif filter_type == DateFilter.FILTER_CUSTOM and custom_range:
            return self.browser.get_custom_range(
                custom_range[0],
                custom_range[1],
                self.all_screenshots
            )
        return self.all_screenshots

    def _on_filter_change(
        self,
        filter_type: str,
        custom_range: Optional[Tuple[datetime, datetime]]
    ):
        """Handle date filter change."""
        filtered = self._filter_screenshots(filter_type, custom_range)
        self.gallery.load_screenshots(filtered)
        self._update_count_label(len(filtered))

    def _on_selection_change(self, selected_count: int):
        """Handle selection change in gallery."""
        total_count = self.gallery.get_screenshot_count()

        if selected_count > 0:
            self.delete_btn.configure(
                text=f"Delete ({selected_count})",
                state="normal"
            )
        else:
            self.delete_btn.configure(
                text="Delete (0)",
                state="disabled"
            )

        # Update Select All button text
        if selected_count == total_count and total_count > 0:
            self.select_all_btn.configure(text="Deselect All")
        else:
            self.select_all_btn.configure(text="Select All")

    def _toggle_select_all(self):
        """Toggle between selecting all and deselecting all screenshots."""
        selected_count = len(self.gallery.get_selected_screenshots())
        total_count = self.gallery.get_screenshot_count()

        if selected_count == total_count and total_count > 0:
            self.gallery.clear_selection()
        else:
            self.gallery.select_all()

    def _update_count_label(self, count: int):
        """Update the screenshot count label."""
        filter_type, _ = self.date_filter.get_current_filter()

        filter_names = {
            DateFilter.FILTER_TODAY: "Today",
            DateFilter.FILTER_3_DAYS: "Last 3 Days",
            DateFilter.FILTER_WEEK: "Last Week",
            DateFilter.FILTER_CUSTOM: "Custom Range",
        }

        filter_name = filter_names.get(filter_type, "")
        plural = "s" if count != 1 else ""
        self.count_label.configure(text=f"{count} screenshot{plural} - {filter_name}")

    def _delete_selected(self):
        """Delete selected screenshots after confirmation."""
        selected = self.gallery.get_selected_screenshots()
        if not selected:
            return

        count = len(selected)
        plural = "s" if count != 1 else ""

        # Confirmation dialog
        result = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete {count} screenshot{plural}?\n\n"
            "This action cannot be undone.",
            icon="warning"
        )

        if not result:
            return

        # Delete files
        success, failed = self.browser.delete_screenshots(selected)

        # Show result
        if failed > 0:
            messagebox.showwarning(
                "Delete Complete",
                f"Deleted {success} screenshot{'' if success == 1 else 's'}.\n"
                f"Failed to delete {failed} file{'' if failed == 1 else 's'}."
            )
        else:
            messagebox.showinfo(
                "Delete Complete",
                f"Successfully deleted {success} screenshot{'' if success == 1 else 's'}."
            )

        # Refresh view
        self._refresh_screenshots()

    def run(self):
        """Start the application."""
        self.mainloop()
