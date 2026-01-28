# Screenshot Cleaner

A simple Windows desktop app to browse and delete screenshots from your screenshot folder. Built with Python and CustomTkinter for a modern dark-themed UI.

![Screenshot Cleaner](https://img.shields.io/badge/Platform-Windows-blue) ![Python](https://img.shields.io/badge/Python-3.11+-green)

## Features

- **Browse Screenshots** - View all your screenshots in a thumbnail grid
- **Date Filtering** - Filter by Today, Last 3 Days, Last Week, or Custom date range
- **Bulk Selection** - Select multiple screenshots with checkboxes or "Select All"
- **Quick Delete** - Delete selected screenshots with confirmation
- **Preview** - Click any thumbnail to open the full image
- **Dark Theme** - Modern, eye-friendly dark UI

## Screenshots

```
┌───────────────────────────────────────────────────────────┐
│  Screenshot Cleaner                           [—] [□] [×] │
├───────────────────────────────────────────────────────────┤
│  [Today] [Last 3 Days] [Last Week] [Custom...]           │
├───────────────────────────────────────────────────────────┤
│  24 screenshots        [Refresh] [Select All] [Delete(0)]│
├───────────────────────────────────────────────────────────┤
│   ┌───────┐  ┌───────┐  ┌───────┐  ┌───────┐            │
│   │ thumb │  │ thumb │  │ thumb │  │ thumb │            │
│   │ [✓]   │  │ [ ]   │  │ [✓]   │  │ [ ]   │            │
│   │ 2:30p │  │ 2:45p │  │ 3:00p │  │ 3:15p │            │
│   └───────┘  └───────┘  └───────┘  └───────┘            │
└───────────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites
- Python 3.11 or higher
- Windows 10/11

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/screenshot-cleaner.git
   cd screenshot-cleaner
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your screenshot folder:
   - Copy `config.example.json` to `config.json`
   - Edit `config.json` and set your screenshot folder path:
     ```json
     {
       "screenshot_folder": "C:\\Users\\YourUsername\\Pictures\\Screenshots"
     }
     ```
   - Or just run the app - it will use your default Pictures/Screenshots folder

4. Run the app:
   ```bash
   python main.py
   ```

## Building Standalone Executable

To create a standalone `.exe` file:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "Screenshot Cleaner" main.py
```

The executable will be in the `dist/` folder.

## Project Structure

```
screenshot-cleaner/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── config.example.json     # Example configuration
├── config.json            # Your configuration (not in git)
├── README.md
└── src/
    ├── __init__.py
    ├── app.py             # Main window
    ├── config.py          # Configuration handling
    ├── gallery_view.py    # Thumbnail grid component
    ├── screenshot_browser.py  # File scanning & filtering
    └── date_filter.py     # Date range selection
```

## Configuration

The app stores its configuration in `config.json`:

| Setting | Description | Default |
|---------|-------------|---------|
| `screenshot_folder` | Path to your screenshots folder | `~/Pictures/Screenshots` |

## Usage

1. **Filter by Date** - Click the date filter buttons to show screenshots from specific time periods
2. **Select Screenshots** - Click the checkbox on each thumbnail to select it
3. **Select All** - Click "Select All" to select all visible screenshots
4. **Delete** - Click the Delete button to remove selected screenshots (with confirmation)
5. **Preview** - Click any thumbnail to open the full-size image in your default viewer
6. **Refresh** - Click Refresh to rescan the folder for new screenshots

## Dependencies

- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern UI framework
- [Pillow](https://python-pillow.org/) - Image processing for thumbnails

## License

MIT License - feel free to use and modify as you like.

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.
