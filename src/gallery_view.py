"""
Gallery View Component
Displays screenshots in a scrollable grid with thumbnails and selection.
"""

import customtkinter as ctk
from PIL import Image, ImageTk
from typing import List, Set, Callable, Optional
import os
import subprocess
from .screenshot_browser import Screenshot


class ThumbnailCard(ctk.CTkFrame):
    """A single thumbnail card with image, checkbox, and timestamp."""

    THUMB_SIZE = (150, 100)

    def __init__(
        self,
        parent,
        screenshot: Screenshot,
        on_select: Callable[[Screenshot, bool], None],
        on_click: Callable[[Screenshot], None]
    ):
        super().__init__(parent, corner_radius=8, fg_color=("gray85", "gray20"))
        self.screenshot = screenshot
        self.on_select = on_select
        self.on_click = on_click
        self.selected = ctk.BooleanVar(value=False)
        self.thumbnail_image: Optional[ImageTk.PhotoImage] = None

        self._create_widgets()
        self._load_thumbnail()

    def _create_widgets(self):
        # Container with padding
        self.configure(width=170, height=160)
        self.pack_propagate(False)

        # Image label (clickable)
        self.image_label = ctk.CTkLabel(
            self,
            text="Loading...",
            width=150,
            height=100,
            fg_color=("gray75", "gray30"),
            corner_radius=4
        )
        self.image_label.pack(pady=(10, 5), padx=10)
        self.image_label.bind("<Button-1>", self._on_image_click)
        self.image_label.configure(cursor="hand2")

        # Bottom frame for checkbox and time
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=10, pady=(0, 5))

        # Checkbox
        self.checkbox = ctk.CTkCheckBox(
            bottom_frame,
            text="",
            variable=self.selected,
            width=20,
            height=20,
            command=self._on_checkbox_change
        )
        self.checkbox.pack(side="left")

        # Time label
        time_text = self.screenshot.time_display
        if not self._is_today():
            time_text = f"{self.screenshot.date_display} {time_text}"

        self.time_label = ctk.CTkLabel(
            bottom_frame,
            text=time_text,
            font=("Segoe UI", 10),
            text_color=("gray40", "gray60")
        )
        self.time_label.pack(side="right")

    def _is_today(self) -> bool:
        """Check if screenshot is from today."""
        from datetime import datetime
        today = datetime.now().date()
        return self.screenshot.modified_time.date() == today

    def _load_thumbnail(self):
        """Load and display thumbnail image."""
        try:
            img = Image.open(self.screenshot.path)
            img.thumbnail(self.THUMB_SIZE, Image.Resampling.LANCZOS)

            # Convert to CTkImage for high-DPI support
            ctk_image = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=img.size
            )
            self.image_label.configure(image=ctk_image, text="")
            self.thumbnail_image = ctk_image
        except Exception as e:
            self.image_label.configure(text="Error")

    def _on_checkbox_change(self):
        """Handle checkbox state change."""
        self.on_select(self.screenshot, self.selected.get())

    def _on_image_click(self, event):
        """Handle image click - open full size."""
        self.on_click(self.screenshot)

    def set_selected(self, selected: bool):
        """Set selection state."""
        self.selected.set(selected)

    def is_selected(self) -> bool:
        """Get selection state."""
        return self.selected.get()


class GalleryView(ctk.CTkFrame):
    """Scrollable grid view of screenshot thumbnails."""

    COLUMNS = 4

    def __init__(self, parent, on_selection_change: Callable[[int], None]):
        super().__init__(parent)
        self.on_selection_change = on_selection_change
        self.screenshots: List[Screenshot] = []
        self.cards: List[ThumbnailCard] = []
        self.selected_screenshots: Set[Screenshot] = set()

        self._create_widgets()

    def _create_widgets(self):
        # Scrollable frame
        self.scrollable = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scrollable.pack(fill="both", expand=True, padx=5, pady=5)

        # Grid container
        self.grid_frame = ctk.CTkFrame(self.scrollable, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True)

    def load_screenshots(self, screenshots: List[Screenshot]):
        """Load and display screenshots."""
        self.screenshots = screenshots
        self.selected_screenshots.clear()
        self._clear_cards()
        self._create_cards()
        self.on_selection_change(0)

    def _clear_cards(self):
        """Remove all thumbnail cards."""
        for card in self.cards:
            card.destroy()
        self.cards.clear()

    def _create_cards(self):
        """Create thumbnail cards for all screenshots."""
        for idx, screenshot in enumerate(self.screenshots):
            row = idx // self.COLUMNS
            col = idx % self.COLUMNS

            card = ThumbnailCard(
                self.grid_frame,
                screenshot,
                on_select=self._on_card_select,
                on_click=self._on_card_click
            )
            card.grid(row=row, column=col, padx=5, pady=5, sticky="nw")
            self.cards.append(card)

    def _on_card_select(self, screenshot: Screenshot, selected: bool):
        """Handle card selection change."""
        if selected:
            self.selected_screenshots.add(screenshot)
        else:
            self.selected_screenshots.discard(screenshot)

        self.on_selection_change(len(self.selected_screenshots))

    def _on_card_click(self, screenshot: Screenshot):
        """Handle card click - open image in default viewer."""
        try:
            os.startfile(str(screenshot.path))
        except Exception:
            # Fallback for other systems
            subprocess.run(['start', '', str(screenshot.path)], shell=True)

    def get_selected_screenshots(self) -> List[Screenshot]:
        """Return list of selected screenshots."""
        return list(self.selected_screenshots)

    def clear_selection(self):
        """Clear all selections."""
        for card in self.cards:
            card.set_selected(False)
        self.selected_screenshots.clear()
        self.on_selection_change(0)

    def select_all(self):
        """Select all screenshots."""
        for card in self.cards:
            card.set_selected(True)
            self.selected_screenshots.add(card.screenshot)
        self.on_selection_change(len(self.selected_screenshots))

    def get_screenshot_count(self) -> int:
        """Return total number of screenshots displayed."""
        return len(self.screenshots)
