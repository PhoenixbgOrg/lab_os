# Application Shell and Module Boundaries

**Version:** 11.0.0  
**Date:** 2026-03-26

---

## Application Shell (`LabOSApp`)

The `LabOSApp` class serves as the unified entry point and container for all modules.

### Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Window Management** | Main window setup, sizing, theming |
| **Menu System** | File, View, Help menus |
| **Module Container** | Notebook widget holding all modules |
| **Service Initialization** | FontManager, LabelGenerator, ExportManager |
| **Event Coordination** | Context events, module communication |
| **Status Display** | Status bar with current state |

### Lifecycle

```
1. __init__()
   ├── _init_core()         # Initialize services
   ├── _setup_window()      # Configure main window
   ├── _create_menu()       # Create menu bar
   ├── _create_layout()     # Create main layout
   ├── _init_modules()      # Load all modules
   └── _setup_events()      # Bind event handlers

2. mainloop()              # Run application

3. _on_exit()              # Cleanup on close
```

### Public Interface

```python
class LabOSApp(tk.Tk):
    # Class constants
    APP_NAME = "Laboratory OS"
    APP_VERSION = "11.0.0"
    
    # Services (available to all modules)
    font_manager: FontManager
    label_generator: LabelGenerator
    export_manager: ExportManager
    context: AppContext
    
    # Module access
    modules: Dict[str, BaseModule]
```

---

## Module Boundaries

### Module Base Class (`BaseModule`)

All modules extend `BaseModule` which provides:

```python
class BaseModule(tk.Frame):
    # Metadata (override in subclass)
    MODULE_NAME: str = "Base Module"
    MODULE_ICON: str = "📋"
    MODULE_DESCRIPTION: str = ""
    
    # Common functionality
    context: AppContext           # Shared application state
    
    # UI utilities
    show_error(message, title)
    show_warning(message, title)
    show_info(message, title)
    ask_yes_no(message, title)
    create_toolbar_button(parent, text, command, icon, bg)
    create_labeled_entry(parent, label, variable, width)
    
    # Lifecycle hooks
    refresh()                     # Refresh module data
    on_activate()                 # Called when tab selected
    on_deactivate()               # Called when tab deselected
```

### Module Layout Standard

Each module follows a consistent layout:

```
┌─────────────────────────────────────────┐
│ Header                                  │
│ [Icon] Module Name    Description       │
├─────────────────────────────────────────┤
│                                         │
│ Content Area                            │
│ (Module-specific content)               │
│                                         │
├─────────────────────────────────────────┤
│ Footer (optional)                       │
│ Status, buttons, etc.                   │
└─────────────────────────────────────────┘
```

---

## Module Catalog

### 1. RepellentModule

**Purpose:** Tablet/repellent production management

**Features:**
- Formula version selection
- Ingredient display with categories
- Batch calculator
- Formula info display

**Data:** `repellent.json`

**Boundaries:**
- Reads: repellent config, inventory
- Writes: none (calculator only)

---

### 2. PerfumeModule

**Purpose:** Perfume formulation and calculation

**Features:**
- Formula input (ingredient:percent)
- Volume/concentration calculation
- Accord management
- Results display

**Data:** `perfume_accords.json`

**Boundaries:**
- Reads: accord config
- Writes: accord definitions

---

### 3. CandleModule

**Purpose:** Candle production management

**Features:**
- Wax type selection
- Fragrance load calculation
- Pouring parameters
- Batch management

**Data:** `batches.json`, candle CSV data

**Boundaries:**
- Reads: batch data, reference data
- Writes: batch records

---

### 4. ProductionModule

**Purpose:** Batch workflow management and label generation

**Features:**
- Batch list with filtering
- Status workflow tracking
- Cost calculation
- Burn time prediction
- QC data entry
- Label preview and export

**Data:** `batches.json`, `inventory.json`

**Boundaries:**
- Reads: batch data, inventory, repellent config
- Writes: batch records, inventory reservations

**Integration:**
- Uses `LabelGenerator` for labels
- Uses `WorkflowEngine` for status tracking
- Emits `batch_changed` events

---

### 5. InventoryModule

**Purpose:** Material database management

**Features:**
- Material list with stock levels
- Low stock warnings
- Supplier tracking
- Add/edit materials

**Data:** `inventory.json`

**Boundaries:**
- Reads: inventory data
- Writes: inventory records

---

### 6. AdminModule

**Purpose:** System configuration and management

**Features:**
- Materials management
- Categories configuration
- Repellent formulas
- Perfume accords
- Dosage rules
- Production defaults
- QC rules
- Suppliers
- System settings
- Import/Export

**Data:** All configuration files

**Boundaries:**
- Reads/Writes: all config files

---

## Inter-Module Communication

### Event-Based Communication

Modules communicate through the `AppContext` event system:

```python
# Publishing event
context.emit("batch_changed", batch_id="TAB-001", product_type="tablet")

# Subscribing to event
context.subscribe("batch_changed", on_batch_changed)

def on_batch_changed(batch_id, product_type):
    # Handle event
    pass
```

### Standard Events

| Event | Payload | Description |
|-------|---------|-------------|
| `batch_changed` | `batch_id`, `product_type` | Active batch changed |
| `batch_cleared` | `batch_id` | Active batch cleared |
| `state_changed` | `dirty` | Unsaved changes state |
| `user_changed` | `username`, `role`, `old_user` | User changed |

### Direct Service Access

Modules can access shared services directly:

```python
# Access font manager
font = self.context.font_manager.get_font(spec)

# Generate label
image = self.context.label_generator.generate_label(batch_data)

# Export data
path = self.context.export_manager.export_json(data)
```

---

## Module Isolation Rules

### What Modules CAN Do

- ✅ Access their own UI components
- ✅ Read from any config file
- ✅ Write to their designated config files
- ✅ Emit events through AppContext
- ✅ Access shared services
- ✅ Call public methods on other modules

### What Modules CANNOT Do

- ❌ Directly modify another module's UI
- ❌ Write to another module's config files
- ❌ Access another module's private attributes
- ❌ Make assumptions about module load order

---

## Module Registration

Modules are registered in `LabOSApp._init_modules()`:

```python
def _init_modules(self) -> None:
    self.modules: Dict[str, BaseModule] = {}
    
    module_classes = [
        RepellentModule,
        PerfumeModule,
        CandleModule,
        ProductionModule,
        InventoryModule,
        AdminModule,
    ]
    
    for module_class in module_classes:
        module = module_class(self.notebook, self.context)
        self.modules[module_class.MODULE_NAME] = module
        self.notebook.add(
            module,
            text=f" {module_class.MODULE_ICON} {module_class.MODULE_NAME} "
        )
```

---

## Adding a New Module

1. Create module file:
```python
# lab_os/gui/modules/my_module.py
from ..base_module import BaseModule

class MyModule(BaseModule):
    MODULE_NAME = "My Module"
    MODULE_ICON = "🔧"
    MODULE_DESCRIPTION = "Module description"
    
    def _create_content(self) -> None:
        # Create module content
        pass
```

2. Register in `__init__.py`:
```python
from .my_module import MyModule
__all__.append("MyModule")
```

3. Add to `LabOSApp._init_modules()`:
```python
module_classes = [
    # ... existing modules
    MyModule,
]
```

---

## Module Testing

### Unit Testing

Test module in isolation:

```python
def test_repellent_module():
    app = LabOSApp()
    module = RepellentModule(app.notebook, app.context)
    
    # Test module functionality
    assert module.MODULE_NAME == "Таблети"
```

### Integration Testing

Test module interactions:

```python
def test_batch_creation_flow():
    app = LabOSApp()
    
    # Create batch in ProductionModule
    production = app.modules["Производство"]
    production.create_batch(...)
    
    # Verify event emitted
    assert app.context.active_batch_id is not None
```

---

*End of Application Shell and Module Boundaries Documentation*
