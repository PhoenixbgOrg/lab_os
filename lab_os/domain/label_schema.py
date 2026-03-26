# -*- coding: utf-8 -*-
"""
Label schema system - product-specific label definitions.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from abc import ABC, abstractmethod


@dataclass
class LabelField:
    """Definition of a field that appears on a label."""
    name: str
    label: str
    required: bool = True
    visible: bool = True
    order: int = 0
    formatter: Optional[Callable[[Any], str]] = None
    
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
    conditional: Optional[Callable[[Dict[str, Any]], bool]] = None
    
    def should_show(self, batch_data: Dict[str, Any]) -> bool:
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
    label_size: tuple = (384, 576)  # Default label size in pixels
    margin: int = 10
    line_spacing: int = 5
    
    def __init__(self):
        self.sections: List[LabelSection] = []
        self._build_schema()
    
    @abstractmethod
    def _build_schema(self) -> None:
        """Build the schema sections and fields. Override in subclasses."""
        pass
    
    @abstractmethod
    def get_title(self, batch_data: Dict[str, Any]) -> str:
        """Get the main title for the label."""
        pass
    
    def get_sections(self, batch_data: Dict[str, Any]) -> List[LabelSection]:
        """Get sections that should be shown for this batch."""
        return [s for s in sorted(self.sections, key=lambda x: x.order) 
                if s.should_show(batch_data)]
    
    def get_all_fields(self, batch_data: Dict[str, Any]) -> List[tuple]:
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


class LabelSchemaRegistry:
    """Registry for label schemas by product type."""
    
    _schemas: Dict[str, LabelSchema] = {}
    _initialized: bool = False
    
    @classmethod
    def register(cls, schema_class: type) -> type:
        """Register a schema class."""
        instance = schema_class()
        cls._schemas[instance.product_type] = instance
        return schema_class
    
    @classmethod
    def get_schema(cls, product_type: str) -> LabelSchema:
        """Get schema for product type."""
        if product_type not in cls._schemas:
            # Return generic schema as fallback
            from .schemas import TabletLabelSchema
            return TabletLabelSchema()
        return cls._schemas[product_type]
    
    @classmethod
    def get_available_types(cls) -> List[str]:
        """Get all registered product types."""
        return list(cls._schemas.keys())
    
    @classmethod
    def is_registered(cls, product_type: str) -> bool:
        """Check if a product type has a registered schema."""
        return product_type in cls._schemas
    
    @classmethod
    def initialize(cls) -> None:
        """Initialize all built-in schemas."""
        if cls._initialized:
            return
        
        from .schemas import (
            TabletLabelSchema,
            PerfumeLabelSchema,
            CandleLabelSchema,
        )
        
        cls.register(TabletLabelSchema)
        cls.register(PerfumeLabelSchema)
        cls.register(CandleLabelSchema)
        
        cls._initialized = True
