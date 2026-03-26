# -*- coding: utf-8 -*-
"""
Centralized configuration management.
Handles persistence of all application settings and data.
"""

import os
import json
import copy
from typing import Dict, Any, Optional
from datetime import datetime


class ConfigManager:
    """
    Centralized JSON-based configuration manager.
    
    Features:
    - Automatic directory creation
    - Default value merging
    - Backward compatibility
    - Atomic saves
    """
    
    CONFIG_DIR = os.path.expanduser("~/.labos_configs")
    
    # Default configurations for all modules
    DEFAULTS = {
        "repellent.json": {
            "version": "Thasos v2.1",
            "formula_versions": {},
            "base_weight": 30.0,
            "wax_per_tablet": 0.35,
            "burn_time_factor": 2.5,
            "categories": {
                "charcoal": {"icon": "🔥", "name": "ВЪГЛИЩА", "hazard": "dust"},
                "herbs": {"icon": "🌿", "name": "БИЛКИ", "hazard": "dust"},
                "resins": {"icon": "🟤", "name": "СМОЛИ", "hazard": "heat"},
                "binders": {"icon": "🔗", "name": "СВЪРЗВАЩИ", "hazard": "none"},
                "waxes": {"icon": "🐝", "name": "ВОСЪЦИ", "hazard": "flammable"}
            }
        },
        "inventory.json": {
            "version": "2.0",
            "last_updated": "",
            "items": {}
        },
        "batches.json": {
            "batches": [],
            "next_id": 1
        },
        "perfume_accords.json": {
            "accords": {},
            "categories": {
                "top": {"label": "Top Notes", "evaporation": "fast", "duration": "15-30 min"},
                "heart": {"label": "Heart Notes", "evaporation": "medium", "duration": "2-4 hours"},
                "base": {"label": "Base Notes", "evaporation": "slow", "duration": "4-8+ hours"}
            }
        },
        "suppliers.json": {
            "suppliers": []
        },
        "production_defaults.json": {
            "version": "1.0",
            "batch_prefix": "TAB",
            "experimental_prefix": "TEST",
            "default_batch_size": 24,
            "experimental_batch_size": 6,
            "default_tablet_weight": 30.0,
            "experimental_tablet_weight": 25.0,
            "default_operator": "Алекс",
            "default_product_type": "tablet",
            "qc_enabled": True,
            "auto_reserve_inventory": True,
        },
        "qc_rules.json": {
            "version": "1.0",
            "tablet": {
                "burn_time": {"min": 20, "max": 60, "unit": "min"},
                "smoke": {"options": ["none", "low", "medium", "high"]},
                "aroma": {"min": 1, "max": 5}
            },
            "perfume": {
                "longevity": {"unit": "hours"},
                "projection": {"scale": "1-5"},
                "scent_accuracy": {"scale": "1-5"}
            },
            "candle": {
                "burn_time": {"unit": "hours"},
                "scent_throw": {"scale": "1-5"},
                "appearance": {"options": ["excellent", "good", "fair", "poor"]}
            }
        },
        "system_settings.json": {
            "version": "1.0",
            "backup_folder": os.path.expanduser("~/labos_backups"),
            "auto_backup": True,
            "backup_on_exit": False,
            "ui_scale": 1.0,
            "font_size": 10,
            "export_format": "json",
            "date_format": "%Y-%m-%d",
            "datetime_format": "%Y-%m-%d %H:%M",
            "label_dpi": 300,
            "label_width_mm": 50,
            "label_height_mm": 70,
        },
        "workflows.json": {
            "version": "1.0",
            "custom_workflows": {}
        },
        # New configuration files for admin panel
        "company.json": {
            "_schema_version": "1.0",
            "name": "Atelier Laboratory",
            "legal_name": "Atelier Laboratory OOD",
            "tax_id": "",
            "registration_number": "",
            "address": {
                "street": "",
                "city": "Sofia",
                "postal_code": "1000",
                "country": "Bulgaria"
            },
            "contact": {
                "phone": "",
                "email": "",
                "website": ""
            },
            "branding": {
                "primary_color": "#58a6ff",
                "secondary_color": "#3fb950",
                "logo_path": "",
                "default_language": "bg",
                "date_format": "%d.%m.%Y"
            }
        },
        "products.json": {
            "_schema_version": "1.0",
            "product_types": [
                {
                    "id": "tablet",
                    "display_name": "Таблети",
                    "display_name_en": "Tablets",
                    "icon": "🦟",
                    "batch_prefix": "TAB",
                    "operator_title": "Оператор",
                    "enabled": True,
                    "order": 1
                },
                {
                    "id": "perfume",
                    "display_name": "Парфюм",
                    "display_name_en": "Perfume",
                    "icon": "🌸",
                    "batch_prefix": "PER",
                    "operator_title": "Парфюмер",
                    "enabled": True,
                    "order": 2
                },
                {
                    "id": "candle",
                    "display_name": "Свещи",
                    "display_name_en": "Candles",
                    "icon": "🕯️",
                    "batch_prefix": "CAN",
                    "operator_title": "Свещар",
                    "enabled": True,
                    "order": 3
                },
                {
                    "id": "cosmetic",
                    "display_name": "Козметика",
                    "display_name_en": "Cosmetics",
                    "icon": "💄",
                    "batch_prefix": "COS",
                    "operator_title": "Технолог",
                    "enabled": False,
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
                    "id": "soy_golden_444",
                    "display_name": "Soy Wax (Golden 444)",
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
                },
                {
                    "id": "beeswhite",
                    "display_name": "White Beeswax",
                    "category": "beeswax",
                    "min_fragrance_percent": 3,
                    "max_fragrance_percent": 5,
                    "cure_days": 10,
                    "pour_temp_f": 155,
                    "melt_temp_f": 145,
                    "product_type": "candle"
                },
                {
                    "id": "paraffin_4627",
                    "display_name": "Paraffin (IGI 4627)",
                    "category": "paraffin",
                    "min_fragrance_percent": 6,
                    "max_fragrance_percent": 12,
                    "cure_days": 5,
                    "pour_temp_f": 170,
                    "melt_temp_f": 135,
                    "product_type": "candle"
                }
            ],
            "wick_types": [
                {
                    "id": "cd_4",
                    "display_name": "CD-4",
                    "material": "cotton",
                    "min_diameter_in": 2.0,
                    "max_diameter_in": 2.5,
                    "size_category": "small",
                    "product_type": "candle"
                },
                {
                    "id": "cd_6",
                    "display_name": "CD-6",
                    "material": "cotton",
                    "min_diameter_in": 2.5,
                    "max_diameter_in": 3.0,
                    "size_category": "small-medium",
                    "product_type": "candle"
                },
                {
                    "id": "cd_8",
                    "display_name": "CD-8",
                    "material": "cotton",
                    "min_diameter_in": 3.0,
                    "max_diameter_in": 3.5,
                    "size_category": "medium",
                    "product_type": "candle"
                },
                {
                    "id": "cd_10",
                    "display_name": "CD-10",
                    "material": "cotton",
                    "min_diameter_in": 3.5,
                    "max_diameter_in": 4.0,
                    "size_category": "medium-large",
                    "product_type": "candle"
                }
            ],
            "vessel_types": [
                {
                    "id": "jar_4oz",
                    "display_name": "4 oz Jar",
                    "category": "jar",
                    "capacity_oz": 4,
                    "diameter_in": 2.25,
                    "height_in": 2.0,
                    "product_type": "candle"
                },
                {
                    "id": "jar_8oz",
                    "display_name": "8 oz Jar",
                    "category": "jar",
                    "capacity_oz": 8,
                    "diameter_in": 2.75,
                    "height_in": 2.5,
                    "product_type": "candle"
                },
                {
                    "id": "tin_4oz",
                    "display_name": "4 oz Tin",
                    "category": "tin",
                    "capacity_oz": 4,
                    "diameter_in": 2.5,
                    "height_in": 1.75,
                    "product_type": "candle"
                }
            ]
        },
        "theme.json": {
            "_schema_version": "1.0",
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
    }
    
    @classmethod
    def ensure_dir(cls) -> None:
        """Ensure configuration directory exists."""
        if not os.path.exists(cls.CONFIG_DIR):
            os.makedirs(cls.CONFIG_DIR, mode=0o755)
    
    @classmethod
    def save(cls, filename: str, data: Dict[str, Any]) -> str:
        """
        Save configuration to JSON file.
        
        Args:
            filename: Name of config file
            data: Data to save
            
        Returns:
            Full path to saved file
        """
        cls.ensure_dir()
        filepath = os.path.join(cls.CONFIG_DIR, filename)
        
        # Add timestamp
        if isinstance(data, dict):
            data = copy.deepcopy(data)
            data["_last_saved"] = datetime.now().isoformat()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    @classmethod
    def load(cls, filename: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Load configuration from JSON file.
        
        Args:
            filename: Name of config file
            default: Default values if file doesn't exist
            
        Returns:
            Loaded configuration merged with defaults
        """
        cls.ensure_dir()
        filepath = os.path.join(cls.CONFIG_DIR, filename)
        
        # Get default from registry if not provided
        if default is None and filename in cls.DEFAULTS:
            default = copy.deepcopy(cls.DEFAULTS[filename])
        
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                
                # Merge with defaults for backward compatibility
                if default:
                    merged = copy.deepcopy(default)
                    merged.update(loaded)
                    return merged
                return loaded
                
            except (json.JSONDecodeError, Exception) as e:
                print(f"Error loading {filename}: {e}, using defaults")
                if default:
                    cls.save(filename, default)
                    return copy.deepcopy(default)
                return {}
        
        # File doesn't exist, create with defaults
        if default:
            cls.save(filename, default)
            return copy.deepcopy(default)
        
        return {}
    
    @classmethod
    def get_path(cls, filename: str) -> str:
        """Get full path to config file."""
        return os.path.join(cls.CONFIG_DIR, filename)
    
    @classmethod
    def exists(cls, filename: str) -> bool:
        """Check if config file exists."""
        return os.path.exists(os.path.join(cls.CONFIG_DIR, filename))
    
    @classmethod
    def backup_all(cls, backup_path: Optional[str] = None) -> str:
        """
        Create ZIP backup of all configurations.
        
        Args:
            backup_path: Optional custom backup path
            
        Returns:
            Path to created backup file
        """
        import zipfile
        
        if backup_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.expanduser(f"~/labos_backup_{timestamp}.zip")
        
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(cls.CONFIG_DIR):
                for file in files:
                    if file.endswith('.json'):
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, cls.CONFIG_DIR)
                        zipf.write(file_path, arcname)
        
        return backup_path
    
    @classmethod
    def initialize_all(cls) -> None:
        """Initialize all default configuration files."""
        for filename in cls.DEFAULTS.keys():
            cls.load(filename)  # This creates the file with defaults
