# Perfume Workflow Specification

**Version:** 1.0  
**Date:** 2026-03-26  
**Scope:** Production workflow for perfume/fragrance manufacturing

---

## Overview

This document defines the step-by-step workflow for professional perfume production, from formula preparation through bottling and quality control.

---

## Workflow Stages

### Visual Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  FORMULA_PREP   │───▶│   BASE_PREP     │───▶│  BLEND_COMBINED │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  FINAL_ADJUST   │◀───│   EVALUATION    │◀───│   MACERATION    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
        │
        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│    BOTTLING     │───▶│       QC        │───▶│     READY       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## Stage 1: FORMULA_PREP (Formula Preparation)

### Purpose
Define and validate the perfume formula before production begins.

### Activities

| Activity | Description | Output |
|----------|-------------|--------|
| Formula Entry | Input or load formula | Formula document |
| Accord Expansion | Expand any accords to child ingredients | Expanded ingredient list |
| Percentage Check | Verify total = 100% | Validation report |
| Volume Planning | Define target volume and concentration | Production plan |
| Cost Estimation | Calculate ingredient costs | Cost breakdown |

### Data Captured

```python
{
    "stage": "FORMULA_PREP",
    "formula_name": str,
    "formula_text": str,
    "expanded_ingredients": Dict[str, float],
    "target_volume_ml": float,
    "concentration": str,  # Parfum/EDP/EDT/EDC
    "estimated_cost": float,
    "prepared_by": str,
    "prepared_at": datetime
}
```

### Validation

- [ ] Total percentage = 100% (±1% tolerance)
- [ ] All ingredients available in inventory
- [ ] Cost within budget
- [ ] Concentration appropriate for target market

### Transition to Next Stage

Automatic after formula validation passes.

---

## Stage 2: BASE_PREP (Base Preparation)

### Purpose
Prepare accord bases and pre-mixes before final blending.

### Activities

| Activity | Description | Duration |
|----------|-------------|----------|
| Accord Base Mixing | Mix accord ingredients | 15-30 min |
| Pre-maceration | Allow bases to marry (optional) | 24-48 hours |
| Base Labeling | Label all prepared bases | 5-10 min |
| Documentation | Record base preparation details | 5 min |

### Data Captured

```python
{
    "stage": "BASE_PREP",
    "bases_prepared": [
        {
            "name": str,
            "ingredients": List[str],
            "volume_ml": float,
            "prepared_at": datetime,
            "lot_number": str
        }
    ],
    "premaceration_start": Optional[datetime],
    "premaceration_end": Optional[datetime],
    "prepared_by": str
}
```

### Notes

- Some perfumers pre-macerate woody/amber bases for 24-48 hours
- Keep detailed lot numbers for traceability
- Store bases in cool, dark place

### Transition to Next Stage

Manual confirmation after all bases prepared.

---

## Stage 3: BLEND_COMBINED (Blend Combination)

### Purpose
Combine all ingredients and bases into final perfume concentrate.

### Activities

| Activity | Description | Notes |
|----------|-------------|-------|
| Ingredient Weighing | Weigh all ingredients precisely | Use calibrated scale |
| Addition Order | Add ingredients in specific order | Heavy molecules last |
| Initial Mixing | Gentle homogenization | Avoid air incorporation |
| Documentation | Record actual weights used | Compare to formula |

### Addition Order (Recommended)

1. **First:** Alcohol/carrier base
2. **Second:** Base notes (resins, woods, musks)
3. **Third:** Heart notes (florals, spices)
4. **Fourth:** Top notes (citrus, herbs)
5. **Last:** Fixatives and modifiers

### Data Captured

```python
{
    "stage": "BLEND_COMBINED",
    "actual_weights": Dict[str, float],  # ingredient: weight
    "addition_order": List[str],
    "combined_at": datetime,
    "combined_by": str,
    "initial_observations": str,  # color, clarity, etc.
    "alcohol_lot_number": str
}
```

### Validation

- [ ] All ingredients weighed accurately (±0.1g)
- [ ] Addition order followed
- [ ] Blend is homogeneous
- [ ] No visible contamination

### Transition to Next Stage

Automatic after blend completion.

---

## Stage 4: MACERATION (Maceration/Resting)

### Purpose
Allow perfume to mature and develop its full character.

### Activities

| Activity | Description | Frequency |
|----------|-------------|-----------|
| Storage | Store in cool, dark place | Continuous |
| Temperature Monitoring | Log temperature daily | Daily |
| Periodic Evaluation | Smell test for development | Weekly |
| Documentation | Record observations | Weekly |

### Maceration Times

| Perfume Type | Minimum | Optimal | Extended |
|--------------|---------|---------|----------|
| Citrus-heavy | 1 week | 2-4 weeks | 6 weeks |
| Floral | 2 weeks | 4-6 weeks | 8 weeks |
| Oriental/Amber | 4 weeks | 6-8 weeks | 12 weeks |
| Woody/Chypre | 4 weeks | 8-12 weeks | 16+ weeks |

### Storage Conditions

- **Temperature:** 15-20°C (59-68°F)
- **Light:** Complete darkness
- **Container:** Glass, sealed
- **Headspace:** Minimal (reduces oxidation)

### Data Captured

```python
{
    "stage": "MACERATION",
    "maceration_start": datetime,
    "maceration_end": Optional[datetime],
    "storage_location": str,
    "temperature_c": float,
    "weekly_evaluations": [
        {
            "date": datetime,
            "evaluator": str,
            "notes": str,
            "development_score": int  # 1-5
        }
    ],
    "planned_duration_days": int
}
```

### Transition to Next Stage

Manual after planned maceration period complete.

---

## Stage 5: EVALUATION (Olfactory Evaluation)

### Purpose
Assess perfume development and decide on adjustments.

### Activities

| Activity | Description | Method |
|----------|-------------|--------|
| Initial Assessment | First impression test | Paper strip |
| Dry-down Test | Evolution over time | Skin test |
| Comparison | Compare to target/standard | Side-by-side |
| Documentation | Record evaluation notes | Form |

### Evaluation Criteria

| Aspect | Scale | Description |
|--------|-------|-------------|
| Top Notes | 1-5 | Initial impression strength |
| Heart Development | 1-5 | Middle phase character |
| Base Longevity | 1-5 | Duration of dry-down |
| Balance | 1-5 | Harmony between notes |
| Projection | 1-5 | Sillage strength |
| Overall | 1-5 | General impression |

### Evaluation Form

```
Perfume Evaluation
==================
Batch: [ID]
Date: [Date]
Evaluator: [Name]

Initial Impression (paper strip):
- Top notes: [description]
- Strength: [1-5]

Skin Test (after 15 min):
- Heart notes: [description]
- Development: [1-5]

Dry-down (after 4+ hours):
- Base notes: [description]
- Longevity: [1-5]

Overall Assessment:
- Balance: [1-5]
- Projection: [1-5]
- Total Score: [sum/30]

Recommendation:
[ ] Proceed to bottling
[ ] Minor adjustment needed
[ ] Extended maceration needed
[ ] Significant rework needed

Notes:
[free text]
```

### Data Captured

```python
{
    "stage": "EVALUATION",
    "evaluations": [
        {
            "date": datetime,
            "evaluator": str,
            "scores": {
                "top_notes": int,
                "heart_development": int,
                "base_longevity": int,
                "balance": int,
                "projection": int,
                "overall": int
            },
            "notes": str,
            "recommendation": str  # proceed/adjust/extend/rework
        }
    ]
}
```

### Transition Options

| Recommendation | Next Stage |
|----------------|------------|
| Proceed to bottling | BOTTLING |
| Minor adjustment needed | FINAL_ADJUST |
| Extended maceration needed | MACERATION (extended) |
| Significant rework needed | FORMULA_PREP (restart) |

---

## Stage 6: FINAL_ADJUST (Final Adjustment)

### Purpose
Apply minor tweaks to perfect the perfume.

### Activities

| Activity | Description | Typical Adjustments |
|----------|-------------|---------------------|
| Adjustment Calculation | Calculate tweak amounts | ±0.1-1% additions |
| Addition | Add adjustment ingredients | Drop by drop |
| Re-homogenization | Gentle mixing | 5-10 min |
| Brief Rest | Allow to settle | 24-48 hours |

### Common Adjustments

| Issue | Typical Fix |
|-------|-------------|
| Too sharp | Add fixative (amber, musk) |
| Too weak | Boost concentration 1-2% |
| Unbalanced | Add complementary note |
| Poor longevity | Add base notes |
| Too heavy | Add fresh top note |

### Data Captured

```python
{
    "stage": "FINAL_ADJUST",
    "adjustments": [
        {
            "ingredient": str,
            "amount_ml": float,
            "reason": str,
            "added_at": datetime,
            "added_by": str
        }
    ],
    "rest_start": datetime,
    "rest_end": datetime,
    "post_adjustment_evaluation": str
}
```

### Validation

- [ ] Adjustments documented
- [ ] New total concentration calculated
- [ ] Post-adjustment evaluation complete

### Transition to Next Stage

Manual after brief rest period.

---

## Stage 7: BOTTLING (Bottling and Packaging)

### Purpose
Transfer finished perfume to final containers.

### Activities

| Activity | Description | Equipment |
|----------|-------------|-----------|
| Filtration | Filter to remove particles | Coffee filter or professional |
| Bottle Preparation | Clean and sanitize bottles | Alcohol rinse |
| Filling | Transfer perfume to bottles | Pipette or filler |
| Capping | Seal bottles | Caps/corks |
| Labeling | Apply labels | Printed labels |
| Packaging | Box and prepare for sale | Boxes, padding |

### Filtration Options

| Method | When to Use | Notes |
|--------|-------------|-------|
| Coffee filter | Small batches, home production | May absorb some scent |
| Filter paper (5μm) | Professional small batches | Good balance |
| Membrane filter (0.45μm) | Commercial production | Removes all particles |
| Cold filtration | High-wax formulas | Prevents cloudiness |

### Data Captured

```python
{
    "stage": "BOTTLING",
    "filtration_method": str,
    "bottles": [
        {
            "size_ml": int,
            "quantity": int,
            "bottle_lot": str,
            "filled_at": datetime
        }
    ],
    "labels_applied": bool,
    "packaging_type": str,
    "bottled_by": str,
    "bottled_at": datetime
}
```

### Validation

- [ ] Filtration complete
- [ ] Bottles clean and dry
- [ ] Fill level consistent
- [ ] Caps sealed properly
- [ ] Labels straight and secure

### Transition to Next Stage

Automatic after bottling complete.

---

## Stage 8: QC (Quality Control)

### Purpose
Final quality verification before release.

### Activities

| Activity | Description | Acceptance Criteria |
|----------|-------------|---------------------|
| Visual Inspection | Check clarity, color | Clear, no particles |
| Odor Check | Verify scent profile | Matches standard |
| Seal Check | Verify cap seal | No leakage |
| Label Check | Verify label accuracy | Correct information |
| Documentation | Record QC results | Complete form |

### QC Checklist

```
Quality Control Checklist
=========================
Batch: [ID]
Date: [Date]
Inspector: [Name]

Visual:
[ ] Clear (no cloudiness)
[ ] No visible particles
[ ] Color matches standard
[ ] Fill level correct

Odor:
[ ] Top notes present
[ ] Heart notes balanced
[ ] Base notes stable
[ ] No off-notes

Packaging:
[ ] Cap sealed properly
[ ] Label straight and secure
[ ] Batch number correct
[ ] Expiration date present

Documentation:
[ ] Production record complete
[ ] QC form signed
[ ] Batch released

Result: [ ] PASS  [ ] FAIL
```

### Data Captured

```python
{
    "stage": "QC",
    "inspection_date": datetime,
    "inspector": str,
    "visual_check": bool,
    "odor_check": bool,
    "packaging_check": bool,
    "documentation_check": bool,
    "result": str,  # PASS/FAIL
    "notes": str,
    "corrective_actions": Optional[str]
}
```

### Transition to Next Stage

- **PASS** → READY
- **FAIL** → Return to appropriate stage for correction

---

## Stage 9: READY (Product Ready)

### Purpose
Mark product as complete and ready for sale/distribution.

### Activities

| Activity | Description |
|----------|-------------|
| Final Documentation | Complete batch record |
| Inventory Update | Add to finished goods |
| Release | Authorize for sale |

### Data Captured

```python
{
    "stage": "READY",
    "completed_at": datetime,
    "released_by": str,
    "batch_record_complete": bool,
    "storage_location": str,
    "expiration_date": datetime
}
```

### Final Batch Record

```
========================================
PERFUME BATCH RECORD
========================================
Batch ID: [ID]
Product Name: [Name]
Formula Version: [Version]

PRODUCTION TIMELINE:
- Formula Prep: [Date]
- Blend Combined: [Date]
- Maceration: [Start] to [End] ([Days] days)
- Evaluation: [Date] - Score: [Score]/30
- Bottling: [Date]
- QC: [Date] - Result: [PASS/FAIL]
- Released: [Date]

INGREDIENTS USED:
[Table of ingredients with actual weights]

COST SUMMARY:
- Ingredient cost: [Amount]
- Packaging cost: [Amount]
- Total cost: [Amount]
- Cost per ml: [Amount]

PRODUCED BY:
[Operator signatures]

QC APPROVAL:
[QC signature]

========================================
```

---

## Workflow Implementation

### Using WorkflowEngine

```python
from lab_os.services import WorkflowEngine
from lab_os.core import ProductType

# Create perfume workflow
workflow = WorkflowEngine(ProductType.PERFUME)

# Advance through stages
workflow.advance(user="Alex")

# Get current stage
current = workflow.get_current_step()
print(f"Current: {current.name}")

# Get progress
progress = workflow.get_progress()
print(f"Complete: {progress['percentage']}%")
```

### Custom Perfume Workflow

```python
PERFUME_WORKFLOW_STEPS = [
    "Formula Prep",
    "Base Prep",
    "Blend Combined",
    "Maceration",
    "Evaluation",
    "Final Adjust",
    "Bottling",
    "QC",
    "Ready"
]
```

---

*End of Perfume Workflow Specification*
