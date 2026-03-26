# -*- coding: utf-8 -*-
"""
Branding Module
===============

RitualForge Labs brand identity and visual assets.

This module provides centralized access to branding elements:
- Company name and legal information
- Logo paths (full and compact)
- Color scheme
- Typography
- Application identity
"""

import os
from typing import Optional, Dict, Any


class Branding:
    """
    RitualForge Labs brand identity.
    
    Provides canonical brand information and asset paths.
    """
    
    # Company Identity
    COMPANY_NAME = "RitualForge Labs"
    COMPANY_LEGAL_NAME = "RitualForge Labs OOD"
    COMPANY_TAGLINE = "Crafting natural products with precision and care"
    
    # Application Identity
    APP_NAME = "Laboratory OS"
    APP_VERSION = "11.0.0"
    APP_DESCRIPTION = "Professional laboratory and production workflow management"
    APP_SHORT_NAME = "LabOS"
    
    # Contact
    WEBSITE = "https://ritualforge.com"
    EMAIL = "contact@ritualforge.com"
    
    # Copyright
    COPYRIGHT = "© 2026 RitualForge Labs. All rights reserved."
    
    # Brand Colors (Dark, premium, forged, industrial-clean)
    COLORS = {
        # Primary
        'primary': '#58a6ff',           # RitualForge blue
        'primary_dark': '#1f6feb',
        'primary_light': '#79b8ff',
        
        # Secondary
        'secondary': '#f0883e',         # Warm accent
        'success': '#3fb950',
        'warning': '#d29922',
        'error': '#f85149',
        'info': '#58a6ff',
        
        # Neutrals (Dark theme)
        'bg': '#0d1117',
        'bg_secondary': '#161b22',
        'bg_tertiary': '#21262d',
        'border': '#30363d',
        'text': '#c9d1d9',
        'text_secondary': '#8b949e',
        'text_muted': '#6e7681',
    }
    
    @classmethod
    def get_logo_path(cls, variant: str = 'full') -> Optional[str]:
        """
        Get path to logo file.
        
        Args:
            variant: 'full' for full logo, 'compact' for symbol only
        
        Returns:
            Path to logo file, or None if not available
        """
        try:
            from resources import get_resource_path, resource_exists
            
            filename = f"logo_{variant}.png"
            if resource_exists('branding', filename):
                return get_resource_path('branding', filename)
            
            # Fallback to SVG
            filename = f"logo_{variant}.svg"
            if resource_exists('branding', filename):
                return get_resource_path('branding', filename)
            
            return None
        except ImportError:
            return None
    
    @classmethod
    def get_app_title(cls) -> str:
        """Get the full application title."""
        return f"{cls.APP_NAME} v{cls.APP_VERSION}"
    
    @classmethod
    def get_window_title(cls, module: Optional[str] = None) -> str:
        """Get window title, optionally with module name."""
        if module:
            return f"{cls.APP_NAME} - {module}"
        return cls.APP_NAME
    
    @classmethod
    def get_about_text(cls) -> str:
        """Get formatted about dialog text."""
        return f"""{cls.APP_NAME}
Version {cls.APP_VERSION}

{cls.APP_DESCRIPTION}

{cls.COMPANY_TAGLINE}

{cls.COPYRIGHT}

Website: {cls.WEBSITE}
Email: {cls.EMAIL}
"""
    
    @classmethod
    def get_color(cls, name: str, fallback: str = '#000000') -> str:
        """Get a brand color by name."""
        return cls.COLORS.get(name, fallback)
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert branding to dictionary."""
        return {
            'company_name': cls.COMPANY_NAME,
            'company_legal_name': cls.COMPANY_LEGAL_NAME,
            'company_tagline': cls.COMPANY_TAGLINE,
            'app_name': cls.APP_NAME,
            'app_version': cls.APP_VERSION,
            'app_description': cls.APP_DESCRIPTION,
            'app_short_name': cls.APP_SHORT_NAME,
            'website': cls.WEBSITE,
            'email': cls.EMAIL,
            'copyright': cls.COPYRIGHT,
            'colors': cls.COLORS,
        }


# Convenience exports
COMPANY_NAME = Branding.COMPANY_NAME
APP_NAME = Branding.APP_NAME
APP_VERSION = Branding.APP_VERSION
APP_DESCRIPTION = Branding.APP_DESCRIPTION
