# Next Steps

**Date:** 2026-03-27  
**Status:** Core modules complete - TabletModule, PerfumeModule, CandleModule all implemented

---

## Completed This Pass ✅

### 1. TabletModule Implementation
**Status:** ✅ COMPLETE  
**Files Created:**
- `lab_os/domain/tablet_models.py` (503 lines)
- `lab_os/services/tablet_service.py` (195 lines)
- `lab_os/gui/modules/tablet_module.py` (573 lines)

**Features:**
- Formula browser with Thasos v2.0/v2.1 formulas
- Ingredient display with categories (charcoal, herbs, resins, binders, waxes)
- Batch calculator with cost tracking
- Production workflow (Mixing → Pressing → Drying → QC → Ready → Packaged)
- QC recording (burn time, smoke, aroma)
- Label generation wired
- Export functionality wired

### 2. Label/Export Wiring
**Status:** ✅ COMPLETE for all three product types
- TabletModule: `_generate_label()` and `_export_batch()` implemented
- PerfumeModule: `_generate_label()` and `_export_batch()` implemented
- CandleModule: `_generate_label()` and `_export_batch()` implemented

### 3. Module Registry Cleanup
**Status:** ✅ COMPLETE
- Fixed `modules/__init__.py` MODULES list to match actual modules
- Removed references to non-existent ProductionModule and InventoryModule
- Updated all `__init__.py` files with proper exports

### 4. Documentation Updates
**Status:** ✅ COMPLETE
- Updated `FINAL_INTEGRATION_REPORT.md` with actual status
- Updated `CANONICAL_MODULES.md` with correct module list
- Created `ARCHIVE_README.md` to mark archive files as reference-only

---

## Remaining Next Steps

### Short-Term (Next 1-2 Weeks)

#### 1. Runtime Testing
**Priority:** HIGH  
**Description:** Test the full application on target platform.

**Test Areas:**
- Module loading and navigation
- Batch creation for each product type
- Label preview generation
- Export functionality
- Admin panel settings

**Dependencies:**
- `pip install Pillow` (for label generation)
- `pip install qrcode` (for QR codes)

---

#### 2. Desktop Usability Improvements
**Priority:** MEDIUM  
**Description:** Improve layout for various screen sizes.

**Areas to Review:**
- Window sizing on laptops (1366x768)
- Notebook tab layout
- Form field alignment
- Scroll areas for long content
- Status bar visibility

---

#### 3. Font Discovery Enhancement
**Priority:** LOW  
**Description:** Extend font paths for different platforms.

**Current Paths:** Linux-focused  
**Add:** macOS and Windows specific paths

---

### Medium-Term (Next Month)

#### 4. Production Dashboard (Optional)
**Priority:** LOW  
**Description:** Overview of all active batches across products.

**Features:**
- List of active batches
- Status summary
- Quick actions

**Note:** Current per-product batch managers are sufficient for now.

---

#### 5. Inventory Integration (Optional)
**Priority:** LOW  
**Description:** Track material stock levels.

**Note:** Current formula-based approach is sufficient for initial use.

---

#### 6. Database Persistence (Optional)
**Priority:** LOW  
**Description:** Replace JSON files with SQLite.

**Benefits:**
- Better query capabilities
- Data integrity
- Concurrent access

**Note:** JSON configs are sufficient for single-user desktop use.

---

## Technical Debt

### Test Coverage
**Priority:** MEDIUM  
**Description:** Add unit tests for critical components.

**Target:**
- Domain models: 80%
- Services: 70%

**Critical Tests:**
- `TabletBatch.calculate_batch()`
- `TabletService.create_batch()`
- `LabelGenerator.generate_label()`
- `ExportManager.export_*()` methods

---

## Current Architecture Summary

```
lab_os/
├── Core (config, theme, settings, product types)
├── Domain (models + label schemas for 3 products)
├── Services (business logic for 3 products)
└── GUI (modules + dialogs)
    ├── TabletModule ✅
    ├── PerfumeModule ✅
    ├── CandleModule ✅
    └── AdminModule ✅
```

**Lines of Code:** ~8,000  
**Product Types:** 3 (Tablet, Perfume, Candle)  
**Label Schemas:** 3 (6, 9, and 8 sections respectively)  
**Export Formats:** JSON, CSV, ZIP

---

## Risk Assessment

| Item | Risk | Status |
|------|------|--------|
| PIL Dependency | Low | Documented in code |
| Font Discovery | Low | 5-level fallback chain |
| QR Code | Low | Optional feature |
| Print | Low | Platform-specific handling |

---

*End of Next Steps*
