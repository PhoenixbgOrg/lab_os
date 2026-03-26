#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LABORATORY OS v11.0 – Unified Desktop Application
Professional laboratory and production workflow management system.

Supports: Tablets, Perfumes, Candles, Cosmetics
Features: Labels, Batches, Recipes, Exports, Admin Panel
"""

__version__ = "11.0.0"
__author__ = "Laboratory OS Team"

# Package exports
from .core import (
    ProductType,
    ConfigManager,
    Theme,
    AppContext,
)

from .services import (
    FontManager,
    FontSpec,
    LabelGenerator,
    WorkflowEngine,
    ExportManager,
)

from .domain import (
    LabelSchema,
    LabelSection,
    LabelField,
    LabelSchemaRegistry,
    TabletLabelSchema,
    PerfumeLabelSchema,
    CandleLabelSchema,
)

__all__ = [
    'ProductType',
    'ConfigManager',
    'Theme',
    'AppContext',
    'FontManager',
    'FontSpec',
    'LabelGenerator',
    'WorkflowEngine',
    'ExportManager',
    'LabelSchema',
    'LabelSection',
    'LabelField',
    'LabelSchemaRegistry',
    'TabletLabelSchema',
    'PerfumeLabelSchema',
    'CandleLabelSchema',
]
