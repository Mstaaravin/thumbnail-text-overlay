#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenCV Text Overlay Script - Phase 1
Automatically overlays text on images with customizable styling and positioning.
"""

import cv2
import numpy as np
import argparse
import sys
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import platform

# Set UTF-8 encoding for console output
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# =============================================================================
# GLOBAL CONFIGURATION - CENTRALIZED SETTINGS
# =============================================================================

# --- Text Styling Configuration ---
FONT_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"  # External font path
FONT_SYSTEM_NAME = "DejaVu Sans"  # System font name for Linux
FONT_SIZE = 95  # PIL font size in points
FONT_FALLBACK = cv2.FONT_HERSHEY_DUPLEX  # OpenCV fallback (not used with PIL)
FONT_THICKNESS = 20  # Not used with PIL but kept for compatibility

# Text colors (BGR format for OpenCV)
TEXT_COLOR = (255, 255, 255)  # White
SHADOW_COLOR = (0, 0, 0)      # Black
OUTLINE_COLOR = (0, 0, 0)     # Black

# Text effects
ENABLE_SHADOW = True
SHADOW_OFFSET = (4, 8)  # (x, y) pixels
ENABLE_OUTLINE = True
OUTLINE_THICKNESS = 2

ENABLE_SHADOW_BLUR = True
SHADOW_BLUR_RADIUS = 3  # Intensidad del difuminado (1-10)

# Text wrapping
ENABLE_TEXT_WRAPPING = True
MAX_LINE_WIDTH = 0.9  # Porcentaje del ancho de imagen (0.9 = 90%)
LINE_SPACING = 1.5    # Multiplicador del alto del texto para espaciado entre líneas

# --- Positioning Configuration ---
POSITION_MODE = "center_left"  # Options: top_left, top_center, top_right, 
                         #          center_left, center, center_right,
                         #          bottom_left, bottom_center, bottom_right, custom
MARGIN_TOP = 80     # Pixels from top edge
MARGIN_BOTTOM = 80  # Pixels from bottom edge
MARGIN_SIDES = 50   # Pixels from left/right edges

# Custom position (when POSITION_MODE = "custom")
CUSTOM_X = 100
CUSTOM_Y = 100

# --- Image Processing Configuration ---
# Background effects behind text
ENABLE_BG_BLUR = False
BG_BLUR_RADIUS = 15
ENABLE_BG_DARKEN = False
BG_DARKEN_ALPHA = 0.3
BG_EFFECT_PADDING = 20  # Extra pixels around text for background effects

# Image quality
OUTPUT_QUALITY = 95  # For JPEG output (0-100)
MAINTAIN_ASPECT_RATIO = True

# --- Future Enhancement Hooks ---
# Smart positioning (Phase 2)
ENABLE_SMART_POSITIONING = False
AVOID_FACES = False
PREFER_UNIFORM_AREAS = True

# Advanced effects (Phase 3)
ENABLE_GRADIENT_TEXT = False
GRADIENT_COLORS = [(255, 255, 255), (200, 200, 200)]
ENABLE_3D_EFFECT = False
TEXT_PERSPECTIVE_ANGLE = 0

# Batch processing (Phase 4)
BATCH_MODE = False
BATCH_INPUT_DIR = "./input/"
BATCH_OUTPUT_DIR = "./output/"

# =============================================================================
# CORE FUNCTIONS
# =============================================================================

def load_configuration():
    """
    Load and validate global configuration.
    Future: Could load from JSON/YAML config file.
    """
    config = {
        'position_mode': POSITION_MODE,
        'margins': {
            'top': MARGIN_TOP,
            'bottom': MARGIN_BOTTOM,
            'sides': MARGIN_SIDES
        },
        'custom_position': (CUSTOM_X, CUSTOM_Y)
    }
    
    # Validate configuration
    valid_positions = [
        'top_left', 'top_center', 'top_right',
        'center_left', 'center', 'center_right', 
        'bottom_left', 'bottom_center', 'bottom_right',
        'custom'
    ]
    
    if config['position_mode'] not in valid_positions:
        raise ValueError(f"Invalid position mode: {config['position_mode']}. Must be one of: {valid_positions}")
        
    return config

def load_font():
    """
    Handle font loading with fallback for PIL.
    Tries external font, then system font, then PIL default.
    """
    font_size = FONT_SIZE
    
    # Try external font first
    if os.path.exists(FONT_PATH):
        try:
            font = ImageFont.truetype(FONT_PATH, font_size)
            print(f"Using external font: {FONT_PATH}")
            return font
        except Exception as e:
            print(f"Warning: Could not load external font {FONT_PATH}: {e}")
    
    # Try system font paths for Linux/Debian
    system_font_paths = [
        f"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        f"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        f"/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        f"/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        f"/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        f"/usr/share/fonts/TTF/DejaVuSans.ttf"
    ]
    
    for font_path in system_font_paths:
        if os.path.exists(font_path):
            try:
                font = ImageFont.truetype(font_path, font_size)
                print(f"Using system font: {font_path}")
                return font
            except Exception as e:
                continue
    
    # Fallback to PIL default font
    try:
        font = ImageFont.load_default()
        print("Using PIL default font")
        return font
    except Exception as e:
        print(f"Warning: Could not load any font: {e}")
        return None

def wrap_text(text, font, max_width):
    """
    Wrap text into multiple lines that fit within max_width using PIL.
    
    Args:
        text: Text string to wrap
        font: PIL font object
        max_width: Maximum width in pixels
        
    Returns:
        list: List of text lines that fit within max_width
    """
    if not ENABLE_TEXT_WRAPPING:
        return [text]
    
    if font is None:
        return [text]
    
    words = text.split(' ')
    lines = []
    current_line = ""
    
    # Create a dummy image to measure text
    dummy_img = Image.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy_img)
    
    for word in words:
        test_line = current_line + (" " if current_line else "") + word
        bbox = draw.textbbox((0, 0), test_line, font=font)
        text_width = bbox[2] - bbox[0]
        
        if text_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
                current_line = word
            else:
                # Word is too long, add it anyway
                lines.append(word)
                current_line = ""
    
    if current_line:
        lines.append(current_line)
    
    return lines

def calculate_text_position(image, text, config):
    """
    Calculate optimal text position based on settings using PIL.
    Now supports all 9 positioning modes plus custom.
    
    Args:
        image: OpenCV image array
        text: Text string to position
        config: Configuration dictionary
        
    Returns:
        tuple: (x, y) position for first line, list of wrapped lines, and PIL font
    """
    height, width = image.shape[:2]
    font = load_font()
    
    if font is None:
        return (50, 50), [text], None
    
    # Calculate maximum width for text wrapping
    max_text_width = int(width * MAX_LINE_WIDTH)
    
    # Wrap text into lines
    lines = wrap_text(text, font, max_text_width)
    
    # Create dummy image for text measurements
    dummy_img = Image.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy_img)
    
    # Calculate dimensions of text block
    line_heights = []
    max_line_width = 0
    
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        line_height = bbox[3] - bbox[1]
        line_heights.append(line_height)
        max_line_width = max(max_line_width, line_width)
    
    # Calculate total text block height with line spacing
    if line_heights:
        avg_line_height = sum(line_heights) / len(line_heights)
        total_height = len(lines) * avg_line_height
        if len(lines) > 1:
            total_height += int(avg_line_height * (LINE_SPACING - 1)) * (len(lines) - 1)
    else:
        total_height = 0
        avg_line_height = 20
    
    # Calculate position based on mode
    position_mode = config['position_mode']
    
    # Vertical positioning
    if position_mode.startswith('top_'):
        y = config['margins']['top']
    elif position_mode.startswith('center'):
        y = (height - total_height) // 2
    elif position_mode.startswith('bottom_'):
        y = height - config['margins']['bottom'] - total_height
    elif position_mode == 'custom':
        x, y = config['custom_position']
        return (int(x), int(y)), lines, font
    else:
        y = (height - total_height) // 2  # Default to center
    
    # Horizontal positioning
    if position_mode.endswith('_left'):
        x = config['margins']['sides']
    elif position_mode.endswith('_center') or position_mode == 'center':
        x = (width - max_line_width) // 2
    elif position_mode.endswith('_right'):
        x = width - max_line_width - config['margins']['sides']
    else:
        x = (width - max_line_width) // 2  # Default to center
    
    # Ensure text stays within image bounds
    x = max(config['margins']['sides'], min(x, width - max_line_width - config['margins']['sides']))
    y = max(0, y)
    
    return (int(x), int(y)), lines, font

def get_text_alignment_offset(lines, font, position_mode):
    """
    Calculate alignment offset for each line based on position mode.
    
    Args:
        lines: List of text lines
        font: PIL font object  
        position_mode: Position mode string
        
    Returns:
        list: List of x-offset values for each line
    """
    if font is None or not lines:
        return [0] * len(lines)
    
    # Create dummy image for measurements
    dummy_img = Image.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy_img)
    
    # Find the width of the widest line
    max_width = 0
    line_widths = []
    
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        line_widths.append(line_width)
        max_width = max(max_width, line_width)
    
    # Calculate alignment offset for each line
    offsets = []
    for line_width in line_widths:
        if position_mode.endswith('_left'):
            offset = 0  # Left aligned
        elif position_mode.endswith('_center') or position_mode == 'center':
            offset = (max_width - line_width) // 2  # Center aligned
        elif position_mode.endswith('_right'):
            offset = max_width - line_width  # Right aligned
        else:
            offset = (max_width - line_width) // 2  # Default to center
        
        offsets.append(offset)
    
    return offsets

def render_text_effects(image, lines, position, font, config):
    """
    Render shadow, outline, and main text using PIL for proper UTF-8 support.
    Now supports blurred shadow for a more professional look.
    
    Args:
        image: OpenCV image array (will be modified in-place)
        lines: List of text lines to render
        position: (x, y) position tuple for first line
        font: PIL font object
        config: Configuration dictionary
    """
    if font is None or not lines:
        return
    
    height, width = image.shape[:2]
    
    # Convert OpenCV image (BGR) to PIL image (RGB)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)
    
    x, y = position
    
    # Create dummy draw for measurements
    dummy_img = Image.new('RGB', (1, 1))
    draw_dummy = ImageDraw.Draw(dummy_img)
    
    # Get line height for spacing
    bbox = draw_dummy.textbbox((0, 0), "Ag", font=font)
    line_height = bbox[3] - bbox[1]
    line_spacing = int(line_height * LINE_SPACING)
    
    # Calculate alignment offsets for each line
    alignment_offsets = get_text_alignment_offset(lines, font, config['position_mode'])
    
    # Render shadow with blur if enabled
    if ENABLE_SHADOW:
        # Create a transparent layer for the shadow
        shadow_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow_layer)
        
        shadow_color_rgb = (SHADOW_COLOR[2], SHADOW_COLOR[1], SHADOW_COLOR[0])
        
        current_y = y
        for i, line in enumerate(lines):
            line_x = x + alignment_offsets[i]
            shadow_x = line_x + SHADOW_OFFSET[0]
            shadow_y = current_y + SHADOW_OFFSET[1]
            shadow_draw.text((shadow_x, shadow_y), line, font=font, fill=shadow_color_rgb)
            current_y += line_spacing
        
        # Apply blur to shadow layer if enabled
        if ENABLE_SHADOW_BLUR:
            from PIL import ImageFilter
            shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=SHADOW_BLUR_RADIUS))
        
        # Composite shadow layer onto main image
        pil_image.paste(shadow_layer, (0, 0), shadow_layer)
    
    # Now draw outline and main text on the image
    draw = ImageDraw.Draw(pil_image)
    
    current_y = y
    
    for i, line in enumerate(lines):
        # Calculate line position with alignment
        line_x = x + alignment_offsets[i]
        
        # Convert colors from BGR to RGB for PIL
        text_color_rgb = (TEXT_COLOR[2], TEXT_COLOR[1], TEXT_COLOR[0])
        outline_color_rgb = (OUTLINE_COLOR[2], OUTLINE_COLOR[1], OUTLINE_COLOR[0])
        
        # Render outline (simulate by drawing text multiple times around the main position)
        if ENABLE_OUTLINE:
            outline_thickness = OUTLINE_THICKNESS
            for dx in range(-outline_thickness, outline_thickness + 1):
                for dy in range(-outline_thickness, outline_thickness + 1):
                    if dx == 0 and dy == 0:
                        continue
                    draw.text((line_x + dx, current_y + dy), line, font=font, fill=outline_color_rgb)
        
        # Render main text
        draw.text((line_x, current_y), line, font=font, fill=text_color_rgb)
        
        # Move to next line position
        current_y += line_spacing
    
    # Convert back to OpenCV format (RGB to BGR)
    image_rgb_result = np.array(pil_image)
    image_bgr_result = cv2.cvtColor(image_rgb_result, cv2.COLOR_RGB2BGR)
    
    # Copy result back to original image
    image[:] = image_bgr_result


def get_multiline_text_bbox_pil(lines, position, font):
    """
    Calculate bounding box for multiple lines of text using PIL.
    
    Returns:
        tuple: (x, y, width, height) of text bounding box
    """
    if not lines or font is None:
        return (0, 0, 0, 0)
    
    # Create dummy image for measurements
    dummy_img = Image.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy_img)
    
    x, y = position
    max_width = 0
    
    # Get line height for spacing
    bbox = draw.textbbox((0, 0), "Ag", font=font)
    line_height = bbox[3] - bbox[1]
    line_spacing = int(line_height * LINE_SPACING)
    
    total_height = len(lines) * line_spacing if len(lines) > 1 else line_height
    
    for line in lines:
        line_bbox = draw.textbbox((0, 0), line, font=font)
        line_width = line_bbox[2] - line_bbox[0]
        max_width = max(max_width, line_width)
    
    return (x, y, max_width, total_height)

def apply_background_effects(image, text_bbox, config):
    """
    Apply blur/darken effects behind text area.
    Phase 1: Basic implementation
    Future: More sophisticated background effects
    
    Args:
        image: OpenCV image array (will be modified in-place)
        text_bbox: Bounding box of text area (x, y, width, height)
        config: Configuration dictionary
    """
    if not (ENABLE_BG_BLUR or ENABLE_BG_DARKEN):
        return
    
    x, y, w, h = text_bbox
    padding = BG_EFFECT_PADDING
    
    # Expand bbox with padding
    x1 = max(0, x - padding)
    y1 = max(0, y - padding)
    x2 = min(image.shape[1], x + w + padding)
    y2 = min(image.shape[0], y + h + padding)
    
    # Extract region
    region = image[y1:y2, x1:x2].copy()
    
    # Apply effects
    if ENABLE_BG_BLUR:
        region = cv2.GaussianBlur(region, (BG_BLUR_RADIUS*2+1, BG_BLUR_RADIUS*2+1), 0)
    
    if ENABLE_BG_DARKEN:
        overlay = region.copy()
        region = cv2.addWeighted(region, 1-BG_DARKEN_ALPHA, overlay, BG_DARKEN_ALPHA, 0)
    
    # Put region back
    image[y1:y2, x1:x2] = region

def process_image(input_path, text, output_path):
    """
    Main processing pipeline - orchestrates all operations.
    
    Args:
        input_path: Path to input image
        text: Text to overlay
        output_path: Path for output image
    """
    try:
        # Load and validate configuration
        config = load_configuration()
        
        # Load image
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input image not found: {input_path}")
            
        image = cv2.imread(input_path, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Could not load image: {input_path}")
        
        print(f"Processing image: {input_path}")
        print(f"Image size: {image.shape[1]}x{image.shape[0]}")
        print(f"Text: '{text}'")
        
        # Calculate text position
        position, lines, font = calculate_text_position(image, text, config)
        print(f"Text position: {position}")
        print(f"Lines: {len(lines)} - {lines}")
        print(f"Position mode: {config['position_mode']}")
        
        # Get text bounding box for background effects (using all lines)
        text_bbox = get_multiline_text_bbox_pil(lines, position, font)
        
        # Apply background effects if enabled
        apply_background_effects(image, text_bbox, config)
        
        # Render text with all effects
        render_text_effects(image, lines, position, font, config)
        
        # Save output image
        # Determine output format and quality
        output_ext = Path(output_path).suffix.lower()
        if output_ext in ['.jpg', '.jpeg']:
            cv2.imwrite(output_path, image, [cv2.IMWRITE_JPEG_QUALITY, OUTPUT_QUALITY])
        elif output_ext == '.png':
            cv2.imwrite(output_path, image, [cv2.IMWRITE_PNG_COMPRESSION, 9])
        else:
            cv2.imwrite(output_path, image)
        
        print(f"Output saved: {output_path}")
        
    except Exception as e:
        print(f"Error processing image: {e}")
        sys.exit(1)

def main():
    """
    Command line interface and entry point.
    """
    parser = argparse.ArgumentParser(
        description="Add text overlay to images using OpenCV and PIL",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python text_overlay.py image.jpg "Hello World" -o output.jpg
  python text_overlay.py photo.png "My Title Text" -o titled_photo.png

Position modes (set POSITION_MODE variable in script):
  top_left, top_center, top_right
  center_left, center, center_right  
  bottom_left, bottom_center, bottom_right
  custom (uses CUSTOM_X, CUSTOM_Y)
        """
    )
    
    parser.add_argument('image_path', help='Path to input image')
    parser.add_argument('text', help='Text to overlay on image')
    parser.add_argument('-o', '--output', required=True, help='Output image path')
    
    # Future: Add command-line overrides for configuration
    # parser.add_argument('--position', choices=['top_left', 'center', 'bottom_right', etc.])
    # parser.add_argument('--color', help='Text color (BGR format)')
    # parser.add_argument('--size', type=int, help='Font size in points')
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.text.strip():
        print("Error: Text cannot be empty")
        sys.exit(1)
    
    # Process the image
    process_image(args.image_path, args.text, args.output)

if __name__ == "__main__":
    main()
