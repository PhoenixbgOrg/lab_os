# -*- coding: utf-8 -*-
"""
Font management service with cross-platform support and fallback chain.
"""

import sys
import os
from dataclasses import dataclass
from typing import Dict, Any, Optional, List, Tuple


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
    - Cross-platform support (Linux, macOS, Windows)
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
    FALLBACK_CHAIN: List[Tuple[str, str]] = [
        ('DejaVu Sans', 'DejaVuSans'),
        ('Liberation Sans', 'LiberationSans'),
        ('FreeSans', 'FreeSans'),
        ('Noto Sans', 'NotoSans'),
        ('Arial', 'arial'),
        ('Helvetica', 'Helvetica'),
    ]
    
    _instance: Optional['FontManager'] = None
    _fonts: Dict[str, Any] = {}
    _font_paths: Dict[str, str] = {}
    _pil_available: bool = False
    
    def __new__(cls) -> 'FontManager':
        """Singleton pattern for font manager."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._discover_fonts()
        return cls._instance
    
    def _ensure_pil(self) -> bool:
        """Ensure PIL is available."""
        if not self._pil_available:
            try:
                from PIL import ImageFont
                self._pil_available = True
            except ImportError:
                raise ImportError("PIL (Pillow) is required. Run: pip install Pillow")
        return self._pil_available
    
    def _discover_fonts(self) -> None:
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
                except (OSError, PermissionError):
                    continue
    
    def get_font(self, spec: FontSpec) -> Any:
        """
        Get a font with the specified characteristics.
        
        Args:
            spec: FontSpec with family, size, bold, italic
            
        Returns:
            PIL ImageFont object
        """
        self._ensure_pil()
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
    
    def _try_load_font(self, spec: FontSpec, file_prefix: Optional[str] = None) -> Optional[Any]:
        """Try to load a specific font."""
        from PIL import ImageFont
        
        family_lower = spec.family.lower()
        
        # Build possible filenames
        candidates = []
        if file_prefix:
            candidates.append(file_prefix)
        candidates.extend([
            spec.family,
            family_lower,
            spec.family.replace(' ', ''),
            family_lower.replace(' ', '')
        ])
        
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
                except (OSError, IOError):
                    continue
        
        return None
    
    def get_font_for_context(self, context: str = "body") -> FontSpec:
        """
        Get recommended font specification for UI context.
        
        Args:
            context: "title", "subtitle", "body", "small", "warning"
            
        Returns:
            FontSpec with appropriate settings
        """
        specs = {
            "title": FontSpec(size=20, bold=True),
            "subtitle": FontSpec(size=16, bold=True),
            "body": FontSpec(size=14, bold=False),
            "small": FontSpec(size=11, bold=False),
            "warning": FontSpec(size=12, bold=True),
        }
        return specs.get(context, FontSpec(size=12))
    
    def get_available_fonts(self) -> List[str]:
        """Get list of available font families."""
        return sorted(set(self._font_paths.keys()))
    
    def clear_cache(self) -> None:
        """Clear the font cache."""
        self._fonts.clear()
