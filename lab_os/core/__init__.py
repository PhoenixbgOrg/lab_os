# -*- coding: utf-8 -*-
"""
Core infrastructure layer - shared foundation for all modules.
"""

from .product_types import ProductType
from .config_manager import ConfigManager
from .theme import Theme
from .app_context import AppContext, get_context, reset_context
from .settings_manager import SettingsManager, get_settings
from .branding import Branding, COMPANY_NAME, APP_NAME, APP_VERSION, APP_DESCRIPTION
from .product_definitions import (
    ProductForm,
    UseContext,
    WorkflowFamily,
    LabelFamily,
    ExportFamily,
    ProductDefinition,
    PRODUCT_DEFINITIONS,
    get_product_definition,
    get_all_product_definitions,
)

__all__ = [
    'ProductType',
    'ConfigManager',
    'Theme',
    'AppContext',
    'get_context',
    'reset_context',
    'SettingsManager',
    'get_settings',
    # Branding
    'Branding',
    'COMPANY_NAME',
    'APP_NAME',
    'APP_VERSION',
    'APP_DESCRIPTION',
    # Product definitions
    'ProductForm',
    'UseContext',
    'WorkflowFamily',
    'LabelFamily',
    'ExportFamily',
    'ProductDefinition',
    'PRODUCT_DEFINITIONS',
    'get_product_definition',
    'get_all_product_definitions',
]
