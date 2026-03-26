# Candle Module Audit

**Date:** 2026-03-26  
**Auditor:** Repository Analysis  
**Scope:** Complete candle functionality assessment

---

## Executive Summary

The candle functionality in the Laboratory OS is **severely underdeveloped** compared to tablets and perfumes. While the label schema exists, there is no actual candle production module, domain models, or service layer. Candles are essentially placeholder functionality.

---

## Root Problems Found

### 1. NO ACTUAL CANDLE MODULE EXISTS

**Problem:** There is no `CandleModule` GUI class anywhere in the codebase.

**Evidence:**
- `lab_os/gui/modules/` contains only `perfume_module.py`
- No candle module in `lab_os_v10_working.py` main file
- The `CandleLabelSchema` exists but has no associated production UI

**Impact:** Users cannot actually create or manage candle batches through the GUI.

---

### 2. CANDLE LABEL SCHEMA IS SUPERFICIAL

**Current Implementation (`CandleLabelSchema` in schemas.py):**

```python
class CandleLabelSchema(LabelSchema):
    product_type = ProductType.CANDLE
    
    def _build_schema(self) -> None:
        # Main info section
        main_section = LabelSection(name="main", order=0)
        main_section.fields = [
            LabelField("candle_name", "Свещ", required=True, order=0),
            LabelField("batch_id", "Партида", required=True, order=1),
            LabelField("date", "Излята", required=True, order=2),
        ]
        
        # Specifications section
        spec_section = LabelSection(name="specs", title="Спецификации", order=1)
        spec_section.fields = [
            LabelField("wax_type", "Вид восък", required=True, order=0),
            LabelField("fragrance_load", "Ароматен товар", order=1,
                      formatter=lambda v: f"{v}%" if v else ""),
            LabelField("net_weight", "Нетно тегло", required=True, order=2,
                      formatter=lambda v: f"{v}г" if v else ""),
            LabelField("burn_time", "Време на горене", order=3,
                      formatter=lambda v: f"~{v} часа" if v else ""),
        ]
```

**Problems:**
- No wick information (type, size, supplier)
- No vessel/mold context (container type, dimensions)
- No color/additive tracking
- No pour temperature data
- No cure time tracking
- No batch size (number of candles)
- No wax blend composition (just single "wax_type")
- No fragrance oil specific data (name, supplier, flash point)

---

### 3. NO CANDLE DOMAIN MODELS

**Problem:** There are no candle-specific domain classes.

**What exists for Perfume:**
- `ConcentrationType` enum
- `NoteType` enum
- `Ingredient` dataclass
- `Accord` dataclass
- `Formula` dataclass
- `PerfumeBatch` dataclass
- `EvaluationScores` dataclass
- `MaturationRecord` dataclass

**What exists for Candle:**
- ❌ NOTHING

**Missing candle domain models:**
- `WaxType` enum (Soy, Beeswax, Coconut, Paraffin, Blends)
- `WickType` enum (cotton, wood, hemp, with sizes)
- `VesselType` enum (jars, tins, molds)
- `FragranceLoad` calculation class
- `CandleFormula` dataclass
- `CandleBatch` dataclass
- `CureRecord` dataclass (candles cure, not macerate)
- `PourRecord` dataclass (temperature, datetime)

---

### 4. NO CANDLE SERVICE LAYER

**Problem:** No service exists for candle calculations.

**What exists for Perfume:**
- `PerfumeService` with 500+ lines
- `FormulaParser` class
- Accord expansion logic
- Volume calculations
- Batch management

**What exists for Candle:**
- ❌ NOTHING

**Missing candle services:**
- Wax blend calculator
- Fragrance load calculator (typically 6-12% of wax weight)
- Wick size selector (based on vessel diameter)
- Pour temperature guidance
- Cure time calculator (varies by wax type)
- Burn time estimator
- Batch cost calculator

---

### 5. WORKFLOW STEPS ARE TOO GENERIC

**Current candle workflow (from product_types.py):**
```python
cls.CANDLE: ["Wax Prep", "Pouring", "Cooling", "Finishing", "QC", "Ready"]
```

**Problems:**
- Missing "Materials Prepared" step
- Missing "Fragrance/Color Prepared" step
- Missing "Melt Complete" verification
- Missing "Cure/Rest" phase (critical for candles!)
- Missing "Wick Trim" step
- Missing "Packaging" step
- No temperature checkpoints
- No timing guidance per step

**Proper candle workflow should be:**
1. Materials Prepared
2. Wax Measured
3. Fragrance/Additives Prepared
4. Melt Complete (with temp check)
5. Pour Complete (with temp check)
6. Cool/Set
7. Cure/Rest (2-14 days depending on wax)
8. Wick Trim / Finishing
9. QC
10. Packaging
11. Ready

---

### 6. NO WAX TYPE LIBRARY

**Problem:** No predefined wax types with their properties.

**Should include:**
| Wax Type | Fragrance Load | Cure Time | Pour Temp | Melt Temp |
|----------|---------------|-----------|-----------|-----------|
| Soy (Golden 464) | 6-10% | 7-14 days | 125-145°F | 185°F |
| Soy (Golden 444) | 6-10% | 7-14 days | 125-145°F | 185°F |
| Beeswax | 3-5% | 7-10 days | 150-160°F | 145-147°F |
| Coconut (C-3) | 6-12% | 10-14 days | 180-190°F | 185°F |
| Paraffin (IGI 4627) | 6-12% | 3-5 days | 160-180°F | 130-140°F |
| Para-Soy Blend | 6-10% | 5-7 days | 140-160°F | 140-150°F |

---

### 7. NO FRAGRANCE LOAD CALCULATION

**Problem:** No understanding of how fragrance load works.

**Fragrance Load Formula:**
```
Fragrance Oil (g) = Wax Weight (g) × Fragrance Load (%)

Example:
- Wax: 500g
- Fragrance Load: 8%
- Fragrance Oil: 500 × 0.08 = 40g
- Total Batch: 540g
```

**Missing:**
- Max fragrance load by wax type
- Flash point tracking (for safety)
- Fragrance oil density conversion
- Vanillin content (for discoloration warnings)

---

### 8. NO WICK SELECTION LOGIC

**Problem:** No wick sizing based on vessel diameter.

**Typical Wick Sizing:**
| Vessel Diameter | Recommended Wick |
|-----------------|------------------|
| 2.0-2.5" | CD-4, ECO-4, LX-14 |
| 2.5-3.0" | CD-6, ECO-6, LX-16 |
| 3.0-3.5" | CD-8, ECO-8, LX-18 |
| 3.5-4.0" | CD-10, ECO-10, LX-20 |

**Missing:**
- Wick library with specifications
- Vessel diameter input
- Automatic wick recommendation
- Wick supplier tracking

---

### 9. NO CURE TIME TRACKING

**Problem:** Candles need cure time, not maceration.

**Difference:**
- **Perfume maceration:** Chemical blending, 2-12 weeks
- **Candle curing:** Wax crystallization, 3-14 days

**Cure times by wax:**
- Soy: 7-14 days
- Coconut: 10-14 days
- Beeswax: 7-10 days
- Paraffin: 3-5 days

**Missing:**
- `CureRecord` class (similar to `MaturationRecord`)
- Cure start date tracking
- Cure completion calculation
- "Too early to burn" warnings

---

### 10. NO BATCH SIZE / VESSEL QUANTITY

**Problem:** No tracking of how many candles in a batch.

**Current label schema only has:**
- `net_weight` - single candle weight

**Missing:**
- `vessel_count` - how many candles
- `vessel_type` - jar, tin, mold
- `vessel_size` - oz or ml capacity
- `batch_total_weight` - total wax used

---

## Comparison with Perfume Module

| Feature | Perfume | Candle | Status |
|---------|---------|--------|--------|
| Domain Models | 8 classes | 0 classes | ❌ MISSING |
| Service Layer | 500+ lines | 0 lines | ❌ MISSING |
| GUI Module | Full implementation | None | ❌ MISSING |
| Label Schema | Enhanced with pyramid | Basic | ⚠️ NEEDS WORK |
| Accord System | 12 accords | N/A | N/A |
| Workflow | 9 stages | 6 generic | ⚠️ NEEDS WORK |
| Formula Parser | Full implementation | None | ❌ MISSING |
| Batch Management | Complete | None | ❌ MISSING |

---

## Recommendations

### Immediate Priority (Must Have)

1. **Create candle domain models** - Wax types, wick types, vessel types
2. **Create CandleService** - Calculations for fragrance load, batch costs
3. **Create CandleModule GUI** - Formula editor, batch manager
4. **Enhance CandleLabelSchema** - Add wick, vessel, cure information

### Medium Priority (Should Have)

5. **Implement proper workflow** - 10-stage candle-specific workflow
6. **Add cure tracking** - Similar to perfume maturation
7. **Add wick selector** - Based on vessel diameter
8. **Add wax blend support** - Multiple wax types per formula

### Low Priority (Nice to Have)

9. **Add burn testing** - Track actual vs estimated burn time
10. **Add hot/cold throw evaluation** - Scent strength scoring
11. **Add vessel inventory** - Track jar/tin stock
12. **Add colorant tracking** - Dye chips, liquid dyes

---

## Files Requiring Changes

| File | Changes Needed |
|------|----------------|
| `lab_os/domain/candle_models.py` | CREATE NEW - Domain models |
| `lab_os/services/candle_service.py` | CREATE NEW - Service layer |
| `lab_os/gui/modules/candle_module.py` | CREATE NEW - GUI module |
| `lab_os/domain/schemas.py` | ENHANCE - CandleLabelSchema |
| `lab_os/core/product_types.py` | UPDATE - Workflow steps |
| `lab_os/domain/__init__.py` | UPDATE - Export new models |
| `lab_os/services/__init__.py` | UPDATE - Export new service |
| `lab_os/gui/__init__.py` | UPDATE - Export new module |

---

## Conclusion

The candle functionality is currently a **placeholder only**. To make it production-ready, we need to implement:

1. Complete domain model layer (similar to perfume)
2. Full service layer with calculations
3. GUI module with formula editor and batch tracking
4. Enhanced label schema with candle-specific fields
5. Proper 10-stage workflow with cure tracking

**Estimated effort:** ~1500-2000 lines of code (similar to perfume module's 2016 lines)

---

*End of Candle Module Audit*
