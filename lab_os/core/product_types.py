# -*- coding: utf-8 -*-
"""
Product Type Definitions
========================

Unified product type system for Laboratory OS.

This module provides the canonical product type enumeration that works
seamlessly with the rich ProductDefinition system.

Usage:
    from lab_os.core import ProductType
    
    # Get product type
    product = ProductType.TABLET
    
    # Get rich definition
    definition = product.get_definition()
    
    # Check compatibility
    if product.is_implemented():
        # Use the product
"""

from enum import Enum
from typing import List, Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .product_definitions import ProductDefinition


class ProductType(str, Enum):
    """
    Canonical product type enumeration.
    
    Each product type maps to a rich ProductDefinition that contains
    all metadata about the product family.
    
    Product Families:
        TABLET - Outdoor repellent tablets (Thasos formula family)
        LIQUID_PERFUME - Liquid perfumes (EDP/EDT)
        SOLID_PERFUME - Solid perfume sticks (wax-based)
        CANDLE - Scented container candles
        CAR_FRESHENER - Liquid car fresheners
        HOME_FRESHENER - Solid home fresheners (non-burn)
        RODENT_WAX - Functional rodent deterrent wax cubes
    """
    
    # Implemented product families
    TABLET = "tablet"
    LIQUID_PERFUME = "liquid_perfume"
    CANDLE = "candle"
    
    # Staged product families (definitions ready, GUI pending)
    SOLID_PERFUME = "solid_perfume"
    CAR_FRESHENER = "car_freshener"
    HOME_FRESHENER = "home_freshener"
    RODENT_WAX = "rodent_wax"
    
    # Legacy/deprecated (kept for compatibility)
    PERFUME = "perfume"  # Alias for LIQUID_PERFUME
    COSMETIC = "cosmetic"
    CUSTOM = "custom"
    
    def __str__(self) -> str:
        """String representation."""
        return self.value
    
    def get_definition(self) -> Optional['ProductDefinition']:
        """Get the rich product definition for this type."""
        from .product_definitions import get_product_definition
        return get_product_definition(self.value)
    
    @property
    def display_name(self) -> str:
        """Get localized display name."""
        definition = self.get_definition()
        if definition:
            return definition.canonical_name
        
        # Fallback for legacy types
        names = {
            self.TABLET: "Таблети",
            self.LIQUID_PERFUME: "Течен парфюм",
            self.SOLID_PERFUME: "Твърд парфюм",
            self.CANDLE: "Свещи",
            self.CAR_FRESHENER: "Ароматизатор за кола",
            self.HOME_FRESHENER: "Ароматизатор за дома",
            self.RODENT_WAX: "Восък против гризачи",
            self.PERFUME: "Парфюм",
            self.COSMETIC: "Козметика",
            self.CUSTOM: "Други",
        }
        return names.get(self, self.value.replace('_', ' ').title())
    
    @property
    def english_name(self) -> str:
        """Get English display name."""
        definition = self.get_definition()
        if definition:
            return definition.canonical_name
        return self.value.replace('_', ' ').title()
    
    @property
    def short_name(self) -> str:
        """Get short display name."""
        definition = self.get_definition()
        if definition:
            return definition.short_name
        return self.english_name
    
    @property
    def icon(self) -> str:
        """Get emoji icon."""
        definition = self.get_definition()
        if definition:
            return definition.icon
        
        icons = {
            self.TABLET: "🦟",
            self.LIQUID_PERFUME: "🌸",
            self.SOLID_PERFUME: "🧴",
            self.CANDLE: "🕯️",
            self.CAR_FRESHENER: "🚗",
            self.HOME_FRESHENER: "🏠",
            self.RODENT_WAX: "🐭",
            self.PERFUME: "🌸",
            self.COSMETIC: "💄",
            self.CUSTOM: "📦",
        }
        return icons.get(self, "📋")
    
    @property
    def batch_prefix(self) -> str:
        """Get batch ID prefix."""
        definition = self.get_definition()
        if definition:
            return definition.batch_prefix
        return "BAT"
    
    def is_implemented(self) -> bool:
        """Check if this product type has a fully implemented GUI module."""
        return self in IMPLEMENTED_PRODUCTS
    
    def is_staged(self) -> bool:
        """Check if this product type is staged (definition ready, GUI pending)."""
        return self in STAGED_PRODUCTS
    
    @classmethod
    def get_all_types(cls) -> List['ProductType']:
        """Get all product types."""
        return list(cls)
    
    @classmethod
    def get_implemented_types(cls) -> List['ProductType']:
        """Get only implemented product types."""
        return [p for p in cls if p.is_implemented()]
    
    @classmethod
    def get_staged_types(cls) -> List['ProductType']:
        """Get only staged product types."""
        return [p for p in cls if p.is_staged()]
    
    @classmethod
    def from_string(cls, value: str) -> Optional['ProductType']:
        """Get product type from string value."""
        try:
            return cls(value.lower())
        except ValueError:
            # Try legacy aliases
            aliases = {
                'perfume': cls.LIQUID_PERFUME,
                'tablets': cls.TABLET,
                'candles': cls.CANDLE,
            }
            return aliases.get(value.lower())


# Product implementation status
IMPLEMENTED_PRODUCTS = {
    ProductType.TABLET,
    ProductType.LIQUID_PERFUME,
    ProductType.CANDLE,
    ProductType.PERFUME,  # Legacy alias
}

STAGED_PRODUCTS = {
    ProductType.SOLID_PERFUME,
    ProductType.CAR_FRESHENER,
    ProductType.HOME_FRESHENER,
    ProductType.RODENT_WAX,
}


# Legacy compatibility functions
def get_display_name(product_type: str) -> str:
    """Get display name for product type string (legacy compatibility)."""
    pt = ProductType.from_string(product_type)
    return pt.display_name if pt else product_type.capitalize()


def get_english_name(product_type: str) -> str:
    """Get English name for product type string (legacy compatibility)."""
    pt = ProductType.from_string(product_type)
    return pt.english_name if pt else product_type.capitalize()


def get_icon(product_type: str) -> str:
    """Get icon for product type string (legacy compatibility)."""
    pt = ProductType.from_string(product_type)
    return pt.icon if pt else "📋"


def get_batch_prefix(product_type: str) -> str:
    """Get batch prefix for product type string (legacy compatibility)."""
    pt = ProductType.from_string(product_type)
    return pt.batch_prefix if pt else "BAT"
