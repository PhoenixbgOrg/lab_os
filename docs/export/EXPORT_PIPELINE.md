# Export Pipeline Documentation

**Version:** 1.0  
**Date:** 2026-03-26  
**Purpose:** Document the export system architecture and integration points

---

## Export Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     EXPORT PIPELINE                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   Product    │───▶│   Export     │───▶│   Output     │      │
│  │   Module     │    │   Manager    │    │   Format     │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                   │                   │               │
│         │                   │                   ├── JSON        │
│         │                   │                   ├── CSV         │
│         │                   │                   ├── PDF         │
│         │                   │                   └── Image       │
│         │                   │                                   │
│         ▼                   ▼                                   │
│  ┌──────────────┐    ┌──────────────┐                          │
│  │  Batch Data  │    │   Export     │                          │
│  │  Conversion  │    │   Dialog     │                          │
│  └──────────────┘    └──────────────┘                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## ExportManager Service

**Location:** `lab_os/services/export_manager.py`

**Purpose:** Centralized export functionality for all product types.

### Supported Formats

| Format | Extension | Use Case |
|--------|-----------|----------|
| JSON | .json | Data backup, API integration |
| CSV | .csv | Spreadsheet import, reporting |
| PDF | .pdf | Printable reports |
| PNG | .png | Label images |

### Core Methods

```python
class ExportManager:
    """Centralized export functionality."""
    
    def export_batch_json(self, batch, filepath: str) -> str:
        """Export batch to JSON format."""
        
    def export_batch_csv(self, batch, filepath: str) -> str:
        """Export batch to CSV format."""
        
    def export_batches_csv(self, batches: List, filepath: str) -> str:
        """Export multiple batches to CSV."""
        
    def export_report_pdf(self, batch, filepath: str) -> str:
        """Export batch report to PDF."""
```

---

## Batch Data Conversion

Each product module must convert batch data to export format:

### Common Export Fields

```python
EXPORT_SCHEMA = {
    "batch_id": str,           # Unique batch identifier
    "product_type": str,       # Product type (tablet/perfume/candle)
    "created_at": str,         # ISO timestamp
    "operator": str,           # Person who created batch
    "current_stage": str,      # Current workflow stage
    "is_complete": bool,       # Batch completion status
    "formula": dict,           # Formula/recipe data
    "calculations": dict,      # Computed values
    "qc_data": dict,           # Quality control data
}
```

### Product-Specific Fields

**Tablet Batch:**
```python
{
    "formula": {
        "name": str,
        "ingredients": List[dict],
        "target_weight_g": float,
        "target_burn_time_min": int,
    },
    "calculations": {
        "total_tablets": int,
        "total_weight_g": float,
        "package_count": int,
    }
}
```

**Perfume Batch:**
```python
{
    "formula": {
        "name": str,
        "concentration": str,
        "target_volume_ml": float,
        "ingredients": List[dict],
    },
    "calculations": {
        "fragrance_volume_ml": float,
        "alcohol_volume_ml": float,
    },
    "maturation": {
        "progress_percent": float,
        "days_remaining": int,
    }
}
```

**Candle Batch:**
```python
{
    "formula": {
        "name": str,
        "wax_type": str,
        "fragrance_load_percent": float,
        "target_weight_g": float,
    },
    "calculations": {
        "wax_weight_g": float,
        "fragrance_weight_g": float,
        "estimated_burn_time_hours": int,
    },
    "cure": {
        "progress_percent": float,
        "days_remaining": int,
    }
}
```

---

## Export Dialog

**Purpose:** User interface for export operations.

**Features:**
- Format selection (JSON, CSV, PDF)
- File path selection
- Export preview
- Progress indication
- Success/error feedback

**Integration:**
```python
class ExportDialog(tk.Toplevel):
    def __init__(self, parent, batch, product_type: ProductType):
        self.batch = batch
        self.product_type = product_type
        self.export_manager = ExportManager()
        
    def on_export(self):
        format = self.format_var.get()
        filepath = self.filepath_var.get()
        
        if format == "JSON":
            self.export_manager.export_batch_json(self.batch, filepath)
        elif format == "CSV":
            self.export_manager.export_batch_csv(self.batch, filepath)
        elif format == "PDF":
            self.export_manager.export_report_pdf(self.batch, filepath)
```

---

## Integration Points

### Product Module Integration

Each product module must:
1. Add "Export" button to toolbar
2. Implement `_on_export()` method
3. Convert batch to export format
4. Show export dialog

```python
class ProductModule(BaseModule):
    def _create_ui(self):
        # Add export button
        ttk.Button(toolbar, text="Export", command=self._on_export)
        
    def _on_export(self):
        batch = self._get_current_batch()
        if not batch:
            messagebox.showwarning("No Batch", "Please select a batch")
            return
            
        dialog = ExportDialog(self, batch, self.PRODUCT_TYPE)
        dialog.grab_set()
```

---

## Configuration

Export settings are stored in `system.json`:

```json
{
  "export": {
    "default_format": "json",
    "date_format": "%Y-%m-%d",
    "datetime_format": "%Y-%m-%d %H:%M",
    "default_directory": "~/labos_exports"
  }
}
```

---

## Usage Examples

### Export Single Batch
```python
from lab_os.services import ExportManager

export_manager = ExportManager()
export_manager.export_batch_json(batch, "/path/to/export.json")
```

### Export Multiple Batches
```python
batches = [batch1, batch2, batch3]
export_manager.export_batches_csv(batches, "/path/to/export.csv")
```

### Export with Dialog
```python
def _on_export(self):
    batch = self._get_current_batch()
    dialog = ExportDialog(self, batch, ProductType.PERFUME)
    dialog.grab_set()
```

---

## Validation

### Export Data Validation
```python
def validate_export_data(data: dict) -> bool:
    """Validate export data structure."""
    required_fields = ["batch_id", "product_type", "created_at"]
    for field in required_fields:
        if field not in data:
            return False
    return True
```

### File Format Validation
```python
def validate_export_format(filepath: str, format: str) -> bool:
    """Validate file extension matches format."""
    extensions = {
        "json": ".json",
        "csv": ".csv",
        "pdf": ".pdf",
        "png": ".png"
    }
    expected = extensions.get(format)
    return filepath.endswith(expected) if expected else False
```

---

## Error Handling

| Error | Cause | Handling |
|-------|-------|----------|
| FileNotFoundError | Invalid path | Show error dialog, suggest default path |
| PermissionError | No write access | Show error, suggest different location |
| ValueError | Invalid data | Log error, show user-friendly message |
| JSONDecodeError | Corrupt data | Log error, skip invalid records |

---

*End of Export Pipeline Documentation*
