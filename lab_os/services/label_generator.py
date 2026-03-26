# -*- coding: utf-8 -*-
"""
Label generation service - product-aware label rendering.
"""

import json
from typing import Dict, Any, Optional, Tuple
from datetime import datetime

from lab_os.core import ProductType
from lab_os.domain import LabelSchemaRegistry
from .font_manager import FontManager


class LabelGenerator:
    """
    Product-aware label generator.
    
    Generates labels with correct content, layout, and typography
    based on the product type of the batch.
    """
    
    # Default label size in pixels (50mm x 70mm at 300 DPI)
    DEFAULT_SIZE: Tuple[int, int] = (591, 827)
    
    def __init__(self, font_manager: Optional[FontManager] = None):
        """
        Initialize label generator.
        
        Args:
            font_manager: Optional FontManager instance (creates one if not provided)
        """
        self.font_manager = font_manager or FontManager()
    
    def generate_label(self, 
                       batch_data: Dict[str, Any], 
                       output_path: Optional[str] = None,
                       size: Optional[Tuple[int, int]] = None) -> Any:
        """
        Generate a label image for the given batch data.
        
        Args:
            batch_data: Dictionary containing batch information
            output_path: Optional path to save the image
            size: Optional (width, height) tuple for label size
            
        Returns:
            PIL Image object
        """
        # Lazy import PIL
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            raise ImportError("PIL (Pillow) is required for label generation")
        
        # Lazy import qrcode
        try:
            import qrcode
        except ImportError:
            raise ImportError("qrcode is required for QR code generation")
        
        # Determine product type
        product_type = batch_data.get("product_type", ProductType.TABLET)
        
        # Get appropriate schema
        schema = LabelSchemaRegistry.get_schema(product_type)
        
        # Use schema size or provided size
        width, height = size or schema.label_size
        
        # Create image
        img = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(img)
        
        # Get fonts for different contexts
        title_font = self.font_manager.get_font(
            self.font_manager.get_font_for_context("title")
        )
        subtitle_font = self.font_manager.get_font(
            self.font_manager.get_font_for_context("subtitle")
        )
        body_font = self.font_manager.get_font(
            self.font_manager.get_font_for_context("body")
        )
        small_font = self.font_manager.get_font(
            self.font_manager.get_font_for_context("small")
        )
        warning_font = self.font_manager.get_font(
            self.font_manager.get_font_for_context("warning")
        )
        
        # Starting position
        y = schema.margin
        x = schema.margin
        
        # Draw title
        title = schema.get_title(batch_data)
        draw.text((x, y), title, font=title_font, fill="black")
        y += 30 + schema.line_spacing
        
        # Draw separator line
        draw.line([(x, y), (width - x, y)], fill="black", width=2)
        y += 10
        
        # Draw sections
        for section in schema.get_sections(batch_data):
            if section.title:
                draw.text((x, y), section.title, font=subtitle_font, fill="black")
                y += 25 + schema.line_spacing
            
            for field in sorted(section.fields, key=lambda f: f.order):
                if not field.visible:
                    continue
                
                value = batch_data.get(field.name)
                formatted = field.format_value(value)
                
                if not formatted:
                    continue
                
                # Choose font based on field type
                if section.name in ("warnings", "experimental"):
                    font = warning_font
                    color = "red" if section.name == "experimental" else "black"
                elif field.name in ("safety_notes", "safety_text"):
                    font = small_font
                    color = "black"
                else:
                    font = body_font
                    color = "black"
                
                # Draw field
                text = f"{field.label}: {formatted}" if field.label else formatted
                draw.text((x, y), text, font=font, fill=color)
                y += 20 + schema.line_spacing
            
            # Add spacing between sections
            y += 10
        
        # Add QR code
        self._add_qr_code(img, batch_data, product_type, schema.margin)
        
        # Save if path provided
        if output_path:
            img.save(output_path)
        
        return img
    
    def _add_qr_code(self, 
                     img: Any, 
                     batch_data: Dict[str, Any], 
                     product_type: str,
                     margin: int) -> None:
        """Add QR code to the label."""
        try:
            import qrcode
            from PIL import Image
            
            # Build QR data
            qr_data = json.dumps({
                "batch": batch_data.get("id"),
                "date": batch_data.get("date"),
                "product": product_type,
                "formula": batch_data.get("formula_version") or batch_data.get("perfume_name"),
                "generated": datetime.now().isoformat()
            })
            
            # Generate QR code
            qr = qrcode.QRCode(box_size=3, border=2)
            qr.add_data(qr_data)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white")
            
            # Position at bottom right
            qr_x = img.size[0] - qr_img.size[0] - margin
            qr_y = img.size[1] - qr_img.size[1] - margin
            img.paste(qr_img, (qr_x, qr_y))
            
        except Exception as e:
            # QR code is optional, log but don't fail
            print(f"Warning: Could not add QR code: {e}")
    
    def preview_label(self, batch_data: Dict[str, Any]) -> Any:
        """
        Generate a label preview (smaller size for UI display).
        
        Args:
            batch_data: Dictionary containing batch information
            
        Returns:
            PIL Image object (resized for preview)
        """
        # Generate at full size
        img = self.generate_label(batch_data)
        
        # Resize for preview (50% scale)
        preview_size = (img.size[0] // 2, img.size[1] // 2)
        return img.resize(preview_size, Image.Resampling.LANCZOS)
