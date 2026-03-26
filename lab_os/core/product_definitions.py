# -*- coding: utf-8 -*-
"""
Product Definitions
===================
Rich product family definitions with metadata.

This module provides a more comprehensive product model than the simple
ProductType enum, including:
- Product family classification
- Physical form (liquid, solid, wax, etc.)
- Use context (outdoor, personal, vehicle, etc.)
- Workflow family
- Label family
- Export family
- Packaging family
- Compatibility rules
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Any
from enum import Enum


class ProductForm(Enum):
    """Physical form of product."""
    LIQUID = "liquid"           # Liquid (perfume, car freshener)
    SOLID = "solid"             # Solid block/stick
    WAX = "wax"                 # Wax-based
    TABLET = "tablet"           # Compressed tablet
    POWDER = "powder"           # Powder form
    GEL = "gel"                 # Gel form
    SPRAY = "spray"             # Aerosol/spray
    OTHER = "other"             # Other form


class UseContext(Enum):
    """Where/how the product is used."""
    OUTDOOR = "outdoor"                 # Outdoor use (tablets)
    PERSONAL_FRAGRANCE = "personal"     # Personal fragrance
    VEHICLE = "vehicle"                 # Car/vehicle use
    WARDROBE = "wardrobe"               # Closet/wardrobe use
    HOME_SPACE = "home"                 # Home ambient use
    UTILITY_SPACE = "utility"           # Garage, storage, etc.
    PASSIVE_PLACEMENT = "passive"       # Passive placement (rodent wax)
    BURN = "burn"                       # Requires burning (candles)
    NON_BURN = "non_burn"               # Non-burn use


class WorkflowFamily(Enum):
    """Workflow family for production."""
    TABLET_WORKFLOW = "tablet"          # Tablet production workflow
    PERFUME_WORKFLOW = "perfume"        # Perfume workflow (maturation)
    CANDLE_WORKFLOW = "candle"          # Candle workflow (cure)
    SOLID_WORKFLOW = "solid"            # Solid product workflow
    LIQUID_WORKFLOW = "liquid"          # Simple liquid workflow
    PASSIVE_WORKFLOW = "passive"        # Passive product workflow


class LabelFamily(Enum):
    """Label template family."""
    TABLET_LABEL = "tablet"
    PERFUME_LABEL = "perfume"
    CANDLE_LABEL = "candle"
    SOLID_LABEL = "solid"
    LIQUID_LABEL = "liquid"


class ExportFamily(Enum):
    """Export format family."""
    TABLET_EXPORT = "tablet"
    PERFUME_EXPORT = "perfume"
    CANDLE_EXPORT = "candle"
    SOLID_EXPORT = "solid"
    LIQUID_EXPORT = "liquid"


@dataclass
class ProductDefinition:
    """
    Complete product family definition.
    
    This defines everything needed to support a product family:
    - Identity and naming
    - Physical characteristics
    - Production workflow
    - Label/export/packaging requirements
    - Compatibility rules
    """
    
    # Identity
    id: str                              # Unique ID (e.g., "liquid_perfume")
    canonical_name: str                  # Display name (e.g., "Liquid Perfume")
    short_name: str                      # Short name (e.g., "Perfume")
    icon: str                            # Emoji icon
    
    # Classification
    form: ProductForm
    use_context: UseContext
    workflow_family: WorkflowFamily
    label_family: LabelFamily
    export_family: ExportFamily
    
    # Production characteristics
    requires_maturation: bool = False
    requires_cure: bool = False
    requires_burn_test: bool = False
    requires_qc: bool = True
    
    # Timing
    typical_maturation_days: Optional[int] = None
    typical_cure_days: Optional[int] = None
    
    # Batch defaults
    default_batch_size: int = 24
    batch_prefix: str = "BAT"
    
    # Material compatibility
    compatible_material_categories: List[str] = field(default_factory=list)
    
    # Label requirements
    required_label_fields: List[str] = field(default_factory=list)
    optional_label_fields: List[str] = field(default_factory=list)
    
    # Safety requirements
    requires_safety_warnings: bool = True
    default_safety_notes: str = ""
    
    # Internal notes
    internal_notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "canonical_name": self.canonical_name,
            "short_name": self.short_name,
            "icon": self.icon,
            "form": self.form.value,
            "use_context": self.use_context.value,
            "workflow_family": self.workflow_family.value,
            "label_family": self.label_family.value,
            "export_family": self.export_family.value,
            "requires_maturation": self.requires_maturation,
            "requires_cure": self.requires_cure,
            "requires_burn_test": self.requires_burn_test,
            "requires_qc": self.requires_qc,
            "typical_maturation_days": self.typical_maturation_days,
            "typical_cure_days": self.typical_cure_days,
            "default_batch_size": self.default_batch_size,
            "batch_prefix": self.batch_prefix,
            "compatible_material_categories": self.compatible_material_categories,
            "required_label_fields": self.required_label_fields,
            "optional_label_fields": self.optional_label_fields,
            "requires_safety_warnings": self.requires_safety_warnings,
            "default_safety_notes": self.default_safety_notes,
            "internal_notes": self.internal_notes,
        }


# Product family definitions
PRODUCT_DEFINITIONS = {
    # 1. Outdoor Tablets
    "tablet": ProductDefinition(
        id="tablet",
        canonical_name="Repellent Tablets",
        short_name="Tablets",
        icon="🦟",
        form=ProductForm.TABLET,
        use_context=UseContext.OUTDOOR,
        workflow_family=WorkflowFamily.TABLET_WORKFLOW,
        label_family=LabelFamily.TABLET_LABEL,
        export_family=ExportFamily.TABLET_EXPORT,
        requires_qc=True,
        default_batch_size=24,
        batch_prefix="TAB",
        compatible_material_categories=["charcoal", "herbs", "resins", "binders", "waxes"],
        required_label_fields=["batch_id", "formula_version", "quantity", "date"],
        optional_label_fields=["qc_burn_time", "qc_smoke", "operator"],
        requires_safety_warnings=True,
        default_safety_notes="Flammable. Use in well-ventilated outdoor areas.",
        internal_notes="Thasos formula family. Burn time target: 45+ minutes.",
    ),
    
    # 2. Liquid Perfumes
    "liquid_perfume": ProductDefinition(
        id="liquid_perfume",
        canonical_name="Liquid Perfume",
        short_name="Perfume",
        icon="🌸",
        form=ProductForm.LIQUID,
        use_context=UseContext.PERSONAL_FRAGRANCE,
        workflow_family=WorkflowFamily.PERFUME_WORKFLOW,
        label_family=LabelFamily.PERFUME_LABEL,
        export_family=ExportFamily.PERFUME_EXPORT,
        requires_maturation=True,
        typical_maturation_days=21,
        requires_qc=True,
        default_batch_size=12,
        batch_prefix="PER",
        compatible_material_categories=["oils", "fragrances", "solvents", "additives"],
        required_label_fields=["brand", "perfume_name", "concentration", "volume_ml", "batch_id"],
        optional_label_fields=["top_notes", "heart_notes", "base_notes", "maturation_weeks"],
        requires_safety_warnings=True,
        default_safety_notes="For external use only. Keep away from eyes.",
        internal_notes="Eau de Parfum / Eau de Toilette concentrations.",
    ),
    
    # 3. Solid Perfume Sticks
    "solid_perfume": ProductDefinition(
        id="solid_perfume",
        canonical_name="Solid Perfume Stick",
        short_name="Solid Perfume",
        icon="🧴",
        form=ProductForm.SOLID,
        use_context=UseContext.PERSONAL_FRAGRANCE,
        workflow_family=WorkflowFamily.SOLID_WORKFLOW,
        label_family=LabelFamily.SOLID_LABEL,
        export_family=ExportFamily.SOLID_EXPORT,
        requires_cure=True,
        typical_cure_days=7,
        requires_qc=True,
        default_batch_size=24,
        batch_prefix="SOL",
        compatible_material_categories=["waxes", "oils", "fragrances"],
        required_label_fields=["brand", "product_name", "net_weight", "batch_id"],
        optional_label_fields=["fragrance_notes", "texture_rating"],
        requires_safety_warnings=True,
        default_safety_notes="For external use only.",
        internal_notes="Wax-based solid perfume in stick/twist-up format.",
    ),
    
    # 4. Candles
    "candle": ProductDefinition(
        id="candle",
        canonical_name="Scented Candle",
        short_name="Candles",
        icon="🕯️",
        form=ProductForm.WAX,
        use_context=UseContext.BURN,
        workflow_family=WorkflowFamily.CANDLE_WORKFLOW,
        label_family=LabelFamily.CANDLE_LABEL,
        export_family=ExportFamily.CANDLE_EXPORT,
        requires_cure=True,
        typical_cure_days=14,
        requires_burn_test=True,
        requires_qc=True,
        default_batch_size=12,
        batch_prefix="CAN",
        compatible_material_categories=["waxes", "fragrances", "additives"],
        required_label_fields=["brand", "candle_name", "wax_type", "net_weight", "batch_id"],
        optional_label_fields=["fragrance_load", "burn_time", "cure_status", "hot_throw_score"],
        requires_safety_warnings=True,
        default_safety_notes="Never leave burning candle unattended. Trim wick to 5mm.",
        internal_notes="Container candles with full safety labeling.",
    ),
    
    # 5. Liquid Car Fresheners
    "car_freshener": ProductDefinition(
        id="car_freshener",
        canonical_name="Car Freshener",
        short_name="Car Fresh",
        icon="🚗",
        form=ProductForm.LIQUID,
        use_context=UseContext.VEHICLE,
        workflow_family=WorkflowFamily.LIQUID_WORKFLOW,
        label_family=LabelFamily.LIQUID_LABEL,
        export_family=ExportFamily.LIQUID_EXPORT,
        requires_qc=True,
        default_batch_size=48,
        batch_prefix="CAR",
        compatible_material_categories=["fragrances", "solvents", "additives"],
        required_label_fields=["product_name", "volume_ml", "batch_id", "vehicle_use_warning"],
        optional_label_fields=["fragrance_family", "duration_estimate"],
        requires_safety_warnings=True,
        default_safety_notes="For vehicle use only. Keep away from direct sunlight and heat.",
        internal_notes="Vehicle-specific liquid fresheners with heat warnings.",
    ),
    
    # 6. Solid Home Fresheners
    "home_freshener": ProductDefinition(
        id="home_freshener",
        canonical_name="Home Freshener",
        short_name="Home Fresh",
        icon="🏠",
        form=ProductForm.WAX,
        use_context=UseContext.HOME_SPACE,
        workflow_family=WorkflowFamily.PASSIVE_WORKFLOW,
        label_family=LabelFamily.SOLID_LABEL,
        export_family=ExportFamily.SOLID_EXPORT,
        requires_qc=True,
        default_batch_size=36,
        batch_prefix="HOM",
        compatible_material_categories=["waxes", "fragrances"],
        required_label_fields=["product_name", "net_weight", "batch_id", "non_burn_warning"],
        optional_label_fields=["intended_area", "replacement_interval"],
        requires_safety_warnings=True,
        default_safety_notes="Do not burn. For passive use only.",
        internal_notes="Non-burn wax-based home fresheners (drawers, closets, rooms).",
    ),
    
    # 7. Functional Rodent Wax Cubes
    "rodent_wax": ProductDefinition(
        id="rodent_wax",
        canonical_name="Rodent Deterrent Wax",
        short_name="Rodent Wax",
        icon="🐭",
        form=ProductForm.WAX,
        use_context=UseContext.PASSIVE_PLACEMENT,
        workflow_family=WorkflowFamily.PASSIVE_WORKFLOW,
        label_family=LabelFamily.SOLID_LABEL,
        export_family=ExportFamily.SOLID_EXPORT,
        requires_qc=True,
        default_batch_size=48,
        batch_prefix="ROD",
        compatible_material_categories=["waxes", "fragrances", "herbs"],
        required_label_fields=["product_name", "net_weight", "batch_id", "placement_instructions"],
        optional_label_fields=["effective_radius", "replacement_interval"],
        requires_safety_warnings=True,
        default_safety_notes="Keep away from children and pets. Non-toxic deterrent only.",
        internal_notes="Lavender/clove functional wax cubes for rodent deterrence. Non-kill.",
    ),
}


def get_product_definition(product_id: str) -> Optional[ProductDefinition]:
    """Get product definition by ID."""
    return PRODUCT_DEFINITIONS.get(product_id)


def get_all_product_definitions() -> List[ProductDefinition]:
    """Get all product definitions."""
    return list(PRODUCT_DEFINITIONS.values())


def get_product_definitions_by_form(form: ProductForm) -> List[ProductDefinition]:
    """Get product definitions by physical form."""
    return [p for p in PRODUCT_DEFINITIONS.values() if p.form == form]


def get_product_definitions_by_context(context: UseContext) -> List[ProductDefinition]:
    """Get product definitions by use context."""
    return [p for p in PRODUCT_DEFINITIONS.values() if p.use_context == context]
