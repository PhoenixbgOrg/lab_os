# -*- coding: utf-8 -*-
"""
Domain layer - business logic and domain models.
"""

from .label_schema import (
    LabelField,
    LabelSection,
    LabelSchema,
    LabelSchemaRegistry,
)
from .schemas import (
    TabletLabelSchema,
    PerfumeLabelSchema,
    CandleLabelSchema,
)
from .perfume_models import (
    ConcentrationType,
    NoteType,
    WorkflowStage,
    Ingredient,
    Accord,
    Formula,
    MaturationRecord,
    EvaluationScores,
    PerfumeBatch,
    ACCORD_LIBRARY,
    INGREDIENT_NOTES,
    get_note_for_ingredient,
    get_maturation_weeks,
)
from .candle_models import (
    WaxType,
    WickType,
    VesselType,
    CandleWorkflowStage,
    CandleFormula,
    CureRecord,
    CandleBatch,
    calculate_fragrance_weights,
    get_recommended_wicks,
    estimate_burn_time,
)
from .tablet_models import (
    IngredientCategory,
    TabletWorkflowStage,
    TabletIngredient,
    TabletFormula,
    TabletBatchCalculation,
    QCData,
    TabletBatch,
    DEFAULT_FORMULAS,
)
from .material_models import (
    MaterialCategory,
    MaterialGrade,
    ProductFamily,
    MaterialForm,
    Material,
    MaterialLot,
    InventoryItem,
    EXAMPLE_MATERIALS,
)

__all__ = [
    'LabelField',
    'LabelSection',
    'LabelSchema',
    'LabelSchemaRegistry',
    'TabletLabelSchema',
    'PerfumeLabelSchema',
    'CandleLabelSchema',
    # Perfume models
    'ConcentrationType',
    'NoteType',
    'WorkflowStage',
    'Ingredient',
    'Accord',
    'Formula',
    'MaturationRecord',
    'EvaluationScores',
    'PerfumeBatch',
    'ACCORD_LIBRARY',
    'INGREDIENT_NOTES',
    'get_note_for_ingredient',
    'get_maturation_weeks',
    # Candle models
    'WaxType',
    'WickType',
    'VesselType',
    'CandleWorkflowStage',
    'CandleFormula',
    'CureRecord',
    'CandleBatch',
    'calculate_fragrance_weights',
    'get_recommended_wicks',
    'estimate_burn_time',
    # Tablet models
    'IngredientCategory',
    'TabletWorkflowStage',
    'TabletIngredient',
    'TabletFormula',
    'TabletBatchCalculation',
    'QCData',
    'TabletBatch',
    'DEFAULT_FORMULAS',
    # Material models
    'MaterialCategory',
    'MaterialGrade',
    'ProductFamily',
    'MaterialForm',
    'Material',
    'MaterialLot',
    'InventoryItem',
    'EXAMPLE_MATERIALS',
]
