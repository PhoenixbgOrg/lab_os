# -*- coding: utf-8 -*-
"""
Tablet/Repellent Models
=======================
Domain models for repellent tablet production.

Features:
- Formula versioning (Thasos v2.0, v2.1, etc.)
- Ingredient categories (charcoal, herbs, resins, binders, waxes)
- Batch calculations with cost tracking
- Production workflow tracking
- QC data (burn time, smoke, aroma)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum, auto


class IngredientCategory(Enum):
    """Ingredient categories for tablets."""
    CHARCOAL = "charcoal"
    HERBS = "herbs"
    RESINS = "resins"
    BINDERS = "binders"
    WAXES = "waxes"


class TabletWorkflowStage(Enum):
    """Workflow stages for tablet production."""
    MIXING = ("mixing", "Смесване", "Подготовка на сместа")
    PRESSING = ("pressing", "Пресоване", "Формиране на таблетки")
    DRYING = ("drying", "Сушене", "Отстраняване на влага")
    QC = ("qc", "Качествен контрол", "Тестване на проби")
    READY = ("ready", "Готово", "Готово за опаковане")
    PACKAGED = ("packaged", "Опаковано", "Опаковано за експедиция")
    
    def __init__(self, key: str, display_name: str, description: str):
        self.key = key
        self.display_name = display_name
        self.description = description


@dataclass
class TabletIngredient:
    """Single ingredient in a tablet formula."""
    name: str
    g_per_tablet: float  # grams per 20g tablet
    price_kg: float
    category: IngredientCategory
    cas: str = "N/A"
    density: Optional[float] = None
    flash_point: Optional[float] = None
    note: str = ""


@dataclass
class TabletFormula:
    """A tablet formula version."""
    name: str  # e.g., "Thasos v2.0"
    version: str
    date: str
    changes: str
    ingredients: Dict[str, TabletIngredient] = field(default_factory=dict)
    parent: Optional[str] = None  # Parent formula version
    
    @property
    def total_ingredients_g(self) -> float:
        """Total ingredient weight per tablet (excluding wax)."""
        return sum(ing.g_per_tablet for ing in self.ingredients.values())
    
    @property
    def wax_g(self) -> float:
        """Wax per tablet (starter)."""
        for name, ing in self.ingredients.items():
            if "восък" in name.lower() or "wax" in name.lower():
                return ing.g_per_tablet
        return 0.35  # Default wax amount
    
    @property
    def total_weight_g(self) -> float:
        """Total tablet weight."""
        return self.total_ingredients_g
    
    def calculate_batch(self, quantity: int, include_waste: bool = True) -> 'TabletBatchCalculation':
        """Calculate batch requirements."""
        waste_factor = 1.5 if include_waste else 1.0
        
        ingredient_weights = {}
        total_cost = 0.0
        
        for name, ing in self.ingredients.items():
            weight_g = ing.g_per_tablet * quantity * waste_factor
            ingredient_weights[name] = weight_g
            cost = (weight_g / 1000) * ing.price_kg
            total_cost += cost
        
        # Add wax cost (default 0.35g per tablet at 55 lv/kg)
        wax_g = 0.35 * quantity * waste_factor
        wax_cost = (wax_g / 1000) * 55.0
        total_cost += wax_g
        
        total_weight = sum(ingredient_weights.values()) + wax_g
        
        return TabletBatchCalculation(
            formula=self,
            quantity=quantity,
            ingredient_weights=ingredient_weights,
            wax_g=wax_g,
            total_weight_g=total_weight,
            total_cost_lv=total_cost,
            waste_factor=waste_factor
        )


@dataclass
class TabletBatchCalculation:
    """Calculated batch requirements."""
    formula: TabletFormula
    quantity: int
    ingredient_weights: Dict[str, float]
    wax_g: float
    total_weight_g: float
    total_cost_lv: float
    waste_factor: float
    
    @property
    def cost_per_tablet(self) -> float:
        """Cost per individual tablet."""
        return self.total_cost_lv / self.quantity if self.quantity > 0 else 0.0
    
    @property
    def estimated_burn_time_min(self) -> int:
        """Estimated burn time in minutes (based on charcoal content)."""
        charcoal_g = sum(
            self.ingredient_weights.get(name, 0)
            for name, ing in self.formula.ingredients.items()
            if ing.category == IngredientCategory.CHARCOAL
        )
        # ~2.5 min per gram of charcoal
        return int((charcoal_g / self.quantity) * 2.5)


@dataclass
class QCData:
    """Quality control data for a tablet batch."""
    burn_time_min: Optional[int] = None
    smoke: str = ""  # low, medium, high
    aroma: int = 0  # 1-5 rating
    notes: str = ""
    inspector: str = ""
    date: Optional[datetime] = None
    
    @property
    def passed(self) -> bool:
        """QC passed if burn time >= 40 min and smoke is low."""
        if self.burn_time_min is None:
            return False
        return self.burn_time_min >= 40 and self.smoke.lower() == "low"


@dataclass
class TabletBatch:
    """A tablet production batch."""
    batch_id: str
    formula: TabletFormula
    quantity: int
    operator: str
    created_at: datetime = field(default_factory=datetime.now)
    
    # Workflow
    current_stage: TabletWorkflowStage = field(default=TabletWorkflowStage.MIXING)
    stage_history: List[Dict[str, Any]] = field(default_factory=list)
    
    # Calculations
    calculation: Optional[TabletBatchCalculation] = None
    
    # QC
    qc: Optional[QCData] = None
    
    # Status
    experimental: bool = False
    notes: str = ""
    
    def __post_init__(self):
        if self.calculation is None:
            self.calculation = self.formula.calculate_batch(self.quantity)
        if not self.stage_history:
            self.stage_history.append({
                "stage": self.current_stage.key,
                "entered_at": self.created_at.isoformat()
            })
    
    @property
    def days_in_production(self) -> int:
        """Days since batch creation."""
        return (datetime.now() - self.created_at).days
    
    def advance_stage(self) -> bool:
        """Advance to next workflow stage."""
        stages = list(TabletWorkflowStage)
        current_idx = stages.index(self.current_stage)
        if current_idx < len(stages) - 1:
            self.current_stage = stages[current_idx + 1]
            self.stage_history.append({
                "stage": self.current_stage.key,
                "entered_at": datetime.now().isoformat()
            })
            return True
        return False
    
    def record_qc(self, burn_time: int, smoke: str, aroma: int, notes: str = "", inspector: str = ""):
        """Record QC data."""
        self.qc = QCData(
            burn_time_min=burn_time,
            smoke=smoke,
            aroma=aroma,
            notes=notes,
            inspector=inspector,
            date=datetime.now()
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert batch to dictionary for export."""
        return {
            "batch_id": self.batch_id,
            "formula_version": self.formula.name,
            "quantity": self.quantity,
            "operator": self.operator,
            "date": self.created_at.isoformat(),
            "current_stage": self.current_stage.key,
            "experimental": self.experimental,
            "notes": self.notes,
            "qc": {
                "burn_time": self.qc.burn_time_min,
                "smoke": self.qc.smoke,
                "aroma": self.qc.aroma,
                "notes": self.qc.notes
            } if self.qc else None,
            "calculations": {
                "total_weight_g": self.calculation.total_weight_g if self.calculation else 0,
                "total_cost_lv": self.calculation.total_cost_lv if self.calculation else 0,
                "cost_per_tablet": self.calculation.cost_per_tablet if self.calculation else 0,
                "estimated_burn_time_min": self.calculation.estimated_burn_time_min if self.calculation else 0
            } if self.calculation else None
        }


# Default tablet formulas
DEFAULT_FORMULAS = {
    "Thasos v2.0": TabletFormula(
        name="Thasos v2.0",
        version="2.0",
        date="2025-01-15",
        changes="Initial release",
        ingredients={
            "Дървени въглища ПРАХ 200 mesh": TabletIngredient(
                name="Дървени въглища ПРАХ 200 mesh",
                g_per_tablet=3.80, price_kg=8.0,
                category=IngredientCategory.CHARCOAL,
                cas="7440-44-0", density=0.4,
                note="Бавно горене"
            ),
            "Кокосови въглища ГРАНУЛИ 1-2mm": TabletIngredient(
                name="Кокосови въглища ГРАНУЛИ 1-2mm",
                g_per_tablet=2.60, price_kg=12.0,
                category=IngredientCategory.CHARCOAL,
                cas="N/A", density=0.5,
                note="Равномерно"
            ),
            "Босилек (Ocimum basilicum)": TabletIngredient(
                name="Босилек (Ocimum basilicum)",
                g_per_tablet=1.50, price_kg=45.0,
                category=IngredientCategory.HERBS,
                cas="8015-73-4", density=0.3, flash_point=65,
                note="Мощен репелент"
            ),
            "Салвия (сушена, смляна)": TabletIngredient(
                name="Салвия (сушена, смляна)",
                g_per_tablet=1.40, price_kg=35.0,
                category=IngredientCategory.HERBS,
                cas="8022-56-8", density=0.35, flash_point=70,
                note="Комари, мухи"
            ),
            "Лимонена трева (сушена, смляна)": TabletIngredient(
                name="Лимонена трева (сушена, смляна)",
                g_per_tablet=1.40, price_kg=28.0,
                category=IngredientCategory.HERBS,
                cas="8007-02-1", density=0.32, flash_point=68,
                note="Комари, оси"
            ),
            "Коча билка (сушена, смляна)": TabletIngredient(
                name="Коча билка (сушена, смляна)",
                g_per_tablet=1.60, price_kg=15.0,
                category=IngredientCategory.HERBS,
                cas="90063-94-8", density=0.4, flash_point=75,
                note="Комари"
            ),
            "Карамфил (настърган)": TabletIngredient(
                name="Карамфил (настърган)",
                g_per_tablet=0.50, price_kg=65.0,
                category=IngredientCategory.HERBS,
                cas="8000-34-8", density=0.45, flash_point=85,
                note="Оси, мухи"
            ),
            "Канела цейлонска (прах)": TabletIngredient(
                name="Канела цейлонска (прах)",
                g_per_tablet=0.35, price_kg=55.0,
                category=IngredientCategory.HERBS,
                cas="8007-80-5", density=0.5, flash_point=90,
                note="Комари"
            ),
            "Розмарин (сушен, смлян)": TabletIngredient(
                name="Розмарин (сушен, смлян)",
                g_per_tablet=0.35, price_kg=25.0,
                category=IngredientCategory.HERBS,
                cas="8000-25-7", density=0.35, flash_point=66,
                note="Комари, мухи"
            ),
            "Лавандула + Мента + Маточина": TabletIngredient(
                name="Лавандула + Мента + Маточина",
                g_per_tablet=1.25, price_kg=40.0,
                category=IngredientCategory.HERBS,
                cas="8000-28-0", density=0.33, flash_point=70,
                note="Комари"
            ),
            "Колофон ПРАХ": TabletIngredient(
                name="Колофон ПРАХ",
                g_per_tablet=1.80, price_kg=18.0,
                category=IngredientCategory.RESINS,
                cas="8050-09-7", density=1.08, flash_point=187,
                note="Залепва"
            ),
            "Колофон ГРАНУЛИ": TabletIngredient(
                name="Колофон ГРАНУЛИ",
                g_per_tablet=1.40, price_kg=20.0,
                category=IngredientCategory.RESINS,
                cas="8050-09-7", density=1.08, flash_point=187,
                note="Забавя горене"
            ),
            "Царевично нишесте": TabletIngredient(
                name="Царевично нишесте",
                g_per_tablet=1.60, price_kg=6.0,
                category=IngredientCategory.BINDERS,
                cas="9005-25-8", density=0.6, flash_point=400,
                note="Свързващ"
            ),
            "Тапиока нишесте": TabletIngredient(
                name="Тапиока нишесте",
                g_per_tablet=0.60, price_kg=12.0,
                category=IngredientCategory.BINDERS,
                cas="9005-25-8", density=0.65, flash_point=400,
                note="Свързващ"
            ),
            "Гума арабика": TabletIngredient(
                name="Гума арабика",
                g_per_tablet=0.50, price_kg=45.0,
                category=IngredientCategory.BINDERS,
                cas="9000-01-5", density=1.5,
                note="Свързващ"
            ),
            "Ксантанова гума": TabletIngredient(
                name="Ксантанова гума",
                g_per_tablet=0.15, price_kg=85.0,
                category=IngredientCategory.BINDERS,
                cas="11138-66-2", density=1.5,
                note="Сгъстител"
            ),
            "Пчелен восък (стартер)": TabletIngredient(
                name="Пчелен восък (стартер)",
                g_per_tablet=0.35, price_kg=55.0,
                category=IngredientCategory.WAXES,
                cas="8006-40-4", density=0.95, flash_point=204,
                note="Запалване"
            ),
        }
    ),
    "Thasos v2.1": TabletFormula(
        name="Thasos v2.1",
        version="2.1",
        date="2026-03-13",
        changes="+0.2g босилек, по-добър репелентен ефект",
        parent="Thasos v2.0"
    )
}
