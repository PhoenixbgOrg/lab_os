# Archive Files - Reference Only

**Date:** 2026-03-27  
**Purpose:** Document archive files and their status

---

## Archive Files

The following files in this directory are **ARCHIVE/REFERENCE ONLY** and are **NOT part of the canonical application**:

### 1. `lab_os_v10_working_original.py`
- **Status:** Archive / Reference
- **Purpose:** Original single-file version of the application
- **Size:** ~159KB
- **Content:** Contains legacy RepellentModule, PerfumeModule, and AdminModule implementations
- **Note:** This file was the starting point for the refactored `lab_os/` package structure

### 2. `lab_os_v10_working.py`
- **Status:** Archive / Working Copy (potentially outdated)
- **Purpose:** Working copy that may contain experimental changes
- **Size:** ~116KB
- **Content:** May be outdated compared to canonical `lab_os/` package
- **Note:** Do not use for quality validation or import testing

---

## Canonical Application

The **canonical application** is located in the `lab_os/` directory:

```
lab_os/
├── __init__.py
├── core/           # Config, Theme, Settings, ProductType
├── domain/         # Models and label schemas
├── services/       # Business logic services
└── gui/            # GUI modules and dialogs
```

**Entry point:** `lab_os/gui/app_shell.py`

---

## Quality Validation Scope

When performing quality checks, imports validation, or syntax checking:

✅ **DO validate:**
- All files in `lab_os/` directory
- All files in `lab_os/gui/dialogs/`
- All files in `lab_os/gui/modules/`
- All files in `lab_os/services/`
- All files in `lab_os/domain/`
- All files in `lab_os/core/`

❌ **DO NOT validate:**
- `lab_os_v10_working_original.py`
- `lab_os_v10_working.py`
- `__pycache__/` directories
- Any `.pyc` files

---

## Using Archive Content

If you need to extract functionality from the archive files:

1. **Read and understand** the relevant code section
2. **Adapt to current architecture** (follow `lab_os/` patterns)
3. **Place in appropriate module** (domain/service/gui)
4. **Update exports** in `__init__.py` files
5. **Test integration** with existing modules

---

## Historical Context

The archive files represent earlier iterations of the application before the modular refactor:

- **Single-file design:** All code in one file
- **Mixed concerns:** UI, business logic, and data mixed together
- **Limited extensibility:** Hard to add new product types

The current `lab_os/` package structure addresses these issues:

- **Separation of concerns:** Domain, services, GUI layers
- **Product-aware architecture:** Each product type has its own models and schema
- **Extensible:** New product types can be added following established patterns

---

*End of Archive Documentation*
