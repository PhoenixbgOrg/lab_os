# -*- coding: utf-8 -*-
"""
Candle Domain Models
====================
Serious candle production data models supporting:
- Wax types with properties (fragrance load limits, cure times, temperatures)
- Wick types with sizing
- Vessel types
- Fragrance load calculations
- Pour and cure tracking
- 10-stage production workflow
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
from enum import Enum


class WaxType(Enum):
    """
    Candle wax types with production properties.
    
    Properties:
    - display_name: Human-readable name
    - category: soy, coconut, beeswax, paraffin, blend
    - min_fragrance_percent: Minimum recommended fragrance load
    - max_fragrance_percent: Maximum recommended fragrance load
    - cure_days: Recommended cure time
    - pour_temp_f: Recommended pour temperature (Fahrenheit)
    - melt_temp_f: Melting point temperature (Fahrenheit)
    """
    
    SOY_GOLDEN_464 = ("Soy Wax (Golden 464)", "soy", 6, 10, 14, 135, 185)
    SOY_GOLDEN_444 = ("Soy Wax (Golden 444)", "soy", 6, 10, 14, 135, 185)
    COCONUT_C3 = ("Coconut Wax (C-3)", "coconut", 6, 12, 14, 185, 185)
    COCONUT_ECO = ("Coconut Wax (EcoSoya)", "coconut", 6, 12, 14, 180, 185)
    BEESWHITE = ("White Beeswax", "beeswax", 3, 5, 10, 155, 145)
    BEESYELLOW = ("Yellow Beeswax", "beeswax", 3, 5, 10, 155, 145)
    PARAFFIN_4627 = ("Paraffin (IGI 4627)", "paraffin", 6, 12, 5, 170, 135)
    PARAFFIN_4630 = ("Paraffin (IGI 4630)", "paraffin", 6, 12, 5, 170, 135)
    PARA_SOY_50_50 = ("Para-Soy Blend (50/50)", "blend", 6, 10, 7, 155, 140)
    CUSTOM_BLEND = ("Custom Blend", "blend", 6, 10, 10, 150, 140)
    
    def __init__(self, display_name: str, category: str, min_fragrance: int, 
                 max_fragrance: int, cure_days: int, pour_temp_f: int, melt_temp_f: int):
        self.display_name = display_name
        self.category = category
        self.min_fragrance_percent = min_fragrance
        self.max_fragrance_percent = max_fragrance
        self.cure_days = cure_days
        self.pour_temp_f = pour_temp_f
        self.melt_temp_f = melt_temp_f
    
    @property
    def pour_temp_c(self) -> float:
        """Get pour temperature in Celsius."""
        return (self.pour_temp_f - 32) * 5 / 9
    
    @property
    def melt_temp_c(self) -> float:
        """Get melt temperature in Celsius."""
        return (self.melt_temp_f - 32) * 5 / 9


class WickType(Enum):
    """
    Candle wick types with sizing information.
    
    Properties:
    - display_name: Human-readable name
    - material: cotton, wood, hemp
    - min_diameter_in: Minimum recommended vessel diameter (inches)
    - max_diameter_in: Maximum recommended vessel diameter (inches)
    - size_category: small, medium, large classification
    """
    
    # Cotton wicks (CD series)
    CD_4 = ("CD-4", "cotton", 2.0, 2.5, "small")
    CD_6 = ("CD-6", "cotton", 2.5, 3.0, "small-medium")
    CD_8 = ("CD-8", "cotton", 3.0, 3.5, "medium")
    CD_10 = ("CD-10", "cotton", 3.5, 4.0, "medium-large")
    CD_12 = ("CD-12", "cotton", 4.0, 4.5, "large")
    CD_14 = ("CD-14", "cotton", 4.5, 5.0, "extra-large")
    
    # ECO wicks
    ECO_4 = ("ECO-4", "cotton", 2.0, 2.5, "small")
    ECO_6 = ("ECO-6", "cotton", 2.5, 3.0, "small-medium")
    ECO_8 = ("ECO-8", "cotton", 3.0, 3.5, "medium")
    ECO_10 = ("ECO-10", "cotton", 3.5, 4.0, "medium-large")
    ECO_12 = ("ECO-12", "cotton", 4.0, 4.5, "large")
    
    # LX wicks
    LX_14 = ("LX-14", "cotton", 2.0, 2.5, "small")
    LX_16 = ("LX-16", "cotton", 2.5, 3.0, "small-medium")
    LX_18 = ("LX-18", "cotton", 3.0, 3.5, "medium")
    LX_20 = ("LX-20", "cotton", 3.5, 4.0, "medium-large")
    LX_22 = ("LX-22", "cotton", 4.0, 4.5, "large")
    
    # Wood wicks
    WOOD_0_5 = ("Wood Wick 0.5\"", "wood", 2.0, 2.75, "small")
    WOOD_0_75 = ("Wood Wick 0.75\"", "wood", 2.75, 3.5, "medium")
    WOOD_1_0 = ("Wood Wick 1.0\"", "wood", 3.5, 4.5, "large")
    WOOD_1_25 = ("Wood Wick 1.25\"", "wood", 4.5, 5.5, "extra-large")
    
    # Hemp wicks
    HEMP_100 = ("Hemp Wick #100", "hemp", 2.0, 2.5, "small")
    HEMP_200 = ("Hemp Wick #200", "hemp", 2.5, 3.0, "small-medium")
    HEMP_300 = ("Hemp Wick #300", "hemp", 3.0, 3.5, "medium")
    
    def __init__(self, display_name: str, material: str, min_diameter_in: float, 
                 max_diameter_in: float, size_category: str):
        self.display_name = display_name
        self.material = material
        self.min_diameter_in = min_diameter_in
        self.max_diameter_in = max_diameter_in
        self.size_category = size_category
    
    def is_suitable_for(self, vessel_diameter_in: float) -> bool:
        """Check if wick is suitable for vessel diameter."""
        return self.min_diameter_in <= vessel_diameter_in <= self.max_diameter_in


class VesselType(Enum):
    """
    Candle vessel/container types.
    
    Properties:
    - display_name: Human-readable name
    - category: jar, tin, mold, votive
    - capacity_oz: Typical capacity in ounces
    - diameter_in: Vessel diameter in inches
    - height_in: Vessel height in inches
    """
    
    # Jars
    JAR_4_OZ = ("4 oz Jar", "jar", 4, 2.25, 2.0)
    JAR_6_OZ = ("6 oz Jar", "jar", 6, 2.5, 2.25)
    JAR_8_OZ = ("8 oz Jar", "jar", 8, 2.75, 2.5)
    JAR_9_OZ = ("9 oz Jar", "jar", 9, 3.0, 2.75)
    JAR_12_OZ = ("12 oz Jar", "jar", 12, 3.25, 3.0)
    JAR_16_OZ = ("16 oz Jar", "jar", 16, 3.5, 3.5)
    
    # Tins
    TIN_4_OZ = ("4 oz Tin", "tin", 4, 2.5, 1.75)
    TIN_6_OZ = ("6 oz Tin", "tin", 6, 2.75, 2.0)
    TIN_8_OZ = ("8 oz Tin", "tin", 8, 3.0, 2.25)
    TIN_12_OZ = ("12 oz Tin", "tin", 12, 3.5, 2.5)
    
    # Votives
    VOTIVE_2_OZ = ("2 oz Votive", "votive", 2, 1.75, 2.0)
    VOTIVE_3_OZ = ("3 oz Votive", "votive", 3, 2.0, 2.25)
    
    # Pillar molds
    MOLD_3_INCH = ("3\" Pillar Mold", "mold", 0, 3.0, 4.0)
    MOLD_4_INCH = ("4\" Pillar Mold", "mold", 0, 4.0, 6.0)
    
    # Custom
    CUSTOM = ("Custom Vessel", "custom", 0, 0, 0)
    
    def __init__(self, display_name: str, category: str, capacity_oz: int, 
                 diameter_in: float, height_in: float):
        self.display_name = display_name
        self.category = category
        self.capacity_oz = capacity_oz
        self.diameter_in = diameter_in
        self.height_in = height_in
    
    @property
    def capacity_ml(self) -> int:
        """Get capacity in milliliters."""
        return int(self.capacity_oz * 29.57)
    
    @property
    def diameter_mm(self) -> float:
        """Get diameter in millimeters."""
        return self.diameter_in * 25.4


class CandleWorkflowStage(Enum):
    """
    10-stage candle production workflow.
    
    Each stage has:
    - display_name: Human-readable name
    - order: Stage sequence number
    - description: What happens in this stage
    """
    
    MATERIALS_PREPARED = ("Materials Prepared", 1, "Gather all materials, check stock")
    WAX_MEASURED = ("Wax Measured", 2, "Weigh wax, prepare double boiler")
    FRAGRANCE_PREPARED = ("Fragrance/Additives Ready", 3, "Measure FO, prepare colorants")
    MELT_COMPLETE = ("Melt Complete", 4, "Wax fully melted, check temperature")
    POUR_COMPLETE = ("Pour Complete", 5, "Poured at correct temperature")
    COOL_SET = ("Cool/Set", 6, "Candles cooling, do not disturb")
    CURE_REST = ("Cure/Rest", 7, "Curing period - critical for scent throw")
    WICK_TRIM = ("Wick Trim/Finishing", 8, "Trim wicks, clean vessels")
    QC = ("Quality Control", 9, "Visual inspection, test burn")
    PACKAGING = ("Packaging", 10, "Label, box, prepare for sale")
    READY = ("Ready for Release", 11, "Approved for sale")
    
    def __init__(self, display_name: str, order: int, description: str):
        self.display_name = display_name
        self.order = order
        self.description = description


@dataclass
class CandleFormula:
    """
    Complete candle formula with wax, fragrance, and wick specifications.
    """
    name: str
    wax_type: WaxType
    fragrance_load_percent: float  # Typically 6-12%
    fragrance_name: str
    wick_type: Optional[WickType] = None
    vessel_type: Optional[VesselType] = None
    
    # Optional specifications
    colorant: Optional[str] = None
    additives: List[str] = field(default_factory=list)
    description: str = ""
    
    # Batch sizing
    target_weight_g: float = 200.0  # Per candle (wax + fragrance)
    vessel_count: int = 1
    
    # Cost tracking
    wax_cost_per_kg: float = 0.0
    fragrance_cost_per_kg: float = 0.0
    vessel_cost_each: float = 0.0
    wick_cost_each: float = 0.0
    
    @property
    def wax_weight_g(self) -> float:
        """Calculate wax weight for batch."""
        total = self.target_weight_g * self.vessel_count
        fragrance = total * (self.fragrance_load_percent / 100)
        return total - fragrance
    
    @property
    def fragrance_weight_g(self) -> float:
        """Calculate fragrance oil weight for batch."""
        total = self.target_weight_g * self.vessel_count
        return total * (self.fragrance_load_percent / 100)
    
    @property
    def batch_total_weight_g(self) -> float:
        """Total batch weight (wax + fragrance)."""
        return self.target_weight_g * self.vessel_count
    
    @property
    def per_candle_wax_g(self) -> float:
        """Wax weight per candle."""
        return self.wax_weight_g / self.vessel_count
    
    @property
    def per_candle_fragrance_g(self) -> float:
        """Fragrance weight per candle."""
        return self.fragrance_weight_g / self.vessel_count
    
    @property
    def estimated_burn_time_hours(self) -> int:
        """
        Estimate burn time based on wax and vessel.
        
        Rough guide:
        - Soy: 1 oz = 6-7 hours
        - Coconut: 1 oz = 7-8 hours
        - Beeswax: 1 oz = 8-9 hours
        - Paraffin: 1 oz = 5-6 hours
        """
        oz_per_candle = self.target_weight_g / 28.35
        
        rates = {
            "soy": 6.5,
            "coconut": 7.5,
            "beeswax": 8.5,
            "paraffin": 5.5,
            "blend": 6.5
        }
        
        rate = rates.get(self.wax_type.category, 6.0)
        
        # Adjust for vessel diameter (wider = faster burn)
        if self.vessel_type:
            if self.vessel_type.diameter_in > 3.5:
                rate *= 0.9
            elif self.vessel_type.diameter_in < 2.5:
                rate *= 1.1
        
        return int(oz_per_candle * rate)
    
    @property
    def cure_days(self) -> int:
        """Get cure time based on wax type."""
        return self.wax_type.cure_days
    
    @property
    def recommended_pour_temp_f(self) -> int:
        """Get recommended pour temperature."""
        return self.wax_type.pour_temp_f
    
    def validate_fragrance_load(self) -> Tuple[bool, str]:
        """Validate fragrance load is within wax limits."""
        min_pct = self.wax_type.min_fragrance_percent
        max_pct = self.wax_type.max_fragrance_percent
        
        if self.fragrance_load_percent < min_pct:
            return False, f"Fragrance load {self.fragrance_load_percent}% below minimum {min_pct}%"
        if self.fragrance_load_percent > max_pct:
            return False, f"Fragrance load {self.fragrance_load_percent}% exceeds maximum {max_pct}%"
        return True, "Valid"
    
    def recommend_wicks(self) -> List[WickType]:
        """Recommend wick types based on vessel diameter."""
        if not self.vessel_type or self.vessel_type.diameter_in == 0:
            return []
        
        recommendations = []
        for wick in WickType:
            if wick.is_suitable_for(self.vessel_type.diameter_in):
                recommendations.append(wick)
        
        return recommendations[:3]  # Top 3 recommendations
    
    def calculate_costs(self) -> Dict[str, float]:
        """Calculate batch costs."""
        wax_cost = (self.wax_weight_g / 1000) * self.wax_cost_per_kg
        fragrance_cost = (self.fragrance_weight_g / 1000) * self.fragrance_cost_per_kg
        vessel_cost = self.vessel_count * self.vessel_cost_each
        wick_cost = self.vessel_count * self.wick_cost_each
        
        materials_total = wax_cost + fragrance_cost + vessel_cost + wick_cost
        overhead = materials_total * 0.15  # 15% overhead
        total = materials_total + overhead
        
        return {
            "wax": wax_cost,
            "fragrance": fragrance_cost,
            "vessels": vessel_cost,
            "wicks": wick_cost,
            "materials_total": materials_total,
            "overhead": overhead,
            "total": total,
            "per_candle": total / self.vessel_count if self.vessel_count > 0 else 0
        }


@dataclass
class CureRecord:
    """Track candle cure period."""
    
    start_date: datetime
    expected_days: int
    notes: List[Tuple[datetime, str]] = field(default_factory=list)
    
    def add_note(self, note: str):
        """Add a note to the cure record."""
        self.notes.append((datetime.now(), note))
    
    @property
    def is_complete(self) -> bool:
        """Check if cure period is complete."""
        elapsed = datetime.now() - self.start_date
        return elapsed.days >= self.expected_days
    
    @property
    def progress_percent(self) -> float:
        """Calculate cure progress 0-100%."""
        elapsed = datetime.now() - self.start_date
        if self.expected_days == 0:
            return 100.0
        return min(100.0, (elapsed.days / self.expected_days) * 100)
    
    @property
    def days_remaining(self) -> int:
        """Days until cure complete."""
        elapsed = datetime.now() - self.start_date
        remaining = self.expected_days - elapsed.days
        return max(0, remaining)
    
    @property
    def can_burn(self) -> bool:
        """Check if candle is ready to burn."""
        return self.is_complete
    
    @property
    def status_text(self) -> str:
        """Get human-readable cure status."""
        if self.is_complete:
            return f"Cure complete ({self.expected_days} days)"
        return f"Curing: {self.progress_percent:.0f}% ({self.days_remaining} days left)"


@dataclass
class CandleBatch:
    """
    Candle batch with complete production tracking.
    """
    batch_id: str
    formula: CandleFormula
    created_at: datetime = field(default_factory=datetime.now)
    
    # Operator
    operator: str = ""
    
    # Individual vessel tracking (optional)
    vessel_ids: List[str] = field(default_factory=list)
    
    # Workflow tracking
    current_stage: CandleWorkflowStage = CandleWorkflowStage.MATERIALS_PREPARED
    stage_history: List[Tuple[CandleWorkflowStage, datetime, str]] = field(default_factory=list)
    
    # Temperature data (Fahrenheit)
    melt_temperature: Optional[float] = None
    pour_temperature: Optional[float] = None
    room_temperature: Optional[float] = None
    
    # Timing
    melt_start_time: Optional[datetime] = None
    melt_complete_time: Optional[datetime] = None
    pour_time: Optional[datetime] = None
    cool_complete_time: Optional[datetime] = None
    
    # Cure tracking
    cure_record: Optional[CureRecord] = None
    
    # QC data
    qc_passed: bool = False
    qc_notes: str = ""
    qc_date: Optional[datetime] = None
    qc_inspector: str = ""
    
    # Burn test data
    actual_burn_time: Optional[int] = None  # Minutes tested
    hot_throw_score: Optional[int] = None  # 1-5
    cold_throw_score: Optional[int] = None  # 1-5
    melt_pool_diameter_in: Optional[float] = None
    soot_level: Optional[str] = None  # none, low, medium, high
    
    @property
    def is_complete(self) -> bool:
        """Check if batch has reached final stage."""
        return self.current_stage == CandleWorkflowStage.READY
    
    @property
    def days_in_production(self) -> int:
        """Days since batch creation."""
        return (datetime.now() - self.created_at).days
    
    @property
    def can_start_cure(self) -> bool:
        """Check if batch is ready to start curing."""
        return self.current_stage.order >= CandleWorkflowStage.COOL_SET.order
    
    @property
    def can_burn(self) -> bool:
        """Check if candles are ready to burn."""
        if not self.cure_record:
            return False
        return self.cure_record.can_burn
    
    def advance_stage(self, notes: str = ""):
        """Advance to next workflow stage."""
        self.stage_history.append((self.current_stage, datetime.now(), notes))
        
        stages = list(CandleWorkflowStage)
        current_idx = stages.index(self.current_stage)
        if current_idx < len(stages) - 1:
            self.current_stage = stages[current_idx + 1]
    
    def start_cure(self) -> bool:
        """Start cure period. Returns True if started successfully."""
        if not self.can_start_cure:
            return False
        
        self.cure_record = CureRecord(
            start_date=datetime.now(),
            expected_days=self.formula.cure_days
        )
        return True
    
    def record_qc(self, passed: bool, notes: str = "", inspector: str = "",
                  hot_throw: int = None, cold_throw: int = None):
        """Record quality control results."""
        self.qc_passed = passed
        self.qc_notes = notes
        self.qc_inspector = inspector
        self.qc_date = datetime.now()
        
        if hot_throw is not None:
            self.hot_throw_score = hot_throw
        if cold_throw is not None:
            self.cold_throw_score = cold_throw
    
    def get_stage_duration(self, stage: CandleWorkflowStage) -> Optional[int]:
        """Get number of hours spent in a specific stage."""
        entries = [(s, t, n) for s, t, n in self.stage_history if s == stage]
        if not entries:
            return None
        
        entry_time = entries[0][1]
        
        # Find next stage entry
        next_entries = [(s, t, n) for s, t, n in self.stage_history 
                       if s.order > stage.order]
        if next_entries:
            exit_time = min(t for s, t, n in next_entries)
            hours = (exit_time - entry_time).total_seconds() / 3600
            return int(hours)
        
        # Still in this stage
        hours = (datetime.now() - entry_time).total_seconds() / 3600
        return int(hours)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert batch to dictionary for serialization."""
        return {
            "batch_id": self.batch_id,
            "product_type": "candle",
            "created_at": self.created_at.isoformat(),
            "operator": self.operator,
            "formula": {
                "name": self.formula.name,
                "wax_type": self.formula.wax_type.name,
                "fragrance_name": self.formula.fragrance_name,
                "fragrance_load_percent": self.formula.fragrance_load_percent,
                "target_weight_g": self.formula.target_weight_g,
                "vessel_count": self.formula.vessel_count,
            },
            "current_stage": self.current_stage.display_name,
            "temperatures": {
                "melt_f": self.melt_temperature,
                "pour_f": self.pour_temperature,
                "room_f": self.room_temperature,
            },
            "cure": {
                "started": self.cure_record.start_date.isoformat() if self.cure_record else None,
                "expected_days": self.formula.cure_days,
                "progress_percent": self.cure_record.progress_percent if self.cure_record else 0,
                "is_complete": self.cure_record.is_complete if self.cure_record else False,
            },
            "qc": {
                "passed": self.qc_passed,
                "date": self.qc_date.isoformat() if self.qc_date else None,
                "hot_throw": self.hot_throw_score,
                "cold_throw": self.cold_throw_score,
            }
        }


# Helper functions

def get_recommended_wicks(vessel_diameter_in: float) -> List[WickType]:
    """Get recommended wick types for vessel diameter."""
    recommendations = []
    for wick in WickType:
        if wick.is_suitable_for(vessel_diameter_in):
            recommendations.append(wick)
    return recommendations


def calculate_fragrance_weights(
    vessel_count: int,
    target_weight_g: float,
    fragrance_load_percent: float
) -> Dict[str, float]:
    """
    Calculate wax and fragrance weights for batch.
    
    Args:
        vessel_count: Number of candles
        target_weight_g: Final weight per candle (wax + FO)
        fragrance_load_percent: FO percentage (6-12% typical)
    
    Returns:
        Dict with wax_g, fragrance_g, total_g, per_candle_g
    """
    total_batch_g = vessel_count * target_weight_g
    fragrance_g = total_batch_g * (fragrance_load_percent / 100)
    wax_g = total_batch_g - fragrance_g
    
    return {
        "wax_g": wax_g,
        "fragrance_g": fragrance_g,
        "total_g": total_batch_g,
        "per_candle_g": target_weight_g,
        "fragrance_percent": fragrance_load_percent,
        "per_candle_wax_g": wax_g / vessel_count,
        "per_candle_fragrance_g": fragrance_g / vessel_count,
    }


def estimate_burn_time(
    wax_weight_g: float,
    wax_category: str,
    vessel_diameter_in: float = 3.0
) -> int:
    """
    Estimate candle burn time in hours.
    
    Args:
        wax_weight_g: Weight of wax per candle
        wax_category: soy, coconut, beeswax, paraffin, blend
        vessel_diameter_in: Vessel diameter in inches
    
    Returns:
        Estimated burn time in hours
    """
    oz = wax_weight_g / 28.35
    
    rates = {
        "soy": 6.5,
        "coconut": 7.5,
        "beeswax": 8.5,
        "paraffin": 5.5,
        "blend": 6.5
    }
    
    rate = rates.get(wax_category, 6.0)
    
    # Adjust for vessel diameter
    if vessel_diameter_in > 3.5:
        rate *= 0.9
    elif vessel_diameter_in < 2.5:
        rate *= 1.1
    
    return int(oz * rate)
