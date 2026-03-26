# Perfume Module Implementation

## Overview

The perfume module has been transformed from a "loose formula toy" into a serious production-ready product module with full accord expansion, formula parsing, and 9-stage workflow support.

## Files Created

### Domain Models (`lab_os/domain/perfume_models.py`)

**Core Classes:**
- `ConcentrationType` - Parfum/EDP/EDT/EDC with fragrance percentages and longevity
- `NoteType` - Olfactory pyramid classifications (Top/Heart/Base)
- `WorkflowStage` - 9-stage production workflow enum
- `Ingredient` - Single ingredient with percentage, note type, and accord tracking
- `Accord` - Pre-defined accord with expansion capability
- `Formula` - Complete formula with pyramid organization and calculations
- `MaturationRecord` - Tracks maceration progress over 2-12 weeks
- `EvaluationScores` - 6-criteria evaluation with overall scoring
- `PerfumeBatch` - Complete batch record with workflow stage tracking

**Pre-defined Accord Library:**
- `WOODY_BASE` - Sandalwood, Cedarwood, Vetiver
- `AMBER_BASE` - Labdanum, Vanilla, Benzoin, Patchouli
- `MUSK_BASE` - White Musk, Ambrette, Exaltolide
- `CITRUS_TOP` - Bergamot, Lemon, Grapefruit
- `FLORAL_HEART` - Rose, Jasmine, Ylang Ylang
- `SPICY_HEART` - Cardamom, Cinnamon, Clove, Nutmeg
- `GREEN_TOP` - Galbanum, Green Notes, Fig Leaf
- `HERBAL_HEART` - Lavender, Rosemary, Sage
- `ORIENTAL_BASE` - Vanilla, Amber, Sandalwood, Musk
- `GOURMAND_BASE` - Vanilla, Tonka Bean, Caramel, Cocoa
- `AQUATIC_TOP` - Calone, Sea Notes, Cucumber
- `CHYPRE_BASE` - Oakmoss, Patchouli, Labdanum, Bergamot

**Ingredient Note Classifications:**
- 60+ ingredients mapped to Top/Heart/Base notes
- Automatic note detection for expanded accord ingredients

### Service Layer (`lab_os/services/perfume_service.py`)

**FormulaParser:**
- Parses "Ingredient: Percentage" syntax
- Supports comments (#)
- Detects and marks accord ingredients
- Validates percentage totals
- Reports errors and warnings

**Accord Expansion:**
- Recursively expands accord names into constituent ingredients
- Calculates child percentages proportionally
- Merges duplicate ingredients from multiple accord sources
- Generates expansion log for transparency

**PerfumeService:**
- `create_formula()` - Full formula creation with validation
- `validate_formula()` - Production readiness checks
- `get_formula_breakdown()` - Detailed formula analysis
- `create_batch()` - Batch creation with workflow tracking
- `start_macration()` - Begin maturation period
- `record_evaluation()` - Store evaluation scores
- `advance_workflow()` - Move to next production stage
- `complete_qc()` - Quality control sign-off
- `get_batch_status()` - Comprehensive batch status

### Label Schema (`lab_os/domain/perfume_label_schema.py`)

**Enhanced PerfumeLabelSchema:**
- Elegant typography (Playfair Display, Cormorant Garamond, Montserrat)
- Brand and product name display
- Concentration badge
- Volume with fragrance/alcohol breakdown
- Olfactory pyramid section (Top/Heart/Base notes)
- Full ingredient disclosure with percentages
- Accord usage disclosure
- Maturation information
- Evaluation scores and rating
- Batch ID with barcode
- Production date
- Safety warnings

### GUI Module (`lab_os/gui/modules/perfume_module.py`)

**FormulaEditor:**
- Formula name, concentration, volume inputs
- Multi-line formula text editor
- Example formula loader
- Live parse and preview
- Three-tab preview:
  - Ingredients tree view (Name, %, ml, Note, Expanded From)
  - Olfactory pyramid visualization
  - Accord expansion log
- Real-time summary (total %, accord count, ingredient count, volumes)

**BatchManager:**
- Batch list with ID, Formula, Stage, Days
- Batch details display
- Workflow stage advancement
- Evaluation recording dialog
- QC completion
- Maturation progress tracking

**AccordBrowser:**
- Browse all 12 pre-defined accords
- View accord composition
- See usage syntax

**EvaluationDialog:**
- 6-criteria scoring (1-5 scale):
  - Longevity
  - Sillage/Projection
  - Balance
  - Complexity
  - Originality
  - Commercial Potential
- Notes field
- Overall score and rating calculation

**PerfumeModule (Main):**
- Toolbar: New Formula, Create Batch, Generate Label, Browse Accords
- Tabbed interface:
  - Formula Editor
  - Batch Management
  - Accord Library

## 9-Stage Workflow

1. **Formula Preparation** - Formula validation, ingredient verification
2. **Base Preparation** - Measure alcohol, prepare workspace
3. **Blend Combined** - Mix fragrance compounds
4. **Maceration** - 2-12 weeks maturation (auto-started)
5. **Evaluation** - 6-criteria scoring
6. **Final Adjustment** - Tweaks based on evaluation
7. **Bottling** - Fill bottles, apply caps
8. **Quality Control** - Final inspection
9. **Ready for Release** - Approved for sale

## Formula Syntax

```
# Comments start with #
IngredientName: Percentage

# Example:
Bergamot: 12
CITRUS_TOP: 8
Rose: 15
Jasmine: 10
FLORAL_HEART: 10
Cardamom: 5
Sandalwood: 12
Cedarwood: 8
WOODY_BASE: 15
Vanilla: 5
```

## Key Features

### Accord Expansion Example
Input:
```
WOODY_BASE: 25
```

Expansion:
```
Expanding WOODY_BASE (25%)
  -> Sandalwood: 12.5%
  -> Cedarwood: 7.5%
  -> Vetiver: 5%
```

### Volume Calculations
- EDP at 100ml target:
  - Fragrance: 15ml (15%)
  - Alcohol: 85ml (85%)

### Maturation Timing
- Parfum: 8 weeks
- EDP: 6 weeks
- EDT: 4 weeks
- EDC: 2 weeks

### Pyramid Balance Validation
- Warns if top notes > 35%
- Warns if base notes < 10%
- Recommends 15-30% top, 30-50% heart, 20-40% base

## Integration Points

### With Label System
- `PerfumeLabelSchema.generate_label_data()` creates label-ready data
- Includes full ingredient list with accord breakdown
- Shows maturation status
- Displays evaluation scores

### With Workflow Engine
- `PerfumeBatch.advance_stage()` moves through 9 stages
- Auto-starts maturation when reaching stage 4
- QC gate before final release

### With Export System
- Formula can be exported as JSON
- Batch history exportable
- Label PDF generation ready

## Usage Example

```python
from lab_os.services import get_perfume_service
from lab_os.domain import ConcentrationType

service = get_perfume_service()

# Create formula
formula, errors, warnings = service.create_formula(
    name="Bois de Rose",
    formula_text="""
Bergamot: 12
CITRUS_TOP: 8
Rose: 15
Jasmine: 10
FLORAL_HEART: 10
Sandalwood: 12
Cedarwood: 8
WOODY_BASE: 15
Vanilla: 5
""",
    concentration=ConcentrationType.EDP,
    target_volume_ml=100
)

# Create batch
batch = service.create_batch(
    batch_id="PERF-20250326-001",
    formula=formula,
    vessel_id="MAC-001",
    storage_location="Cellar A"
)

# Advance through workflow
service.advance_workflow(batch.batch_id, "Formula validated")
service.advance_workflow(batch.batch_id, "Base prepared")
service.advance_workflow(batch.batch_id, "Blended")
# Maceration auto-starts here

# Record evaluation
from lab_os.domain import EvaluationScores
scores = EvaluationScores(
    longevity=4,
    sillage=5,
    balance=4,
    complexity=5,
    originality=4,
    commercial_potential=5,
    notes="Excellent sillage, well-balanced"
)
service.record_evaluation(batch.batch_id, scores)

# Check status
status = service.get_batch_status(batch.batch_id)
print(f"Stage: {status['current_stage']}")
print(f"Maturation: {status['maturation']['progress_percent']:.0f}%")
print(f"Evaluation: {status['evaluation']['rating']}")
```

## Testing the Module

Run the perfume module standalone:

```python
import tkinter as tk
from lab_os.gui import PerfumeModule
from lab_os.core import AppContext

root = tk.Tk()
root.title("Perfume Module Test")
root.geometry("1200x800")

context = AppContext()
module = PerfumeModule(root, context)
module.pack(fill=tk.BOTH, expand=True)

root.mainloop()
```

## Migration from Old System

The old `PerfumeModule` in `lab_os_v10_working.py`:
- Basic formula parsing without accord expansion
- No workflow tracking
- Simple label generation

New serious module:
- Full accord expansion from `perfume_recipe_builder_linux_gui.py`
- 9-stage workflow tracking
- Enhanced label schema with pyramid visualization
- Maturation monitoring
- Evaluation scoring system

## Next Steps

1. **Integrate with main app shell** - Add PerfumeModule to LabOSApp module registry
2. **Connect label generator** - Wire up `generate_label()` to LabelGenerator service
3. **Add persistence** - Save formulas and batches to database
4. **Create reports** - Export batch reports and evaluation summaries
5. **Add inventory tracking** - Link ingredients to inventory system
