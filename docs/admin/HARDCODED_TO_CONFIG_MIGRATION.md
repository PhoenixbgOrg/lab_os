# Hardcoded to Configuration Migration Guide

**Version:** 1.0  
**Date:** 2026-03-26  
**Purpose:** Guide for migrating hardcoded settings to configurable JSON files

---

## Migration Strategy

### Phase 1: Infrastructure (Foundation)
1. Create `SettingsManager` class with validation
2. Create `ConfigurableEnum` base class
3. Update `ConfigManager` with new config files

### Phase 2: Extract Hardcoded Values
1. Move Theme constants → `theme.json`
2. Move ProductType data → `products.json`
3. Move Workflow steps → `workflows.json`
4. Move Material categories → `materials.json`

### Phase 3: Domain Models
1. Move WaxType enum → `products.json`
2. Move WickType enum → `products.json`
3. Move ConcentrationType enum → `products.json`
4. Move Accord library → `perfume_accords.json`

### Phase 4: Admin UI
1. Create comprehensive AdminModule
2. Add settings editors for each config file
3. Add validation and error handling
4. Add import/export functionality

---

## Detailed Migration Plan

### 1. Theme Migration (theme.py → theme.json)

**Current (Hardcoded):**
```python
class Theme:
    BG = "#0e1117"
    PANEL = "#161b22"
    ACCENT = "#58a6ff"
    FONT_FAMILY = "Segoe UI"
```

**Target (Configurable):**
```python
class Theme:
    """Theme loaded from configuration."""
    
    _settings = None
    
    @classmethod
    def load(cls):
        cls._settings = ConfigManager.load("theme.json")
    
    @classmethod
    def get(cls, key, default=None):
        if cls._settings is None:
            cls.load()
        return cls._settings.get(key, default)
    
    @classmethod
    @property
    def BG(cls):
        return cls.get("colors.bg", "#0e1117")
```

**Migration Steps:**
1. Create `theme.json` with current hardcoded values as defaults
2. Add `Theme.load()` call in app initialization
3. Replace direct constant access with property methods
4. Update all modules to use `Theme.get()` instead of direct access

---

### 2. Product Type Migration (product_types.py → products.json)

**Current (Hardcoded):**
```python
class ProductType(str, Enum):
    TABLET = "tablet"
    PERFUME = "perfume"
    CANDLE = "candle"
    
    @classmethod
    def get_display_name(cls, product_type: str) -> str:
        names = {
            cls.TABLET: "Таблети",
            cls.PERFUME: "Парфюм",
            cls.CANDLE: "Свещи",
        }
        return names.get(product_type, product_type.capitalize())
```

**Target (Configurable):**
```python
class ProductType(str, Enum):
    """Product types - core identifiers remain in code."""
    TABLET = "tablet"
    PERFUME = "perfume"
    CANDLE = "candle"
    COSMETIC = "cosmetic"
    CUSTOM = "custom"


class ProductTypeConfig:
    """Configurable product type data."""
    
    _config = None
    
    @classmethod
    def load(cls):
        cls._config = ConfigManager.load("products.json")
    
    @classmethod
    def get_display_name(cls, product_type: str) -> str:
        for pt in cls._config.get("product_types", []):
            if pt["id"] == product_type:
                return pt["display_name"]
        return product_type.capitalize()
    
    @classmethod
    def get_icon(cls, product_type: str) -> str:
        for pt in cls._config.get("product_types", []):
            if pt["id"] == product_type:
                return pt["icon"]
        return "📋"
    
    @classmethod
    def get_workflow_steps(cls, product_type: str) -> List[str]:
        workflows = ConfigManager.load("workflows.json")
        workflow = workflows.get("workflows", {}).get(product_type, {})
        return [step["id"] for step in workflow.get("steps", [])]
```

**Migration Steps:**
1. Create `products.json` with current product type data
2. Create `ProductTypeConfig` class
3. Update all references from `ProductType.get_display_name()` to `ProductTypeConfig.get_display_name()`
4. Add `ProductTypeConfig.load()` to app initialization

---

### 3. Workflow Migration (product_types.py → workflows.json)

**Current (Hardcoded):**
```python
@classmethod
def get_workflow_steps(cls, product_type: str) -> List[str]:
    workflows = {
        cls.TABLET: ["Mixing", "Pressing", "Drying", "QC", "Ready"],
        cls.PERFUME: ["Preparation", "Mixing", "Maturation", "Bottling", "QC", "Ready"],
        cls.CANDLE: ["Wax Prep", "Pouring", "Cooling", "Finishing", "QC", "Ready"],
    }
    return workflows.get(product_type, ["Started", "In Progress", "QC", "Ready"])
```

**Target (Configurable):**
```python
class WorkflowConfig:
    """Configurable workflow management."""
    
    _config = None
    
    @classmethod
    def load(cls):
        cls._config = ConfigManager.load("workflows.json")
    
    @classmethod
    def get_steps(cls, product_type: str) -> List[Dict]:
        workflow = cls._config.get("workflows", {}).get(product_type, {})
        return workflow.get("steps", [])
    
    @classmethod
    def get_step_display_name(cls, product_type: str, step_id: str) -> str:
        for step in cls.get_steps(product_type):
            if step["id"] == step_id:
                return step["display_name"]
        return step_id
    
    @classmethod
    def add_step(cls, product_type: str, step: Dict) -> bool:
        """Add new workflow step."""
        # Validate and add
        pass
    
    @classmethod
    def reorder_steps(cls, product_type: str, new_order: List[str]) -> bool:
        """Reorder workflow steps."""
        pass
```

**Migration Steps:**
1. Create `workflows.json` with current workflow definitions
2. Create `WorkflowConfig` class
3. Update all workflow references
4. Add workflow editor to AdminModule

---

### 4. Wax Type Migration (candle_models.py → products.json)

**Current (Hardcoded):**
```python
class WaxType(Enum):
    SOY_GOLDEN_464 = ("Soy Wax (Golden 464)", "soy", 6, 10, 14, 135, 185)
    COCONUT_C3 = ("Coconut Wax (C-3)", "coconut", 6, 12, 14, 185, 185)
    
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

**Target (Configurable):**
```python
@dataclass
class WaxType:
    """Wax type loaded from configuration."""
    id: str
    display_name: str
    category: str
    min_fragrance_percent: int
    max_fragrance_percent: int
    cure_days: int
    pour_temp_f: int
    melt_temp_f: int


class WaxTypeRegistry:
    """Registry for wax types loaded from config."""
    
    _types: Dict[str, WaxType] = {}
    
    @classmethod
    def load(cls):
        config = ConfigManager.load("products.json")
        cls._types = {}
        for wax_data in config.get("wax_types", []):
            wax = WaxType(**wax_data)
            cls._types[wax.id] = wax
    
    @classmethod
    def get(cls, wax_id: str) -> Optional[WaxType]:
        return cls._types.get(wax_id)
    
    @classmethod
    def get_all(cls) -> List[WaxType]:
        return list(cls._types.values())
    
    @classmethod
    def get_by_category(cls, category: str) -> List[WaxType]:
        return [w for w in cls._types.values() if w.category == category]
```

**Migration Steps:**
1. Add wax types to `products.json`
2. Create `WaxType` dataclass and `WaxTypeRegistry`
3. Replace `WaxType.SOY_GOLDEN_464` with `WaxTypeRegistry.get("soy_golden_464")`
4. Update all candle module references

---

### 5. Wick Type Migration (candle_models.py → products.json)

**Current (Hardcoded):**
```python
class WickType(Enum):
    CD_4 = ("CD-4", "cotton", 2.0, 2.5, "small")
    CD_6 = ("CD-6", "cotton", 2.5, 3.0, "small-medium")
```

**Target (Configurable):**
```python
@dataclass
class WickType:
    """Wick type loaded from configuration."""
    id: str
    display_name: str
    material: str
    min_diameter_in: float
    max_diameter_in: float
    size_category: str


class WickTypeRegistry:
    """Registry for wick types loaded from config."""
    
    _types: Dict[str, WickType] = {}
    
    @classmethod
    def load(cls):
        config = ConfigManager.load("products.json")
        cls._types = {}
        for wick_data in config.get("wick_types", []):
            wick = WickType(**wick_data)
            cls._types[wick.id] = wick
    
    @classmethod
    def get(cls, wick_id: str) -> Optional[WickType]:
        return cls._types.get(wick_id)
    
    @classmethod
    def get_all(cls) -> List[WickType]:
        return list(cls._types.values())
    
    @classmethod
    def get_for_vessel(cls, diameter_in: float) -> List[WickType]:
        return [
            w for w in cls._types.values()
            if w.min_diameter_in <= diameter_in <= w.max_diameter_in
        ]
```

---

### 6. Concentration Type Migration (perfume_models.py → products.json)

**Current (Hardcoded):**
```python
class ConcentrationType(Enum):
    PARFUM = ("Parfum / Extrait", 25.0, "15-40%", "6-12+ hours")
    EDP = ("Eau de Parfum", 15.0, "15-20%", "4-6 hours")
```

**Target (Configurable):**
```python
@dataclass
class ConcentrationType:
    """Concentration type loaded from configuration."""
    id: str
    display_name: str
    fragrance_percent: float
    range: str
    longevity: str


class ConcentrationRegistry:
    """Registry for concentration types."""
    
    _types: Dict[str, ConcentrationType] = {}
    
    @classmethod
    def load(cls):
        config = ConfigManager.load("products.json")
        cls._types = {}
        for conc_data in config.get("concentration_types", []):
            conc = ConcentrationType(**conc_data)
            cls._types[conc.id] = conc
    
    @classmethod
    def get(cls, conc_id: str) -> Optional[ConcentrationType]:
        return cls._types.get(conc_id)
```

---

## Backward Compatibility

### Migration Wrapper Pattern

```python
class ProductTypeCompat:
    """Backward-compatible wrapper for ProductType."""
    
    @staticmethod
    def get_display_name(product_type: str) -> str:
        """Try config first, fall back to hardcoded."""
        try:
            return ProductTypeConfig.get_display_name(product_type)
        except:
            # Fall back to old hardcoded method
            return ProductType.get_display_name(product_type)
```

### Config Versioning

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  "_migrated_from": "hardcoded"
}
```

---

## Validation Rules

### Setting Validators

```python
VALIDATORS = {
    # Theme
    "colors.bg": r"^#[0-9a-fA-F]{6}$",
    "fonts.size_normal": lambda v: 8 <= v <= 24,
    
    # Label
    "label.dpi": lambda v: 72 <= v <= 1200,
    "label.width_mm": lambda v: 20 <= v <= 100,
    "label.height_mm": lambda v: 20 <= v <= 150,
    
    # Wax
    "wax_types.*.min_fragrance_percent": lambda v: 0 <= v <= 20,
    "wax_types.*.max_fragrance_percent": lambda v: 0 <= v <= 20,
    "wax_types.*.cure_days": lambda v: 1 <= v <= 30,
    "wax_types.*.pour_temp_f": lambda v: 100 <= v <= 250,
    
    # UI
    "ui.ui_scale": lambda v: 0.5 <= v <= 2.0,
}
```

---

## Admin Module Structure

```
AdminModule
├── Company Settings
│   ├── Company Info (name, address, contact)
│   └── Branding (colors, logo)
├── Product Types
│   ├── List/Edit Product Types
│   ├── Concentration Types
│   ├── Wax Types
│   ├── Wick Types
│   └── Vessel Types
├── Workflows
│   ├── Workflow Editor
│   └── Step Management
├── Materials
│   ├── Categories
│   ├── Materials Database
│   └── Suppliers
├── Theme & UI
│   ├── Colors
│   ├── Fonts
│   └── Spacing
├── System Settings
│   ├── Paths
│   ├── Backup
│   ├── Export
│   └── Label
├── QC Rules
│   └── QC Criteria Editor
└── Import/Export
    ├── Export All Configs
    ├── Import Configs
    └── Reset to Defaults
```

---

## Implementation Checklist

### Phase 1: Infrastructure
- [ ] Create `SettingsManager` class
- [ ] Add validation framework
- [ ] Update `ConfigManager` with new defaults

### Phase 2: Config Files
- [ ] Create `company.json` defaults
- [ ] Create `products.json` defaults
- [ ] Create `workflows.json` defaults
- [ ] Create `materials.json` defaults
- [ ] Create `theme.json` defaults
- [ ] Create `system.json` defaults
- [ ] Create `qc_rules.json` defaults

### Phase 3: Refactoring
- [ ] Refactor `Theme` class
- [ ] Create `ProductTypeConfig` class
- [ ] Create `WorkflowConfig` class
- [ ] Create `WaxTypeRegistry` class
- [ ] Create `WickTypeRegistry` class
- [ ] Create `ConcentrationRegistry` class

### Phase 4: Admin Module
- [ ] Create `AdminModule` base structure
- [ ] Implement Company Settings tab
- [ ] Implement Product Types tab
- [ ] Implement Workflows tab
- [ ] Implement Materials tab
- [ ] Implement Theme & UI tab
- [ ] Implement System Settings tab
- [ ] Implement QC Rules tab
- [ ] Implement Import/Export tab

### Phase 5: Testing
- [ ] Test all config validations
- [ ] Test backward compatibility
- [ ] Test admin module UI
- [ ] Test import/export functionality

---

*End of Migration Guide*
