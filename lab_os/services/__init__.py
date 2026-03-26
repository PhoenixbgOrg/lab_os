# -*- coding: utf-8 -*-
"""
Services layer - business logic and external integrations.
"""

from .font_manager import FontManager, FontSpec
from .label_generator import LabelGenerator
from .workflow_engine import WorkflowEngine, WorkflowStep
from .export_manager import ExportManager
from .perfume_service import (
    PerfumeService,
    FormulaParser,
    ParseResult,
    ExpansionResult,
    get_perfume_service,
)
from .candle_service import (
    CandleService,
    FormulaValidationResult,
    BatchCalculationResult,
    get_candle_service,
)
from .tablet_service import (
    TabletService,
    get_tablet_service,
)
from .material_service import (
    MaterialService,
    get_material_service,
)

__all__ = [
    'FontManager',
    'FontSpec',
    'LabelGenerator',
    'WorkflowEngine',
    'WorkflowStep',
    'ExportManager',
    # Perfume service
    'PerfumeService',
    'FormulaParser',
    'ParseResult',
    'ExpansionResult',
    'get_perfume_service',
    # Candle service
    'CandleService',
    'FormulaValidationResult',
    'BatchCalculationResult',
    'get_candle_service',
    # Tablet service
    'TabletService',
    'get_tablet_service',
    # Material service
    'MaterialService',
    'get_material_service',
]
