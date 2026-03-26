# Candle Data and Workflow Specification

**Version:** 1.0  
**Date:** 2026-03-26  
**Purpose:** Define candle-specific data models and production workflow

---

## Domain Models

### WaxType Enum

```python
class WaxType(Enum):
    """Candle wax types with properties."""
    
    SOY_GOLDEN_464 = ("Soy Wax (Golden 464)", "soy", 6, 10, 14, 125, 185)
    SOY_GOLDEN_444 = ("Soy Wax (Golden 444)", "soy", 6, 10, 14, 125, 185)
    COCONUT_C3 = ("Coconut Wax (C-3)", "coconut", 6, 12, 14, 180, 185)
    BEESWHITE = ("White Beeswax", "beeswax", 3, 5, 10, 150, 145)
    BEESYELLOW = ("Yellow Beeswax", "beeswax", 3, 5, 10, 150, 145)
    PARAFFIN_4627 = ("Paraffin (IGI 4627)", "paraffin", 6, 12, 5, 170, 135)
    PARAFFIN_4630 = ("Paraffin (IGI 4630)", "paraffin", 6, 12, 5, 170, 135)
    PARA_SOY_50_50 = ("Para-Soy Blend (50/50)", "blend", 6, 10, 7, 150, 140)
    CUSTOM_BLEND = ("Custom Blend", "blend", 6, 10, 10, 150, 140)
    
    def __init__(self, display_name, category, min_fragrance, max_fragrance, 
                 cure_days, pour_temp_f, melt_temp_f):
        self.display_name = display_name
        self.category = category
        self.min_fragrance_percent = min_fragrance
        self.max_fragrance_percent = max_fragrance
        self.cure_days = cure_days
        self.pour_temp_f = pour_temp_f
        self.melt_temp_f = melt_temp_f
```

**Wax Properties Reference:**

| Wax | Category | Min FO% | Max FO% | Cure Days | Pour °F | Melt °F |
|-----|----------|---------|---------|-----------|---------|---------|
| Soy 464 | soy | 6% | 10% | 14 | 125-145 | 185 |
| Soy 444 | soy | 6% | 10% | 14 | 125-145 | 185 |
| Coconut C-3 | coconut | 6% | 12% | 14 | 180-190 | 185 |
| White Beeswax | beeswax | 3% | 5% | 10 | 150-160 | 145 |
| Paraffin 4627 | paraffin | 6% | 12% | 5 | 160-180 | 135 |
| Para-Soy 50/50 | blend | 6% | 10% | 7 | 150-160 | 140 |

---

### WickType Enum

```python
class WickType(Enum):
    """Candle wick types and sizes."""
    
    # Cotton wicks (CD series)
    CD_4 = ("CD-4", "cotton", 2.0, 2.5, "small")
    CD_6 = ("CD-6", "cotton", 2.5, 3.0, "small-medium")
    CD_8 = ("CD-8", "cotton", 3.0, 3.5, "medium")
    CD_10 = ("CD-10", "cotton", 3.5, 4.0, "medium-large")
    CD_12 = ("CD-12", "cotton", 4.0, 4.5, "large")
    
    # ECO wicks
    ECO_4 = ("ECO-4", "cotton", 2.0, 2.5, "small")
    ECO_6 = ("ECO-6", "cotton", 2.5, 3.0, "small-medium")
    ECO_8 = ("ECO-8", "cotton", 3.0, 3.5, "medium")
    ECO_10 = ("ECO-10", "cotton", 3.5, 4.0, "medium-large")
    
    # LX wicks
    LX_14 = ("LX-14", "cotton", 2.0, 2.5, "small")
    LX_16 = ("LX-16", "cotton", 2.5, 3.0, "small-medium")
    LX_18 = ("LX-18", "cotton", 3.0, 3.5, "medium")
    LX_20 = ("LX-20", "cotton", 3.5, 4.0, "medium-large")
    
    # Wood wicks
    WOOD_0_5 = ("Wood Wick 0.5\"", "wood", 2.0, 2.75, "small")
    WOOD_0_75 = ("Wood Wick 0.75\"", "wood", 2.75, 3.5, "medium")
    WOOD_1_0 = ("Wood Wick 1.0\"", "wood", 3.5, 4.5, "large")
    
    def __init__(self, display_name, material, min_diameter, max_diameter, size_category):
        self.display_name = display_name
        self.material = material
        self.min_diameter_in = min_diameter
        self.max_diameter_in = max_diameter
        self.size_category = size_category
```

**Wick Sizing Chart:**

| Vessel Diameter | CD Wick | ECO Wick | LX Wick | Wood Wick |
|-----------------|---------|----------|---------|-----------|
| 2.0-2.5" | CD-4 | ECO-4 | LX-14 | 0.5" |
| 2.5-3.0" | CD-6 | ECO-6 | LX-16 | - |
| 3.0-3.5" | CD-8 | ECO-8 | LX-18 | 0.75" |
| 3.5-4.0" | CD-10 | ECO-10 | LX-20 | - |
| 4.0-4.5" | CD-12 | - | - | 1.0" |

---

### VesselType Enum

```python
class VesselType(Enum):
    """Candle vessel/container types."""
    
    # Jars
    JAR_4_OZ = ("4 oz Jar", "jar", 4, 2.5, 2.0)
    JAR_8_OZ = ("8 oz Jar", "jar", 8, 3.0, 2.5)
    JAR_12_OZ = ("12 oz Jar", "jar", 12, 3.5, 3.0)
    JAR_16_OZ = ("16 oz Jar", "jar", 16, 4.0, 3.5)
    
    # Tins
    TIN_4_OZ = ("4 oz Tin", "tin", 4, 2.5, 1.8)
    TIN_6_OZ = ("6 oz Tin", "tin", 6, 2.75, 2.0)
    TIN_8_OZ = ("8 oz Tin", "tin", 8, 3.0, 2.25)
    
    # Molds
    MOLD_3_INCH = ("3\" Pillar Mold", "mold", 0, 3.0, 0)
    MOLD_4_INCH = ("4\" Pillar Mold", "mold", 0, 4.0, 0)
    
    # Custom
    CUSTOM = ("Custom Vessel", "custom", 0, 0, 0)
    
    def __init__(self, display_name, category, capacity_oz, diameter_in, height_in):
        self.display_name = display_name
        self.category = category
        self.capacity_oz = capacity_oz
        self.diameter_in = diameter_in
        self.height_in = height_in
```

---

### CandleFormula Dataclass

```python
@dataclass
class CandleFormula:
    """Complete candle formula with wax, fragrance, and wick."""
    
    name: str
    wax_type: WaxType
    fragrance_load_percent: float  # Typically 6-12%
    fragrance_name: str
    wick_type: WickType
    vessel_type: VesselType
    
    # Optional
    colorant: Optional[str] = None
    additives: List[str] = field(default_factory=list)
    description: str = ""
    
    # Calculated properties
    target_weight_g: float = 200.0  # Per candle
    vessel_count: int = 1
    
    @property
    def wax_weight_g(self) -> float:
        """Calculate wax weight for formula."""
        total = self.target_weight_g * self.vessel_count
        fragrance = total * (self.fragrance_load_percent / 100)
        return total - fragrance
    
    @property
    def fragrance_weight_g(self) -> float:
        """Calculate fragrance oil weight."""
        total = self.target_weight_g * self.vessel_count
        return total * (self.fragrance_load_percent / 100)
    
    @property
    def batch_total_weight_g(self) -> float:
        """Total batch weight."""
        return self.target_weight_g * self.vessel_count
    
    @property
    def estimated_burn_time_hours(self) -> int:
        """Estimate burn time based on wax and vessel."""
        # Rough estimate: 1 oz = 5-7 hours
        oz_per_candle = self.target_weight_g / 28.35
        return int(oz_per_candle * 6)
    
    @property
    def cure_days(self) -> int:
        """Get cure time based on wax type."""
        return self.wax_type.cure_days
    
    def validate_fragrance_load(self) -> Tuple[bool, str]:
        """Validate fragrance load is within wax limits."""
        min_pct = self.wax_type.min_fragrance_percent
        max_pct = self.wax_type.max_fragrance_percent
        
        if self.fragrance_load_percent < min_pct:
            return False, f"Fragrance load {self.fragrance_load_percent}% below minimum {min_pct}%"
        if self.fragrance_load_percent > max_pct:
            return False, f"Fragrance load {self.fragrance_load_percent}% exceeds maximum {max_pct}%"
        return True, "Valid"
```

---

### CandleBatch Dataclass

```python
@dataclass
class CandleBatch:
    """Candle batch with production tracking."""
    
    batch_id: str
    formula: CandleFormula
    created_at: datetime = field(default_factory=datetime.now)
    
    # Production data
    operator: str = ""
    vessel_ids: List[str] = field(default_factory=list)  # Individual vessel tracking
    
    # Workflow tracking
    current_stage: CandleWorkflowStage = CandleWorkflowStage.MATERIALS_PREPARED
    stage_history: List[Tuple[CandleWorkflowStage, datetime, str]] = field(default_factory=list)
    
    # Temperature data (°F)
    melt_temperature: Optional[float] = None
    pour_temperature: Optional[float] = None
    room_temperature: Optional[float] = None
    
    # Timing
    melt_start_time: Optional[datetime] = None
    pour_time: Optional[datetime] = None
    cool_complete_time: Optional[datetime] = None
    
    # Cure tracking
    cure_record: Optional[CureRecord] = None
    
    # QC data
    qc_passed: bool = False
    qc_notes: str = ""
    qc_date: Optional[datetime] = None
    
    # Burn test data
    actual_burn_time: Optional[int] = None
    hot_throw_score: Optional[int] = None  # 1-5
    cold_throw_score: Optional[int] = None  # 1-5
    
    @property
    def is_complete(self) -> bool:
        """Check if batch has reached final stage."""
        return self.current_stage == CandleWorkflowStage.READY
    
    @property
    def days_in_production(self) -> int:
        """Days since batch creation."""
        return (datetime.now() - self.created_at).days
    
    def advance_stage(self, notes: str = ""):
        """Advance to next workflow stage."""
        self.stage_history.append((self.current_stage, datetime.now(), notes))
        
        stages = list(CandleWorkflowStage)
        current_idx = stages.index(self.current_stage)
        if current_idx < len(stages) - 1:
            self.current_stage = stages[current_idx + 1]
    
    def start_cure(self):
        """Start cure period."""
        self.cure_record = CureRecord(
            start_date=datetime.now(),
            expected_days=self.formula.cure_days
        )
```

---

### CureRecord Dataclass

```python
@dataclass
class CureRecord:
    """Track candle cure period."""
    
    start_date: datetime
    expected_days: int
    notes: List[Tuple[datetime, str]] = field(default_factory=list)
    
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
```

---

## Production Workflow

### CandleWorkflowStage Enum

```python
class CandleWorkflowStage(Enum):
    """10-stage candle production workflow."""
    
    MATERIALS_PREPARED = ("Materials Prepared", 1, "Gather all materials, check stock")
    WAX_MEASURED = ("Wax Measured", 2, "Weigh wax, prepare double boiler")
    FRAGRANCE_PREPARED = ("Fragrance/Additives Ready", 3, "Measure FO, prepare colorants")
    MELT_COMPLETE = ("Melt Complete", 4, "Wax fully melted, check temp")
    POUR_COMPLETE = ("Pour Complete", 5, "Poured at correct temperature")
    COOL_SET = ("Cool/Set", 6, "Candles cooling, do not disturb")
    CURE_REST = ("Cure/Rest", 7, "Curing period - critical for scent throw")
    WICK_TRIM = ("Wick Trim/Finishing", 8, "Trim wicks, clean vessels")
    QC = ("Quality Control", 9, "Visual inspection, test burn")
    PACKAGING = ("Packaging", 10, "Label, box, prepare for sale")
    READY = ("Ready for Release", 11, "Approved for sale")
    
    def __init__(self, display_name, order, description):
        self.display_name = display_name
        self.order = order
        self.description = description
```

---

### Workflow Stage Details

#### Stage 1: Materials Prepared
**Activities:**
- Gather wax, fragrance, wicks, vessels
- Check stock levels
- Prepare workspace
- Pre-wick vessels (if needed)

**Data Captured:**
- Operator name
- Materials batch numbers
- Workspace temperature

**Validation:**
- All materials available
- Wax not expired
- Fragrance oil flash point known

---

#### Stage 2: Wax Measured
**Activities:**
- Weigh wax for batch size
- Account for fragrance load
- Prepare double boiler or melter

**Calculations:**
```
Wax Needed (g) = (Target Weight × Vessel Count) / (1 + Fragrance Load%)

Example:
- Target: 200g per candle
- Vessels: 6
- FO Load: 8%
- Wax = (200 × 6) / 1.08 = 1111g
- FO = 1111 × 0.08 = 89g
- Total = 1200g
```

**Data Captured:**
- Wax weight
- Wax lot number

---

#### Stage 3: Fragrance/Additives Ready
**Activities:**
- Measure fragrance oil
- Prepare colorants (if used)
- Prepare additives (vybar, stearic, etc.)

**Data Captured:**
- Fragrance oil weight
- Fragrance lot number
- Colorant used
- Additives used

**Validation:**
- Fragrance load within wax limits
- Flash point noted for safety

---

#### Stage 4: Melt Complete
**Activities:**
- Melt wax to recommended temperature
- Monitor with thermometer
- Add colorants (if used)

**Target Temperatures:**
| Wax | Melt Temp | Add FO At |
|-----|-----------|-----------|
| Soy 464 | 185°F | 180-185°F |
| Coconut | 185°F | 180-185°F |
| Beeswax | 145-147°F | 150-160°F |
| Paraffin | 130-140°F | 160-180°F |

**Data Captured:**
- Melt start time
- Melt complete time
- Wax temperature

**Validation:**
- Wax fully melted (no chunks)
- Temperature within range

---

#### Stage 5: Pour Complete
**Activities:**
- Remove from heat
- Add fragrance oil at correct temp
- Stir gently for 2 minutes
- Pour into vessels at pour temperature

**Critical:**
- Add FO at correct temp (varies by wax)
- Stir 2 minutes for binding
- Pour immediately after adding FO

**Data Captured:**
- Pour temperature
- Pour time
- Room temperature
- Any observations

**Validation:**
- Pour temp within wax specifications
- No fragrance separation

---

#### Stage 6: Cool/Set
**Activities:**
- Let candles cool undisturbed
- Avoid moving vessels
- Cool at room temperature

**Timing:**
- Initial set: 2-4 hours
- Full hardening: 12-24 hours

**Data Captured:**
- Cool start time
- Set complete time

**Validation:**
- Candles fully hardened
- No cracks or sinkholes

---

#### Stage 7: Cure/Rest ⭐ CRITICAL
**Activities:**
- Store candles in cool, dry place
- Wait for wax crystallization
- DO NOT BURN during cure

**Cure Times:**
| Wax | Minimum | Optimal |
|-----|---------|---------|
| Soy | 7 days | 14 days |
| Coconut | 10 days | 14 days |
| Beeswax | 7 days | 10 days |
| Paraffin | 3 days | 5 days |

**Why Cure Matters:**
- Wax crystallizes for better scent throw
- Fragrance binds with wax
- Prevents poor hot throw

**Data Captured:**
- Cure start date
- Expected cure days
- Cure progress

**Validation:**
- Full cure period completed
- Cure record shows 100%

---

#### Stage 8: Wick Trim/Finishing
**Activities:**
- Trim wicks to 1/4 inch (6mm)
- Clean any wax drips from vessel
- Apply warning labels
- Apply decorative labels

**Data Captured:**
- Wick trim length
- Final weight (if checking)

---

#### Stage 9: Quality Control
**Activities:**
- Visual inspection (no flaws)
- Test burn (if curing complete)
- Check scent throw
- Document results

**QC Checklist:**
- [ ] No cracks or sinkholes
- [ ] Wick centered
- [ ] Even melt pool (test burn)
- [ ] Good hot throw
- [ ] No soot

**Data Captured:**
- QC pass/fail
- Test burn duration
- Hot throw score (1-5)
- Cold throw score (1-5)
- Notes

---

#### Stage 10: Packaging
**Activities:**
- Apply product labels
- Box individual candles
- Prepare for shipping/storage

**Data Captured:**
- Packaging date
- Package type

---

#### Stage 11: Ready for Release
**Activities:**
- Final approval
- Move to inventory
- Update stock levels

**Data Captured:**
- Release date
- Location in inventory

---

## Fragrance Load Calculations

### Formula

```python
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
        Dict with wax_g, fragrance_g, total_g
    """
    total_batch_g = vessel_count * target_weight_g
    
    # Fragrance load is % of total
    fragrance_g = total_batch_g * (fragrance_load_percent / 100)
    
    # Wax is remainder
    wax_g = total_batch_g - fragrance_g
    
    return {
        "wax_g": wax_g,
        "fragrance_g": fragrance_g,
        "total_g": total_batch_g,
        "per_candle_g": target_weight_g,
        "fragrance_percent": fragrance_load_percent
    }
```

### Example Calculations

**Example 1: 6 candles, 200g each, 8% FO**
```
Total: 6 × 200g = 1200g
Fragrance: 1200 × 0.08 = 96g
Wax: 1200 - 96 = 1104g
```

**Example 2: 12 candles, 8oz jars, 10% FO**
```
8 oz = 227g
Total: 12 × 227g = 2724g
Fragrance: 2724 × 0.10 = 272g
Wax: 2724 - 272 = 2452g
```

---

## Wick Selection Logic

```python
def recommend_wick(vessel_diameter_in: float, wax_category: str) -> List[WickType]:
    """
    Recommend wick types based on vessel diameter.
    
    Args:
        vessel_diameter_in: Vessel diameter in inches
        wax_category: "soy", "coconut", "beeswax", "paraffin", "blend"
    
    Returns:
        List of recommended wick types
    """
    recommendations = []
    
    for wick in WickType:
        if wick.min_diameter_in <= vessel_diameter_in <= wick.max_diameter_in:
            recommendations.append(wick)
    
    # Sort by relevance
    return recommendations[:3]
```

---

## Cost Calculation

```python
@dataclass
class CandleCost:
    """Cost breakdown for candle batch."""
    
    wax_cost: float
    fragrance_cost: float
    wick_cost: float
    vessel_cost: float
    label_cost: float
    overhead_percent: float = 15.0
    
    @property
    def materials_total(self) -> float:
        """Total material cost."""
        return self.wax_cost + self.fragrance_cost + self.wick_cost + self.vessel_cost + self.label_cost
    
    @property
    def overhead_amount(self) -> float:
        """Overhead cost."""
        return self.materials_total * (self.overhead_percent / 100)
    
    @property
    def total_cost(self) -> float:
        """Total cost with overhead."""
        return self.materials_total + self.overhead_amount
    
    def per_candle(self, vessel_count: int) -> Dict[str, float]:
        """Cost per candle."""
        return {
            "materials": self.materials_total / vessel_count,
            "overhead": self.overhead_amount / vessel_count,
            "total": self.total_cost / vessel_count
        }
```

---

## Burn Time Estimation

```python
def estimate_burn_time(
    wax_weight_g: float,
    wax_category: str,
    vessel_diameter_in: float
) -> int:
    """
    Estimate candle burn time in hours.
    
    Rough guide:
    - Soy: 1 oz = 6-7 hours
    - Coconut: 1 oz = 7-8 hours  
    - Beeswax: 1 oz = 8-9 hours
    - Paraffin: 1 oz = 5-6 hours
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
    
    # Adjust for vessel diameter (wider = faster burn)
    if vessel_diameter_in > 3.5:
        rate *= 0.9
    elif vessel_diameter_in < 2.5:
        rate *= 1.1
    
    return int(oz * rate)
```

---

*End of Candle Data and Workflow Specification*
