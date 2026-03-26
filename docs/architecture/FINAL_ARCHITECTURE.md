# Final Architecture Documentation

**Version:** 11.0.0  
**Date:** 2026-03-26  
**Status:** Consolidated

---

## Executive Summary

The Laboratory OS has been refactored from a monolithic single-file application to a modular, layered architecture while preserving all working functionality. The new architecture provides:

- **Clear separation of concerns** between UI, domain, and services
- **Shared service layer** for fonts, labels, exports, and workflows
- **Product-aware label system** supporting tablets, perfumes, and candles
- **Unified application shell** with consistent navigation and styling
- **Extensible module system** for future product families

---

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ Repellent   │ │  Perfume    │ │   Candle    │           │
│  │   Module    │ │   Module    │ │   Module    │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ Production  │ │  Inventory  │ │    Admin    │           │
│  │   Module    │ │   Module    │ │   Module    │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
├─────────────────────────────────────────────────────────────┤
│                      SERVICE LAYER                           │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ FontManager │ │LabelGenerator│ │ExportManager│           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
│  ┌─────────────┐                                            │
│  │WorkflowEngine│                                           │
│  └─────────────┘                                            │
├─────────────────────────────────────────────────────────────┤
│                      DOMAIN LAYER                            │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │   Label     │ │   Label     │ │   Label     │           │
│  │   Schema    │ │   Section   │ │   Field     │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
│  ┌─────────────────────────────────────────────┐           │
│  │         LabelSchemaRegistry                  │           │
│  └─────────────────────────────────────────────┘           │
├─────────────────────────────────────────────────────────────┤
│                    INFRASTRUCTURE LAYER                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ ConfigManager│ │    Theme    │ │ AppContext  │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
│  ┌─────────────┐                                            │
│  │  ProductType │                                           │
│  └─────────────┘                                            │
└─────────────────────────────────────────────────────────────┘
```

---

## Layer Responsibilities

### 1. Infrastructure Layer (`lab_os/core/`)

**Purpose:** Foundation services used by all other layers.

| Component | Responsibility |
|-----------|----------------|
| `ProductType` | Product family constants and metadata |
| `ConfigManager` | JSON configuration persistence |
| `Theme` | UI styling and color constants |
| `AppContext` | Shared application state and event system |

**Key Features:**
- Cross-platform configuration directory
- Dark theme color palette
- Event-driven state management
- User permission system

---

### 2. Domain Layer (`lab_os/domain/`)

**Purpose:** Business logic and domain models.

| Component | Responsibility |
|-----------|----------------|
| `LabelSchema` | Abstract base for product-specific labels |
| `LabelSection` | Grouped fields on a label |
| `LabelField` | Individual field definition |
| `LabelSchemaRegistry` | Central schema registration |
| `TabletLabelSchema` | Tablet-specific label layout |
| `PerfumeLabelSchema` | Perfume-specific label layout |
| `CandleLabelSchema` | Candle-specific label layout |

**Key Features:**
- Product-aware label definitions
- Conditional field visibility
- Field formatting
- Extensible schema system

---

### 3. Service Layer (`lab_os/services/`)

**Purpose:** Business operations and external integrations.

| Component | Responsibility |
|-----------|----------------|
| `FontManager` | Cross-platform font loading with fallback |
| `LabelGenerator` | Product-aware label rendering |
| `WorkflowEngine` | Production workflow step management |
| `ExportManager` | Data export (JSON, CSV, ZIP) |

**Key Features:**
- 6-level font fallback chain
- QR code generation
- Workflow progress tracking
- Multiple export formats

---

### 4. Presentation Layer (`lab_os/gui/`)

**Purpose:** User interface and interaction.

| Component | Responsibility |
|-----------|----------------|
| `BaseModule` | Common module functionality |
| `LabOSApp` | Main application shell |
| `RepellentModule` | Tablet production UI |
| `PerfumeModule` | Perfume formulation UI |
| `CandleModule` | Candle production UI |
| `ProductionModule` | Batch management UI |
| `InventoryModule` | Material database UI |
| `AdminModule` | System configuration UI |

**Key Features:**
- Consistent dark theme
- Notebook-based navigation
- Shared toolbar components
- Error handling utilities

---

## Package Structure

```
lab_os/
├── __init__.py              # Package exports
├── core/                    # Infrastructure layer
│   ├── __init__.py
│   ├── product_types.py     # ProductType enum
│   ├── config_manager.py    # ConfigManager
│   ├── theme.py             # Theme constants
│   └── app_context.py       # AppContext
├── domain/                  # Domain layer
│   ├── __init__.py
│   ├── label_schema.py      # Base schema classes
│   └── schemas.py           # Product-specific schemas
├── services/                # Service layer
│   ├── __init__.py
│   ├── font_manager.py      # Font management
│   ├── label_generator.py   # Label generation
│   ├── workflow_engine.py   # Workflow management
│   └── export_manager.py    # Export functionality
├── gui/                     # Presentation layer
│   ├── __init__.py
│   ├── base_module.py       # Base module class
│   ├── app_shell.py         # Main application
│   └── modules/             # Product modules
│       ├── __init__.py
│       ├── repellent.py     # Repellent module
│       ├── perfume.py       # Perfume module
│       ├── candle.py        # Candle module
│       ├── production.py    # Production module
│       ├── inventory.py     # Inventory module
│       └── admin.py         # Admin module
└── main.py                  # Entry point
```

---

## Key Design Decisions

### 1. Single-File Deployment Preserved

While the code is organized into modules, the application can still be deployed as a single file by combining all modules. This maintains the simplicity of the original design.

### 2. Backward Compatibility

All existing configuration files (`~/.labos_configs/*.json`) remain compatible. No data migration required.

### 3. Product-Aware Labels

The label system is fully product-aware:
- Each product type has its own schema
- Labels show product-specific fields
- Font and layout adapt to content

### 4. Shared Services

Common functionality is centralized:
- Font loading with fallback
- Label generation
- Export management
- Workflow tracking

### 5. Event-Driven Architecture

The `AppContext` provides an event system for loose coupling between modules:
- Batch change notifications
- State change tracking
- Module communication

---

## Extension Points

### Adding a New Product Type

1. Add to `ProductType` enum:
```python
SOAP = "soap"
```

2. Create schema class:
```python
class SoapLabelSchema(LabelSchema):
    product_type = ProductType.SOAP
    
    def _build_schema(self):
        # Define sections and fields
        pass
    
    def get_title(self, batch_data):
        return "HANDMADE SOAP"
```

3. Register schema:
```python
LabelSchemaRegistry.register(SoapLabelSchema)
```

4. Create GUI module:
```python
class SoapModule(BaseModule):
    MODULE_NAME = "Сапун"
    MODULE_ICON = "🧼"
```

### Adding a New Export Format

Extend `ExportManager`:
```python
def export_pdf(self, data, filename=None):
    # PDF export implementation
    pass
```

### Adding a New Workflow Step

Extend `WorkflowEngine`:
```python
def _get_step_description(self, step_name):
    descriptions = {
        "NEW_STEP": "Description",
    }
    return descriptions.get(step_name, step_name)
```

---

## Data Flow

### Batch Creation Flow

```
User Input (GUI)
      ↓
ProductionModule
      ↓
ConfigManager.save("batches.json")
      ↓
Context.emit("batch_changed")
      ↓
All modules notified
```

### Label Generation Flow

```
Batch Selected
      ↓
LabelGenerator.generate_label()
      ↓
ProductType → LabelSchemaRegistry
      ↓
Product-specific schema
      ↓
FontManager (fonts)
      ↓
PIL Image → PNG
```

### Export Flow

```
Export Request
      ↓
ExportManager
      ↓
Format selection (JSON/CSV/ZIP)
      ↓
Data transformation
      ↓
File written to ~/labos_exports/
```

---

## Configuration Files

All configuration stored in `~/.labos_configs/`:

| File | Purpose |
|------|---------|
| `repellent.json` | Tablet formulas and ingredients |
| `inventory.json` | Material stock levels |
| `batches.json` | Batch records |
| `perfume_accords.json` | Perfume accord library |
| `suppliers.json` | Supplier directory |
| `production_defaults.json` | Default production settings |
| `qc_rules.json` | QC criteria by product type |
| `system_settings.json` | UI and system settings |
| `workflows.json` | Custom workflow definitions |

---

## Performance Considerations

- **Font caching:** Fonts loaded once, reused
- **Schema singletons:** Registered once at startup
- **Lazy imports:** PIL/qrcode only loaded when needed
- **Event-driven:** No polling, only event notifications

---

## Security Notes

- Configs stored in user home directory
- No encryption (add if needed for sensitive data)
- File permissions depend on OS defaults
- No network communication

---

## Migration from v10.x

### Automatic Migration

1. Config files are automatically merged with defaults
2. Existing batches work without changes
3. No data loss

### Manual Steps

1. Backup existing configs:
```bash
cp -r ~/.labos_configs ~/.labos_configs.backup
```

2. Install new version

3. Verify configs loaded correctly

---

*End of Final Architecture Documentation*
