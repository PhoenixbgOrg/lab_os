# Admin Panel Audit

**Date:** 2026-03-26  
**Auditor:** Code Analysis  
**Scope:** Complete audit of admin/configuration functionality

---

## Executive Summary

The Laboratory OS has a **partial admin infrastructure** but lacks a comprehensive, centralized admin panel. While `ConfigManager` provides a solid foundation for configuration persistence, many critical settings remain hardcoded across modules, and the existing AdminModule (referenced in architecture docs) is not fully implemented.

---

## Root Problems Found

### 1. NO COMPREHENSIVE ADMIN MODULE EXISTS

**Problem:** The AdminModule referenced in architecture documentation is not fully implemented.

**Evidence:**
- `lab_os/gui/modules/admin.py` does not exist
- Only placeholder references in `app_shell.py` import statements
- No centralized admin UI for configuration management

**Impact:** Users must manually edit JSON config files or rely on scattered UI controls.

---

### 2. HARDCODED SETTINGS THROUGHOUT CODEBASE

#### Theme Constants (theme.py)
```python
# All hardcoded - no runtime configuration
BG = "#0e1117"
PANEL = "#161b22"
ACCENT = "#58a6ff"
FONT_FAMILY = "Segoe UI"
FONT_SIZE_NORMAL = 10
```

**Problem:** Cannot customize colors, fonts, or spacing without code changes.

---

#### Product Type Definitions (product_types.py)
```python
# Hardcoded display names, icons, workflows
names = {
    cls.TABLET: "Таблети",
    cls.PERFUME: "Парфюм",
    cls.CANDLE: "Свещи",
}

icons = {
    cls.TABLET: "🦟",
    cls.PERFUME: "🌸",
    cls.CANDLE: "🕯️",
}

workflows = {
    cls.TABLET: ["Mixing", "Pressing", "Drying", "QC", "Ready"],
    cls.PERFUME: ["Preparation", "Mixing", "Maturation", "Bottling", "QC", "Ready"],
}
```

**Problem:** Cannot add new product types or modify workflows without code changes.

---

#### Font Manager Settings (font_manager.py)
```python
# Hardcoded font paths and fallback chain
FONT_PATHS = {
    'linux': ['/usr/share/fonts/truetype/dejavu/', ...],
    'darwin': ['/System/Library/Fonts/', ...],
}

FALLBACK_CHAIN = [
    ('DejaVu Sans', 'DejaVuSans'),
    ('Liberation Sans', 'LiberationSans'),
    ...
]
```

**Problem:** Cannot add custom font paths or modify fallback chain.

---

#### Wax Types (candle_models.py)
```python
# Hardcoded wax specifications
SOY_GOLDEN_464 = ("Soy Wax (Golden 464)", "soy", 6, 10, 14, 135, 185)
COCONUT_C3 = ("Coconut Wax (C-3)", "coconut", 6, 12, 14, 185, 185)
```

**Problem:** Cannot add new wax types or modify properties without code changes.

---

#### Perfume Concentrations (perfume_models.py)
```python
# Hardcoded concentration types
PARFUM = ("Parfum / Extrait", 25.0, "15-40%", "6-12+ hours")
EDP = ("Eau de Parfum", 15.0, "15-20%", "4-6 hours")
```

**Problem:** Cannot add custom concentration types.

---

### 3. CONFIG DEFAULTS ARE HARDCODED IN CONFIGMANAGER

```python
DEFAULTS = {
    "repellent.json": {
        "version": "Thasos v2.1",  # Hardcoded
        "base_weight": 30.0,        # Hardcoded
        "wax_per_tablet": 0.35,     # Hardcoded
    },
    "production_defaults.json": {
        "batch_prefix": "TAB",           # Hardcoded
        "default_batch_size": 24,        # Hardcoded
        "default_operator": "Алекс",     # Hardcoded
    },
    "system_settings.json": {
        "label_dpi": 300,               # Hardcoded
        "label_width_mm": 50,           # Hardcoded
        "label_height_mm": 70,          # Hardcoded
    }
}
```

**Problem:** Default values are embedded in code, not configurable.

---

### 4. NO CENTRALIZED SETTINGS UI

**Missing Admin Panels:**
- ❌ Company/Organization Settings
- ❌ User/Operator Management
- ❌ Product Type Configuration
- ❌ Material Database Editor
- ❌ Workflow Step Editor
- ❌ Label Template Editor
- ❌ Export Format Settings
- ❌ Backup/Restore Management
- ❌ System Paths Configuration

---

### 5. INCONSISTENT CONFIGURATION APPROACH

| Setting Type | Current Location | Configurable? |
|--------------|------------------|---------------|
| Batch prefixes | product_types.py | ❌ No |
| Workflow steps | product_types.py | ❌ No |
| Display names | product_types.py | ❌ No |
| Theme colors | theme.py | ❌ No |
| Font settings | theme.py | ❌ No |
| Label dimensions | ConfigManager defaults | ⚠️ Via JSON only |
| Production defaults | ConfigManager defaults | ⚠️ Via JSON only |
| QC rules | ConfigManager defaults | ⚠️ Via JSON only |
| Wax types | candle_models.py | ❌ No |
| Wick types | candle_models.py | ❌ No |
| Concentrations | perfume_models.py | ❌ No |
| Accord library | ConfigManager defaults | ⚠️ Via JSON only |

---

### 6. NO VALIDATION FOR CONFIGURATION CHANGES

**Problem:** When editing JSON configs directly:
- No validation of value ranges
- No type checking
- No dependency checking
- No rollback mechanism

**Example:** User could set `label_dpi: 0` or `fragrance_load: 50%` for soy wax.

---

### 7. MISSING CONFIGURATION DOCUMENTATION

**Problem:** No documentation for:
- Available configuration options
- Valid value ranges
- Configuration dependencies
- Default values

---

## Recommendations

### Immediate Priority (Must Have)

1. **Create comprehensive AdminModule** with organized sections
2. **Move hardcoded enums to configurable data** loaded from JSON
3. **Add configuration validation** for all settings
4. **Create settings documentation**

### Medium Priority (Should Have)

5. **Add import/export for all configuration types**
6. **Add configuration versioning**
7. **Add configuration backup/restore**
8. **Add user permission levels** for admin access

### Low Priority (Nice to Have)

9. **Add configuration change logging**
10. **Add configuration templates/presets**
11. **Add multi-language support for settings**

---

## Files Requiring Changes

| File | Changes Needed |
|------|----------------|
| `lab_os/gui/modules/admin.py` | CREATE NEW - Full admin module |
| `lab_os/core/config_manager.py` | ENHANCE - Add validation, more defaults |
| `lab_os/core/product_types.py` | REFACTOR - Load from config |
| `lab_os/core/theme.py` | REFACTOR - Load from config |
| `lab_os/services/font_manager.py` | REFACTOR - Load paths from config |
| `lab_os/domain/candle_models.py` | REFACTOR - Load wax/wick types from config |
| `lab_os/domain/perfume_models.py` | REFACTOR - Load concentrations from config |

---

## Conclusion

The application has a solid foundation with `ConfigManager`, but lacks:

1. **Centralized admin UI** for configuration management
2. **Runtime configurability** for many critical settings
3. **Validation** for configuration changes
4. **Documentation** for available options

**Estimated effort:** ~1500-2000 lines of code for comprehensive admin panel

---

*End of Admin Panel Audit*
