# -*- coding: utf-8 -*-
"""
GUI modules - product-specific and shared modules.
"""

from .tablet_module import TabletModule
from .perfume_module import PerfumeModule
from .candle_module import CandleModule
from .admin_module import AdminModule

# Actually implemented modules (matches app_shell.py)
MODULES = [
    "TabletModule",
    "PerfumeModule",
    "CandleModule",
    "AdminModule",
]

__all__ = [
    'TabletModule',
    'PerfumeModule',
    'CandleModule',
    'AdminModule',
    'MODULES',
]
