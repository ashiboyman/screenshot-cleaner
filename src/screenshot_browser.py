"""
Screenshot Browser Module
Handles scanning, filtering, and deleting screenshots from the folder.
"""

import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Tuple, Optional
from dataclasses import dataclass

from .config import get_screenshot_folder


@dataclass(unsafe_hash=True)
class Screenshot:
    """Represents a screenshot file."""
    path: Path
    filename: str
    modified_time: datetime
    size: int

    @property
    def time_display(self) -> str:
        """Return formatted time for display (e.g., '2:30 PM')."""
        return self.modified_time.strftime("%I:%M %p").lstrip("0")

    @property
    def date_display(self) -> str:
        """Return formatted date for display (e.g., 'Jan 15')."""
        return self.modified_time.strftime("%b %d")


class ScreenshotBrowser:
    """Manages screenshot files from a specified folder."""

    SUPPORTED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.gif'}

    def __init__(self, folder_path: Optional[str] = None):
        if folder_path is None:
            folder_path = get_screenshot_folder()
        self.folder_path = Path(folder_path)

    def folder_exists(self) -> bool:
        """Check if the screenshot folder exists."""
        return self.folder_path.exists() and self.folder_path.is_dir()

    def get_all_screenshots(self) -> List[Screenshot]:
        """Scan folder and return all screenshot files."""
        if not self.folder_exists():
            return []

        screenshots = []
        for file_path in self.folder_path.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS:
                try:
                    stat = file_path.stat()
                    screenshot = Screenshot(
                        path=file_path,
                        filename=file_path.name,
                        modified_time=datetime.fromtimestamp(stat.st_mtime),
                        size=stat.st_size
                    )
                    screenshots.append(screenshot)
                except (OSError, PermissionError):
                    continue

        # Sort by modified time, newest first
        screenshots.sort(key=lambda s: s.modified_time, reverse=True)
        return screenshots

    def filter_by_date_range(
        self,
        screenshots: List[Screenshot],
        start_date: datetime,
        end_date: datetime
    ) -> List[Screenshot]:
        """Filter screenshots by date range (inclusive)."""
        # Normalize dates to start/end of day
        start = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)

        return [s for s in screenshots if start <= s.modified_time <= end]

    def get_today(self, screenshots: Optional[List[Screenshot]] = None) -> List[Screenshot]:
        """Get screenshots from today only."""
        if screenshots is None:
            screenshots = self.get_all_screenshots()

        today = datetime.now()
        return self.filter_by_date_range(screenshots, today, today)

    def get_last_n_days(self, days: int, screenshots: Optional[List[Screenshot]] = None) -> List[Screenshot]:
        """Get screenshots from the last N days."""
        if screenshots is None:
            screenshots = self.get_all_screenshots()

        today = datetime.now()
        start_date = today - timedelta(days=days - 1)
        return self.filter_by_date_range(screenshots, start_date, today)

    def get_last_3_days(self, screenshots: Optional[List[Screenshot]] = None) -> List[Screenshot]:
        """Get screenshots from the last 3 days."""
        return self.get_last_n_days(3, screenshots)

    def get_last_week(self, screenshots: Optional[List[Screenshot]] = None) -> List[Screenshot]:
        """Get screenshots from the last 7 days."""
        return self.get_last_n_days(7, screenshots)

    def get_custom_range(
        self,
        start_date: datetime,
        end_date: datetime,
        screenshots: Optional[List[Screenshot]] = None
    ) -> List[Screenshot]:
        """Get screenshots from a custom date range."""
        if screenshots is None:
            screenshots = self.get_all_screenshots()

        return self.filter_by_date_range(screenshots, start_date, end_date)

    def delete_screenshot(self, screenshot: Screenshot) -> bool:
        """Delete a single screenshot file. Returns True if successful."""
        try:
            screenshot.path.unlink()
            return True
        except (OSError, PermissionError):
            return False

    def delete_screenshots(self, screenshots: List[Screenshot]) -> Tuple[int, int]:
        """
        Delete multiple screenshots.
        Returns tuple of (successful_deletes, failed_deletes).
        """
        success = 0
        failed = 0

        for screenshot in screenshots:
            if self.delete_screenshot(screenshot):
                success += 1
            else:
                failed += 1

        return success, failed
