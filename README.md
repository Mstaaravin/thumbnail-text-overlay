# TextOverlay - Image Text Overlay Script

A Python script that automatically overlays customizable text on images with professional styling effects. Built with OpenCV and PIL/Pillow for high-quality text rendering with full UTF-8 support.

## Table of Contents

- [Features](#features)
- [Usage](#usage)
- [Output Example](#output-example)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Font Management](#font-management)

## Features

- **Full UTF-8 Support**: Handles accents, special characters, and international text correctly
- **Multiple Text Effects**:
  - Customizable shadow with optional gaussian blur
  - Configurable outline/stroke
  - Anti-aliased text rendering
- **Flexible Positioning**: 9 positioning modes (top-left, top-center, top-right, center-left, center, center-right, bottom-left, bottom-center, bottom-right) plus custom coordinates
- **Smart Text Wrapping**: Automatically wraps long text into multiple lines
- **Font Support**: Uses system fonts (DejaVu Sans, Liberation Sans) or custom TTF fonts
- **Image Quality**: Preserves original image quality with configurable output settings
- **Extensible Architecture**: Centralized configuration with global variables for easy customization

## Usage

```bash
python text_overlay.py <original_image_file> "<text>" -o <output_path_file>
```
### Examples

```bash
python text_overlay.py screenshot.png "How to Install ZFS on Debian" -o output.png
python text_overlay.py photo.jpg "My awesome title text" -o titled_photo.jpg
```


## Output Example

![output.png](./doc/img/output.png)

## Requirements

### Debian/Ubuntu Installation

```bash
sudo apt update
sudo apt install python3-opencv python3-pillow -y
```

### Alternative: pip Installation

```bash
pip install opencv-python pillow numpy
```

### Dependencies

- Python 3.6+
- OpenCV (cv2)
- Pillow (PIL)
- NumPy


## Configuration

All styling and positioning options are controlled via global variables at the top of the script:

```python
# Text styling
FONT_SIZE = 90
TEXT_COLOR = (255, 255, 255)  # White
SHADOW_OFFSET = (4, 8)
ENABLE_SHADOW_BLUR = True
SHADOW_BLUR_RADIUS = 3

# Positioning
POSITION_MODE = "center"  # top_left, center, bottom_right, etc.
MAX_LINE_WIDTH = 0.9  # 90% of image width

# Text effects
ENABLE_OUTLINE = True
OUTLINE_THICKNESS = 1
```

## Font Management

### Finding Available Fonts

To list all available fonts on your system:

```bash
# List all fonts
fc-list

# Search for specific font families
fc-list | grep -i sans
fc-list | grep -i dejavu
fc-list | grep -i liberation

# Find specific font file
fc-list | grep -i "DejaVuSans.ttf"
```

### Commonly Available Fonts on Debian

- **DejaVu Sans**: `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`
- **DejaVu Sans Bold**: `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`
- **Liberation Sans**: `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf`
- **Liberation Sans Bold**: `/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf`

### Configuring Font Path

Edit the `FONT_PATH` variable in the script to use your preferred font:

```python
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
```

The script will automatically fall back to system fonts if the specified font is not found.
