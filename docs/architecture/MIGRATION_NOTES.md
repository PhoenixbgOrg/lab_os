# Migration Notes

**From:** v10.x (Monolithic)  
**To:** v11.0 (Modular Architecture)  
**Date:** 2026-03-26

---

## Overview

This document provides guidance for migrating from Laboratory OS v10.x to v11.0. The migration is designed to be **non-breaking** - all existing data and configurations remain compatible.

---

## What's Changed

### Architecture

| Aspect | v10.x | v11.0 |
|--------|-------|-------|
| Structure | Single file | Modular packages |
| Organization | Monolithic | Layered (core/domain/services/gui) |
| Extensibility | Limited | Plugin-style modules |
| Testing | None | Testable architecture |

### Code Organization

**v10.x:**
```
lab_os_v10_working.py (3,233 lines)
├── All code in one file
├── Mixed concerns
└── Hard to test
```

**v11.0:**
```
lab_os/
├── core/          # Infrastructure
├── domain/        # Business logic
├── services/      # External integrations
└── gui/           # User interface
```

---

## Migration Steps

### Step 1: Backup Existing Data

```bash
# Backup config directory
cp -r ~/.labos_configs ~/.labos_configs_v10_backup

# Backup any custom scripts
cp lab_os_v10_working.py lab_os_v10_working.py.backup
```

### Step 2: Install New Version

```bash
# Option A: Clone repository
git clone <repository-url> lab_os_v11
cd lab_os_v11

# Option B: Extract archive
tar -xzf lab_os_v11.tar.gz
cd lab_os_v11
```

### Step 3: Run Migration

```bash
# Run the application - configs will be automatically migrated
python -m lab_os
```

### Step 4: Verify Migration

1. Check config files loaded correctly:
   - Open Admin → System Settings
   - Verify all settings present

2. Check existing batches:
   - Open Production module
   - Verify batch list shows existing batches

3. Check inventory:
   - Open Inventory module
   - Verify materials and stock levels

---

## Automatic Migrations

The following migrations happen automatically:

### Config File Merging

New config files are merged with defaults:

```python
# Old batches.json
{
    "batches": [...],
    "next_id": 5
}

# New batches.json (auto-merged)
{
    "version": "1.0",
    "batches": [...],
    "next_id": 5,
    "_last_saved": "2026-03-26T10:30:00"
}
```

### Batch Data Compatibility

Existing batches without `product_type` field:

```python
# Old batch (no product_type)
{
    "id": "TAB-20260326-001",
    "formula_version": "Thasos v2.1",
    ...
}

# Treated as (inferred from formula_version)
{
    "id": "TAB-20260326-001",
    "product_type": "tablet",  # Inferred
    "formula_version": "Thasos v2.1",
    ...
}
```

---

## Breaking Changes

### None (Intentional)

The v11.0 release is designed to have **zero breaking changes**:

- ✅ All config files remain compatible
- ✅ All existing batches work
- ✅ All existing recipes work
- ✅ UI behavior unchanged
- ✅ Export formats unchanged

### Minor Behavioral Changes

| Change | Impact | Mitigation |
|--------|--------|------------|
| Font loading uses fallback chain | May use different font if preferred not available | Font will still render |
| Label preview size changed | Preview is 50% of full size | Click to see full size |
| Status bar shows more info | More verbose | No action needed |

---

## Manual Adjustments

### Custom Scripts

If you have custom scripts that import from `lab_os_v10_working.py`:

**Old:**
```python
from lab_os_v10_working import ConfigManager, Theme
```

**New:**
```python
from lab_os.core import ConfigManager, Theme
```

### Direct Config Access

If you access config files directly:

**Old:**
```python
import json
with open("~/.labos_configs/batches.json") as f:
    data = json.load(f)
```

**New:**
```python
from lab_os.core import ConfigManager
data = ConfigManager.load("batches.json")
```

### Custom Modules

If you have custom modules extending the application:

**Old:**
```python
class MyModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0e1117")
```

**New:**
```python
from lab_os.gui import BaseModule

class MyModule(BaseModule):
    MODULE_NAME = "My Module"
    MODULE_ICON = "🔧"
    
    def _create_content(self):
        # Use self.content as parent
        pass
```

---

## Rollback Procedure

If you need to rollback to v10.x:

```bash
# 1. Stop v11.0 application

# 2. Restore v10.x script
cp lab_os_v10_working.py.backup lab_os_v10_working.py

# 3. Configs are backward compatible, no restore needed

# 4. Run v10.x
python lab_os_v10_working.py
```

---

## Feature Comparison

| Feature | v10.x | v11.0 | Notes |
|---------|-------|-------|-------|
| Tablet production | ✅ | ✅ | Same functionality |
| Perfume formulation | ✅ | ✅ | Same functionality |
| Candle production | ⚠️ Schema only | ✅ Full module | New in v11 |
| Batch workflows | ✅ | ✅ | Enhanced with WorkflowEngine |
| Label generation | ✅ | ✅ | Same functionality |
| Inventory | ✅ | ✅ | Same functionality |
| Admin panel | ✅ | ✅ | Same functionality |
| Font fallback | ⚠️ Basic | ✅ 6-level chain | Improved |
| Export formats | JSON, PNG | JSON, CSV, ZIP, PNG | Added CSV, ZIP |
| Workflow tracking | ⚠️ Manual | ✅ Automated | New in v11 |
| Event system | ❌ | ✅ | New in v11 |
| Plugin system | ❌ | ✅ | New in v11 |

---

## Troubleshooting

### Issue: Config files not loading

**Symptoms:** Empty config, defaults not applied

**Solution:**
```bash
# Check config directory exists
ls -la ~/.labos_configs/

# If missing, create and re-run
mkdir -p ~/.labos_configs
python -m lab_os
```

### Issue: Fonts not rendering

**Symptoms:** Labels show default font instead of DejaVu Sans

**Solution:**
```bash
# Install DejaVu fonts (Linux)
sudo apt-get install fonts-dejavu

# Or update font cache
fc-cache -fv
```

### Issue: Module not loading

**Symptoms:** Module tab missing or empty

**Solution:**
```python
# Check module imports correctly
python -c "from lab_os.gui.modules import RepellentModule; print('OK')"

# Check for import errors
python -m lab_os 2>&1 | head -50
```

### Issue: Existing batches not showing

**Symptoms:** Production module shows empty batch list

**Solution:**
```bash
# Verify batches.json exists and is valid
python -c "
import json
with open('~/.labos_configs/batches.json') as f:
    data = json.load(f)
    print(f'Batches: {len(data.get(\"batches\", []))}')
"
```

---

## Performance Considerations

### Startup Time

| Version | Cold Start | Warm Start |
|---------|------------|------------|
| v10.x | ~2s | ~1s |
| v11.0 | ~2.5s | ~1s |

**Note:** v11.0 has slightly longer cold start due to module initialization, but warm start is identical.

### Memory Usage

| Version | Base Memory | With Data |
|---------|-------------|-----------|
| v10.x | ~50MB | ~80MB |
| v11.0 | ~55MB | ~85MB |

**Note:** v11.0 uses slightly more memory due to service objects, but difference is negligible.

---

## Post-Migration Checklist

- [ ] Application starts without errors
- [ ] All modules visible in tabs
- [ ] Existing batches displayed correctly
- [ ] Inventory shows correct stock levels
- [ ] Label preview works for all product types
- [ ] Export functionality works
- [ ] Config changes persist after restart
- [ ] Backup created and verified

---

## Support

For migration issues:

1. Check this document for common issues
2. Review logs in terminal output
3. Verify config file integrity
4. Create issue with:
   - Version migrating from/to
   - Error message
   - Steps to reproduce

---

*End of Migration Notes*
