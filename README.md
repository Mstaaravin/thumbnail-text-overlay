# Screengen - Image Text Overlay Tool

A Python script that automatically overlays customizable text on images with professional styling effects. Built with OpenCV and PIL/Pillow for high-quality text rendering with full UTF-8 support.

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

## Output Example

![Texto alternativo](./doc/img/output.png)

## Usage
```bash
python text_overlay.py <image_path> "<text>" -o <output_path>
