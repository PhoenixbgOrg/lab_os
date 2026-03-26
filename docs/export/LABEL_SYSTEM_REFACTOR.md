# Label System Refactor - Wiring Implementation

**Version:** 2.0  
**Date:** 2026-03-26  
**Status:** Architecture verified, wiring implementation in progress

---

## Current State

The label system architecture is **genuinely product-aware** and functional. The remaining work is **integration wiring** between product modules and the label/export services.

---

## Architecture Verification

### Schema System - ✅ VERIFIED
```
LabelSchema (abstract base)
├── TabletLabelSchema - 6 sections, tablet-specific fields
├── PerfumeLabelSchema - 6 sections, perfume-specific fields  
└── CandleLabelSchema - 6 sections, candle-specific fields

LabelSchemaRegistry
├── Maps ProductType → LabelSchema
├── Validates batch data against schema
└── Provides field metadata
```

### Font System - ✅ VERIFIED
```
FontManager
├── Discovers 1,790+ system fonts
├── Cross-platform paths (Linux/macOS/Windows)
├── 5-level fallback chain
└── PIL integration for rendering
```

### Label Generation - ✅ VERIFIED
```
LabelGenerator
├── Uses FontManager for fonts
├── 300 DPI default (configurable)
├── Outputs: PNG, PDF, PIL Image
├── Product-aware via LabelSchemaRegistry
└── Renders sections with proper styling
```

---

## Wiring Implementation Plan

### Phase 1: Label Preview Dialog (CRITICAL)

Create a reusable label preview dialog that all product modules can use:

```python
class LabelPreviewDialog(tk.Toplevel):
    """
    Reusable label preview dialog.
    
    Features:
    - Display generated label image
    - Zoom in/out
    - Print label
    - Save to file
    - Close/refresh
    """
    
    def __init__(self, parent, batch_data: dict, product_type: ProductType):
        self.batch_data = batch_data
        self.product_type = product_type
        self.label_generator = LabelGenerator()
        self.schema = LabelSchemaRegistry.get_schema(product_type)
        
    def generate_preview(self) -> PIL.Image:
        """Generate label image from batch data."""
        return self.label_generator.generate_label(
            batch_data=self.batch_data,
            schema=self.schema
        )
```

### Phase 2: Wire Product Modules

Update each product module's `_generate_label()` method:

```python
# Before (placeholder)
def _generate_label(self):
    messagebox.showinfo("Label", "Label generation would open here...")

# After (actual implementation)
def _generate_label(self):
    """Generate and preview label for current batch."""
    batch = self._get_current_batch()
    if not batch:
        messagebox.showwarning("No Batch", "Please select a batch first")
        return
    
    # Convert batch to label data
    label_data = self._batch_to_label_data(batch)
    
    # Show preview dialog
    dialog = LabelPreviewDialog(self, label_data, self.PRODUCT_TYPE)
    dialog.grab_set()
```

### Phase 3: Export Integration

Create export dialog and wire to product modules:

```python
class ExportDialog(tk.Toplevel):
    """
    Export dialog for batch data.
    
    Features:
    - Format selection (JSON, CSV, PDF)
    - Export preview
    - Save to file
    """
    
    def __init__(self, parent, batch, product_type: ProductType):
        self.batch = batch
        self.product_type = product_type
        self.export_manager = ExportManager()
```

---

## Implementation Files

### New Files to Create

| File | Purpose | Lines |
|------|---------|-------|
| `lab_os/gui/dialogs/label_preview.py` | Label preview dialog | ~200 |
| `lab_os/gui/dialogs/export_dialog.py` | Export dialog | ~150 |
| `lab_os/gui/dialogs/__init__.py` | Dialog exports | ~20 |

### Files to Modify

| File | Changes |
|------|---------|
| `lab_os/gui/modules/perfume_module.py` | Wire _generate_label(), add export |
| `lab_os/gui/modules/candle_module.py` | Wire _generate_label(), add export |
| `lab_os/gui/modules/repellent_module.py` | Wire _generate_label(), add export (when created) |
| `lab_os/gui/__init__.py` | Export dialogs |

---

## Label Data Mapping

Each product module must convert batch data to label data:

### Perfume Module
```python
def _batch_to_label_data(self, batch: PerfumeBatch) -> dict:
    return {
        "brand": "Atelier Parfum",
        "perfume_name": batch.formula.name,
        "batch_id": batch.batch_id,
        "date": batch.created_at.strftime("%Y-%m-%d"),
        "concentration": batch.formula.concentration.display_name,
        "volume_ml": str(int(batch.formula.target_volume_ml)),
        "top_notes": self._format_notes(batch.formula.top_notes),
        "heart_notes": self._format_notes(batch.formula.heart_notes),
        "base_notes": self._format_notes(batch.formula.base_notes),
        "operator": batch.operator,
    }
```

### Candle Module
```python
def _batch_to_label_data(self, batch: CandleBatch) -> dict:
    return {
        "brand": "Atelier Candles",
        "candle_name": batch.formula.name,
        "batch_id": batch.batch_id,
        "pour_date": batch.created_at.strftime("%Y-%m-%d"),
        "wax_type": batch.formula.wax_type.display_name,
        "net_weight": str(int(batch.formula.target_weight_g)),
        "fragrance_load": f"{batch.formula.fragrance_load_percent:.0f}",
        "wick_type": batch.formula.wick_type.display_name if batch.formula.wick_type else "",
        "operator": batch.operator,
    }
```

---

## Validation Plan

### Test 1: Schema Verification
```python
# Verify each product type has correct schema
for pt in ProductType:
    schema = LabelSchemaRegistry.get_schema(pt)
    assert schema is not None, f"Missing schema for {pt}"
    assert len(schema.sections) > 0, f"Empty schema for {pt}"
```

### Test 2: Label Generation
```python
# Verify label generation works
generator = LabelGenerator()
for pt in ProductType:
    schema = LabelSchemaRegistry.get_schema(pt)
    test_data = {"batch_id": "TEST-001", "date": "2026-03-26"}
    image = generator.generate_label(test_data, schema)
    assert image is not None, f"Label generation failed for {pt}"
```

### Test 3: Product Module Integration
```python
# Verify product modules can generate labels
for module_class in [PerfumeModule, CandleModule]:
    module = module_class(parent, context)
    assert hasattr(module, '_generate_label'), f"Missing _generate_label in {module_class}"
    assert hasattr(module, '_batch_to_label_data'), f"Missing _batch_to_label_data in {module_class}"
```

---

## Success Criteria

- [ ] Label preview dialog displays correctly
- [ ] Product modules can generate labels
- [ ] Labels are product-specific (different content per type)
- [ ] Export dialog works for all formats
- [ ] Print functionality works
- [ ] Save to file works

---

*End of Label System Refactor - Wiring Implementation*
