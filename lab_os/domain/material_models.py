# -*- coding: utf-8 -*-
"""
Material/Warehouse Models
=========================
Centralized material management with product-aware validation.

Features:
- Structured material metadata (grade, purity, supplier, etc.)
- Product applicability rules
- Lot tracking
- Safety/handling notes
- Natural/bio metadata
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Any
from datetime import datetime
from enum import Enum


class MaterialCategory(Enum):
    """Material categories."""
    CHARCOAL = "charcoal"
    HERBS = "herbs"
    RESINS = "resins"
    BINDERS = "binders"
    WAXES = "waxes"
    OILS = "oils"
    FRAGRANCES = "fragrances"
    SOLVENTS = "solvents"
    ADDITIVES = "additives"
    CONTAINERS = "containers"
    PACKAGING = "packaging"
    OTHER = "other"


class MaterialGrade(Enum):
    """Quality/usage grades for materials."""
    COSMETIC = "cosmetic"           # Cosmetic grade
    PERFUMERY = "perfumery"         # Perfumery grade
    CANDLE = "candle"               # Candle-safe grade
    FOOD = "food"                   # Food grade
    TECHNICAL = "technical"         # Technical/industrial grade
    PHARMA = "pharma"               # Pharmaceutical grade
    NATURAL = "natural"             # Natural/organic grade
    SYNTHETIC = "synthetic"         # Synthetic grade


class ProductFamily(Enum):
    """Product families that materials can be used in."""
    TABLET = "tablet"                       # Outdoor repellent tablets
    LIQUID_PERFUME = "liquid_perfume"       # Liquid perfumes
    SOLID_PERFUME = "solid_perfume"         # Solid perfume sticks
    CANDLE = "candle"                       # Candles
    CAR_FRESHENER = "car_freshener"         # Liquid car fresheners
    HOME_FRESHENER = "home_freshener"       # Solid home fresheners
    RODENT_WAX = "rodent_wax"               # Functional rodent wax cubes
    COSMETIC = "cosmetic"                   # General cosmetics


class MaterialForm(Enum):
    """Physical form of material."""
    POWDER = "powder"
    GRANULES = "granules"
    LIQUID = "liquid"
    SOLID = "solid"
    PASTE = "paste"
    CRYSTAL = "crystal"
    FLAKES = "flakes"
    OTHER = "other"


@dataclass
class Material:
    """
    Centralized material definition.
    
    Materials are NOT simple name-only entries. Each material has:
    - Canonical name and variant/grade
    - Product applicability (which product families can use it)
    - Quality/purity metadata
    - Supplier/source tracking
    - Safety/handling notes
    """
    
    # Identity
    id: str                              # Unique material ID (e.g., "sandalwood_perfumery")
    canonical_name: str                  # Base name (e.g., "Sandalwood")
    variant: str                         # Variant/grade suffix (e.g., "Perfumery Grade")
    
    # Classification
    category: MaterialCategory
    form: MaterialForm
    grade: MaterialGrade
    
    # Product applicability - which product families can use this material
    compatible_families: Set[ProductFamily] = field(default_factory=set)
    
    # Physical properties
    default_unit: str = "g"              # Default unit (g, ml, pcs, etc.)
    density: Optional[float] = None      # g/ml for liquids
    flash_point: Optional[float] = None  # Celsius
    melting_point: Optional[float] = None  # Celsius
    
    # Quality/Purity
    purity_percent: Optional[float] = None  # Purity percentage if applicable
    concentration: Optional[str] = None     # Concentration note (e.g., "100% pure")
    
    # Natural/Bio metadata
    is_natural: bool = True
    is_organic: bool = False
    organic_cert: Optional[str] = None   # Organic certification code
    origin_country: Optional[str] = None
    extraction_method: Optional[str] = None
    
    # Supplier/Source
    supplier: Optional[str] = None
    supplier_code: Optional[str] = None
    manufacturer: Optional[str] = None
    
    # Safety/Handling
    cas_number: Optional[str] = None
    safety_notes: str = ""
    handling_notes: str = ""
    storage_conditions: str = ""
    shelf_life_months: Optional[int] = None
    
    # Internal notes
    internal_notes: str = ""             # Not for customer-facing labels
    quality_notes: str = ""              # Internal quality observations
    
    # Status
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    @property
    def display_name(self) -> str:
        """Full display name including variant."""
        if self.variant:
            return f"{self.canonical_name} - {self.variant}"
        return self.canonical_name
    
    @property
    def short_name(self) -> str:
        """Short name for compact displays."""
        return self.canonical_name
    
    def is_compatible_with(self, family: ProductFamily) -> bool:
        """Check if material is compatible with a product family."""
        return family in self.compatible_families
    
    def can_use_in_product(self, product_type: str) -> bool:
        """Check compatibility by product type string."""
        try:
            family = ProductFamily(product_type)
            return self.is_compatible_with(family)
        except ValueError:
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "canonical_name": self.canonical_name,
            "variant": self.variant,
            "category": self.category.value,
            "form": self.form.value,
            "grade": self.grade.value,
            "compatible_families": [f.value for f in self.compatible_families],
            "default_unit": self.default_unit,
            "density": self.density,
            "flash_point": self.flash_point,
            "melting_point": self.melting_point,
            "purity_percent": self.purity_percent,
            "concentration": self.concentration,
            "is_natural": self.is_natural,
            "is_organic": self.is_organic,
            "organic_cert": self.organic_cert,
            "origin_country": self.origin_country,
            "extraction_method": self.extraction_method,
            "supplier": self.supplier,
            "supplier_code": self.supplier_code,
            "manufacturer": self.manufacturer,
            "cas_number": self.cas_number,
            "safety_notes": self.safety_notes,
            "handling_notes": self.handling_notes,
            "storage_conditions": self.storage_conditions,
            "shelf_life_months": self.shelf_life_months,
            "internal_notes": self.internal_notes,
            "quality_notes": self.quality_notes,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Material':
        """Create Material from dictionary."""
        return cls(
            id=data["id"],
            canonical_name=data["canonical_name"],
            variant=data.get("variant", ""),
            category=MaterialCategory(data.get("category", "other")),
            form=MaterialForm(data.get("form", "other")),
            grade=MaterialGrade(data.get("grade", "technical")),
            compatible_families={ProductFamily(f) for f in data.get("compatible_families", [])},
            default_unit=data.get("default_unit", "g"),
            density=data.get("density"),
            flash_point=data.get("flash_point"),
            melting_point=data.get("melting_point"),
            purity_percent=data.get("purity_percent"),
            concentration=data.get("concentration"),
            is_natural=data.get("is_natural", True),
            is_organic=data.get("is_organic", False),
            organic_cert=data.get("organic_cert"),
            origin_country=data.get("origin_country"),
            extraction_method=data.get("extraction_method"),
            supplier=data.get("supplier"),
            supplier_code=data.get("supplier_code"),
            manufacturer=data.get("manufacturer"),
            cas_number=data.get("cas_number"),
            safety_notes=data.get("safety_notes", ""),
            handling_notes=data.get("handling_notes", ""),
            storage_conditions=data.get("storage_conditions", ""),
            shelf_life_months=data.get("shelf_life_months"),
            internal_notes=data.get("internal_notes", ""),
            quality_notes=data.get("quality_notes", ""),
            is_active=data.get("is_active", True),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
        )


@dataclass
class MaterialLot:
    """
    A specific lot/batch of a material in inventory.
    
    Tracks:
    - Quantity on hand
    - Lot number and receipt date
    - Expiry date
    - Quality status
    """
    
    lot_id: str
    material_id: str
    quantity: float                    # Current quantity
    unit: str                          # Unit (g, ml, etc.)
    
    # Lot tracking
    supplier_lot: Optional[str] = None # Supplier's lot number
    received_date: datetime = field(default_factory=datetime.now)
    expiry_date: Optional[datetime] = None
    
    # Quality
    coa_available: bool = False        # Certificate of Analysis
    qc_passed: Optional[bool] = None   # QC status
    qc_date: Optional[datetime] = None
    qc_notes: str = ""
    
    # Location
    storage_location: str = ""         # Where stored in warehouse
    
    # Status
    is_active: bool = True
    
    @property
    def is_expired(self) -> bool:
        """Check if lot has expired."""
        if self.expiry_date:
            return datetime.now() > self.expiry_date
        return False
    
    @property
    def days_until_expiry(self) -> Optional[int]:
        """Days until expiry (None if no expiry date)."""
        if self.expiry_date:
            delta = self.expiry_date - datetime.now()
            return max(0, delta.days)
        return None


@dataclass
class InventoryItem:
    """
    Inventory summary for a material.
    
    Aggregates all lots for a material.
    """
    material_id: str
    total_quantity: float = 0.0
    unit: str = "g"
    min_stock: float = 0.0             # Minimum stock level
    reorder_point: float = 0.0         # When to reorder
    lots: List[MaterialLot] = field(default_factory=list)
    
    @property
    def available_quantity(self) -> float:
        """Total available quantity (excluding expired)."""
        return sum(
            lot.quantity for lot in self.lots
            if lot.is_active and not lot.is_expired
        )
    
    @property
    def is_low_stock(self) -> bool:
        """Check if stock is below minimum."""
        return self.available_quantity < self.min_stock
    
    @property
    def needs_reorder(self) -> bool:
        """Check if reorder is needed."""
        return self.available_quantity < self.reorder_point


# Example materials showing grade differentiation
EXAMPLE_MATERIALS = {
    # Sandalwood - different grades for different products
    "sandalwood_perfumery": Material(
        id="sandalwood_perfumery",
        canonical_name="Sandalwood",
        variant="Perfumery Grade",
        category=MaterialCategory.OILS,
        form=MaterialForm.LIQUID,
        grade=MaterialGrade.PERFUMERY,
        compatible_families={ProductFamily.LIQUID_PERFUME, ProductFamily.SOLID_PERFUME},
        default_unit="ml",
        purity_percent=100.0,
        is_natural=True,
        origin_country="India",
        extraction_method="Steam distillation",
        cas_number="8006-87-9",
        safety_notes="For external use only. Keep away from eyes.",
        storage_conditions="Cool, dark place",
        shelf_life_months=24,
    ),
    "sandalwood_candle": Material(
        id="sandalwood_candle",
        canonical_name="Sandalwood",
        variant="Candle Grade",
        category=MaterialCategory.FRAGRANCES,
        form=MaterialForm.LIQUID,
        grade=MaterialGrade.CANDLE,
        compatible_families={ProductFamily.CANDLE, ProductFamily.HOME_FRESHENER},
        default_unit="ml",
        purity_percent=95.0,
        is_natural=False,  # May contain stabilizers for candle use
        safety_notes="Flash point: 85°C. Handle with care.",
        storage_conditions="Cool, ventilated area",
        shelf_life_months=36,
    ),
    
    # Lavender - different forms
    "lavender_essential": Material(
        id="lavender_essential",
        canonical_name="Lavender",
        variant="Essential Oil",
        category=MaterialCategory.OILS,
        form=MaterialForm.LIQUID,
        grade=MaterialGrade.NATURAL,
        compatible_families={
            ProductFamily.LIQUID_PERFUME,
            ProductFamily.SOLID_PERFUME,
            ProductFamily.CANDLE,
            ProductFamily.HOME_FRESHENER,
            ProductFamily.RODENT_WAX,
        },
        default_unit="ml",
        purity_percent=100.0,
        is_natural=True,
        is_organic=True,
        organic_cert="ECOCERT",
        origin_country="Bulgaria",
        extraction_method="Steam distillation",
        cas_number="8000-28-0",
        storage_conditions="Cool, dark place",
        shelf_life_months=36,
    ),
    
    # Charcoal for tablets
    "charcoal_wood_powder": Material(
        id="charcoal_wood_powder",
        canonical_name="Charcoal",
        variant="Wood Powder 200 mesh",
        category=MaterialCategory.CHARCOAL,
        form=MaterialForm.POWDER,
        grade=MaterialGrade.TECHNICAL,
        compatible_families={ProductFamily.TABLET},
        default_unit="g",
        density=0.4,
        is_natural=True,
        cas_number="7440-44-0",
        safety_notes="Flammable. Keep away from ignition sources.",
        storage_conditions="Dry, ventilated area",
    ),
    
    # Soy wax
    "soy_wax": Material(
        id="soy_wax",
        canonical_name="Soy Wax",
        variant="Container Blend",
        category=MaterialCategory.WAXES,
        form=MaterialForm.FLAKES,
        grade=MaterialGrade.NATURAL,
        compatible_families={
            ProductFamily.CANDLE,
            ProductFamily.HOME_FRESHENER,
            ProductFamily.SOLID_PERFUME,
            ProductFamily.RODENT_WAX,
        },
        default_unit="g",
        melting_point=52,
        is_natural=True,
        is_organic=True,
        storage_conditions="Cool, dry place",
    ),
}
