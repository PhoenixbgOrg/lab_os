# -*- coding: utf-8 -*-
"""
Resources Package
=================

Branding, icons, fonts, and other static assets.
"""

import os

# Resource paths
RESOURCES_DIR = os.path.dirname(os.path.abspath(__file__))
BRANDING_DIR = os.path.join(RESOURCES_DIR, "branding")
ICONS_DIR = os.path.join(RESOURCES_DIR, "icons")
FONTS_DIR = os.path.join(RESOURCES_DIR, "fonts")


def get_resource_path(resource_type: str, filename: str) -> str:
    """
    Get the full path to a resource file.
    
    Args:
        resource_type: 'branding', 'icons', or 'fonts'
        filename: Name of the resource file
    
    Returns:
        Full path to the resource
    """
    dirs = {
        'branding': BRANDING_DIR,
        'icons': ICONS_DIR,
        'fonts': FONTS_DIR,
    }
    
    if resource_type not in dirs:
        raise ValueError(f"Unknown resource type: {resource_type}")
    
    return os.path.join(dirs[resource_type], filename)


def resource_exists(resource_type: str, filename: str) -> bool:
    """Check if a resource file exists."""
    return os.path.exists(get_resource_path(resource_type, filename))
