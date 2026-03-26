#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LABORATORY OS v10.4 – Product-Aware Label Edition
With full Admin/Control Panel and Product-Specific Label System
"""

import sys
import os
import json
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog, scrolledtext
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple, Callable
import traceback
import shutil
import zipfile
import copy
from dataclasses import dataclass, field, asdict
from abc import ABC, abstractmethod

# Lazy imports - loaded only when needed
_pil_available = None
_qrcode_available = None

def _ensure_pil():
    """Lazy load PIL when needed."""
    global _pil_available
    if _pil_available is None:
        try:
            from PIL import Image, ImageDraw, ImageFont
            _pil_available = True
        except ImportError:
            _pil_available = False
            raise ImportError("PIL (Pillow) is required. Run: pip install Pillow")
    return _pil_available

def _ensure_qrcode():
    """Lazy load qrcode when needed."""
    global _qrcode_available
    if _qrcode_available is None:
        try:
            import qrcode
            _qrcode_available = True
        except ImportError:
            _qrcode_available = False
            raise ImportError("qrcode is required. Run: pip install qrcode")
    return _qrcode_available

# Safe startup wrapper
def safe_startup():
    try:
        app = LabOS()
        app.mainloop()
    except Exception as e:
        error_msg = f"Startup Error:\n{str(e)}\n\n{traceback.format_exc()}"
        print(error_msg)
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Fatal Startup Error", error_msg)
            root.destroy()
        except:
            pass
        sys.exit(1)

# ═══════════════════════════════════════════════════════════
# PRODUCT TYPE ENUMERATION
# ═══════════════════════════════════════════════════════════

class ProductType:
    """Product type constants for label system."""
    TABLET = "tablet"           # Repellent tablets
    PERFUME = "perfume"         # Perfume/fragrance
    CANDLE = "candle"           # Candles
    COSMETIC = "cosmetic"       # General cosmetics
    CUSTOM = "custom"           # Custom products
    
    @classmethod
    def get_display_name(cls, product_type: str) -> str:
        """Get human-readable display name for product type."""
        names = {
            cls.TABLET: "Tablet",
            cls.PERFUME: "Perfume",
            cls.CANDLE: "Candle",
            cls.COSMETIC: "Cosmetic",
            cls.CUSTOM: "Custom"
        }
        return names.get(product_type, product_type.capitalize())
    
    @classmethod
    def get_all_types(cls) -> List[str]:
        """Get all available product types."""
        return [cls.TABLET, cls.PERFUME, cls.CANDLE, cls.COSMETIC, cls.CUSTOM]

# ═══════════════════════════════════════════════════════════
# FONT MANAGEMENT SYSTEM
# ═══════════════════════════════════════════════════════════

@dataclass
class FontSpec:
    """Font specification with family, size, and style."""
    family: str = "DejaVu Sans"
    size: int = 12
    bold: bool = False
    italic: bool = False
    
    def get_font_key(self) -> str:
        """Generate unique key for caching."""
        style = ""
        if self.bold:
            style += "B"
        if self.italic:
            style += "I"
        return f"{self.family}:{self.size}:{style}"

class FontManager:
    """
    Centralized font management with robust fallback strategy.
    
    Features:
    - Font discovery across common system paths
    - Caching of loaded fonts
    - Graceful fallback chain
    - Cross-platform support
    """
    
    # Common font search paths by platform
    FONT_PATHS = {
        'linux': [
            '/usr/share/fonts/truetype/dejavu/',
            '/usr/share/fonts/truetype/liberation/',
            '/usr/share/fonts/truetype/freefont/',
            '/usr/share/fonts/truetype/noto/',
            '/usr/share/fonts/TTF/',
            os.path.expanduser('~/.fonts/'),
            os.path.expanduser('~/.local/share/fonts/'),
        ],
        'darwin': [
            '/System/Library/Fonts/',
            '/Library/Fonts/',
            os.path.expanduser('~/Library/Fonts/'),
        ],
        'win32': [
            'C:/Windows/Fonts/',
            os.path.expanduser('~/.fonts/'),
        ]
    }
    
    # Font family fallback chain (most preferred first)
    FALLBACK_CHAIN = [
        ('DejaVu Sans', 'DejaVuSans'),
        ('Liberation Sans', 'LiberationSans'),
        ('FreeSans', 'FreeSans'),
        ('Noto Sans', 'NotoSans'),
        ('Arial', 'arial'),
        ('Helvetica', 'Helvetica'),
    ]
    
    _instance = None
    _fonts: Dict[str, Any] = {}
    _font_paths: Dict[str, str] = {}
    
    def __new__(cls):
        """Singleton pattern for font manager."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._discover_fonts()
        return cls._instance
    
    def _discover_fonts(self):
        """Discover available fonts on the system."""
        platform = sys.platform
        paths = self.FONT_PATHS.get(platform, self.FONT_PATHS['linux'])
        
        for directory in paths:
            if os.path.exists(directory):
                try:
                    for filename in os.listdir(directory):
                        if filename.lower().endswith(('.ttf', '.otf')):
                            # Extract font family name from filename
                            family = filename.replace('.ttf', '').replace('.otf', '')
                            family = family.replace('-Bold', '').replace('-Italic', '')
                            family = family.replace('-Regular', '').replace('-Normal', '')
                            self._font_paths[family.lower()] = os.path.join(directory, filename)
                except:
                    continue
    
    def get_font(self, spec: FontSpec) -> Any:
        """
        Get a font with the specified characteristics.
        
        Args:
            spec: FontSpec with family, size, bold, italic
            
        Returns:
            PIL ImageFont object
        """
        _ensure_pil()
        from PIL import ImageFont
        
        cache_key = spec.get_font_key()
        if cache_key in self._fonts:
            return self._fonts[cache_key]
        
        # Try to find the requested font
        font = self._try_load_font(spec)
        if font:
            self._fonts[cache_key] = font
            return font
        
        # Fallback: try fallback chain
        for family, file_prefix in self.FALLBACK_CHAIN:
            fallback_spec = FontSpec(family=family, size=spec.size, bold=spec.bold, italic=spec.italic)
            font = self._try_load_font(fallback_spec, file_prefix)
            if font:
                self._fonts[cache_key] = font
                return font
        
        # Ultimate fallback: default font
        font = ImageFont.load_default()
        self._fonts[cache_key] = font
        return font
    
    def _try_load_font(self, spec: FontSpec, file_prefix: str = None) -> Optional[Any]:
        """Try to load a specific font."""
        from PIL import ImageFont
        
        family_lower = spec.family.lower()
        
        # Build possible filenames
        candidates = []
        if file_prefix:
            candidates.append(file_prefix)
        candidates.append(spec.family)
        candidates.append(family_lower)
        candidates.append(spec.family.replace(' ', ''))
        candidates.append(family_lower.replace(' ', ''))
        
        # Add style suffixes
        style_suffix = ""
        if spec.bold and spec.italic:
            style_suffix = "-BoldItalic"
        elif spec.bold:
            style_suffix = "-Bold"
        elif spec.italic:
            style_suffix = "-Italic"
        else:
            style_suffix = "-Regular"
        
        for candidate in candidates[:]:
            candidates.append(candidate + style_suffix)
            candidates.append(candidate + style_suffix.replace('-', ''))
        
        # Search in discovered fonts
        for candidate in candidates:
            if candidate.lower() in self._font_paths:
                try:
                    path = self._font_paths[candidate.lower()]
                    return ImageFont.truetype(path, spec.size)
                except:
                    continue
        
        return None
    
    def get_font_for_product(self, product_type: str, context: str = "body") -> FontSpec:
        """
        Get recommended font specification for product type and context.
        
        Args:
            product_type: One of ProductType constants
            context: "title", "subtitle", "body", "small", "warning"
            
        Returns:
            FontSpec with appropriate settings
        """
        # Base specifications by context
        specs = {
            "title": FontSpec(size=20, bold=True),
            "subtitle": FontSpec(size=16, bold=True),
            "body": FontSpec(size=14, bold=False),
            "small": FontSpec(size=11, bold=False),
            "warning": FontSpec(size=12, bold=True),
        }
        
        spec = specs.get(context, FontSpec(size=12))
        
        # Product-specific font preferences could be added here
        # For now, use consistent fonts across products
        
        return spec

# ═══════════════════════════════════════════════════════════
# LABEL SCHEMA SYSTEM
# ═══════════════════════════════════════════════════════════

@dataclass
class LabelField:
    """Definition of a field that appears on a label."""
    name: str
    label: str
    required: bool = True
    visible: bool = True
    order: int = 0
    formatter: Optional[Callable] = None
    
    def format_value(self, value: Any) -> str:
        """Format a value for display."""
        if self.formatter and value is not None:
            return self.formatter(value)
        return str(value) if value is not None else ""

@dataclass
class LabelSection:
    """A section of related fields on a label."""
    name: str
    title: Optional[str] = None
    fields: List[LabelField] = field(default_factory=list)
    order: int = 0
    visible: bool = True
    conditional: Optional[Callable] = None
    
    def should_show(self, batch_data: Dict) -> bool:
        """Determine if this section should be shown."""
        if self.conditional:
            return self.conditional(batch_data)
        return self.visible

class LabelSchema(ABC):
    """
    Abstract base class for product-specific label schemas.
    
    Each product type (tablet, perfume, candle) has its own schema
    that defines:
    - Which fields appear on the label
    - Field order and grouping
    - Layout hints
    - Typography rules
    """
    
    product_type: str = ""
    label_size: Tuple[int, int] = (384, 576)  # Default label size in pixels
    margin: int = 10
    line_spacing: int = 5
    
    def __init__(self):
        self.sections: List[LabelSection] = []
        self._build_schema()
    
    @abstractmethod
    def _build_schema(self):
        """Build the schema sections and fields. Override in subclasses."""
        pass
    
    @abstractmethod
    def get_title(self, batch_data: Dict) -> str:
        """Get the main title for the label."""
        pass
    
    def get_sections(self, batch_data: Dict) -> List[LabelSection]:
        """Get sections that should be shown for this batch."""
        return [s for s in sorted(self.sections, key=lambda x: x.order) 
                if s.should_show(batch_data)]
    
    def get_all_fields(self, batch_data: Dict) -> List[Tuple[str, str, str]]:
        """
        Get all visible fields as (section_name, field_label, formatted_value) tuples.
        """
        result = []
        for section in self.get_sections(batch_data):
            for field in sorted(section.fields, key=lambda x: x.order):
                if field.visible:
                    value = batch_data.get(field.name)
                    formatted = field.format_value(value)
                    result.append((section.name, field.label, formatted))
        return result

class TabletLabelSchema(LabelSchema):
    """Label schema for repellent tablets."""
    
    product_type = ProductType.TABLET
    
    def _build_schema(self):
        # Main info section
        main_section = LabelSection(
            name="main",
            title=None,  # Title is handled separately
            order=0
        )
        main_section.fields = [
            LabelField("id", "Batch", required=True, order=0),
            LabelField("date", "Date", required=True, order=1, 
                      formatter=lambda v: v[:10] if v else ""),
            LabelField("formula_version", "Formula", required=True, order=2),
        ]
        self.sections.append(main_section)
        
        # Quantity section
        qty_section = LabelSection(
            name="quantity",
            order=1
        )
        qty_section.fields = [
            LabelField("quantity", "Quantity", required=True, order=0,
                      formatter=lambda v: f"{v} pcs" if v else ""),
            LabelField("weight", "Weight", required=True, order=1,
                      formatter=lambda v: f"{v}g each" if v else ""),
        ]
        self.sections.append(qty_section)
        
        # Production section
        prod_section = LabelSection(
            name="production",
            order=2
        )
        prod_section.fields = [
            LabelField("operator", "Operator", required=True, order=0),
            LabelField("status", "Status", required=False, order=1),
        ]
        self.sections.append(prod_section)
        
        # QC section (conditional)
        qc_section = LabelSection(
            name="qc",
            title="Quality Control",
            order=3,
            conditional=lambda batch: bool(batch.get("qc"))
        )
        qc_section.fields = [
            LabelField("qc_burn_time", "Burn Time", order=0,
                      formatter=lambda v: f"{v} min" if v else ""),
            LabelField("qc_smoke", "Smoke Level", order=1),
            LabelField("qc_aroma", "Aroma Rating", order=2),
        ]
        self.sections.append(qc_section)
        
        # Warning section
        warning_section = LabelSection(
            name="warnings",
            title="WARNINGS",
            order=4,
            conditional=lambda batch: not batch.get("experimental", False)
        )
        warning_section.fields = [
            LabelField("safety_notes", "", order=0,
                      formatter=lambda v: "Flammable materials! Use in ventilated area."),
        ]
        self.sections.append(warning_section)
        
        # Experimental warning
        exp_section = LabelSection(
            name="experimental",
            order=5,
            conditional=lambda batch: batch.get("experimental", False)
        )
        exp_section.fields = [
            LabelField("experimental", "", order=0,
                      formatter=lambda v: "EXPERIMENTAL BATCH" if v else ""),
        ]
        self.sections.append(exp_section)
    
    def get_title(self, batch_data: Dict) -> str:
        """Get tablet-specific title."""
        formula = batch_data.get("formula_version", "")
        if "Thasos" in formula:
            return "THASOS REPELLENT"
        return "REPELLENT TABLETS"

class PerfumeLabelSchema(LabelSchema):
    """Label schema for perfumes and fragrances."""
    
    product_type = ProductType.PERFUME
    
    def _build_schema(self):
        # Main info section
        main_section = LabelSection(
            name="main",
            order=0
        )
        main_section.fields = [
            LabelField("perfume_name", "Fragrance", required=True, order=0),
            LabelField("batch_id", "Batch", required=True, order=1),
            LabelField("date", "Bottled", required=True, order=2,
                      formatter=lambda v: v[:10] if v else ""),
        ]
        self.sections.append(main_section)
        
        # Volume section
        vol_section = LabelSection(
            name="volume",
            order=1
        )
        vol_section.fields = [
            LabelField("volume_ml", "Volume", required=True, order=0,
                      formatter=lambda v: f"{v} ml" if v else ""),
            LabelField("concentration", "Concentration", required=True, order=1),
            LabelField("total_volume", "Total", order=2,
                      formatter=lambda v: f"{v} ml" if v else ""),
        ]
        self.sections.append(vol_section)
        
        # Formula section
        formula_section = LabelSection(
            name="formula",
            title="Formula Notes",
            order=2
        )
        formula_section.fields = [
            LabelField("formula_notes", "", order=0),
            LabelField("accords", "Accords", order=1),
        ]
        self.sections.append(formula_section)
        
        # Production section
        prod_section = LabelSection(
            name="production",
            order=3
        )
        prod_section.fields = [
            LabelField("operator", "Perfumer", required=True, order=0),
            LabelField("batch_code", "Lot Number", order=1),
        ]
        self.sections.append(prod_section)
        
        # Ingredients section
        ing_section = LabelSection(
            name="ingredients",
            title="Key Ingredients",
            order=4
        )
        ing_section.fields = [
            LabelField("top_notes", "Top Notes", order=0),
            LabelField("heart_notes", "Heart Notes", order=1),
            LabelField("base_notes", "Base Notes", order=2),
        ]
        self.sections.append(ing_section)
        
        # Safety section
        safety_section = LabelSection(
            name="safety",
            title="Safety",
            order=5
        )
        safety_section.fields = [
            LabelField("alcohol_content", "Alcohol", order=0,
                      formatter=lambda v: f"{v}%" if v else ""),
            LabelField("safety_warnings", "Warnings", order=1),
        ]
        self.sections.append(safety_section)
    
    def get_title(self, batch_data: Dict) -> str:
        """Get perfume-specific title."""
        name = batch_data.get("perfume_name", "")
        if name:
            return name.upper()
        return "FRAGRANCE"

class CandleLabelSchema(LabelSchema):
    """Label schema for candles."""
    
    product_type = ProductType.CANDLE
    
    def _build_schema(self):
        # Main info section
        main_section = LabelSection(
            name="main",
            order=0
        )
        main_section.fields = [
            LabelField("candle_name", "Candle", required=True, order=0),
            LabelField("batch_id", "Batch", required=True, order=1),
            LabelField("date", "Poured", required=True, order=2,
                      formatter=lambda v: v[:10] if v else ""),
        ]
        self.sections.append(main_section)
        
        # Specifications section
        spec_section = LabelSection(
            name="specs",
            title="Specifications",
            order=1
        )
        spec_section.fields = [
            LabelField("wax_type", "Wax Type", required=True, order=0),
            LabelField("fragrance_load", "Fragrance Load", order=1,
                      formatter=lambda v: f"{v}%" if v else ""),
            LabelField("net_weight", "Net Weight", required=True, order=2,
                      formatter=lambda v: f"{v}g" if v else ""),
            LabelField("burn_time", "Est. Burn Time", order=3,
                      formatter=lambda v: f"~{v} hours" if v else ""),
        ]
        self.sections.append(spec_section)
        
        # Fragrance section
        frag_section = LabelSection(
            name="fragrance",
            title="Fragrance",
            order=2
        )
        frag_section.fields = [
            LabelField("fragrance_name", "Scent", order=0),
            LabelField("fragrance_family", "Family", order=1),
            LabelField("scent_notes", "Notes", order=2),
        ]
        self.sections.append(frag_section)
        
        # Production section
        prod_section = LabelSection(
            name="production",
            order=3
        )
        prod_section.fields = [
            LabelField("operator", "Chandler", required=True, order=0),
            LabelField("batch_code", "Lot", order=1),
        ]
        self.sections.append(prod_section)
        
        # Safety instructions
        safety_section = LabelSection(
            name="safety",
            title="Safety Instructions",
            order=4
        )
        safety_section.fields = [
            LabelField("safety_text", "", order=0,
                      formatter=lambda v: "Trim wick to 5mm. Never leave burning candle unattended."),
        ]
        self.sections.append(safety_section)
    
    def get_title(self, batch_data: Dict) -> str:
        """Get candle-specific title."""
        name = batch_data.get("candle_name", "")
        if name:
            return name.upper()
        return "ARTISAN CANDLE"

class LabelSchemaRegistry:
    """Registry for label schemas by product type."""
    
    _schemas: Dict[str, LabelSchema] = {}
    
    @classmethod
    def register(cls, schema_class):
        """Register a schema class."""
        instance = schema_class()
        cls._schemas[instance.product_type] = instance
        return schema_class
    
    @classmethod
    def get_schema(cls, product_type: str) -> LabelSchema:
        """Get schema for product type."""
        if product_type not in cls._schemas:
            # Return generic schema as fallback
            return cls._schemas.get(ProductType.CUSTOM, TabletLabelSchema())
        return cls._schemas[product_type]
    
    @classmethod
    def get_available_types(cls) -> List[str]:
        """Get all registered product types."""
        return list(cls._schemas.keys())

# Register schemas
LabelSchemaRegistry.register(TabletLabelSchema)
LabelSchemaRegistry.register(PerfumeLabelSchema)
LabelSchemaRegistry.register(CandleLabelSchema)

# ═══════════════════════════════════════════════════════════
# LABEL GENERATOR
# ═══════════════════════════════════════════════════════════

class LabelGenerator:
    """
    Product-aware label generator.
    
    Generates labels with correct content, layout, and typography
    based on the product type of the batch.
    """
    
    def __init__(self):
        self.font_manager = FontManager()
    
    def generate_label(self, batch_data: Dict, output_path: Optional[str] = None) -> Any:
        """
        Generate a label image for the given batch data.
        
        Args:
            batch_data: Dictionary containing batch information
            output_path: Optional path to save the image
            
        Returns:
            PIL Image object
        """
        _ensure_pil()
        from PIL import Image, ImageDraw, ImageFont
        _ensure_qrcode()
        import qrcode
        
        # Determine product type
        product_type = batch_data.get("product_type", ProductType.TABLET)
        
        # Get appropriate schema
        schema = LabelSchemaRegistry.get_schema(product_type)
        
        # Create image
        width, height = schema.label_size
        img = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(img)
        
        # Get fonts
        title_font = self.font_manager.get_font(
            self.font_manager.get_font_for_product(product_type, "title")
        )
        subtitle_font = self.font_manager.get_font(
            self.font_manager.get_font_for_product(product_type, "subtitle")
        )
        body_font = self.font_manager.get_font(
            self.font_manager.get_font_for_product(product_type, "body")
        )
        small_font = self.font_manager.get_font(
            self.font_manager.get_font_for_product(product_type, "small")
        )
        warning_font = self.font_manager.get_font(
            self.font_manager.get_font_for_product(product_type, "warning")
        )
        
        # Starting Y position
        y = schema.margin
        x = schema.margin
        
        # Draw title
        title = schema.get_title(batch_data)
        draw.text((x, y), title, font=title_font, fill="black")
        y += 30 + schema.line_spacing
        
        # Draw a separator line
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
                
                # Choose font based on field
                if section.name == "warnings" or section.name == "experimental":
                    font = warning_font
                    color = "red" if section.name == "experimental" else "black"
                elif field.name in ["safety_notes", "safety_text"]:
                    font = small_font
                    color = "black"
                else:
                    font = body_font
                    color = "black"
                
                # Draw label and value
                if field.label:
                    text = f"{field.label}: {formatted}"
                else:
                    text = formatted
                
                draw.text((x, y), text, font=font, fill=color)
                y += 20 + schema.line_spacing
            
            # Add spacing between sections
            y += 10
        
        # Add QR code
        qr_data = json.dumps({
            "batch": batch_data.get("id"),
            "date": batch_data.get("date"),
            "product": product_type,
            "formula": batch_data.get("formula_version") or batch_data.get("perfume_name")
        })
        qr = qrcode.QRCode(box_size=3, border=2)
        qr.add_data(qr_data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        # Position QR code at bottom right
        qr_x = width - qr_img.size[0] - schema.margin
        qr_y = height - qr_img.size[1] - schema.margin
        img.paste(qr_img, (qr_x, qr_y))
        
        # Save if path provided
        if output_path:
            img.save(output_path)
        
        return img

# ═══════════════════════════════════════════════════════════
# CONFIGURATION MANAGER
# ═══════════════════════════════════════════════════════════

class ConfigManager:
    CONFIG_DIR = os.path.expanduser("~/.labos_configs")

    @classmethod
    def ensure_dir(cls):
        if not os.path.exists(cls.CONFIG_DIR):
            os.makedirs(cls.CONFIG_DIR)

    @classmethod
    def save(cls, filename: str, data: dict):
        cls.ensure_dir()
        filepath = os.path.join(cls.CONFIG_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return filepath

    @classmethod
    def load(cls, filename: str, default: dict = None) -> dict:
        cls.ensure_dir()
        filepath = os.path.join(cls.CONFIG_DIR, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge with defaults for backward compatibility
                    if default:
                        merged = copy.deepcopy(default)
                        merged.update(loaded)
                        return merged
                    return loaded
            except (json.JSONDecodeError, Exception) as e:
                print(f"Error loading {filename}: {e}, using defaults")
                if default:
                    cls.save(filename, default)
                    return copy.deepcopy(default)
                return {}
        if default:
            cls.save(filename, default)
            return copy.deepcopy(default)
        return {}

    @classmethod
    def get_path(cls, filename: str) -> str:
        return os.path.join(cls.CONFIG_DIR, filename)

# ═══════════════════════════════════════════════════════════
# DEFAULT CONFIGS
# ═══════════════════════════════════════════════════════════

DEFAULT_REPELLENT_CONFIG = {
    "version": "Thasos v2.1",
    "formula_versions": {
        "Thasos v2.0": {
            "date": "2025-01-15",
            "changes": "Initial release",
            "ingredients": {
                "Дървени въглища ПРАХ 200 mesh": {"g": 3.80, "price_kg": 8.0, "cat": "charcoal", "note": "Бавно горене", "cas": "7440-44-0", "density": 0.4, "flash_point": None},
                "Кокосови въглища ГРАНУЛИ 1-2mm": {"g": 2.60, "price_kg": 12.0, "cat": "charcoal", "note": "Равномерно", "cas": "N/A", "density": 0.5, "flash_point": None},
                "Босилек (Ocimum basilicum)": {"g": 1.50, "price_kg": 45.0, "cat": "herbs", "note": "Мощен репелент", "cas": "8015-73-4", "density": 0.3, "flash_point": 65},
                "Салвия (сушена, смляна)": {"g": 1.40, "price_kg": 35.0, "cat": "herbs", "note": "Комари, мухи", "cas": "8022-56-8", "density": 0.35, "flash_point": 70},
                "Лимонена трева (сушена, смляна)": {"g": 1.40, "price_kg": 28.0, "cat": "herbs", "note": "Комари, оси", "cas": "8007-02-1", "density": 0.32, "flash_point": 68},
                "Коча билка (сушена, смляна)": {"g": 1.60, "price_kg": 15.0, "cat": "herbs", "note": "Комари", "cas": "90063-94-8", "density": 0.4, "flash_point": 75},
                "Карамфил (настърган)": {"g": 0.50, "price_kg": 65.0, "cat": "herbs", "note": "Оси, мухи", "cas": "8000-34-8", "density": 0.45, "flash_point": 85},
                "Канела цейлонска (прах)": {"g": 0.35, "price_kg": 55.0, "cat": "herbs", "note": "Комари", "cas": "8007-80-5", "density": 0.5, "flash_point": 90},
                "Розмарин (сушен, смлян)": {"g": 0.35, "price_kg": 25.0, "cat": "herbs", "note": "Комари, мухи", "cas": "8000-25-7", "density": 0.35, "flash_point": 66},
                "Лавандула + Мента + Маточина": {"g": 1.25, "price_kg": 40.0, "cat": "herbs", "note": "Комари", "cas": "8000-28-0", "density": 0.33, "flash_point": 70},
                "Колофон ПРАХ": {"g": 1.80, "price_kg": 18.0, "cat": "resins", "note": "Залепва", "cas": "8050-09-7", "density": 1.08, "flash_point": 187},
                "Колофон ГРАНУЛИ": {"g": 1.40, "price_kg": 20.0, "cat": "resins", "note": "Забавя горене", "cas": "8050-09-7", "density": 1.08, "flash_point": 187},
                "Царевично нишесте": {"g": 1.60, "price_kg": 6.0, "cat": "binders", "note": "Свързващ", "cas": "9005-25-8", "density": 0.6, "flash_point": 400},
                "Тапиока нишесте": {"g": 0.60, "price_kg": 12.0, "cat": "binders", "note": "Свързващ", "cas": "9005-25-8", "density": 0.65, "flash_point": 400},
                "Гума арабика": {"g": 0.50, "price_kg": 45.0, "cat": "binders", "note": "Свързващ", "cas": "9000-01-5", "density": 1.5, "flash_point": None},
                "Ксантанова гума": {"g": 0.15, "price_kg": 85.0, "cat": "binders", "note": "Сгъстител", "cas": "11138-66-2", "density": 1.5, "flash_point": None},
                "Пчелен восък (стартер)": {"g": 0.35, "price_kg": 55.0, "cat": "waxes", "note": "Запалване", "cas": "8006-40-4", "density": 0.95, "flash_point": 204}
            }
        },
        "Thasos v2.1": {
            "date": "2026-03-13",
            "changes": "+0.2g босилек, по-добър репелентен ефект",
            "parent": "Thasos v2.0"
        }
    },
    "base_weight": 30.0,
    "wax_per_tablet": 0.35,
    "burn_time_factor": 2.5,
    "safety_notes": "⚠️ Запалими материали! Работи в проветриво помещение.",
    "categories": {
        "charcoal": {"icon": "🔥", "name": "ВЪГЛИЩА", "hazard": "dust"},
        "herbs": {"icon": "🌿", "name": "БИЛКИ", "hazard": "dust"},
        "resins": {"icon": "🟤", "name": "СМОЛИ", "hazard": "heat"},
        "binders": {"icon": "🔗", "name": "СВЪРЗВАЩИ", "hazard": "none"},
        "waxes": {"icon": "🐝", "name": "ВОСЪЦИ", "hazard": "flammable"}
    }
}

DEFAULT_SUPPLIERS = {
    "suppliers": [
        {"name": "BilkiBG", "contact": "bilki@example.com", "phone": "+359 888 123 456", "rating": 5, "notes": "Бърза доставка"},
        {"name": "ResinMaster", "contact": "sales@resin.bg", "phone": "+359 899 789 012", "rating": 4, "notes": "Колофон"},
        {"name": "CharcoalPro", "contact": "orders@charcoal.pro", "phone": "+359 877 345 678", "rating": 5, "notes": "Въглища"}
    ]
}

DEFAULT_INVENTORY = {
    "version": "2.0",
    "last_updated": "",
    "items": {
        "Босилек (Ocimum basilicum)": {
            "stock_g": 1200, "min_stock": 300, "reserved_g": 0,
            "supplier": "BilkiBG", "price_kg": 45.0, "last_order": "2026-03-01",
            "cas": "8015-73-4", "density": 0.3, "flash_point": 65, "shelf_life_months": 24
        },
        "Колофон ПРАХ": {
            "stock_g": 5000, "min_stock": 1000, "reserved_g": 0,
            "supplier": "ResinMaster", "price_kg": 18.0, "last_order": "2026-02-15",
            "cas": "8050-09-7", "density": 1.08, "flash_point": 187, "shelf_life_months": 36
        },
        "Дървени въглища ПРАХ 200 mesh": {
            "stock_g": 10000, "min_stock": 2000, "reserved_g": 0,
            "supplier": "CharcoalPro", "price_kg": 8.0, "last_order": "2026-01-20",
            "cas": "7440-44-0", "density": 0.4, "flash_point": None, "shelf_life_months": 999
        }
    }
}

DEFAULT_BATCHES = {
    "batches": [],
    "next_id": 1
}

DEFAULT_PERFUME_ACCORDS = {
    "accords": {
        "WOODY_BASE": {"name": "WOODY_BASE", "formula": "Sandalwood:50,Cedarwood:30,Vetiver:20", "notes": "Classic woody base accord", "category": "base"},
        "AMBER_BASE": {"name": "AMBER_BASE", "formula": "Labdanum:40,Vanilla:30,Benzoin:20,Patchouli:10", "notes": "Warm amber base", "category": "base"},
        "MUSK_BASE": {"name": "MUSK_BASE", "formula": "White Musk:60,Ambrette:25,Exaltolide:15", "notes": "Clean musk base", "category": "base"},
        "ORIENTAL_BASE": {"name": "ORIENTAL_BASE", "formula": "Vanilla:35,Benzoin:25,Labdanum:20,Tonka:20", "notes": "Rich oriental base", "category": "base"},
        "CHYPRE_BASE": {"name": "CHYPRE_BASE", "formula": "Oakmoss:30,Patchouli:25,Bergamot:25,Labdanum:20", "notes": "Classic chypre structure", "category": "base"},
    },
    "categories": {
        "top": {"label": "Top Notes", "evaporation": "fast", "duration": "15-30 min"},
        "heart": {"label": "Heart Notes", "evaporation": "medium", "duration": "2-4 hours"},
        "base": {"label": "Base Notes", "evaporation": "slow", "duration": "4-8+ hours"}
    }
}

DEFAULT_DOSAGE_RULES = {
    "version": "1.0",
    "rules": {
        "parfum": {"concentration": "20-30%", "label": "Parfum / Extrait", "score": 5, "description": "Highest concentration, longest lasting"},
        "edp": {"concentration": "15-20%", "label": "Eau de Parfum", "score": 4, "description": "Strong and long-lasting"},
        "edt": {"concentration": "5-15%", "label": "Eau de Toilette", "score": 3, "description": "Balanced strength"},
        "edc": {"concentration": "2-5%", "label": "Eau de Cologne", "score": 2, "description": "Light and refreshing"},
        "body_spray": {"concentration": "1-3%", "label": "Body Spray", "score": 1, "description": "Very light, subtle"},
    },
    "recommendations": {
        "woody": {"label": "woody", "recommended": "edp", "alternative": "parfum"},
        "oriental": {"label": "oriental", "recommended": "parfum", "alternative": "edp"},
        "fresh": {"label": "fresh", "recommended": "edt", "alternative": "edc"},
        "floral": {"label": "floral", "recommended": "edp", "alternative": "edt"},
    }
}

DEFAULT_PRODUCTION_DEFAULTS = {
    "version": "1.0",
    "batch_prefix": "TAB",
    "experimental_prefix": "TEST",
    "default_batch_size": 24,
    "experimental_batch_size": 6,
    "default_tablet_weight": 30.0,
    "experimental_tablet_weight": 25.0,
    "default_operator": "Алекс",
    "default_product_type": "tablet",
    "qc_enabled": True,
    "auto_reserve_inventory": True,
}

DEFAULT_QC_RULES = {
    "version": "1.0",
    "tablet": {
        "burn_time": {"min": 20, "max": 60, "unit": "min", "label": "Burn Time"},
        "smoke": {
            "none": {"label": "None", "score": 5, "description": "No visible smoke"},
            "low": {"label": "Low", "score": 4, "description": "Minimal smoke"},
            "medium": {"label": "Medium", "score": 3, "description": "Acceptable smoke"},
            "high": {"label": "High", "score": 2, "description": "Excessive smoke"},
            "extreme": {"label": "Extreme", "score": 1, "description": "Unacceptable smoke"}
        },
        "aroma": {
            "1": {"label": "Very Weak", "description": "Barely detectable"},
            "2": {"label": "Weak", "description": "Subtle aroma"},
            "3": {"label": "Moderate", "description": "Balanced aroma"},
            "4": {"label": "Strong", "description": "Pronounced aroma"},
            "5": {"label": "Very Strong", "description": "Intense aroma"}
        }
    },
    "perfume": {
        "longevity": {"label": "Longevity", "unit": "hours"},
        "projection": {"label": "Projection", "scale": "1-5"},
        "scent_accuracy": {"label": "Scent Accuracy", "scale": "1-5"}
    }
}

DEFAULT_SYSTEM_SETTINGS = {
    "version": "1.0",
    "backup_folder": os.path.expanduser("~/labos_backups"),
    "auto_backup": True,
    "backup_on_exit": False,
    "ui_scale": 1.0,
    "font_size": 10,
    "export_format": "json",
    "date_format": "%Y-%m-%d",
    "datetime_format": "%Y-%m-%d %H:%M",
    "label_dpi": 300,
    "label_width_mm": 50,
    "label_height_mm": 70,
}

# ═══════════════════════════════════════════════════════════
# THEME
# ═══════════════════════════════════════════════════════════

class Theme:
    BG = "#0e1117"
    PANEL = "#161b22"
    PANEL2 = "#1f2630"
    FG = "#e6edf3"
    ACCENT = "#58a6ff"
    WARN = "#f85149"
    INFO = "#58a6ff"
    MUTED = "#8b949e"
    SUCCESS = "#3fb950"

    @classmethod
    def setup(cls, root):
        style = ttk.Style(root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background=cls.BG)
        style.configure("TLabel", background=cls.BG, foreground=cls.FG, font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TEntry", padding=6)
        style.configure("TNotebook", background=cls.BG, tabmargins=[2, 5, 2, 0])
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[10, 5])
        style.map("TNotebook.Tab", background=[("selected", cls.PANEL)])
        style.configure("Treeview", background=cls.PANEL2, foreground=cls.FG, fieldbackground=cls.PANEL2, rowheight=28)
        style.configure("Treeview.Heading", background=cls.PANEL, foreground=cls.FG, font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", cls.ACCENT)], foreground=[("selected", "#000000")])
        style.configure("TLabelframe", background=cls.PANEL, foreground=cls.FG)
        style.configure("TLabelframe.Label", background=cls.PANEL, foreground=cls.FG, font=("Segoe UI", 10, "bold"))

        root.configure(bg=cls.BG)

# ═══════════════════════════════════════════════════════════
# INVENTORY MODULE
# ═══════════════════════════════════════════════════════════

class InventoryModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.inventory = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        self.categories = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG).get("categories", {})

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = tk.Frame(self, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        tk.Label(header, text="MATERIAL DATABASE", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(side="left")
        tk.Button(header, text="Add", bg=Theme.ACCENT, command=self.add_material_dialog).pack(side="right", padx=5)
        tk.Button(header, text="Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_tree).pack(side="right", padx=5)

        # Treeview
        tree_frame = tk.Frame(self, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(tree_frame, columns=("stock", "reserved", "min", "supplier", "price"), show="headings", height=20)
        self.tree.heading("#0", text="Material")
        self.tree.heading("stock", text="Stock (g)")
        self.tree.heading("reserved", text="Reserved")
        self.tree.heading("min", text="Min")
        self.tree.heading("supplier", text="Supplier")
        self.tree.heading("price", text="Price/kg")

        self.tree.column("#0", width=250, minwidth=150)
        for col in ("stock", "reserved", "min", "price"):
            self.tree.column(col, width=80, anchor="center", minwidth=60)
        self.tree.column("supplier", width=120, minwidth=80)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        # Bind double-click to edit
        self.tree.bind("<Double-1>", self.on_double_click)

        self.refresh_tree()

    def refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        self.inventory = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)

        items = self.inventory.get("items", {})
        for name, data in sorted(items.items()):
            stock = data.get("stock_g", 0)
            reserved = data.get("reserved_g", 0)
            min_stock = data.get("min_stock", 0)
            supplier = data.get("supplier", "-")
            price = data.get("price_kg", 0)

            tags = []
            if stock < min_stock:
                tags.append("low")
            elif stock < min_stock * 1.5:
                tags.append("warning")

            self.tree.insert("", "end", text=name, values=(
                f"{stock:.0f}",
                f"{reserved:.0f}",
                f"{min_stock:.0f}",
                supplier,
                f"{price:.2f}"
            ), tags=tags)

        self.tree.tag_configure("low", foreground=Theme.WARN)
        self.tree.tag_configure("warning", foreground="#ffa500")

    def on_double_click(self, event):
        sel = self.tree.selection()
        if sel:
            item = self.tree.item(sel[0])
            name = item["text"]
            self.edit_material_dialog(name)

    def add_material_dialog(self):
        self.edit_material_dialog(None)

    def edit_material_dialog(self, name=None):
        win = tk.Toplevel(self)
        win.title("Edit Material" if name else "Add Material")
        win.geometry("450x500")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        items = self.inventory.get("items", {})
        data = items.get(name, {}) if name else {}

        # Form fields
        fields = [
            ("Name:", "name", name or ""),
            ("Stock (g):", "stock_g", data.get("stock_g", 0)),
            ("Min Stock (g):", "min_stock", data.get("min_stock", 100)),
            ("Reserved (g):", "reserved_g", data.get("reserved_g", 0)),
            ("Supplier:", "supplier", data.get("supplier", "")),
            ("Price/kg:", "price_kg", data.get("price_kg", 0)),
            ("CAS Number:", "cas", data.get("cas", "")),
            ("Density:", "density", data.get("density", 0.5)),
            ("Flash Point:", "flash_point", data.get("flash_point", "")),
            ("Shelf Life (months):", "shelf_life_months", data.get("shelf_life_months", 24)),
        ]

        entries = {}
        for label, key, default in fields:
            tk.Label(win, text=label, bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
            var = tk.StringVar(value=str(default))
            entry = tk.Entry(win, textvariable=var, width=40)
            entry.pack(anchor="w", padx=20)
            entries[key] = var

        def save():
            n = entries["name"].get().strip()
            if not n:
                messagebox.showerror("Error", "Name is required")
                return

            try:
                new_data = {
                    "stock_g": float(entries["stock_g"].get()),
                    "min_stock": float(entries["min_stock"].get()),
                    "reserved_g": float(entries["reserved_g"].get()),
                    "supplier": entries["supplier"].get().strip(),
                    "price_kg": float(entries["price_kg"].get()),
                    "cas": entries["cas"].get().strip(),
                    "density": float(entries["density"].get()),
                    "flash_point": entries["flash_point"].get().strip() or None,
                    "shelf_life_months": int(entries["shelf_life_months"].get()),
                }

                if name and name != n:
                    del items[name]
                items[n] = new_data
                self.inventory["items"] = items
                self.inventory["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                ConfigManager.save("inventory.json", self.inventory)
                self.refresh_tree()
                win.destroy()
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid value: {e}")

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=20)

# ═══════════════════════════════════════════════════════════
# PRODUCTION MODULE (with Product-Aware Labels)
# ═══════════════════════════════════════════════════════════

class ProductionModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.repellent_config = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        self.batches = ConfigManager.load("batches.json", DEFAULT_BATCHES)
        self.prod_defaults = ConfigManager.load("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)

        # Left panel - Batch list
        left = tk.Frame(self, bg=Theme.PANEL)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.grid_rowconfigure(2, weight=1)
        left.grid_columnconfigure(0, weight=1)

        tk.Label(left, text="PRODUCTION", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL, fg=Theme.INFO).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        # Filter
        filt = tk.Frame(left, bg=Theme.PANEL, padx=10)
        filt.grid(row=1, column=0, sticky="ew")
        tk.Label(filt, text="Status:", bg=Theme.PANEL, fg=Theme.MUTED).pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        tk.OptionMenu(filt, self.filter_var, "All", "Mixing", "Pressing", "Drying", "QC", "Ready", command=lambda _: self.refresh_batch_list()).pack(side="left", padx=5)

        # Treeview
        tree_frame = tk.Frame(left, bg=Theme.PANEL2)
        tree_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.batch_tree = ttk.Treeview(tree_frame, columns=("date", "qty", "status", "operator", "type"), show="headings", height=15)
        self.batch_tree.heading("#0", text="Batch ID")
        self.batch_tree.heading("date", text="Date")
        self.batch_tree.heading("qty", text="Qty")
        self.batch_tree.heading("status", text="Status")
        self.batch_tree.heading("operator", text="Operator")
        self.batch_tree.heading("type", text="Type")

        for col in ("date", "qty", "status", "operator", "type"):
            self.batch_tree.column(col, width=80, minwidth=60)
        self.batch_tree.column("#0", width=120, minwidth=80)
        self.batch_tree.column("qty", width=60, anchor="center")
        self.batch_tree.column("type", width=80, anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.batch_tree.yview)
        self.batch_tree.configure(yscrollcommand=vsb.set)
        self.batch_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        # Buttons
        btn_frame = tk.Frame(left, bg=Theme.PANEL, padx=10, pady=5)
        btn_frame.grid(row=3, column=0, sticky="ew")
        tk.Button(btn_frame, text="New", bg=Theme.ACCENT, command=self.new_batch).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Test", bg="#9b59b6", fg="white", command=lambda: self.new_batch(experimental=True)).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Label", bg="#4361ee", fg="white", command=self.generate_label).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_batch_list).pack(side="left", padx=2)

        self.batch_tree.bind("<<TreeviewSelect>>", self.on_batch_select)

        # Right panel - Details
        right = ttk.Notebook(self)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        details_frame = tk.Frame(right, bg=Theme.PANEL, padx=10, pady=10)
        right.add(details_frame, text=" Details ")
        details_frame.grid_rowconfigure(5, weight=1)
        details_frame.grid_columnconfigure(0, weight=1)

        # Workflow status
        self.workflow_frame = tk.Frame(details_frame, bg=Theme.PANEL)
        self.workflow_frame.grid(row=0, column=0, sticky="ew", pady=5)

        self.status_labels = {}
        for status, bg_name in [("Mixing", "Mixing"), ("Pressing", "Pressing"), ("Drying", "Drying"), ("QC", "QC"), ("Ready", "Ready")]:
            lbl = tk.Label(self.workflow_frame, text=bg_name, bg="#6c757d", fg="white", width=10, height=2, font=("Segoe UI", 9))
            lbl.pack(side="left", padx=2, fill="x", expand=True)
            self.status_labels[status] = lbl

        self.details_text = tk.Text(details_frame, height=8, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.details_text.grid(row=1, column=0, sticky="ew", pady=5)

        action_frame = tk.Frame(details_frame, bg=Theme.PANEL)
        action_frame.grid(row=2, column=0, sticky="ew", pady=5)

        for status, bg_name in [("Mixing", "Mixing"), ("Pressing", "Pressing"), ("Drying", "Drying"), ("QC", "QC"), ("Ready", "Ready")]:
            tk.Button(action_frame, text=f"-> {bg_name}", bg=Theme.PANEL2, fg=Theme.FG,
                     command=lambda s=status: self.update_status(s)).pack(side="left", padx=2, fill="x", expand=True)

        self.cost_frame = tk.Label(details_frame, text="Cost: -", font=("Segoe UI", 10, "bold"), bg=Theme.PANEL, fg=Theme.WARN)
        self.cost_frame.grid(row=3, column=0, sticky="w", pady=5)

        self.burn_pred = tk.Label(details_frame, text="Prediction: -", font=("Segoe UI", 10), bg=Theme.PANEL, fg=Theme.INFO)
        self.burn_pred.grid(row=4, column=0, sticky="w")

        self.log_text = scrolledtext.ScrolledText(details_frame, height=6, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.log_text.grid(row=5, column=0, sticky="nsew", pady=5)

        # QC Tab
        qc_frame = tk.Frame(right, bg=Theme.PANEL2, padx=10, pady=10)
        right.add(qc_frame, text=" QC ")

        tk.Label(qc_frame, text="QUALITY CONTROL", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL2, fg=Theme.ACCENT).pack(anchor="w")

        qc_grid = tk.Frame(qc_frame, bg=Theme.PANEL2)
        qc_grid.pack(fill="x", pady=10)

        tk.Label(qc_grid, text="Burn Time (min):", bg=Theme.PANEL2, fg=Theme.FG).grid(row=0, column=0, sticky="w")
        self.qc_burn = tk.Entry(qc_grid, width=10)
        self.qc_burn.grid(row=0, column=1, padx=5)

        tk.Label(qc_grid, text="Smoke:", bg=Theme.PANEL2, fg=Theme.FG).grid(row=1, column=0, sticky="w", pady=5)
        self.qc_smoke = tk.StringVar(value="low")
        tk.OptionMenu(qc_grid, self.qc_smoke, "none", "low", "medium", "high").grid(row=1, column=1, sticky="w")

        tk.Label(qc_grid, text="Aroma (1-5):", bg=Theme.PANEL2, fg=Theme.FG).grid(row=2, column=0, sticky="w")
        self.qc_aroma = tk.IntVar(value=3)
        tk.Spinbox(qc_grid, from_=1, to=5, textvariable=self.qc_aroma, width=5).grid(row=2, column=1, sticky="w")

        tk.Label(qc_grid, text="Notes:", bg=Theme.PANEL2, fg=Theme.FG).grid(row=3, column=0, sticky="w", pady=(10,0))
        self.qc_notes = tk.Text(qc_grid, height=3, width=40)
        self.qc_notes.grid(row=4, column=0, columnspan=2, pady=5)

        tk.Button(qc_frame, text="Save QC", bg=Theme.ACCENT, command=self.save_qc).pack(anchor="w", pady=10)

        # Label Preview Tab
        preview_frame = tk.Frame(right, bg=Theme.PANEL2, padx=10, pady=10)
        right.add(preview_frame, text=" Label Preview ")
        
        tk.Label(preview_frame, text="Label Preview", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL2, fg=Theme.ACCENT).pack(anchor="w")
        
        self.preview_canvas = tk.Canvas(preview_frame, bg="white", width=384, height=576)
        self.preview_canvas.pack(pady=10)
        
        preview_btn_frame = tk.Frame(preview_frame, bg=Theme.PANEL2)
        preview_btn_frame.pack(fill="x")
        tk.Button(preview_btn_frame, text="Refresh Preview", bg=Theme.INFO, command=self.refresh_label_preview).pack(side="left", padx=2)
        tk.Button(preview_btn_frame, text="Export PNG", bg=Theme.ACCENT, command=self.export_label_png).pack(side="left", padx=2)

        self.current_batch_id = None
        self.label_generator = LabelGenerator()
        self.refresh_batch_list()

    def predict_burn_time(self, formula_version):
        rep = self.repellent_config.get("formula_versions", {}).get(formula_version, {})
        ingredients = rep.get("ingredients", {})

        charcoal = sum(info["g"] for name, info in ingredients.items() if info.get("cat") == "charcoal")
        resin = sum(info["g"] for name, info in ingredients.items() if info.get("cat") == "resins")
        total = charcoal + resin

        if total == 0:
            return None

        charcoal_ratio = charcoal / total
        resin_ratio = resin / total
        base_time = 30 + (resin_ratio * 40) - (charcoal_ratio * 10)
        return max(20, min(60, base_time))

    def refresh_batch_list(self):
        self.batch_tree.delete(*self.batch_tree.get_children())
        self.batches = ConfigManager.load("batches.json", DEFAULT_BATCHES)
        filt = self.filter_var.get()

        for batch in self.batches.get("batches", []):
            status = batch.get("status", "")
            product_type = batch.get("product_type", ProductType.TABLET)
            
            if filt == "All" or status == filt:
                tag = status.lower()
                type_icon = {
                    ProductType.TABLET: "Tablet",
                    ProductType.PERFUME: "Perfume",
                    ProductType.CANDLE: "Candle",
                    ProductType.COSMETIC: "Cosmetic",
                    ProductType.CUSTOM: "Custom"
                }.get(product_type, "Custom")
                
                self.batch_tree.insert("", "end", text=batch["id"], 
                                     values=(batch.get("date", "-")[:10], 
                                            batch.get("quantity", "-"),
                                            status,
                                            batch.get("operator", "-"),
                                            type_icon),
                                     tags=(tag,))

        self.batch_tree.tag_configure("ready", foreground=Theme.ACCENT)

    def on_batch_select(self, event=None):
        sel = self.batch_tree.selection()
        if not sel:
            return

        batch_id = self.batch_tree.item(sel[0])["text"]
        self.current_batch_id = batch_id

        batch = next((b for b in self.batches["batches"] if b["id"] == batch_id), None)
        if not batch:
            return

        current_status = batch.get("status", "")
        for status, lbl in self.status_labels.items():
            if status == current_status:
                lbl.config(bg=Theme.ACCENT, fg="black")
            else:
                lbl.config(bg="#6c757d", fg="white")

        product_type = batch.get("product_type", ProductType.TABLET)
        type_name = ProductType.get_display_name(product_type)
        
        details = f"""BATCH: {batch['id']} {'[TEST]' if batch.get('experimental') else ''}
TYPE: {type_name}
DATE: {batch.get('date', '-')}
QTY: {batch.get('quantity', '-')} pcs x {batch.get('weight', 30)}g
OPERATOR: {batch.get('operator', '-')}
STATUS: {batch.get('status', '-')}"""

        self.details_text.delete("1.0", "end")
        self.details_text.insert("1.0", details)

        self.log_text.delete("1.0", "end")
        for log in batch.get("log", []):
            self.log_text.insert("end", f"• {log}\n")

        qty = batch.get("quantity", 0)
        weight = batch.get("weight", 30)
        multiplier = weight / 20.0
        formula_ver = batch.get("formula_version", "Thasos v2.0")

        rep = self.repellent_config.get("formula_versions", {}).get(formula_ver, {})
        ingredients = rep.get("ingredients", {})

        total = sum(info["g"] * qty * multiplier * (info.get("price_kg", 0) / 1000) for info in ingredients.values())
        total += (0.35 * qty * multiplier / 1000) * 55

        cost_per = total / qty if qty > 0 else 0
        self.cost_frame.config(text=f"Total: {total:.2f} lv | Per unit: {cost_per:.3f} lv")

        pred = self.predict_burn_time(formula_ver)
        if pred:
            self.burn_pred.config(text=f"Burn time estimate: ~{pred:.0f} min")

        qc = batch.get("qc", {})
        self.qc_burn.delete(0, "end")
        self.qc_burn.insert(0, qc.get("burn_time", ""))
        self.qc_smoke.set(qc.get("smoke", "low"))
        self.qc_aroma.set(qc.get("aroma", 3))
        self.qc_notes.delete("1.0", "end")
        self.qc_notes.insert("1.0", qc.get("notes", ""))
        
        # Refresh label preview
        self.refresh_label_preview()

    def new_batch(self, experimental=False):
        win = tk.Toplevel(self)
        win.title("New Batch")
        win.geometry("450x550")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        versions = list(self.repellent_config.get("formula_versions", {}).keys())
        if not versions:
            versions = ["Thasos v2.0"]

        defaults = self.prod_defaults

        tk.Label(win, text="TEST BATCH" if experimental else "NEW BATCH", font=("Segoe UI", 14, "bold"), 
                bg=Theme.PANEL, fg="#9b59b6" if experimental else Theme.ACCENT).pack(pady=10)

        next_num = self.batches.get("next_id", 1)
        prefix = defaults.get("experimental_prefix", "TEST") if experimental else defaults.get("batch_prefix", "TAB")
        batch_id = f"{prefix}-{datetime.now().strftime('%Y%m%d')}-{next_num:03d}"

        tk.Label(win, text=f"ID: {batch_id}", bg=Theme.PANEL, fg=Theme.INFO, font=("Consolas", 12)).pack()

        # Product Type Selection (NEW)
        tk.Label(win, text="Product Type:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        product_type_var = tk.StringVar(value=defaults.get("default_product_type", ProductType.TABLET))
        product_types = ProductType.get_all_types()
        product_menu = tk.OptionMenu(win, product_type_var, *product_types)
        product_menu.pack(anchor="w", padx=20, fill="x")

        # Formula version (for tablets)
        version_frame = tk.Frame(win, bg=Theme.PANEL)
        version_frame.pack(anchor="w", padx=20, fill="x")
        tk.Label(version_frame, text="Version:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", pady=(10,0))
        ver_var = tk.StringVar(value=versions[0])
        opt_menu = tk.OptionMenu(version_frame, ver_var, *versions)
        opt_menu.pack(anchor="w", fill="x")

        tk.Label(win, text="Quantity:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        default_qty = defaults.get("experimental_batch_size", 6) if experimental else defaults.get("default_batch_size", 24)
        qty_var = tk.IntVar(value=default_qty)
        tk.Spinbox(win, from_=1, to=1000, textvariable=qty_var, width=10).pack(anchor="w", padx=20)

        tk.Label(win, text="Weight (g):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        default_weight = defaults.get("experimental_tablet_weight", 25.0) if experimental else defaults.get("default_tablet_weight", 30.0)
        weight_var = tk.DoubleVar(value=default_weight)
        tk.Entry(win, textvariable=weight_var, width=10).pack(anchor="w", padx=20)

        tk.Label(win, text="Operator:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        op_var = tk.StringVar(value=defaults.get("default_operator", "Alex"))
        tk.Entry(win, textvariable=op_var, width=20).pack(anchor="w", padx=20)

        def create():
            try:
                qty = qty_var.get()
                weight = weight_var.get()
                if qty < 1 or weight <= 0:
                    messagebox.showerror("Error", "Quantity and weight must be positive")
                    return

                product_type = product_type_var.get()
                
                new_batch = {
                    "id": batch_id,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "product_type": product_type,
                    "formula_version": ver_var.get() if product_type == ProductType.TABLET else "",
                    "quantity": qty,
                    "weight": weight,
                    "operator": op_var.get().strip() or "Unknown",
                    "status": "Mixing",
                    "experimental": experimental,
                    "log": [f"{datetime.now().strftime('%H:%M')} Created ({ProductType.get_display_name(product_type)})"],
                    "qc": {}
                }

                if not experimental and product_type == ProductType.TABLET:
                    inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
                    rep = self.repellent_config.get("formula_versions", {}).get(ver_var.get(), {})
                    ingredients = rep.get("ingredients", {})
                    multiplier = weight / 20.0

                    for name, info in ingredients.items():
                        need = info["g"] * qty * multiplier
                        if name in inv["items"]:
                            inv["items"][name]["reserved_g"] = inv["items"][name].get("reserved_g", 0) + need

                    ConfigManager.save("inventory.json", inv)
                    self.inventory = inv

                self.batches["batches"].append(new_batch)
                self.batches["next_id"] = next_num + 1
                ConfigManager.save("batches.json", self.batches)

                self.refresh_batch_list()
                win.destroy()
                messagebox.showinfo("Done", f"Batch {batch_id} created!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(win, text="CREATE", bg=Theme.ACCENT if not experimental else "#9b59b6", 
                 fg="black", font=("Segoe UI", 12, "bold"), command=create).pack(pady=20)

    def update_status(self, new_status):
        if not self.current_batch_id:
            return

        for batch in self.batches["batches"]:
            if batch["id"] == self.current_batch_id:
                old = batch["status"]
                batch["status"] = new_status
                batch["log"].append(f"{datetime.now().strftime('%H:%M')} {old} -> {new_status}")

                if new_status == "Ready" and not batch.get("experimental", False):
                    product_type = batch.get("product_type", ProductType.TABLET)
                    
                    if product_type == ProductType.TABLET:
                        inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
                        rep = self.repellent_config.get("formula_versions", {}).get(batch.get("formula_version", ""), {})
                        ingredients = rep.get("ingredients", {})
                        multiplier = batch.get("weight", 30) / 20.0

                        for name, info in ingredients.items():
                            need = info["g"] * batch["quantity"] * multiplier
                            if name in inv["items"]:
                                inv["items"][name]["reserved_g"] = max(0, inv["items"][name].get("reserved_g", 0) - need)
                                inv["items"][name]["stock_g"] = max(0, inv["items"][name]["stock_g"] - need)

                        ConfigManager.save("inventory.json", inv)

                ConfigManager.save("batches.json", self.batches)
                self.refresh_batch_list()
                self.on_batch_select()
                break

    def save_qc(self):
        if not self.current_batch_id:
            return

        for batch in self.batches["batches"]:
            if batch["id"] == self.current_batch_id:
                batch["qc"] = {
                    "burn_time": self.qc_burn.get().strip(),
                    "smoke": self.qc_smoke.get(),
                    "aroma": self.qc_aroma.get(),
                    "notes": self.qc_notes.get("1.0", "end-1c").strip()
                }
                ConfigManager.save("batches.json", self.batches)
                messagebox.showinfo("Done", "QC saved!")
                break

    def generate_label(self):
        """Generate label using the new product-aware label system."""
        if not self.current_batch_id:
            messagebox.showwarning("Warning", "Select a batch!")
            return

        batch = next((b for b in self.batches["batches"] if b["id"] == self.current_batch_id), None)
        if not batch:
            return

        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".png", 
                initialfile=f"label_{batch['id']}"
            )
            if filename:
                self.label_generator.generate_label(batch, filename)
                messagebox.showinfo("Done", f"Label saved: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create label: {str(e)}")

    def refresh_label_preview(self):
        """Refresh the label preview canvas."""
        if not self.current_batch_id:
            self.preview_canvas.delete("all")
            self.preview_canvas.create_text(
                192, 288, 
                text="Select a batch to preview label",
                fill="gray", font=("Segoe UI", 12)
            )
            return

        batch = next((b for b in self.batches["batches"] if b["id"] == self.current_batch_id), None)
        if not batch:
            return

        try:
            # Generate label image
            img = self.label_generator.generate_label(batch)
            
            # Convert PIL image to PhotoImage
            from PIL import ImageTk
            self.preview_image = ImageTk.PhotoImage(img)
            
            # Update canvas
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(0, 0, anchor="nw", image=self.preview_image)
        except Exception as e:
            self.preview_canvas.delete("all")
            self.preview_canvas.create_text(
                192, 288, 
                text=f"Preview error: {str(e)}",
                fill="red", font=("Segoe UI", 10)
            )

    def export_label_png(self):
        """Export label as PNG."""
        self.generate_label()

# ═══════════════════════════════════════════════════════════
# REPELLENT MODULE
# ═══════════════════════════════════════════════════════════

class RepellentModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.config = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)

        # Left panel - Formula and ingredients
        left = tk.Frame(self, bg=Theme.PANEL)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.grid_rowconfigure(2, weight=1)
        left.grid_columnconfigure(0, weight=1)

        # Header
        header = tk.Frame(left, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        tk.Label(header, text="REPELLENT LAB", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg=Theme.ACCENT).pack(side="left")
        tk.Button(header, text="Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_tree).pack(side="right", padx=5)

        # Version selector
        ver_frame = tk.Frame(left, bg=Theme.PANEL, padx=10)
        ver_frame.grid(row=1, column=0, sticky="ew")
        tk.Label(ver_frame, text="Version:", bg=Theme.PANEL, fg=Theme.FG).pack(side="left")

        versions = list(self.config.get("formula_versions", {}).keys())
        if not versions:
            versions = ["Thasos v2.0"]
        self.version_var = tk.StringVar(value=versions[-1])

        ver_menu = tk.OptionMenu(ver_frame, self.version_var, *versions, command=self.refresh_tree)
        ver_menu.pack(side="left", padx=5, fill="x", expand=True)

        # Treeview for ingredients
        tree_frame = tk.Frame(left, bg=Theme.PANEL2)
        tree_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(tree_frame, columns=("g", "price", "cat", "note"), show="headings", height=20)
        self.tree.heading("#0", text="Ingredient")
        self.tree.heading("g", text="g/20g")
        self.tree.heading("price", text="lv/kg")
        self.tree.heading("cat", text="Cat.")
        self.tree.heading("note", text="Note")

        self.tree.column("#0", width=200, minwidth=150)
        for col in ("g", "price", "cat"):
            self.tree.column(col, width=70, anchor="center", minwidth=50)
        self.tree.column("note", width=120, minwidth=80)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        # Calculator frame
        calc_frame = tk.Frame(left, bg=Theme.PANEL, padx=10, pady=10)
        calc_frame.grid(row=3, column=0, sticky="ew")

        tk.Label(calc_frame, text="Number of tablets:", bg=Theme.PANEL, fg=Theme.FG).pack(side="left")
        self.batch_calc_var = tk.IntVar(value=10)
        tk.Spinbox(calc_frame, from_=1, to=1000, textvariable=self.batch_calc_var, width=10).pack(anchor="w", pady=5)

        self.calc_result = scrolledtext.ScrolledText(calc_frame, height=20, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9), wrap=tk.WORD)
        self.calc_result.pack(fill="x", pady=5)

        tk.Button(calc_frame, text="Calculate", bg=Theme.ACCENT, fg="black", command=self.calc_batches).pack(anchor="w")

        # Right panel - Info and notes
        right = tk.Frame(self, bg=Theme.PANEL, padx=10, pady=10)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        tk.Label(right, text="Formula Info", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", pady=(0, 10))
        self.info_text = scrolledtext.ScrolledText(right, height=15, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9), wrap=tk.WORD)
        self.info_text.pack(fill="both", expand=True)

        self.refresh_tree()

    def refresh_tree(self, *args):
        self.tree.delete(*self.tree.get_children())
        self.config = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)

        version = self.version_var.get()
        versions = self.config.get("formula_versions", {})
        formula = versions.get(version, {})

        # Handle inherited versions
        if "parent" in formula:
            parent = versions.get(formula["parent"], {})
            ingredients = parent.get("ingredients", {}).copy()
            # Apply changes if any
        else:
            ingredients = formula.get("ingredients", {})

        categories = self.config.get("categories", {})

        for name, info in sorted(ingredients.items()):
            cat = info.get("cat", "unknown")
            cat_info = categories.get(cat, {})
            icon = cat_info.get("icon", "")

            self.tree.insert("", "end", text=f"{icon} {name}", values=(
                f"{info['g']:.2f}",
                f"{info.get('price_kg', 0):.2f}",
                cat_info.get("name", cat),
                info.get("note", "")
            ))

        # Update info text
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", f"Version: {version}\n")
        if "date" in formula:
            self.info_text.insert("end", f"Date: {formula['date']}\n")
        if "changes" in formula:
            self.info_text.insert("end", f"Changes: {formula['changes']}\n")
        if "parent" in formula:
            self.info_text.insert("end", f"Parent: {formula['parent']}\n")

    def calc_batches(self):
        try:
            n = int(self.batch_calc_var.get())
            version = self.version_var.get()
            versions = self.config.get("formula_versions", {})
            formula = versions.get(version, {})

            if "parent" in formula:
                parent = versions.get(formula["parent"], {})
                ingredients = parent.get("ingredients", {}).copy()
            else:
                ingredients = formula.get("ingredients", {})

            base_weight = self.config.get("base_weight", 30.0)
            multiplier = base_weight / 20.0

            result = [f"Recipe for {n} tablets x {base_weight}g\n"]
            result.append(f"Version: {version}\n")
            result.append("-" * 40 + "\n")

            total_g = 0
            total_cost = 0

            for name, info in sorted(ingredients.items()):
                g_per_20 = info["g"]
                total_for_batch = g_per_20 * n * multiplier
                price_kg = info.get("price_kg", 0)
                cost = total_for_batch * (price_kg / 1000)

                total_g += total_for_batch
                total_cost += cost

                result.append(f"{name}: {total_for_batch:.2f}g ({cost:.2f} lv)\n")

            # Add wax cost
            wax_g = self.config.get("wax_per_tablet", 0.35) * n * multiplier
            wax_cost = wax_g * (55.0 / 1000)  # Assuming 55 lv/kg for wax
            total_g += wax_g
            total_cost += wax_cost

            result.append(f"Beeswax: {wax_g:.2f}g ({wax_cost:.2f} lv)\n")
            result.append("-" * 40 + "\n")
            result.append(f"Total: {total_g:.2f}g\n")
            result.append(f"Total cost: {total_cost:.2f} lv\n")
            result.append(f"Per unit: {total_cost/n:.3f} lv\n")

            self.calc_result.delete("1.0", "end")
            self.calc_result.insert("1.0", "".join(result))

        except Exception as e:
            messagebox.showerror("Error", str(e))

# ═══════════════════════════════════════════════════════════
# PERFUME MODULE
# ═══════════════════════════════════════════════════════════

class PerfumeModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = tk.Frame(self, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        tk.Label(header, text="PERFUME LAB", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg=Theme.ACCENT).pack(side="left")

        # Notebook for different functions
        nb = ttk.Notebook(self)
        nb.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        # Calculator tab
        calc_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(calc_frame, text=" Calculator ")

        self._build_calculator(calc_frame)

        # Accords tab
        accord_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(accord_frame, text=" Accords ")

        self._build_accord_manager(accord_frame)

    def _build_calculator(self, parent):
        """Build the perfume calculator interface."""
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)

        # Left - Input
        left = tk.Frame(parent, bg=Theme.PANEL, padx=10, pady=10)
        left.grid(row=0, column=0, sticky="nsew")

        tk.Label(left, text="Formula Input", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", pady=(0, 10))

        tk.Label(left, text="Fragrance Name:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w")
        self.perfume_name_var = tk.StringVar()
        tk.Entry(left, textvariable=self.perfume_name_var, width=30).pack(anchor="w", pady=(0, 10))

        tk.Label(left, text="Total Volume (ml):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w")
        self.volume_var = tk.DoubleVar(value=40.0)
        tk.Spinbox(left, from_=1, to=1000, textvariable=self.volume_var, width=10).pack(anchor="w", pady=(0, 10))

        tk.Label(left, text="Concentration:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w")
        self.concentration_var = tk.StringVar(value="EDP")
        tk.OptionMenu(left, self.concentration_var, "Parfum", "EDP", "EDT", "EDC").pack(anchor="w", pady=(0, 10))

        tk.Label(left, text="Formula (Ingredient:Percent per line):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w")
        self.formula_text = scrolledtext.ScrolledText(left, height=15, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.formula_text.pack(fill="both", expand=True, pady=(0, 10))

        # Load default formula
        self._load_default_perfume_formula()

        ctrl_frame = tk.Frame(left, bg=Theme.PANEL)
        ctrl_frame.pack(fill="x")
        tk.Button(ctrl_frame, text="Calculate", bg=Theme.ACCENT, command=self.calculate_perfume).pack(side="left", padx=5)
        tk.Button(ctrl_frame, text="Clear", bg=Theme.PANEL2, fg=Theme.FG, command=self.clear_perfume).pack(side="left", padx=5)

        # Right - Output
        right = tk.Frame(parent, bg=Theme.PANEL, padx=10, pady=10)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(right, text="Results", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", pady=(0, 10))

        self.perfume_result = scrolledtext.ScrolledText(right, height=20, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.perfume_result.pack(fill="both", expand=True)

    def _load_default_perfume_formula(self):
        """Load a default perfume formula."""
        default = """Iso E Super: 18.0
Ambroxan: 10.0
Hedione: 12.0
Cashmeran: 6.0
Galaxolide: 8.0
Vanilla absolute: 7.0
Tonka Bean absolute: 6.0
Cardamom essential oil: 4.0
Pink Pepper essential oil: 3.0
Sandalwood essential oil: 8.0
Bergamot essential oil (FCF): 5.0
Jasmine absolute: 2.0
Benzoin resinoid: 3.0
Patchouli essential oil: 3.0
Vetiver essential oil: 2.0
Labdanum resinoid: 1.5
Cedarwood essential oil: 1.5"""
        self.formula_text.delete("1.0", "end")
        self.formula_text.insert("1.0", default)

    def _build_accord_manager(self, parent):
        """Build the accord manager interface."""
        parent.grid_rowconfigure(1, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(parent, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_accord_list).pack(side="left", padx=2)
        tk.Button(toolbar, text="Add Accord", bg=Theme.ACCENT, command=self.add_accord_dialog).pack(side="left", padx=2)

        tree_frame = tk.Frame(parent, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.accord_tree = ttk.Treeview(tree_frame, columns=("formula", "category", "notes"), show="headings")
        self.accord_tree.heading("#0", text="Accord Name")
        self.accord_tree.heading("formula", text="Formula")
        self.accord_tree.heading("category", text="Category")
        self.accord_tree.heading("notes", text="Notes")

        self.accord_tree.column("#0", width=150)
        self.accord_tree.column("formula", width=200)
        self.accord_tree.column("category", width=80)
        self.accord_tree.column("notes", width=200)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.accord_tree.yview)
        self.accord_tree.configure(yscrollcommand=vsb.set)
        self.accord_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self.refresh_accord_list()

    def refresh_accord_list(self):
        """Refresh the accord list."""
        self.accord_tree.delete(*self.accord_tree.get_children())
        config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        accords = config.get("accords", {})

        for name, data in sorted(accords.items()):
            self.accord_tree.insert("", "end", text=name, values=(
                data.get("formula", ""),
                data.get("category", ""),
                data.get("notes", "")
            ))

    def add_accord_dialog(self):
        """Dialog to add a new accord."""
        win = tk.Toplevel(self)
        win.title("Add Accord")
        win.geometry("400x300")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        tk.Label(win, text="Name:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        name_var = tk.StringVar()
        tk.Entry(win, textvariable=name_var, width=40).pack(anchor="w", padx=20)

        tk.Label(win, text="Formula (Ingredient:Percent,...):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        formula_var = tk.StringVar()
        tk.Entry(win, textvariable=formula_var, width=40).pack(anchor="w", padx=20)

        tk.Label(win, text="Category:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        cat_var = tk.StringVar(value="heart")
        tk.OptionMenu(win, cat_var, "top", "heart", "base").pack(anchor="w", padx=20)

        tk.Label(win, text="Notes:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        notes_var = tk.StringVar()
        tk.Entry(win, textvariable=notes_var, width=40).pack(anchor="w", padx=20)

        def save():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Error", "Name is required")
                return

            config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
            if "accords" not in config:
                config["accords"] = {}

            config["accords"][name] = {
                "name": name,
                "formula": formula_var.get().strip(),
                "category": cat_var.get(),
                "notes": notes_var.get().strip()
            }

            ConfigManager.save("perfume_accords.json", config)
            self.refresh_accord_list()
            win.destroy()

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=20)

    def calculate_perfume(self):
        """Calculate perfume formula."""
        try:
            total_ml = self.volume_var.get()
            name = self.perfume_name_var.get().strip() or "Unnamed Fragrance"
            concentration = self.concentration_var.get()

            # Parse formula
            formula_text = self.formula_text.get("1.0", "end-1c")
            ingredients = []
            total_percent = 0

            for line in formula_text.strip().split("\n"):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                if ":" in line:
                    parts = line.split(":")
                    ing_name = parts[0].strip()
                    percent = float(parts[1].strip())
                    ingredients.append((ing_name, percent))
                    total_percent += percent

            # Calculate results
            result = []
            result.append(f"FRAGRANCE: {name}\n")
            result.append(f"Volume: {total_ml} ml\n")
            result.append(f"Concentration: {concentration}\n")
            result.append(f"Total Formula: {total_percent:.1f}%\n")
            result.append("-" * 40 + "\n")

            for ing_name, percent in ingredients:
                ml = (percent / 100.0) * total_ml
                result.append(f"{ing_name}: {ml:.2f} ml ({percent}%)\n")

            result.append("-" * 40 + "\n")
            
            # Calculate alcohol needed
            concentration_map = {
                "Parfum": 0.25,
                "EDP": 0.15,
                "EDT": 0.10,
                "EDC": 0.05
            }
            conc_percent = concentration_map.get(concentration, 0.15)
            fragrance_total = total_ml * conc_percent
            alcohol_total = total_ml - fragrance_total
            
            result.append(f"Fragrance concentrate: {fragrance_total:.2f} ml\n")
            result.append(f"Alcohol/carrier: {alcohol_total:.2f} ml\n")

            self.perfume_result.delete("1.0", "end")
            self.perfume_result.insert("1.0", "".join(result))

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_perfume(self):
        """Clear perfume calculator."""
        self.perfume_name_var.set("")
        self.volume_var.set(40.0)
        self._load_default_perfume_formula()
        self.perfume_result.delete("1.0", "end")


# ═══════════════════════════════════════════════════════════
# ARCHITECT MODULE (Advanced Formula Builder)
# ═══════════════════════════════════════════════════════════

class ArchitectModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header = tk.Frame(self, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        tk.Label(header, text="FORMULA ARCHITECT", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg=Theme.ACCENT).pack(side="left")

        # Main content
        content = tk.Frame(self, bg=Theme.PANEL)
        content.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        # Left - Formula builder
        left = tk.Frame(content, bg=Theme.PANEL, padx=10, pady=10)
        left.grid(row=0, column=0, sticky="nsew")

        tk.Label(left, text="Base Formula", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", pady=(0, 10))

        self.arch_base_text = scrolledtext.ScrolledText(left, height=10, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.arch_base_text.pack(fill="x", pady=(0, 10))

        tk.Label(left, text="Modifiers (one per line)", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", pady=(0, 10))

        self.arch_mod_text = scrolledtext.ScrolledText(left, height=8, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.arch_mod_text.pack(fill="x", pady=(0, 10))

        ctrl_frame = tk.Frame(left, bg=Theme.PANEL)
        ctrl_frame.pack(fill="x")
        tk.Button(ctrl_frame, text="Generate Protocol", bg=Theme.ACCENT, command=self.generate_protocol).pack(side="left", padx=5)
        tk.Button(ctrl_frame, text="Clear", bg=Theme.PANEL2, fg=Theme.FG, command=self.clear_architect).pack(side="left", padx=5)

        # Right - Output and accords
        right = tk.Frame(content, bg=Theme.PANEL, padx=10, pady=10)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(right, text="Available Accords", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", pady=(0, 10))

        self.arch_accord_list = tk.Listbox(right, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9), height=10)
        self.arch_accord_list.pack(fill="x", pady=(0, 10))

        tk.Label(right, text="Generated Protocol", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", pady=(0, 10))

        self.arch_result = scrolledtext.ScrolledText(right, height=15, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.arch_result.pack(fill="both", expand=True)

        self.refresh_accords()

    def refresh_accords(self):
        """Refresh the accord list."""
        self.arch_accord_list.delete(0, tk.END)
        config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        accords = config.get("accords", {})
        for name in sorted(accords.keys()):
            self.arch_accord_list.insert(tk.END, name)

    def generate_protocol(self):
        """Generate a formula protocol."""
        try:
            base = self.arch_base_text.get("1.0", "end-1c").strip()
            modifiers = self.arch_mod_text.get("1.0", "end-1c").strip()

            result = []
            result.append("FORMULA PROTOCOL\n")
            result.append("=" * 40 + "\n\n")

            if base:
                result.append("BASE FORMULA:\n")
                result.append(base + "\n\n")

            if modifiers:
                result.append("MODIFIERS:\n")
                for i, mod in enumerate(modifiers.split("\n"), 1):
                    if mod.strip():
                        result.append(f"{i}. {mod.strip()}\n")
                result.append("\n")

            result.append("INSTRUCTIONS:\n")
            result.append("1. Weigh all base ingredients\n")
            result.append("2. Add modifiers in order\n")
            result.append("3. Mix thoroughly\n")
            result.append("4. Allow to mature 24-48 hours\n")
            result.append("5. Evaluate and adjust\n")

            self.arch_result.delete("1.0", "end")
            self.arch_result.insert("1.0", "".join(result))

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_architect(self):
        """Clear architect fields."""
        self.arch_base_text.delete("1.0", "end")
        self.arch_mod_text.delete("1.0", "end")
        self.arch_result.delete("1.0", "end")

# ═══════════════════════════════════════════════════════════
# ADMIN MODULE
# ═══════════════════════════════════════════════════════════

class AdminModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = tk.Frame(self, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        tk.Label(header, text="ADMIN PANEL", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg=Theme.ACCENT).pack(side="left")

        # Notebook for admin functions
        nb = ttk.Notebook(self)
        nb.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        # Materials tab
        self.materials_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.materials_frame, text=" Materials ")
        self.create_materials_tab()

        # Categories tab
        self.categories_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.categories_frame, text=" Categories ")
        self.create_categories_tab()

        # Repellent Formulas tab
        self.rep_formulas_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.rep_formulas_frame, text=" Repellent Formulas ")
        self.create_rep_formulas_tab()

        # Perfume Accords tab
        self.accords_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.accords_frame, text=" Perfume Accords ")
        self.create_perfume_accords_tab()

        # Dosage Rules tab
        self.dosage_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.dosage_frame, text=" Dosage Rules ")
        self.create_dosage_tab()

        # Production Defaults tab
        self.prod_defaults_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.prod_defaults_frame, text=" Production Defaults ")
        self.create_production_defaults_tab()

        # QC Rules tab
        self.qc_rules_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.qc_rules_frame, text=" QC Rules ")
        self.create_qc_rules_tab()

        # Suppliers tab
        self.suppliers_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.suppliers_frame, text=" Suppliers ")
        self.create_suppliers_tab()

        # System Settings tab
        self.sys_settings_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.sys_settings_frame, text=" System Settings ")
        self.create_system_settings_tab()

        # Import/Export tab
        self.import_export_frame = tk.Frame(nb, bg=Theme.PANEL)
        nb.add(self.import_export_frame, text=" Import/Export ")
        self.create_import_export_tab()

    def create_materials_tab(self):
        """Create materials management tab."""
        frame = self.materials_frame
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_materials).pack(side="left", padx=2)
        tk.Button(toolbar, text="Add", bg=Theme.ACCENT, command=self.add_material_dialog).pack(side="left", padx=2)

        tree_frame = tk.Frame(frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.admin_mat_tree = ttk.Treeview(tree_frame, columns=("stock", "supplier", "price"), show="headings")
        self.admin_mat_tree.heading("#0", text="Material")
        self.admin_mat_tree.heading("stock", text="Stock")
        self.admin_mat_tree.heading("supplier", text="Supplier")
        self.admin_mat_tree.heading("price", text="Price/kg")
        self.admin_mat_tree.pack(fill="both", expand=True)

        self.refresh_materials()

    def refresh_materials(self):
        """Refresh materials list."""
        self.admin_mat_tree.delete(*self.admin_mat_tree.get_children())
        inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        for name, data in sorted(inv.get("items", {}).items()):
            self.admin_mat_tree.insert("", "end", text=name, values=(
                f"{data.get('stock_g', 0):.0f}g",
                data.get('supplier', '-'),
                f"{data.get('price_kg', 0):.2f}"
            ))

    def add_material_dialog(self):
        """Dialog to add material."""
        messagebox.showinfo("Info", "Use Inventory module to add materials")

    def create_categories_tab(self):
        """Create categories management tab."""
        frame = self.categories_frame
        tk.Label(frame, text="Category Management", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(pady=10)
        tk.Label(frame, text="Manage ingredient categories and hazard levels", bg=Theme.PANEL, fg=Theme.MUTED).pack()

    def create_rep_formulas_tab(self):
        """Create repellent formulas management tab."""
        frame = self.rep_formulas_frame
        tk.Label(frame, text="Repellent Formula Management", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(pady=10)
        tk.Label(frame, text="Manage tablet formulas and versions", bg=Theme.PANEL, fg=Theme.MUTED).pack()

    def create_perfume_accords_tab(self):
        """Create perfume accords management tab."""
        frame = self.accords_frame
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_perfume_accords).pack(side="left", padx=2)

        tree_frame = tk.Frame(frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.admin_accord_tree = ttk.Treeview(tree_frame, columns=("formula", "category"), show="headings")
        self.admin_accord_tree.heading("#0", text="Accord")
        self.admin_accord_tree.heading("formula", text="Formula")
        self.admin_accord_tree.heading("category", text="Category")
        self.admin_accord_tree.pack(fill="both", expand=True)

        self.refresh_perfume_accords()

    def refresh_perfume_accords(self):
        """Refresh perfume accords."""
        self.admin_accord_tree.delete(*self.admin_accord_tree.get_children())
        config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        for name, data in sorted(config.get("accords", {}).items()):
            self.admin_accord_tree.insert("", "end", text=name, values=(
                data.get("formula", ""),
                data.get("category", "")
            ))

    def create_dosage_tab(self):
        """Create dosage rules tab."""
        frame = self.dosage_frame
        tk.Label(frame, text="Dosage Rules", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(pady=10)

    def create_production_defaults_tab(self):
        """Create production defaults tab."""
        frame = self.prod_defaults_frame
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="Save", bg=Theme.ACCENT, command=self.save_production_defaults).pack(side="left", padx=2)
        tk.Button(toolbar, text="Reload", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_production_defaults).pack(side="left", padx=2)
        tk.Button(toolbar, text="Reset to Defaults", bg=Theme.WARN, command=self.reset_production_defaults).pack(side="left", padx=2)

        form_frame = tk.Frame(frame, bg=Theme.PANEL2, padx=20, pady=20)
        form_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.prod_entries = {}
        fields = [
            ("Batch Prefix:", "batch_prefix", "TAB"),
            ("Experimental Prefix:", "experimental_prefix", "TEST"),
            ("Default Batch Size:", "default_batch_size", 24),
            ("Experimental Batch Size:", "experimental_batch_size", 6),
            ("Default Tablet Weight (g):", "default_tablet_weight", 30.0),
            ("Experimental Tablet Weight (g):", "experimental_tablet_weight", 25.0),
            ("Default Operator:", "default_operator", "Alex"),
            ("Default Product Type:", "default_product_type", "tablet"),
        ]

        for i, (label, key, default) in enumerate(fields):
            tk.Label(form_frame, text=label, bg=Theme.PANEL2, fg=Theme.FG).grid(row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar()
            entry = tk.Entry(form_frame, textvariable=var, width=30)
            entry.grid(row=i, column=1, sticky="w", padx=10, pady=5)
            self.prod_entries[key] = var

        self.refresh_production_defaults()

    def refresh_production_defaults(self):
        """Refresh production defaults."""
        config = ConfigManager.load("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)
        for key, var in self.prod_entries.items():
            var.set(str(config.get(key, "")))

    def save_production_defaults(self):
        """Save production defaults."""
        try:
            config = {
                "version": "1.0",
                "batch_prefix": self.prod_entries["batch_prefix"].get(),
                "experimental_prefix": self.prod_entries["experimental_prefix"].get(),
                "default_batch_size": int(self.prod_entries["default_batch_size"].get()),
                "experimental_batch_size": int(self.prod_entries["experimental_batch_size"].get()),
                "default_tablet_weight": float(self.prod_entries["default_tablet_weight"].get()),
                "experimental_tablet_weight": float(self.prod_entries["experimental_tablet_weight"].get()),
                "default_operator": self.prod_entries["default_operator"].get(),
                "default_product_type": self.prod_entries["default_product_type"].get(),
            }
            ConfigManager.save("production_defaults.json", config)
            messagebox.showinfo("Done", "Production defaults saved!")
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid value: {e}")

    def reset_production_defaults(self):
        """Reset production defaults."""
        if messagebox.askyesno("Confirm", "Reset to defaults?"):
            ConfigManager.save("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)
            self.refresh_production_defaults()

    def create_qc_rules_tab(self):
        """Create QC rules tab."""
        frame = self.qc_rules_frame
        tk.Label(frame, text="Quality Control Rules", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(pady=10)

    def create_suppliers_tab(self):
        """Create suppliers management tab."""
        frame = self.suppliers_frame
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_suppliers).pack(side="left", padx=2)

        tree_frame = tk.Frame(frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.suppliers_tree = ttk.Treeview(tree_frame, columns=("contact", "phone", "rating"), show="headings")
        self.suppliers_tree.heading("#0", text="Supplier")
        self.suppliers_tree.heading("contact", text="Contact")
        self.suppliers_tree.heading("phone", text="Phone")
        self.suppliers_tree.heading("rating", text="Rating")
        self.suppliers_tree.pack(fill="both", expand=True)

        self.refresh_suppliers()

    def refresh_suppliers(self):
        """Refresh suppliers list."""
        self.suppliers_tree.delete(*self.suppliers_tree.get_children())
        config = ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
        for sup in config.get("suppliers", []):
            self.suppliers_tree.insert("", "end", text=sup.get("name", ""), values=(
                sup.get("contact", ""),
                sup.get("phone", ""),
                sup.get("rating", "")
            ))

    def create_system_settings_tab(self):
        """Create system settings tab."""
        frame = self.sys_settings_frame
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="Save", bg=Theme.ACCENT, command=self.save_system_settings).pack(side="left", padx=2)
        tk.Button(toolbar, text="Reload", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_system_settings).pack(side="left", padx=2)

        form_frame = tk.Frame(frame, bg=Theme.PANEL2, padx=20, pady=20)
        form_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.sys_entries = {}
        fields = [
            ("Backup Folder:", "backup_folder", os.path.expanduser("~/labos_backups")),
            ("Auto Backup:", "auto_backup", "True"),
            ("UI Scale:", "ui_scale", "1.0"),
            ("Font Size:", "font_size", "10"),
            ("Export Format:", "export_format", "json"),
        ]

        for i, (label, key, default) in enumerate(fields):
            tk.Label(form_frame, text=label, bg=Theme.PANEL2, fg=Theme.FG).grid(row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar()
            entry = tk.Entry(form_frame, textvariable=var, width=40)
            entry.grid(row=i, column=1, sticky="w", padx=10, pady=5)
            self.sys_entries[key] = var

        self.refresh_system_settings()

    def refresh_system_settings(self):
        """Refresh system settings."""
        config = ConfigManager.load("system_settings.json", DEFAULT_SYSTEM_SETTINGS)
        for key, var in self.sys_entries.items():
            var.set(str(config.get(key, "")))

    def save_system_settings(self):
        """Save system settings."""
        try:
            config = {
                "backup_folder": self.sys_entries["backup_folder"].get(),
                "auto_backup": self.sys_entries["auto_backup"].get().lower() == "true",
                "ui_scale": float(self.sys_entries["ui_scale"].get()),
                "font_size": int(self.sys_entries["font_size"].get()),
                "export_format": self.sys_entries["export_format"].get(),
            }
            ConfigManager.save("system_settings.json", config)
            messagebox.showinfo("Done", "System settings saved!")
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid value: {e}")

    def create_import_export_tab(self):
        """Create import/export tab."""
        frame = self.import_export_frame

        export_frame = tk.LabelFrame(frame, text=" Export ", bg=Theme.PANEL, fg=Theme.FG, padx=10, pady=10)
        export_frame.pack(fill="x", padx=10, pady=10)
        tk.Button(export_frame, text="Export All (ZIP)", bg=Theme.ACCENT, command=self.export_all_configs).pack(side="left", padx=5)

        import_frame = tk.LabelFrame(frame, text=" Import ", bg=Theme.PANEL, fg=Theme.FG, padx=10, pady=10)
        import_frame.pack(fill="x", padx=10, pady=10)
        tk.Button(import_frame, text="Import All (ZIP)", bg=Theme.WARN, command=self.import_all_configs).pack(side="left", padx=5)

    def export_all_configs(self):
        """Export all configurations as ZIP."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.expanduser(f"~/labos_backup_{timestamp}.zip")
            config_dir = ConfigManager.CONFIG_DIR

            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(config_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, config_dir)
                        zipf.write(file_path, arcname)

            messagebox.showinfo("Backup", f"Exported to:\n{backup_path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def import_all_configs(self):
        """Import all configurations from ZIP."""
        messagebox.showinfo("Info", "Import functionality - select ZIP file to import")

# ═══════════════════════════════════════════════════════════
# MAIN APPLICATION
# ═══════════════════════════════════════════════════════════

class LabOS(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Laboratory OS v10.4 – Product-Aware Label Edition")
        self.geometry("1400x900")
        self.minsize(1200, 800)

        Theme.setup(self)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Menu bar
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="System", menu=file_menu)
        file_menu.add_command(label="Config folder", command=self.open_config_dir)
        file_menu.add_command(label="Backup configs", command=self.backup_configs)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)

        # Main notebook
        nb = ttk.Notebook(self)
        nb.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Add modules
        nb.add(RepellentModule(nb), text=" Repellent ")
        nb.add(PerfumeModule(nb), text=" Perfume ")
        nb.add(ProductionModule(nb), text=" Production ")
        nb.add(InventoryModule(nb), text=" Inventory ")
        nb.add(ArchitectModule(nb), text=" Architect ")
        nb.add(AdminModule(nb), text=" Admin ")

        # Status bar
        status = tk.Frame(self, bg=Theme.PANEL, height=25)
        status.grid(row=1, column=0, sticky="ew")
        tk.Label(status, text=f"v10.4 Product-Aware Labels | Config: ~/.labos_configs/ | Desktop Optimized", 
                bg=Theme.PANEL, fg=Theme.MUTED, anchor="w").pack(side="left", padx=10)

        self.init_configs()

    def init_configs(self):
        """Initialize all config files with defaults if they don't exist."""
        ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        ConfigManager.load("perfume.json", {})
        ConfigManager.load("architect.json", {})
        ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
        ConfigManager.load("batches.json", DEFAULT_BATCHES)
        ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        ConfigManager.load("dosage_rules.json", DEFAULT_DOSAGE_RULES)
        ConfigManager.load("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)
        ConfigManager.load("qc_rules.json", DEFAULT_QC_RULES)
        ConfigManager.load("system_settings.json", DEFAULT_SYSTEM_SETTINGS)

    def open_config_dir(self):
        """Open configuration directory."""
        import subprocess
        path = ConfigManager.CONFIG_DIR
        if sys.platform == 'linux':
            subprocess.run(['xdg-open', path])
        elif sys.platform == 'darwin':
            subprocess.run(['open', path])
        elif sys.platform == 'win32':
            os.startfile(path)

    def backup_configs(self):
        """Create backup of all configurations."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.expanduser(f"~/labos_backup_{timestamp}.zip")
            config_dir = ConfigManager.CONFIG_DIR

            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(config_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, config_dir)
                        zipf.write(file_path, arcname)

            messagebox.showinfo("Backup", f"Configuration saved to:\n{backup_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Backup failed: {str(e)}")

def main():
    safe_startup()

if __name__ == "__main__":
    main()
