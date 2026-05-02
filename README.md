# Overlay Program

A semi-transparent overlay text display application built with Python and tkinter.

## Features

- Display semi-transparent text on top of other windows
- Customizable text content
- Multiple position options (top-left, top-right, bottom-left, bottom-right, center)
- Adjustable opacity (0.0 to 1.0)
- Customizable font size
- Customizable window size (width and height)
- Rounded corners support
- Drag and drop functionality
- Right-click context menu for hide/show/quit

## Requirements

- Python 3.6+
- tkinter (usually included with Python)

## Installation

1. Clone or download the project to your desired location
2. Ensure you have Python installed
3. Create a virtual environment (recommended):

```bash
python -m venv .venv
```

4. Activate the virtual environment:

```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

## Usage

### Basic Usage

```bash
python overlay.py
```

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--text` | `-t`  | Text to display | "Overlay" |
| `--position` | `-p`  | Position on screen | "top-right" |
| `--opacity` | `-o`  | Window opacity (0.0 to 1.0) | 0.7 |
| `--font-size` | `-s`  | Font size | 16 |
| `--width` | `-w`  | Window width in pixels | 300 |
| `--height` | `-H`  | Window height in pixels | 100 |
| `--corner-radius` | `-c`  | Corner radius for rounded corners (0 for no rounding) | 0 |
| `--file` | `-f`  | File path to monitor for changes | None |
| `--read-file` | `-r`  | Read file content and display it (use with -f) | False |
| `--no-clickable` | `-nc` | Make overlay non-clickable (transparent to mouse events) | False |

### Position Options

- `top-left` - Top left corner of the screen
- `top-right` - Top right corner of the screen
- `bottom-left` - Bottom left corner of the screen
- `bottom-right` - Bottom right corner of the screen
- `center` - Center of the screen

### Examples

Display custom text at the top-left corner:

```bash
python overlay.py -t "Hello World" -p top-left
```

Create a more transparent overlay with larger font:

```bash
python overlay.py -t "Important Info" -o 0.5 -s 24
```

Display centered text with default settings:

```bash
python overlay.py -p center
```

Custom window size with rounded corners:

```bash
python overlay.py -w 400 -H 150 -c 20
```

### File Monitoring

Monitor a file and display its path:

```bash
python overlay.py -f "C:/path/to/file.txt"
```

Monitor a file and display its content:

```bash
python overlay.py -f "C:/path/to/file.txt" -r
```

### Non-clickable Overlay

Make the overlay non-clickable (transparent to mouse events) so it doesn't interfere with other interfaces:

```bash
python overlay.py --no-clickable
```

## Interaction

- **Left-click and drag** - Move the overlay window
- **Right-click** - Show context menu with options to Hide, Show, or Quit

## Project Structure

```
overlay/
├── overlay.py      # Main application file
├── README.md       # This file
├── .venv/          # Virtual environment (optional)
└── .kilocode/      # Kilocode configuration
```

## License

This project is provided as-is for educational and practical use.
