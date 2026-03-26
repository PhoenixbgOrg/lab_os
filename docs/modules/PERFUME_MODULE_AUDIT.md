# Perfume Module Audit Report

**Date:** 2026-03-26  
**Auditor:** AI Assistant  
**Scope:** All perfume/fragrance-related code in repository

---

## Executive Summary

The repository contains multiple implementations of perfume/fragrance functionality across several files. The most complete implementation is in `perfume_recipe_builder_linux_gui.py` (853 lines), which includes sophisticated accord expansion and formula parsing. However, the current integration into the main Lab OS application (`lab_os_v10_working.py`) is superficial - the PerfumeModule only provides a basic calculator without leveraging the full accord/formula capabilities.

---

## Files Analyzed

| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `perfume_recipe_builder_linux_gui.py` | 853 | Full recipe builder with accord expansion | **Most Complete** |
| `accord_lab_pro.py` | 786 | Accord management and formula breakdown | **Rich UI** |
| `perfume_calculator.py` | 271 | Basic aroma and cost calculator | **Simple** |
| `perfume_lab_v2.py` | 221 | Tabbed perfume interface | **Minimal** |
| `accord_lab_v1.py` | 226 | Basic accord tabs | **Obsolete** |
| `lab_os_v10_working.py` | 3,233 | Contains PerfumeModule (basic) | **Integration Point** |
| `aroma_calc.py` | ~100 | Aroma calculation utilities | **Fragment** |

---

## Root Problems Found

### 1. **Incomplete Integration (CRITICAL)**

The `PerfumeModule` in `lab_os_v10_working.py` does NOT use the sophisticated accord expansion logic from `perfume_recipe_builder_linux_gui.py`.

**Current PerfumeModule (simplified):**
```python
class PerfumeModule(tk.Frame):
    def parse_formula(self):
        # Basic parsing - no accord expansion
        for line in formula_text.strip().split("\n"):
            if ":" in line:
                parts = line.split(":")
                ing_name = parts[0].strip()
                percent = float(parts[1].strip())
```

**Missing:** Accord expansion, child ingredient breakdown, complex formula handling.

### 2. **No Accord Expansion in Main App**

The `perfume_recipe_builder_linux_gui.py` has sophisticated accord expansion:

```python
ACCORDS = {
    "WOODY_BASE": {
        "Sandalwood": 50,
        "Cedarwood": 30,
        "Vetiver": 20
    },
    # ... more accords
}

def expand_accord(name, percent, accords_dict):
    # Expands accord into constituent ingredients
    if name in accords_dict:
        for child, child_pct in accords_dict[name].items():
            child_percentages[child] = child_percentages.get(child, 0) + 
                                        (percent * child_pct / 100)
```

**This logic is NOT in the main Lab OS application.**

### 3. **No Ingredient Grouping (Top/Heart/Base)**

The current implementation does not track or display which ingredients belong to which olfactory pyramid level.

### 4. **No Maturation/Resting Workflow**

Perfume production requires maceration/maturation time, but the workflow engine treats perfume batches identically to tablet batches.

### 5. **Label Schema is Title-Only**

While `PerfumeLabelSchema` exists, it only shows basic fields without:
- Full ingredient list with percentages
- Accord breakdown
- Maturation notes
- Concentration details

### 6. **No Export/Report for Perfume-Specific Data**

Exports don't include:
- Full formula with accord expansion
- Ingredient pyramid (top/heart/base)
- Cost breakdown by ingredient
- Maturation timeline

---

## Existing Capabilities (What Works)

### From `perfume_recipe_builder_linux_gui.py`:

1. **Formula Parsing:**
   - Ingredient:Percent format
   - Comment lines (starting with #)
   - Total percentage calculation

2. **Accord Expansion:**
   - Predefined accord library (WOODY_BASE, AMBER_BASE, etc.)
   - Recursive expansion of nested accords
   - Child ingredient percentage calculation

3. **Volume Calculation:**
   - Target volume input
   - Concentration handling (Parfum, EDP, EDT, EDC)
   - Alcohol/carrier calculation

4. **Cost Calculation:**
   - Price per ingredient
   - Total formula cost

5. **JSON Save/Load:**
   - Full formula persistence
   - Accord library customization

### From `accord_lab_pro.py`:

1. **Accord Management UI:**
   - Create/edit accords
   - Category organization (top/heart/base)
   - Formula breakdown display

2. **Rich Formula Display:**
   - Ingredient tree view
   - Percentage breakdown
   - Notes and descriptions

### From `lab_os_v10_working.py`:

1. **Basic PerfumeModule:**
   - Formula input textarea
   - Volume/concentration selection
   - Simple calculation output
   - Accord list display

2. **PerfumeLabelSchema:**
   - Product type identification
   - Basic label fields (name, volume, concentration)
   - Notes sections (top/heart/base)

---

## Capability Gaps

| Feature | perfume_recipe_builder | accord_lab_pro | Lab OS PerfumeModule |
|---------|----------------------|----------------|---------------------|
| Formula parsing | ✅ | ✅ | ✅ |
| Accord expansion | ✅ | ❌ | ❌ |
| Child ingredient breakdown | ✅ | ✅ | ❌ |
| Top/Heart/Base grouping | ❌ | ✅ | ❌ |
| Volume calculation | ✅ | ❌ | ✅ |
| Cost calculation | ✅ | ❌ | ❌ |
| Maturation workflow | ❌ | ❌ | ❌ |
| Batch tracking | ❌ | ❌ | ⚠️ Basic |
| Label generation | ❌ | ❌ | ⚠️ Basic |
| Export/Report | ✅ JSON | ❌ | ❌ |

---

## Recommended Architecture

### New Perfume Domain Model

```python
@dataclass
class PerfumeFormula:
    """A complete perfume formula with accord expansion."""
    name: str
    ingredients: List[FormulaIngredient]
    accords_used: List[str]
    total_volume_ml: float
    concentration: ConcentrationType
    notes: str
    created_at: datetime
    
@dataclass
class FormulaIngredient:
    """Single ingredient in a formula."""
    name: str
    percentage: float
    volume_ml: float
    pyramid_level: Optional[PyramidLevel]  # top/heart/base
    is_accord: bool
    children: List[FormulaIngredient]  # expanded accord children
    price_per_ml: Optional[float]

@dataclass
class PerfumeBatch:
    """A perfume production batch."""
    batch_id: str
    formula: PerfumeFormula
    operator: str
    created_at: datetime
    maceration_start: Optional[datetime]
    maceration_end: Optional[datetime]
    evaluation_notes: str
    final_adjustments: str
    status: PerfumeBatchStatus
```

### New Perfume Workflow

```
1. FORMULA_PREPARED
   - Formula entered/loaded
   - Accords expanded
   - Ingredients calculated
   
2. BASE_PREPARED
   - Accord bases mixed
   - Pre-maceration if needed
   
3. BLEND_COMBINED
   - All ingredients combined
   - Initial homogenization
   
4. MACERATION
   - Resting period (days/weeks)
   - Temperature controlled
   - Periodic evaluation
   
5. EVALUATION
   - Olfactory assessment
   - Adjustment decisions
   
6. FINAL_ADJUSTMENT
   - Tweaks applied
   - Re-maceration if needed
   
7. BOTTLING
   - Final filtration
   - Bottling and labeling
   
8. QC
   - Quality control
   - Documentation
   
9. READY
   - Product ready for sale
```

---

## Files Requiring Changes

### 1. `lab_os/domain/schemas.py`

**Current:** Basic PerfumeLabelSchema

**Needed:** Enhanced schema with:
- Full ingredient list display
- Accord breakdown section
- Maturation notes
- Cost summary

### 2. `lab_os/services/` (NEW FILE)

**Create:** `perfume_service.py`

**Contents:**
- Formula parsing with accord expansion
- Volume/concentration calculations
- Cost calculations
- Top/Heart/Base classification

### 3. `lab_os/gui/modules/perfume.py` (NEW FILE)

**Create:** Full PerfumeModule

**Contents:**
- Formula editor with accord autocomplete
- Ingredient pyramid visualization
- Batch workflow tracking
- Maturation timeline
- Cost breakdown

### 4. `lab_os/core/product_types.py`

**Current:** Generic workflow steps

**Needed:** Perfume-specific workflow:
```python
PERFUME: ["Formula Prep", "Base Prep", "Blend", "Maceration", 
          "Evaluation", "Adjustment", "Bottling", "QC", "Ready"]
```

---

## Migration Path

### Phase 1: Extract Formula Logic (Week 1)
1. Port accord expansion from `perfume_recipe_builder_linux_gui.py`
2. Create `PerfumeService` class
3. Add formula parsing tests

### Phase 2: Enhance Label Schema (Week 1)
1. Update `PerfumeLabelSchema` with full ingredient display
2. Add accord breakdown section
3. Add maturation notes

### Phase 3: Create PerfumeModule (Week 2)
1. Build full GUI module
2. Integrate formula editor
3. Add batch workflow tracking

### Phase 4: Testing (Week 1)
1. Test accord expansion
2. Test volume calculations
3. Test label generation
4. Test export/report

---

*End of Perfume Module Audit Report*
