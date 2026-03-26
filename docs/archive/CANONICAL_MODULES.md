# Canonical Modules Documentation

**Version:** 2.0  
**Date:** 2026-03-27  
**Status:** All core modules implemented

---

## Overview

This document identifies the canonical (authoritative) modules that form the core of the unified Laboratory OS application.

---

## Canonical Application Structure

```
lab_os/
│
├── Core Infrastructure
│   ├── ConfigManager       # JSON-based configuration persistence
│   ├── Theme               # UI theming and styling
│   ├── SettingsManager     # Hierarchical settings management
│   └── FontManager         # Cross-platform font management
│
├── Domain Layer
│   ├── ProductType         # Product family constants (Enum)
│   ├── LabelSchema         # Abstract label schema base
│   ├── LabelSchemaRegistry # Schema registration and lookup
│   ├── TabletLabelSchema   # Tablet-specific labels (6 sections)
│   ├── PerfumeLabelSchema  # Perfume-specific labels (9 sections)
│   ├── CandleLabelSchema   # Candle-specific labels (8 sections)
│   ├── tablet_models.py    # Tablet domain models
│   ├── perfume_models.py   # Perfume domain models
│   └── candle_models.py    # Candle domain models
│
├── Services Layer
│   ├── FontManager         # Font discovery and fallback
│   ├── LabelGenerator      # Product-aware label generation
│   ├── ExportManager       # JSON/CSV/ZIP export
│   ├── WorkflowEngine      # Workflow step management
│   ├── tablet_service.py   # Tablet business logic
│   ├── perfume_service.py  # Perfume business logic
│   └── candle_service.py   # Candle business logic
│
├── GUI Layer
│   ├── dialogs/
│   │   ├── label_preview.py    # Label preview dialog
│   │   └── export_dialog.py    # Export dialog
│   └── modules/
│       ├── tablet_module.py    # ✅ IMPLEMENTED - Tablet production
│       ├── perfume_module.py   # ✅ IMPLEMENTED - Perfume production
│       ├── candle_module.py    # ✅ IMPLEMENTED - Candle production
│       └── admin_module.py     # ✅ IMPLEMENTED - System config
│
└── Main Application
    └── app_shell.py        # LabOSApp main window
```

---

## Implemented GUI Modules

### TabletModule
**Purpose:** Repellent tablet production management  
**File:** `lab_os/gui/modules/tablet_module.py`  
**Status:** ✅ IMPLEMENTED

**Features:**
- Formula browser (Thasos v2.0, v2.1)
- Ingredient display with categories (charcoal, herbs, resins, binders, waxes)
- Batch calculator with cost tracking
- Production workflow (Mixing → Pressing → Drying → QC → Ready → Packaged)
- QC recording (burn time, smoke, aroma)
- Label generation
- Export functionality

**Data:** Uses `tablet_formulas.json` config

---

### PerfumeModule
**Purpose:** Perfume formulation and production  
**File:** `lab_os/gui/modules/perfume_module.py`  
**Status:** ✅ IMPLEMENTED

**Features:**
- Formula editor with accord expansion
- Olfactory pyramid visualization
- Batch creation and workflow tracking
- Maturation monitoring
- Evaluation scoring
- Label generation
- Export functionality

**Data:** Uses `perfume_accords.json` config

---

### CandleModule
**Purpose:** Candle production and workflow management  
**File:** `lab_os/gui/modules/candle_module.py`  
**Status:** ✅ IMPLEMENTED

**Features:**
- Formula editor with wax/wick/vessel selection
- Batch calculator with fragrance load calculations
- Workflow tracking with temperature logging
- Cure monitoring
- QC recording (hot/cold throw)
- Label generation
- Export functionality

**Data:** Uses candle configs

---

### AdminModule
**Purpose:** System configuration and administration  
**File:** `lab_os/gui/modules/admin_module.py`  
**Status:** ✅ IMPLEMENTED

**Tabs:**
- Company Settings
- Product Types
- System Settings
- Import/Export

---

## Core Infrastructure

### ConfigManager
**Purpose:** Persistent configuration storage  
**Type:** Class with static methods  
**Dependencies:** None

```python
class ConfigManager:
    CONFIG_DIR = os.path.expanduser("~/.labos_configs")
    
    @classmethod
    def save(cls, filename: str, data: dict)
    
    @classmethod
    def load(cls, filename: str, default: dict = None) -> dict
```

**Used by:** All modules for data persistence

---

### Theme
**Purpose:** Centralized UI styling  
**Type:** Class with static attributes  
**Dependencies:** tkinter.ttk

```python
class Theme:
    BG = "#0e1117"
    PANEL = "#161b22"
    PANEL2 = "#1f2630"
    FG = "#e6edf3"
    ACCENT = "#58a6ff"
    WARN = "#f85149"
    INFO = "#58a6ff"
    MUTED = "#8b949e"
    SUCCESS = "#3fb950"
```

---

### FontManager
**Purpose:** Cross-platform font loading with fallback  
**Type:** Singleton class  
**Dependencies:** PIL (Pillow)

**Features:**
- Font discovery across platforms (Linux/macOS/Windows)
- 5-level fallback chain
- Font caching
- Style support (bold, italic)

---

## Domain Layer

### ProductType (Enum)
**Purpose:** Type-safe product family identifiers

```python
class ProductType(Enum):
    TABLET = "tablet"
    PERFUME = "perfume"
    CANDLE = "candle"
```

**Used by:** Label schemas, batch data, module selection

---

### LabelSchema (Abstract Base)
**Purpose:** Define product-specific label structure

**Implementations:**
- `TabletLabelSchema` - 6 sections (Bulgarian labels, QC, safety)
- `PerfumeLabelSchema` - 9 sections (pyramid, concentration, maturation)
- `CandleLabelSchema` - 8 sections (wax type, burn info, safety warnings)

---

### LabelGenerator
**Purpose:** Generate product-specific labels  
**Dependencies:** PIL, qrcode, FontManager, LabelSchema

**Features:**
- Product-aware rendering via LabelSchemaRegistry
- QR code generation
- Font management
- Section-based layout

---

## Product-Specific Label Schemas

### TabletLabelSchema
```python
class TabletLabelSchema(LabelSchema):
    product_type = ProductType.TABLET
    label_size = (384, 576)
    
    sections = [
        "main" (id, date, formula_version),
        "quantity" (quantity, weight),
        "production" (operator, status),
        "qc" (qc_burn_time, qc_smoke, qc_aroma) - conditional,
        "warnings" (safety_notes) - conditional,
        "experimental" (experimental warning) - conditional
    ]
```

### PerfumeLabelSchema
```python
class PerfumeLabelSchema(LabelSchema):
    product_type = ProductType.PERFUME
    label_size = (591, 827)
    
    sections = [
        "main" (brand, perfume_name, batch_id, date),
        "volume" (concentration, volume_ml, fragrance_volume),
        "pyramid" (top_notes, heart_notes, base_notes),
        "ingredients" (ingredients_list) - conditional,
        "accords" (accords_used) - conditional,
        "maturation" (maturation_weeks, status) - conditional,
        "production" (operator, crafted_by),
        "evaluation" (score, rating) - conditional,
        "safety" (alcohol_content, warnings)
    ]
```

### CandleLabelSchema
```python
class CandleLabelSchema(LabelSchema):
    product_type = ProductType.CANDLE
    label_size = (576, 800)
    
    sections = [
        "brand" (brand_name, candle_name, fragrance_name),
        "specs" (wax_type, net_weight, vessel_size, wick_type),
        "fragrance" (fragrance_name, family, load, notes),
        "batch" (batch_id, pour_date, operator, cure_status),
        "burn" (estimated_burn_time, first_burn_instruction),
        "safety" (6 required safety warnings),
        "company" (company_name, website, made_in),
        "qc" (qc_date, inspector, throw scores) - conditional
    ]
```

---

## Configuration Files

The application uses JSON configuration files stored in `~/.labos_configs/`:

| File | Purpose | Used By |
|------|---------|---------|
| `tablet_formulas.json` | Tablet formulas (Thasos) | TabletModule |
| `perfume_accords.json` | Accord library | PerfumeModule |
| `candle_*.json` | Candle configs | CandleModule |
| `batches.json` | Batch records | All modules |
| `system_settings.json` | UI and system settings | AdminModule |

---

## Module Dependencies

```
LabOSApp
├── TabletModule
│   ├── TabletService
│   │   └── TabletFormula, TabletBatch
│   ├── LabelPreviewDialog
│   │   └── LabelGenerator → TabletLabelSchema
│   └── ExportDialog
│       └── ExportManager
├── PerfumeModule
│   ├── PerfumeService
│   │   └── Formula, PerfumeBatch
│   ├── LabelPreviewDialog
│   │   └── LabelGenerator → PerfumeLabelSchema
│   └── ExportDialog
├── CandleModule
│   ├── CandleService
│   │   └── CandleFormula, CandleBatch
│   ├── LabelPreviewDialog
│   │   └── LabelGenerator → CandleLabelSchema
│   └── ExportDialog
└── AdminModule
    └── SettingsManager
        └── ConfigManager
```

---

## Extending the System

### Adding a New Product Type

1. Add constant to `ProductType`:
```python
SOAP = "soap"
```

2. Create domain models in `domain/soap_models.py`

3. Create service in `services/soap_service.py`

4. Create schema:
```python
class SoapLabelSchema(LabelSchema):
    product_type = ProductType.SOAP
    
    def _build_schema(self):
        # Define sections and fields
        pass
    
    def get_title(self, batch_data):
        return "HANDMADE SOAP"
```

5. Register schema:
```python
LabelSchemaRegistry.register(SoapLabelSchema)
```

6. Create GUI module in `gui/modules/soap_module.py`

7. Add to app_shell.py

---

## Testing Strategy

### Unit Tests (Recommended)
- `FontManager` - font loading and fallback
- `LabelGenerator` - label rendering
- `ConfigManager` - persistence
- Calculation functions

### Integration Tests
- Batch workflow (create → status changes → complete)
- Label generation for each product type
- Config save/load cycle

### Manual Tests
- UI responsiveness
- Font rendering on target platform
- Export/print functionality

---

## Performance Considerations

- **Font caching:** Fonts loaded once, reused
- **Schema singletons:** Registered once at startup
- **Lazy imports:** PIL/qrcode only loaded when needed
- **Service singletons:** One instance per service type

---

## Archive Files (Reference Only)

The following files are **NOT part of the canonical application**:

- `lab_os_v10_working_original.py` - Original single-file archive
- `lab_os_v10_working.py` - Working copy (may be outdated)

These files are preserved for reference but should not be imported or used.

---

*End of Canonical Modules Documentation*
