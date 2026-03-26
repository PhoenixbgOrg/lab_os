"""
Perfume Domain Models
=====================
Serious perfume production data models supporting:
- Formula definition with accord expansion
- Olfactory pyramid (top/heart/base) classification
- Concentration and volume calculations
- Maturation tracking
- Batch identity
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum, auto


class ConcentrationType(Enum):
    """Perfume concentration levels with fragrance percentages."""
    PARFUM = ("Parfum / Extrait", 25.0, "15-40%", "6-12+ hours")
    EDP = ("Eau de Parfum", 15.0, "15-20%", "4-6 hours")
    EDT = ("Eau de Toilette", 10.0, "5-15%", "2-4 hours")
    EDC = ("Eau de Cologne", 5.0, "2-5%", "1-2 hours")
    
    def __init__(self, display_name: str, default_percent: float, range_str: str, longevity: str):
        self.display_name = display_name
        self.default_percent = default_percent
        self.range_str = range_str
        self.longevity = longevity


class NoteType(Enum):
    """Olfactory pyramid note classifications."""
    TOP = ("Top Notes", "0-15 min", "First impression, volatile")
    HEART = ("Heart Notes", "15 min - 4 hours", "Main body of fragrance")
    BASE = ("Base Notes", "4-12+ hours", "Foundation, long-lasting")
    
    def __init__(self, display_name: str, duration: str, description: str):
        self.display_name = display_name
        self.duration = duration
        self.description = description


class WorkflowStage(Enum):
    """9-stage perfume production workflow."""
    FORMULA_PREP = ("Formula Preparation", 1)
    BASE_PREP = ("Base Preparation", 2)
    BLEND_COMBINED = ("Blend Combined", 3)
    MACERATION = ("Maceration", 4)
    EVALUATION = ("Evaluation", 5)
    FINAL_ADJUST = ("Final Adjustment", 6)
    BOTTLING = ("Bottling", 7)
    QC = ("Quality Control", 8)
    READY = ("Ready for Release", 9)
    
    def __init__(self, display_name: str, order: int):
        self.display_name = display_name
        self.order = order


@dataclass
class Ingredient:
    """Single ingredient in a perfume formula."""
    name: str
    percentage: float
    note_type: Optional[NoteType] = None
    is_accord: bool = False
    expanded_from: Optional[str] = None
    cost_per_ml: float = 0.0
    
    @property
    def volume_ml(self, total_volume: float = 100.0) -> float:
        """Calculate volume in ml for given total volume."""
        return (self.percentage / 100.0) * total_volume


@dataclass
class Accord:
    """Pre-defined accord with constituent ingredients."""
    name: str
    ingredients: Dict[str, float]  # ingredient name -> percentage
    description: str = ""
    category: Optional[NoteType] = None
    
    def expand(self, target_percentage: float) -> List[Ingredient]:
        """Expand accord into constituent ingredients."""
        expanded = []
        for ing_name, ing_percent in self.ingredients.items():
            actual_percent = (target_percentage * ing_percent) / 100.0
            expanded.append(Ingredient(
                name=ing_name,
                percentage=actual_percent,
                note_type=self.category,
                is_accord=False,
                expanded_from=self.name
            ))
        return expanded


@dataclass
class Formula:
    """Complete perfume formula with ingredients and metadata."""
    name: str
    concentration: ConcentrationType
    target_volume_ml: float
    ingredients: List[Ingredient] = field(default_factory=list)
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    version: str = "1.0"
    creator: str = ""
    
    # Olfactory pyramid organization
    top_notes: List[Ingredient] = field(default_factory=list)
    heart_notes: List[Ingredient] = field(default_factory=list)
    base_notes: List[Ingredient] = field(default_factory=list)
    
    @property
    def total_percentage(self) -> float:
        """Sum of all ingredient percentages."""
        return sum(ing.percentage for ing in self.ingredients)
    
    @property
    def is_balanced(self) -> bool:
        """Check if formula totals 100% (within tolerance)."""
        return 99.9 <= self.total_percentage <= 100.1
    
    @property
    def fragrance_volume_ml(self) -> float:
        """Volume of pure fragrance compounds."""
        return self.target_volume_ml * (self.concentration.default_percent / 100.0)
    
    @property
    def alcohol_volume_ml(self) -> float:
        """Volume of alcohol needed."""
        return self.target_volume_ml - self.fragrance_volume_ml
    
    @property
    def pyramid_balance(self) -> Dict[str, float]:
        """Calculate percentage distribution across pyramid levels."""
        total = self.total_percentage
        if total == 0:
            return {"top": 0, "heart": 0, "base": 0}
        
        top_pct = sum(ing.percentage for ing in self.top_notes)
        heart_pct = sum(ing.percentage for ing in self.heart_notes)
        base_pct = sum(ing.percentage for ing in self.base_notes)
        
        return {
            "top": (top_pct / total) * 100,
            "heart": (heart_pct / total) * 100,
            "base": (base_pct / total) * 100
        }
    
    def get_ingredients_by_note(self, note_type: NoteType) -> List[Ingredient]:
        """Get all ingredients of a specific note type."""
        return [ing for ing in self.ingredients if ing.note_type == note_type]
    
    def calculate_cost(self) -> float:
        """Calculate total formula cost."""
        total = 0.0
        for ing in self.ingredients:
            total += ing.volume_ml(self.target_volume_ml) * ing.cost_per_ml
        return total


@dataclass
class MaturationRecord:
    """Track perfume maturation over time."""
    start_date: datetime
    expected_weeks: int
    notes: List[Tuple[datetime, str]] = field(default_factory=list)
    check_dates: List[datetime] = field(default_factory=list)
    
    @property
    def is_complete(self) -> bool:
        """Check if maturation period is complete."""
        elapsed = datetime.now() - self.start_date
        return elapsed.days >= (self.expected_weeks * 7)
    
    @property
    def progress_percent(self) -> float:
        """Calculate maturation progress. 0-100%"""
        elapsed = datetime.now() - self.start_date
        total_days = self.expected_weeks * 7
        if total_days == 0:
            return 100.0
        return min(100.0, (elapsed.days / total_days) * 100)
    
    @property
    def days_remaining(self) -> int:
        """Days until maturation complete."""
        elapsed = datetime.now() - self.start_date
        total_days = self.expected_weeks * 7
        remaining = total_days - elapsed.days
        return max(0, remaining)


@dataclass
class EvaluationScores:
    """Evaluation criteria for perfume assessment."""
    longevity: int = 3  # 1-5 scale
    sillage: int = 3
    balance: int = 3
    complexity: int = 3
    originality: int = 3
    commercial_potential: int = 3
    notes: str = ""
    evaluator: str = ""
    evaluated_at: Optional[datetime] = None
    
    @property
    def overall_score(self) -> float:
        """Calculate average score."""
        scores = [self.longevity, self.sillage, self.balance, 
                  self.complexity, self.originality, self.commercial_potential]
        return sum(scores) / len(scores)
    
    @property
    def rating(self) -> str:
        """Convert score to rating."""
        avg = self.overall_score
        if avg >= 4.5:
            return "Exceptional"
        elif avg >= 4.0:
            return "Excellent"
        elif avg >= 3.5:
            return "Very Good"
        elif avg >= 3.0:
            return "Good"
        elif avg >= 2.5:
            return "Fair"
        else:
            return "Needs Work"


@dataclass
class PerfumeBatch:
    """Complete perfume batch record with workflow tracking."""
    batch_id: str
    formula: Formula
    created_at: datetime = field(default_factory=datetime.now)
    
    # Workflow tracking
    current_stage: WorkflowStage = WorkflowStage.FORMULA_PREP
    stage_history: List[Tuple[WorkflowStage, datetime, str]] = field(default_factory=list)
    
    # Production data
    actual_volume_ml: float = 0.0
    vessel_id: str = ""
    storage_location: str = ""
    
    # Maturation
    maturation: Optional[MaturationRecord] = None
    
    # Evaluation
    evaluation: Optional[EvaluationScores] = None
    
    # QC
    qc_passed: bool = False
    qc_notes: str = ""
    qc_date: Optional[datetime] = None
    
    # Bottling
    bottles_produced: int = 0
    bottle_size_ml: float = 0.0
    
    @property
    def is_complete(self) -> bool:
        """Check if batch has reached final stage."""
        return self.current_stage == WorkflowStage.READY
    
    @property
    def days_in_production(self) -> int:
        """Days since batch creation."""
        return (datetime.now() - self.created_at).days
    
    def advance_stage(self, notes: str = ""):
        """Advance to next workflow stage."""
        self.stage_history.append((self.current_stage, datetime.now(), notes))
        
        # Find next stage
        stages = list(WorkflowStage)
        current_idx = stages.index(self.current_stage)
        if current_idx < len(stages) - 1:
            self.current_stage = stages[current_idx + 1]
    
    def get_stage_duration(self, stage: WorkflowStage) -> Optional[int]:
        """Get number of days spent in a specific stage."""
        entries = [(s, t, n) for s, t, n in self.stage_history if s == stage]
        if not entries:
            return None
        
        # Find when we entered and exited this stage
        entry_time = entries[0][1]
        
        # Find next stage entry
        next_entries = [(s, t, n) for s, t, n in self.stage_history 
                       if s.order > stage.order]
        if next_entries:
            exit_time = min(t for s, t, n in next_entries)
            return (exit_time - entry_time).days
        
        # Still in this stage
        return (datetime.now() - entry_time).days


# Pre-defined accord library (from perfume_recipe_builder_linux_gui.py)
ACCORD_LIBRARY: Dict[str, Accord] = {
    "WOODY_BASE": Accord(
        name="WOODY_BASE",
        ingredients={"Sandalwood": 50, "Cedarwood": 30, "Vetiver": 20},
        description="Rich woody foundation",
        category=NoteType.BASE
    ),
    "AMBER_BASE": Accord(
        name="AMBER_BASE",
        ingredients={"Labdanum": 40, "Vanilla": 30, "Benzoin": 20, "Patchouli": 10},
        description="Warm amber accord",
        category=NoteType.BASE
    ),
    "MUSK_BASE": Accord(
        name="MUSK_BASE",
        ingredients={"White Musk": 60, "Ambrette": 25, "Exaltolide": 15},
        description="Clean musk foundation",
        category=NoteType.BASE
    ),
    "CITRUS_TOP": Accord(
        name="CITRUS_TOP",
        ingredients={"Bergamot": 40, "Lemon": 35, "Grapefruit": 25},
        description="Bright citrus opening",
        category=NoteType.TOP
    ),
    "FLORAL_HEART": Accord(
        name="FLORAL_HEART",
        ingredients={"Rose": 40, "Jasmine": 35, "Ylang Ylang": 25},
        description="Classic floral bouquet",
        category=NoteType.HEART
    ),
    "SPICY_HEART": Accord(
        name="SPICY_HEART",
        ingredients={"Cardamom": 30, "Cinnamon": 25, "Clove": 20, "Nutmeg": 25},
        description="Warm spicy notes",
        category=NoteType.HEART
    ),
    "GREEN_TOP": Accord(
        name="GREEN_TOP",
        ingredients={"Galbanum": 40, "Green Notes": 35, "Fig Leaf": 25},
        description="Fresh green opening",
        category=NoteType.TOP
    ),
    "HERBAL_HEART": Accord(
        name="HERBAL_HEART",
        ingredients={"Lavender": 40, "Rosemary": 30, "Sage": 30},
        description="Aromatic herbal blend",
        category=NoteType.HEART
    ),
    "ORIENTAL_BASE": Accord(
        name="ORIENTAL_BASE",
        ingredients={"Vanilla": 35, "Amber": 30, "Sandalwood": 20, "Musk": 15},
        description="Rich oriental foundation",
        category=NoteType.BASE
    ),
    "GOURMAND_BASE": Accord(
        name="GOURMAND_BASE",
        ingredients={"Vanilla": 40, "Tonka Bean": 30, "Caramel": 20, "Cocoa": 10},
        description="Sweet gourmand base",
        category=NoteType.BASE
    ),
    "AQUATIC_TOP": Accord(
        name="AQUATIC_TOP",
        ingredients={"Calone": 40, "Sea Notes": 35, "Cucumber": 25},
        description="Fresh aquatic opening",
        category=NoteType.TOP
    ),
    "CHYPRE_BASE": Accord(
        name="CHYPRE_BASE",
        ingredients={"Oakmoss": 35, "Patchouli": 30, "Labdanum": 20, "Bergamot": 15},
        description="Classic chypre structure",
        category=NoteType.BASE
    ),
}


# Ingredient note classifications (common perfumery knowledge)
INGREDIENT_NOTES: Dict[str, NoteType] = {
    # Top notes
    "Bergamot": NoteType.TOP,
    "Lemon": NoteType.TOP,
    "Lime": NoteType.TOP,
    "Grapefruit": NoteType.TOP,
    "Orange": NoteType.TOP,
    "Mandarin": NoteType.TOP,
    "Neroli": NoteType.TOP,
    "Petitgrain": NoteType.TOP,
    "Mint": NoteType.TOP,
    "Basil": NoteType.TOP,
    "Galbanum": NoteType.TOP,
    "Green Notes": NoteType.TOP,
    "Fig Leaf": NoteType.TOP,
    "Calone": NoteType.TOP,
    "Sea Notes": NoteType.TOP,
    "Cucumber": NoteType.TOP,
    "Aldehydes": NoteType.TOP,
    "Ginger": NoteType.TOP,
    
    # Heart notes
    "Rose": NoteType.HEART,
    "Jasmine": NoteType.HEART,
    "Ylang Ylang": NoteType.HEART,
    "Tuberose": NoteType.HEART,
    "Gardenia": NoteType.HEART,
    "Lily of the Valley": NoteType.HEART,
    "Iris": NoteType.HEART,
    "Violet": NoteType.HEART,
    "Lavender": NoteType.HEART,
    "Rosemary": NoteType.HEART,
    "Sage": NoteType.HEART,
    "Geranium": NoteType.HEART,
    "Cardamom": NoteType.HEART,
    "Cinnamon": NoteType.HEART,
    "Clove": NoteType.HEART,
    "Nutmeg": NoteType.HEART,
    "Coriander": NoteType.HEART,
    "Black Pepper": NoteType.HEART,
    "Pink Pepper": NoteType.HEART,
    "Freesia": NoteType.HEART,
    "Magnolia": NoteType.HEART,
    "Peony": NoteType.HEART,
    "Chamomile": NoteType.HEART,
    "Immortelle": NoteType.HEART,
    "Hedione": NoteType.HEART,
    "Linalool": NoteType.HEART,
    "Citronellol": NoteType.HEART,
    "Geraniol": NoteType.HEART,
    
    # Base notes
    "Sandalwood": NoteType.BASE,
    "Cedarwood": NoteType.BASE,
    "Vetiver": NoteType.BASE,
    "Patchouli": NoteType.BASE,
    "Labdanum": NoteType.BASE,
    "Vanilla": NoteType.BASE,
    "Benzoin": NoteType.BASE,
    "Tonka Bean": NoteType.BASE,
    "Musk": NoteType.BASE,
    "White Musk": NoteType.BASE,
    "Ambrette": NoteType.BASE,
    "Exaltolide": NoteType.BASE,
    "Amber": NoteType.BASE,
    "Oakmoss": NoteType.BASE,
    "Caramel": NoteType.BASE,
    "Cocoa": NoteType.BASE,
    "Leather": NoteType.BASE,
    "Tobacco": NoteType.BASE,
    "Oud": NoteType.BASE,
    "Cashmeran": NoteType.BASE,
    "Iso E Super": NoteType.BASE,
    "Ambroxan": NoteType.BASE,
    "Civet": NoteType.BASE,
    "Castoreum": NoteType.BASE,
}


def get_note_for_ingredient(name: str) -> NoteType:
    """Get note classification for an ingredient."""
    return INGREDIENT_NOTES.get(name, NoteType.HEART)  # Default to heart


def get_maturation_weeks(concentration: ConcentrationType) -> int:
    """Get recommended maturation period for concentration type."""
    maturation_map = {
        ConcentrationType.PARFUM: 8,
        ConcentrationType.EDP: 6,
        ConcentrationType.EDT: 4,
        ConcentrationType.EDC: 2
    }
    return maturation_map.get(concentration, 4)
