# Admin Configuration Model

**Version:** 1.0  
**Date:** 2026-03-26  
**Purpose:** Define the centralized configuration system for Laboratory OS

---

## Configuration Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    CONFIGURATION LAYER                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Settings   │  │   Product    │  │   System     │          │
│  │   Manager    │  │   Config     │  │   Config     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
├─────────────────────────────────────────────────────────────────┤
│                     CONFIG FILES (~/.labos_configs/)             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  company.    │  │  products.   │  │  system.     │          │
│  │  json        │  │  json        │  │  json        │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  materials.  │  │  workflows.  │  │  theme.      │          │
│  │  json        │  │  json        │  │  json        │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Configuration Files

### 1. Company Settings (`company.json`)

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  
  "name": "Atelier Laboratory",
  "legal_name": "Atelier Laboratory OOD",
  "tax_id": "BG123456789",
  "registration_number": "12345678",
  
  "address": {
    "street": "123 Main Street",
    "city": "Sofia",
    "postal_code": "1000",
    "country": "Bulgaria"
  },
  
  "contact": {
    "phone": "+359 2 123 4567",
    "email": "info@atelier-lab.com",
    "website": "www.atelier-lab.com"
  },
  
  "branding": {
    "primary_color": "#58a6ff",
    "secondary_color": "#3fb950",
    "logo_path": "",
    "default_language": "bg",
    "date_format": "%d.%m.%Y"
  }
}
```

---

### 2. Product Types (`products.json`)

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  
  "product_types": [
    {
      "id": "tablet",
      "display_name": "Таблети",
      "display_name_en": "Tablets",
      "icon": "🦟",
      "batch_prefix": "TAB",
      "operator_title": "Оператор",
      "enabled": true,
      "order": 1
    },
    {
      "id": "perfume",
      "display_name": "Парфюм",
      "display_name_en": "Perfume",
      "icon": "🌸",
      "batch_prefix": "PER",
      "operator_title": "Парфюмер",
      "enabled": true,
      "order": 2
    },
    {
      "id": "candle",
      "display_name": "Свещи",
      "display_name_en": "Candles",
      "icon": "🕯️",
      "batch_prefix": "CAN",
      "operator_title": "Свещар",
      "enabled": true,
      "order": 3
    },
    {
      "id": "cosmetic",
      "display_name": "Козметика",
      "display_name_en": "Cosmetics",
      "icon": "💄",
      "batch_prefix": "COS",
      "operator_title": "Технолог",
      "enabled": false,
      "order": 4
    }
  ],
  
  "concentration_types": [
    {
      "id": "parfum",
      "display_name": "Parfum / Extrait",
      "fragrance_percent": 25.0,
      "range": "15-40%",
      "longevity": "6-12+ hours",
      "product_type": "perfume"
    },
    {
      "id": "edp",
      "display_name": "Eau de Parfum",
      "fragrance_percent": 15.0,
      "range": "15-20%",
      "longevity": "4-6 hours",
      "product_type": "perfume"
    },
    {
      "id": "edt",
      "display_name": "Eau de Toilette",
      "fragrance_percent": 10.0,
      "range": "5-15%",
      "longevity": "2-4 hours",
      "product_type": "perfume"
    },
    {
      "id": "edc",
      "display_name": "Eau de Cologne",
      "fragrance_percent": 5.0,
      "range": "2-5%",
      "longevity": "1-2 hours",
      "product_type": "perfume"
    }
  ],
  
  "wax_types": [
    {
      "id": "soy_golden_464",
      "display_name": "Soy Wax (Golden 464)",
      "category": "soy",
      "min_fragrance_percent": 6,
      "max_fragrance_percent": 10,
      "cure_days": 14,
      "pour_temp_f": 135,
      "melt_temp_f": 185,
      "product_type": "candle"
    },
    {
      "id": "coconut_c3",
      "display_name": "Coconut Wax (C-3)",
      "category": "coconut",
      "min_fragrance_percent": 6,
      "max_fragrance_percent": 12,
      "cure_days": 14,
      "pour_temp_f": 185,
      "melt_temp_f": 185,
      "product_type": "candle"
    }
  ],
  
  "wick_types": [
    {
      "id": "cd_8",
      "display_name": "CD-8",
      "material": "cotton",
      "min_diameter_in": 3.0,
      "max_diameter_in": 3.5,
      "size_category": "medium",
      "product_type": "candle"
    }
  ],
  
  "vessel_types": [
    {
      "id": "jar_8oz",
      "display_name": "8 oz Jar",
      "category": "jar",
      "capacity_oz": 8,
      "diameter_in": 2.75,
      "height_in": 2.5,
      "product_type": "candle"
    }
  ]
}
```

---

### 3. Workflows (`workflows.json`)

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  
  "workflows": {
    "tablet": {
      "steps": [
        {
          "id": "mixing",
          "display_name": "Смесване",
          "display_name_en": "Mixing",
          "description": "Смесване на съставките",
          "order": 1,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "pressing",
          "display_name": "Пресоване",
          "display_name_en": "Pressing",
          "description": "Пресоване на таблетите",
          "order": 2,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "drying",
          "display_name": "Сушене",
          "display_name_en": "Drying",
          "description": "Сушене на таблетите",
          "order": 3,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "qc",
          "display_name": "Контрол",
          "display_name_en": "QC",
          "description": "Качествен контрол",
          "order": 4,
          "color": "#f85149",
          "can_skip": false
        },
        {
          "id": "ready",
          "display_name": "Готово",
          "display_name_en": "Ready",
          "description": "Готово за продажба",
          "order": 5,
          "color": "#3fb950",
          "can_skip": false
        }
      ]
    },
    "perfume": {
      "steps": [
        {
          "id": "preparation",
          "display_name": "Подготовка",
          "display_name_en": "Preparation",
          "description": "Подготовка на материалите",
          "order": 1,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "mixing",
          "display_name": "Смесване",
          "display_name_en": "Mixing",
          "description": "Смесване на компонентите",
          "order": 2,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "maturation",
          "display_name": "Отлежаване",
          "display_name_en": "Maturation",
          "description": "Период на отлежаване",
          "order": 3,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "bottling",
          "display_name": "Бутилиране",
          "display_name_en": "Bottling",
          "description": "Бутилиране на парфюма",
          "order": 4,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "qc",
          "display_name": "Контрол",
          "display_name_en": "QC",
          "description": "Качествен контрол",
          "order": 5,
          "color": "#f85149",
          "can_skip": false
        },
        {
          "id": "ready",
          "display_name": "Готово",
          "display_name_en": "Ready",
          "description": "Готово за продажба",
          "order": 6,
          "color": "#3fb950",
          "can_skip": false
        }
      ]
    },
    "candle": {
      "steps": [
        {
          "id": "materials_prepared",
          "display_name": "Материали",
          "display_name_en": "Materials",
          "description": "Подготовка на материалите",
          "order": 1,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "wax_measured",
          "display_name": "Восък",
          "display_name_en": "Wax",
          "description": "Измерване на восъка",
          "order": 2,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "fragrance_prepared",
          "display_name": "Аромат",
          "display_name_en": "Fragrance",
          "description": "Подготовка на аромата",
          "order": 3,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "melt_complete",
          "display_name": "Разтопяване",
          "display_name_en": "Melt",
          "description": "Разтопяване на восъка",
          "order": 4,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "pour_complete",
          "display_name": "Изливане",
          "display_name_en": "Pour",
          "description": "Изливане в съдовете",
          "order": 5,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "cool_set",
          "display_name": "Изстиване",
          "display_name_en": "Cooling",
          "description": "Изстиване и втвърдяване",
          "order": 6,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "cure_rest",
          "display_name": "Отлежаване",
          "display_name_en": "Curing",
          "description": "Период на отлежаване",
          "order": 7,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "wick_trim",
          "display_name": "Фитил",
          "display_name_en": "Wick Trim",
          "description": "Подрязване на фитила",
          "order": 8,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "qc",
          "display_name": "Контрол",
          "display_name_en": "QC",
          "description": "Качествен контрол",
          "order": 9,
          "color": "#f85149",
          "can_skip": false
        },
        {
          "id": "packaging",
          "display_name": "Опаковане",
          "display_name_en": "Packaging",
          "description": "Опаковане за продажба",
          "order": 10,
          "color": "#58a6ff",
          "can_skip": false
        },
        {
          "id": "ready",
          "display_name": "Готово",
          "display_name_en": "Ready",
          "description": "Готово за продажба",
          "order": 11,
          "color": "#3fb950",
          "can_skip": false
        }
      ]
    }
  }
}
```

---

### 4. Materials (`materials.json`)

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  
  "categories": [
    {
      "id": "charcoal",
      "display_name": "ВЪГЛИЩА",
      "icon": "🔥",
      "hazard": "dust",
      "color": "#6e7681"
    },
    {
      "id": "herbs",
      "display_name": "БИЛКИ",
      "icon": "🌿",
      "hazard": "dust",
      "color": "#3fb950"
    },
    {
      "id": "resins",
      "display_name": "СМОЛИ",
      "icon": "🟤",
      "hazard": "heat",
      "color": "#d29922"
    },
    {
      "id": "binders",
      "display_name": "СВЪРЗВАЩИ",
      "icon": "🔗",
      "hazard": "none",
      "color": "#8b949e"
    },
    {
      "id": "waxes",
      "display_name": "ВОСЪЦИ",
      "icon": "🐝",
      "hazard": "flammable",
      "color": "#e3b341"
    }
  ],
  
  "items": [
    {
      "id": "makko_powder",
      "name": "Makko Powder",
      "category": "binders",
      "unit": "g",
      "cost_per_unit": 0.05,
      "stock": 5000,
      "min_stock": 1000,
      "supplier": "supplier_1",
      "notes": "Natural binder"
    }
  ],
  
  "suppliers": [
    {
      "id": "supplier_1",
      "name": "Aromatics Ltd",
      "contact": "contact@aromatics.com",
      "phone": "+359 2 123 4567",
      "address": "Sofia, Bulgaria"
    }
  ]
}
```

---

### 5. Theme Settings (`theme.json`)

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  
  "mode": "dark",
  
  "colors": {
    "bg": "#0e1117",
    "panel": "#161b22",
    "panel2": "#1f2630",
    "panel_hover": "#2a3340",
    "fg": "#e6edf3",
    "fg_secondary": "#8b949e",
    "accent": "#58a6ff",
    "accent_hover": "#79b8ff",
    "warn": "#f85149",
    "warn_bg": "#3d1414",
    "info": "#58a6ff",
    "success": "#3fb950",
    "success_bg": "#143d1a",
    "muted": "#6e7681",
    "border": "#30363d",
    "highlight": "#388bfd"
  },
  
  "fonts": {
    "family": "Segoe UI",
    "size_small": 9,
    "size_normal": 10,
    "size_large": 12,
    "size_title": 14,
    "size_header": 16
  },
  
  "spacing": {
    "padding_small": 5,
    "padding_normal": 10,
    "padding_large": 20
  },
  
  "sizes": {
    "button_height": 28,
    "entry_height": 28,
    "tree_row_height": 28
  },
  
  "status_colors": {
    "mixing": "#58a6ff",
    "pressing": "#58a6ff",
    "drying": "#58a6ff",
    "qc": "#f85149",
    "ready": "#3fb950",
    "experimental": "#f85149",
    "error": "#f85149"
  }
}
```

---

### 6. System Settings (`system.json`)

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  
  "paths": {
    "config_dir": "~/.labos_configs",
    "export_dir": "~/labos_exports",
    "backup_dir": "~/labos_backups",
    "temp_dir": "~/.labos_temp"
  },
  
  "backup": {
    "auto_backup": true,
    "backup_on_exit": false,
    "backup_interval_hours": 24,
    "max_backups": 10
  },
  
  "export": {
    "default_format": "json",
    "date_format": "%Y-%m-%d",
    "datetime_format": "%Y-%m-%d %H:%M"
  },
  
  "label": {
    "dpi": 300,
    "width_mm": 50,
    "height_mm": 70,
    "default_format": "png"
  },
  
  "batch": {
    "default_operator": "Алекс",
    "default_batch_size": 24,
    "experimental_batch_size": 6,
    "default_tablet_weight": 30.0,
    "experimental_tablet_weight": 25.0
  },
  
  "font": {
    "search_paths": [],
    "fallback_chain": [
      "DejaVu Sans",
      "Liberation Sans",
      "FreeSans",
      "Noto Sans",
      "Arial"
    ]
  },
  
  "ui": {
    "ui_scale": 1.0,
    "window_width": 1400,
    "window_height": 900,
    "window_min_width": 1200,
    "window_min_height": 800,
    "language": "bg"
  }
}
```

---

### 7. QC Rules (`qc_rules.json`)

```json
{
  "_schema_version": "1.0",
  "_last_saved": "2026-03-26T10:30:00",
  
  "rules": {
    "tablet": {
      "burn_time": {
        "min": 20,
        "max": 60,
        "unit": "min",
        "required": true
      },
      "smoke": {
        "options": ["none", "low", "medium", "high"],
        "required": true
      },
      "aroma": {
        "min": 1,
        "max": 5,
        "required": true
      },
      "appearance": {
        "options": ["excellent", "good", "fair", "poor"],
        "required": false
      }
    },
    "perfume": {
      "longevity": {
        "unit": "hours",
        "required": true
      },
      "projection": {
        "scale": "1-5",
        "required": true
      },
      "scent_accuracy": {
        "scale": "1-5",
        "required": true
      }
    },
    "candle": {
      "burn_time": {
        "unit": "hours",
        "required": true
      },
      "hot_throw": {
        "scale": "1-5",
        "required": true
      },
      "cold_throw": {
        "scale": "1-5",
        "required": true
      },
      "appearance": {
        "options": ["excellent", "good", "fair", "poor"],
        "required": false
      }
    }
  }
}
```

---

## Settings Manager Class

```python
class SettingsManager:
    """
    Centralized settings management with validation and caching.
    """
    
    _instance = None
    _cache = {}
    _validators = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_validators()
        return cls._instance
    
    def get(self, key: str, default=None):
        """Get setting value by key (dot notation)."""
        keys = key.split('.')
        value = self._cache.get(keys[0], {})
        for k in keys[1:]:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def set(self, key: str, value) -> bool:
        """Set setting value with validation."""
        if self._validate(key, value):
            # Update cache and save
            return True
        return False
    
    def _validate(self, key: str, value) -> bool:
        """Validate setting value."""
        validator = self._validators.get(key)
        if validator:
            return validator(value)
        return True
    
    def _load_validators(self):
        """Register validators for settings."""
        self._validators = {
            'label.dpi': lambda v: 72 <= v <= 1200,
            'label.width_mm': lambda v: 20 <= v <= 100,
            'label.height_mm': lambda v: 20 <= v <= 150,
            'ui.ui_scale': lambda v: 0.5 <= v <= 2.0,
        }
```

---

*End of Admin Configuration Model*
