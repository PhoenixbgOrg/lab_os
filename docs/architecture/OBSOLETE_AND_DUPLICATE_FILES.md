# Obsolete and Duplicate Files

**Date:** 2026-03-26

---

## Summary

| Category | Count | Total Lines | Action |
|----------|-------|-------------|--------|
| **Obsolete** | 6 | ~500 | Delete |
| **Duplicate** | 10 | ~4,000 | Consolidate |
| **Backup** | 5 | ~2,500 | Archive |
| **Placeholder** | 45 | ~500 | Complete or Delete |
| **Truncated** | 1 | 187 | Delete |

---

## Obsolete Files (Delete)

These files are superseded by newer implementations or serve no current purpose.

### 1. lab_os_v10_fixed.py
**Lines:** 187
**Issue:** **TRUNCATED** - File ends mid-function
**Location:** Root directory
**Action:** DELETE
**Reason:** Broken file, incomplete implementation

---

### 2. repellent_v6_16_simple.py
**Lines:** 197
**Location:** Root directory
**Action:** DELETE
**Reason:** Superseded by `RepellentModule` in lab_os
**Content:** Basic repellent calculator with simple GUI

---

### 3. repellent_v7_0_20g_60min.py
**Lines:** 68
**Location:** Root directory
**Action:** DELETE
**Reason:** Specialized variant, functionality merged into main app
**Content:** Fast 20g tablet calculator

---

### 4. test_d100.py
**Lines:** 20
**Location:** Root directory
**Action:** DELETE
**Reason:** Minimal test stub, not part of test suite
**Content:** Basic image generation test

---

### 5. test_d100_FIXED.py
**Lines:** 29
**Location:** Root directory
**Action:** DELETE
**Reason:** Minimal test stub, not part of test suite
**Content:** Slightly expanded D100 test

---

### 6. d100_MAZE_DRIVER.py
**Lines:** 113
**Location:** Root directory
**Action:** DELETE
**Reason:** Hardware driver script, not part of main application
**Content:** D100 label printer driver with serial communication

---

## Duplicate Files (Consolidate)

These files contain functionality that should be merged into the canonical application.

### Perfume Tools (Consolidate into PerfumeModule)

#### 1. perfume_recipe_builder_linux_gui.py
**Lines:** 853
**Features:**
- Full recipe builder with accord support
- Child ingredient breakdown
- JSON save/load
- Total volume calculation

**Merge Priority:** HIGH
**Notes:** Most feature-complete perfume tool

---

#### 2. perfume_recipe_builder_linux_gui(2).py
**Lines:** 519
**Features:**
- Simplified recipe builder
- Basic accord support
- JSON export

**Merge Priority:** LOW
**Notes:** Subset of (1), may be skipped

---

#### 3. perfume_calculator.py
**Lines:** 271
**Features:**
- Aroma calculator
- Cost calculations
- Base calculator

**Merge Priority:** MEDIUM
**Notes:** Unique calculation features to extract

---

#### 4. perfume_calculator1.py
**Lines:** 240
**Features:**
- Basic ingredient calculator
- Simple UI

**Merge Priority:** LOW
**Notes:** Subset of other tools

---

#### 5. perfume_lab_v2.py
**Lines:** 221
**Features:**
- Tabbed interface
- Ingredient list
- Basic calculations

**Merge Priority:** LOW
**Notes:** UI concepts may be useful

---

### Accord Tools (Consolidate into ArchitectModule)

#### 6. accord_lab_pro.py
**Lines:** 786
**Features:**
- Accord management
- Formula breakdown
- Category organization
- Advanced UI

**Merge Priority:** HIGH
**Notes:** Rich accord functionality

---

#### 7. accord_lab_v1.py
**Lines:** 226
**Features:**
- Basic accord tabs
- Simple formula input

**Merge Priority:** LOW
**Notes:** Subset of accord_lab_pro

---

### Repellent Tools (Consolidate into RepellentModule)

#### 8. epellent_v7_pro.py
**Lines:** 500
**Features:**
- Full repellent calculator
- Formula display
- Batch calculation
- Cost estimation

**Merge Priority:** MEDIUM
**Notes:** Good features but lab_os version is more complete

---

#### 9. repellent_v6_15_TRUE_DARK.py
**Lines:** 170
**Features:**
- Dark theme UI
- Basic calculations

**Merge Priority:** LOW
**Notes:** Theme concepts only

---

### Architect Tools (Consolidate into ArchitectModule)

#### 10. architect.py
**Lines:** 83
**Features:**
- Basic formula builder
- Minimal UI

**Merge Priority:** LOW
**Notes:** Concepts in lab_os ArchitectModule are more complete

---

## Backup Files (Archive)

These are backup versions that should be archived or deleted after confirmation.

### 1. lab_os_v10_working_backup.py
**Lines:** 1,548
**Location:** Root directory
**Action:** ARCHIVE then DELETE
**Reason:** Older version of working file

---

### 2. main_window_bqckup.py
**Lines:** 118
**Location:** ddd_tools/gui/
**Action:** DELETE
**Reason:** Typo in filename, backup of main_window.py

---

### 3. materials_tab_backup.py
**Lines:** 412
**Location:** ddd_tools/gui/tabs/
**Action:** ARCHIVE then DELETE
**Reason:** Backup of materials_tab.py

---

### 4. ddd_data-backup-20251122-093038.sqlite3
**Lines:** 88 (binary)
**Location:** ddd_tools/infrastructure/
**Action:** ARCHIVE
**Reason:** Database backup from 2025-11-22

---

### 5. KIMI_EXPORT/ Directory
**Files:** 5
**Action:** ARCHIVE
**Reason:** Export bundles, may contain useful context
**Contents:**
- KIMI_CONTEXT.md
- KIMI_TOPLEVEL_BUNDLE.txt (9,843 lines)
- KIMI_TREE.txt
- KIMI_ddd_tools_BUNDLE.txt (8,314 lines)
- KIMI_lables_BUNDLE.txt

---

## Placeholder Files (Complete or Delete)

These files exist but contain minimal or no implementation.

### ddd_tools/ Placeholders (43 files)

Most `__init__.py` files and many service/repository files are essentially empty:

**Empty/Near-Empty (Delete or Complete):**
- `ddd_tools/__init__.py` - 6 lines
- `ddd_tools/domain/__init__.py` - 6 lines
- `ddd_tools/domain/services/batch_service.py` - 6 lines
- `ddd_tools/domain/services/label_service.py` - 6 lines
- `ddd_tools/domain/services/materials_service.py` - 6 lines
- `ddd_tools/domain/services/packaging_service.py` - 6 lines
- `ddd_tools/domain/services/product_service.py` - 6 lines
- `ddd_tools/infrastructure/db/connection.py` - 6 lines
- `ddd_tools/infrastructure/db/migrations.py` - 6 lines
- `ddd_tools/infrastructure/printing/label_printer.py` - 6 lines
- `ddd_tools/infrastructure/printing/pdf_generator.py` - 6 lines
- `ddd_tools/infrastructure/repositories/batch_repository.py` - 6 lines
- `ddd_tools/infrastructure/repositories/company_settings_repository.py` - 6 lines
- `ddd_tools/infrastructure/repositories/product_repository.py` - 6 lines
- `ddd_tools/infrastructure/repositories/raw_material_lot_repository.py` - 6 lines
- `ddd_tools/infrastructure/repositories/raw_material_repository.py` - 6 lines
- `ddd_tools/infrastructure/repositories/reprint_log_repository.py` - 6 lines
- `ddd_tools/utils/*.py` - All 6-line placeholders
- `ddd_tools/tests/*.py` - All 6-line placeholders

**Decision Required:**
- If completing DDD architecture: Implement these files
- If using lab_os monolith: Delete these files

---

## Labels Module (Empty)

The `lables/` directory contains only placeholder files:

### 1. label_gui_100x150_linux.py
**Lines:** 6 (essentially empty)
**Action:** DELETE or IMPLEMENT

### 2. label_gui_100x150_win.py
**Lines:** 6 (essentially empty)
**Action:** DELETE or IMPLEMENT

### 3. batch_counter.json
**Lines:** 6 (empty JSON)
**Action:** DELETE

### 4. DejaVuSans.ttf, DejaVuSans-Bold.ttf
**Action:** KEEP (font files)
**Note:** These should be moved to assets/ or fonts/ directory

---

## Consolidation Strategy

### Phase 1: Cleanup (Immediate)
1. Delete truncated files
2. Delete obvious test stubs
3. Archive backup files
4. Remove empty placeholder files (if not completing DDD)

### Phase 2: Feature Extraction
1. Review perfume_recipe_builder_linux_gui.py for unique features
2. Review accord_lab_pro.py for accord management
3. Extract useful calculations from specialized tools
4. Document features to merge

### Phase 3: Integration
1. Merge unique features into lab_os modules
2. Add candle production GUI (currently only schema exists)
3. Enhance label system with extracted features
4. Test consolidated application

---

## File Preservation Guide

### KEEP (Canonical)
- `lab_os_v10_working.py` (refactored version with product-aware labels)
- `Candals/*.csv` (reference data)
- Font files (move to assets/)

### DELETE (Obsolete/Duplicate)
- All files listed in "Obsolete" section
- Most files listed in "Duplicate" section (after feature extraction)
- Backup files (after archiving)
- Empty placeholder files (if not completing DDD)

### ARCHIVE
- `*_backup.py` files
- `KIMI_EXPORT/` directory
- Old database backups

### DECISION PENDING
- `ddd_tools/` entire directory (complete or remove)

---

## Estimated Cleanup Impact

| Metric | Before | After | Reduction |
|--------|--------|-------|-----------|
| Python Files | 98 | ~15 | 85% |
| Lines of Code | ~16,000 | ~3,500 | 78% |
| Repository Size | ~2.5 MB | ~500 KB | 80% |

---

## Post-Cleanup Structure

```
lab-os/
├── lab_os_v10_working.py      ← Main application (2,666 lines)
├── docs/                       ← Documentation
│   ├── REPOSITORY_AUDIT.md
│   ├── CANONICAL_MODULES.md
│   ├── LABEL_SYSTEM_AUDIT.md
│   └── ...
├── assets/                     ← Fonts, images
│   └── fonts/
│       ├── DejaVuSans.ttf
│       └── DejaVuSans-Bold.ttf
├── data/                       ← Reference data
│   └── candles/
│       ├── wax_data.csv
│       ├── aroma_data_40.csv
│       └── ...
└── README.md                   ← Project documentation
```

---

*End of Obsolete and Duplicate Files Documentation*
