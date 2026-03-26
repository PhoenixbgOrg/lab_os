# Repository Audit Report

**Date:** 2026-03-26
**Auditor:** AI Assistant
**Scope:** Full repository analysis for Laboratory OS consolidation

---

## Executive Summary

This repository contains multiple generations of a laboratory/production management application with overlapping functionality across:
- Tablet/Repellent production
- Perfume/Fragrance formulation
- Candle manufacturing
- Label generation and printing
- Batch workflow management

The codebase has significant duplication, with at least 5 different calculator applications and 3 major GUI frameworks. The most complete implementation is `lab_os_v10_working.py` (3,233 lines) which contains a unified application with modular design.

---

## Repository Structure

```
/
├── Root Python Files (18 files)
│   ├── lab_os_v10_working.py      ← PRIMARY APPLICATION (3,233 lines)
│   ├── lab_os_v10_fixed.py        ← Truncated (187 lines)
│   ├── lab_os_v10_working_backup.py ← Backup (1,548 lines)
│   └── Various specialized tools...
├── ddd_tools/                     ← DDD-based architecture (incomplete)
│   ├── domain/                    ← Domain models (implemented)
│   ├── gui/                       ← GUI tabs (implemented)
│   ├── infrastructure/            ← Repositories (partial)
│   └── tests/                     ← Placeholders
├── lables/                        ← Label printing (empty placeholders)
├── Candals/                       ← Candle data files (CSV)
├── KIMI_EXPORT/                   ← Export bundles
└── docs/                          ← Documentation
```

---

## File Inventory

### Total Files: 129

| Category | Count | Lines of Code |
|----------|-------|---------------|
| Root Python | 18 | ~8,500 |
| ddd_tools Python | 78 | ~7,200 |
| Labels Python | 2 | ~12 |
| Data (CSV) | 8 | ~180 |
| Documentation | 10 | ~1,200 |
| Fonts/Binary | 5 | N/A |

---

## Critical Findings

### 1. DUPLICATE CODEBASES

**Severity: HIGH**

There are at least 5 different implementations of similar functionality:

| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| lab_os_v10_working.py | 3,233 | Unified Lab OS | **PRIMARY** |
| perfume_recipe_builder_linux_gui.py | 853 | Perfume calculator | DUPLICATE |
| perfume_recipe_builder_linux_gui(2).py | 519 | Perfume calculator | DUPLICATE |
| epellent_v7_pro.py | 500 | Repellent tool | DUPLICATE |
| accord_lab_pro.py | 786 | Accord manager | PARTIAL DUPLICATE |
| repellent_v6_16_simple.py | 197 | Simple repellent | OBSOLETE |

### 2. INCOMPLETE DDD IMPLEMENTATION

**Severity: MEDIUM**

The `ddd_tools/` directory contains a well-structured Domain-Driven Design architecture but:
- 43 files are **placeholders** (empty or nearly empty)
- Only 35 files have actual implementation
- Missing critical infrastructure (printing, db migrations)
- No integration with main application

**Implemented (35 files):**
- Domain models (batch, product, recipe, user, etc.)
- GUI tabs (production, materials, packaging, admin, history, recipes)
- Calculation engines (mix, price)
- Services (pricing, recipe, user)
- Infrastructure (storage, backup)

**Placeholder (43 files):**
- Most `__init__.py` files
- Domain services (batch, label, materials, packaging, product)
- Infrastructure repositories (most)
- Infrastructure printing (label_printer, pdf_generator)
- Utilities (all)
- Tests (all)

### 3. TRUNCATED/BROKEN FILES

**Severity: HIGH**

| File | Lines | Issue |
|------|-------|-------|
| lab_os_v10_fixed.py | 187 | **TRUNCATED** - ends mid-function |
| d100_MAZE_DRIVER.py | 113 | Incomplete driver script |
| test_d100.py | 20 | Minimal test stub |
| test_d100_FIXED.py | 29 | Minimal test stub |

### 4. BACKUP FILE PROLIFERATION

**Severity: LOW**

Multiple backup versions creating confusion:
- `lab_os_v10_working_backup.py` (1,548 lines)
- `main_window_bqckup.py` (typo in name)
- `materials_tab_backup.py`
- `ddd_data-backup-20251122-093038.sqlite3`

### 5. EMPTY LABELS MODULE

**Severity: MEDIUM**

The `lables/` directory contains:
- `label_gui_100x150_linux.py` - 6 lines (empty placeholder)
- `label_gui_100x150_win.py` - 6 lines (empty placeholder)
- Font files (DejaVuSans.ttf, DejaVuSans-Bold.ttf)
- `batch_counter.json` - empty

This appears to be a failed extraction or incomplete module.

### 6. PRODUCT-AWARE LABEL SYSTEM STATUS

**Severity: INFO**

The refactored version in `/mnt/okcomputer/output/lab_os_v10_working.py` contains:
- ✅ ProductType constants
- ✅ FontManager with fallback
- ✅ LabelSchema system
- ✅ LabelGenerator
- ✅ Product-specific schemas (Tablet, Perfume, Candle)

This is the **most advanced implementation** and should be considered canonical.

---

## Domain Coverage Analysis

### Tablets/Repellents
**Primary:** `lab_os_v10_working.py` - `RepellentModule`
**Duplicates:**
- `epellent_v7_pro.py` - Standalone repellent app
- `repellent_v6_15_TRUE_DARK.py` - Dark theme variant
- `repellent_v6_16_simple.py` - Simplified version
- `repellent_v7_0_20g_60min.py` - Specialized variant

### Perfumes
**Primary:** `lab_os_v10_working.py` - `PerfumeModule`
**Duplicates:**
- `perfume_recipe_builder_linux_gui.py` - Full recipe builder
- `perfume_recipe_builder_linux_gui(2).py` - Variant
- `perfume_calculator.py` - Calculator only
- `perfume_calculator1.py` - Variant
- `perfume_lab_v2.py` - Lab-style interface
- `accord_lab_pro.py` - Accord management
- `accord_lab_v1.py` - Simpler accord tool

### Candles
**Primary:** `lab_os_v10_working.py` (has candle support in schema)
**Data Files:** `Candals/*.csv` - Reference data
**Note:** No dedicated candle GUI module in main app

### Labels
**Primary:** `lab_os_v10_working.py` - `LabelGenerator` class
**Secondary:** `ddd_tools/domain/services/label_service.py` (placeholder)
**Specialized:** `d100_MAZE_DRIVER.py` - D100 label driver

---

## Architecture Comparison

### lab_os_v10_working.py (Monolithic)
```
Pros:
- Single file, easy to run
- All modules integrated
- Working product-aware labels
- 3,233 lines of proven code

Cons:
- Monolithic design
- No separation of concerns
- Hard to test
- No plugin system
```

### ddd_tools/ (Domain-Driven Design)
```
Pros:
- Clean architecture
- Domain separation
- Repository pattern
- Testable

Cons:
- 55% placeholder files
- Not integrated
- No main entry point
- Incomplete infrastructure
```

---

## Recommendations

### Immediate Actions

1. **Consolidate on lab_os_v10_working.py**
   - Use the refactored version with product-aware labels
   - Delete or archive duplicate tools
   - Keep as single-file deployment

2. **Remove Truncated Files**
   - Delete `lab_os_v10_fixed.py` (broken)
   - Clean up test stubs

3. **Decision on ddd_tools/**
   - Option A: Complete the DDD implementation (high effort)
   - Option B: Extract useful components to lab_os (medium effort)
   - Option C: Archive as reference (low effort)

### Canonical Core

The following should form the canonical application:

```python
# From lab_os_v10_working.py (refactored)
- ProductType
- FontManager / FontSpec
- LabelSchema hierarchy
- LabelGenerator
- ConfigManager
- Theme
- InventoryModule
- ProductionModule
- RepellentModule
- PerfumeModule
- AdminModule
- LabOS (main app)
```

### Shared Services to Extract

From `ddd_tools/` (if completing):
- `mix_calculations.py` - Advanced mix calculations
- `price_calculations.py` - Pricing engine
- `recipe_repository.py` - Recipe storage
- `user_repository.py` - User management
- `storage.py` - Data persistence layer

---

## Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|------------|
| Multiple divergent codebases | HIGH | Consolidate on one |
| Placeholder files in ddd_tools | MEDIUM | Complete or remove |
| No candle GUI module | MEDIUM | Add to lab_os |
| Label system fragmentation | MEDIUM | Use unified LabelGenerator |
| Backup file confusion | LOW | Clean up, use git |

---

## Next Steps

1. **Audit Phase** (this document) ✅
2. **Decision Phase** - Choose consolidation strategy
3. **Cleanup Phase** - Remove obsolete files
4. **Integration Phase** - Merge useful components
5. **Testing Phase** - Validate unified application

---

## Appendix A: File Categories

### Canonical (Keep)
- `lab_os_v10_working.py` (refactored version)
- `Candals/*.csv` (reference data)
- `ddd_tools/` (pending decision)

### Obsolete (Remove)
- `lab_os_v10_fixed.py` (truncated)
- `repellent_v6_16_simple.py` (superseded)
- `repellent_v7_0_20g_60min.py` (specialized, merge features)
- `test_d100.py`, `test_d100_FIXED.py` (stubs)

### Duplicate (Consolidate)
- All `perfume_*` files → merge into `PerfumeModule`
- All `repellent_*` files → merge into `RepellentModule`
- All `accord_*` files → merge into `ArchitectModule`

### Backup (Archive)
- `*_backup.py` files
- `*bqckup*` (typo files)
- `KIMI_EXPORT/` (bundles)

---

## Appendix B: Line Count Summary

| Component | Files | Lines | Status |
|-----------|-------|-------|--------|
| lab_os_v10_working.py | 1 | 3,233 | ✅ PRIMARY |
| lab_os (refactored) | 1 | 2,666 | ✅ CANONICAL |
| ddd_tools (implemented) | 35 | ~5,000 | ⚠️ PARTIAL |
| ddd_tools (placeholders) | 43 | ~300 | ❌ INCOMPLETE |
| Root duplicates | 12 | ~4,500 | ❌ CONSOLIDATE |
| Labels module | 2 | 12 | ❌ EMPTY |
| Tests | 4 | 60 | ❌ PLACEHOLDERS |

---

*End of Audit Report*
