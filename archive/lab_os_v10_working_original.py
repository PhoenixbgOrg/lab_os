========================================

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LABORATORY OS v10.3 – Admin Edition
With full Admin/Control Panel for configuration management
"""

import sys
import os
import json
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog, scrolledtext
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import traceback
import shutil
import zipfile
import copy

# Lazy imports - loaded only when needed
_pil_available = None
_qrcode_available = None

def _ensure_pil():
    """Lazy load PIL when needed."""
    global _pil_available
    if _pil_available is None:
        try:
            from PIL import Image, ImageDraw, ImageFont
            _pil_available = True
        except ImportError:
            _pil_available = False
            raise ImportError("PIL (Pillow) is required. Run: pip install Pillow")
    return _pil_available

def _ensure_qrcode():
    """Lazy load qrcode when needed."""
    global _qrcode_available
    if _qrcode_available is None:
        try:
            import qrcode
            _qrcode_available = True
        except ImportError:
            _qrcode_available = False
            raise ImportError("qrcode is required. Run: pip install qrcode")
    return _qrcode_available

# Safe startup wrapper
def safe_startup():
    try:
        app = LabOS()
        app.mainloop()
    except Exception as e:
        error_msg = f"Startup Error:\n{str(e)}\n\n{traceback.format_exc()}"
        print(error_msg)
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Fatal Startup Error", error_msg)
            root.destroy()
        except:
            pass
        sys.exit(1)

# ═══════════════════════════════════════════════════════════
# CONFIGURATION MANAGER
# ═══════════════════════════════════════════════════════════

class ConfigManager:
    CONFIG_DIR = os.path.expanduser("~/.labos_configs")

    @classmethod
    def ensure_dir(cls):
        if not os.path.exists(cls.CONFIG_DIR):
            os.makedirs(cls.CONFIG_DIR)

    @classmethod
    def save(cls, filename: str, data: dict):
        cls.ensure_dir()
        filepath = os.path.join(cls.CONFIG_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return filepath

    @classmethod
    def load(cls, filename: str, default: dict = None) -> dict:
        cls.ensure_dir()
        filepath = os.path.join(cls.CONFIG_DIR, filename)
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
        if default:
            cls.save(filename, default)
            return copy.deepcopy(default)
        return {}

    @classmethod
    def get_path(cls, filename: str) -> str:
        return os.path.join(cls.CONFIG_DIR, filename)

# ═══════════════════════════════════════════════════════════
# DEFAULT CONFIGS
# ═══════════════════════════════════════════════════════════

DEFAULT_REPELLENT_CONFIG = {
    "version": "Thasos v2.1",
    "formula_versions": {
        "Thasos v2.0": {
            "date": "2025-01-15",
            "changes": "Initial release",
            "ingredients": {
                "Дървени въглища ПРАХ 200 mesh": {"g": 3.80, "price_kg": 8.0, "cat": "charcoal", "note": "Бавно горене", "cas": "7440-44-0", "density": 0.4, "flash_point": None},
                "Кокосови въглища ГРАНУЛИ 1-2mm": {"g": 2.60, "price_kg": 12.0, "cat": "charcoal", "note": "Равномерно", "cas": "N/A", "density": 0.5, "flash_point": None},
                "Босилек (Ocimum basilicum)": {"g": 1.50, "price_kg": 45.0, "cat": "herbs", "note": "Мощен репелент", "cas": "8015-73-4", "density": 0.3, "flash_point": 65},
                "Салвия (сушена, смляна)": {"g": 1.40, "price_kg": 35.0, "cat": "herbs", "note": "Комари, мухи", "cas": "8022-56-8", "density": 0.35, "flash_point": 70},
                "Лимонена трева (сушена, смляна)": {"g": 1.40, "price_kg": 28.0, "cat": "herbs", "note": "Комари, оси", "cas": "8007-02-1", "density": 0.32, "flash_point": 68},
                "Коча билка (сушена, смляна)": {"g": 1.60, "price_kg": 15.0, "cat": "herbs", "note": "Комари", "cas": "90063-94-8", "density": 0.4, "flash_point": 75},
                "Карамфил (настърган)": {"g": 0.50, "price_kg": 65.0, "cat": "herbs", "note": "Оси, мухи", "cas": "8000-34-8", "density": 0.45, "flash_point": 85},
                "Канела цейлонска (прах)": {"g": 0.35, "price_kg": 55.0, "cat": "herbs", "note": "Комари", "cas": "8007-80-5", "density": 0.5, "flash_point": 90},
                "Розмарин (сушен, смлян)": {"g": 0.35, "price_kg": 25.0, "cat": "herbs", "note": "Комари, мухи", "cas": "8000-25-7", "density": 0.35, "flash_point": 66},
                "Лавандула + Мента + Маточина": {"g": 1.25, "price_kg": 40.0, "cat": "herbs", "note": "Комари", "cas": "8000-28-0", "density": 0.33, "flash_point": 70},
                "Колофон ПРАХ": {"g": 1.80, "price_kg": 18.0, "cat": "resins", "note": "Залепва", "cas": "8050-09-7", "density": 1.08, "flash_point": 187},
                "Колофон ГРАНУЛИ": {"g": 1.40, "price_kg": 20.0, "cat": "resins", "note": "Забавя горене", "cas": "8050-09-7", "density": 1.08, "flash_point": 187},
                "Царевично нишесте": {"g": 1.60, "price_kg": 6.0, "cat": "binders", "note": "Свързващ", "cas": "9005-25-8", "density": 0.6, "flash_point": 400},
                "Тапиока нишесте": {"g": 0.60, "price_kg": 12.0, "cat": "binders", "note": "Свързващ", "cas": "9005-25-8", "density": 0.65, "flash_point": 400},
                "Гума арабика": {"g": 0.50, "price_kg": 45.0, "cat": "binders", "note": "Свързващ", "cas": "9000-01-5", "density": 1.5, "flash_point": None},
                "Ксантанова гума": {"g": 0.15, "price_kg": 85.0, "cat": "binders", "note": "Сгъстител", "cas": "11138-66-2", "density": 1.5, "flash_point": None},
                "Пчелен восък (стартер)": {"g": 0.35, "price_kg": 55.0, "cat": "waxes", "note": "Запалване", "cas": "8006-40-4", "density": 0.95, "flash_point": 204}
            }
        },
        "Thasos v2.1": {
            "date": "2026-03-13",
            "changes": "+0.2g босилек, по-добър репелентен ефект",
            "parent": "Thasos v2.0"
        }
    },
    "base_weight": 30.0,
    "wax_per_tablet": 0.35,
    "burn_time_factor": 2.5,
    "safety_notes": "⚠️ Запалими материали! Работи в проветриво помещение.",
    "categories": {
        "charcoal": {"icon": "🔥", "name": "ВЪГЛИЩА", "hazard": "dust"},
        "herbs": {"icon": "🌿", "name": "БИЛКИ", "hazard": "dust"},
        "resins": {"icon": "🟤", "name": "СМОЛИ", "hazard": "heat"},
        "binders": {"icon": "🔗", "name": "СВЪРЗВАЩИ", "hazard": "none"},
        "waxes": {"icon": "🐝", "name": "ВОСЪЦИ", "hazard": "flammable"}
    }
}

DEFAULT_SUPPLIERS = {
    "suppliers": [
        {"name": "BilkiBG", "contact": "bilki@example.com", "phone": "+359 888 123 456", "rating": 5, "notes": "Бърза доставка"},
        {"name": "ResinMaster", "contact": "sales@resin.bg", "phone": "+359 899 789 012", "rating": 4, "notes": "Колофон"},
        {"name": "CharcoalPro", "contact": "orders@charcoal.pro", "phone": "+359 877 345 678", "rating": 5, "notes": "Въглища"}
    ]
}

DEFAULT_INVENTORY = {
    "version": "2.0",
    "last_updated": "",
    "items": {
        "Босилек (Ocimum basilicum)": {
            "stock_g": 1200, "min_stock": 300, "reserved_g": 0,
            "supplier": "BilkiBG", "price_kg": 45.0, "last_order": "2026-03-01",
            "cas": "8015-73-4", "density": 0.3, "flash_point": 65, "shelf_life_months": 24
        },
        "Колофон ПРАХ": {
            "stock_g": 5000, "min_stock": 1000, "reserved_g": 0,
            "supplier": "ResinMaster", "price_kg": 18.0, "last_order": "2026-02-15",
            "cas": "8050-09-7", "density": 1.08, "flash_point": 187, "shelf_life_months": 36
        },
        "Дървени въглища ПРАХ 200 mesh": {
            "stock_g": 10000, "min_stock": 2000, "reserved_g": 0,
            "supplier": "CharcoalPro", "price_kg": 8.0, "last_order": "2026-01-20",
            "cas": "7440-44-0", "density": 0.4, "flash_point": None, "shelf_life_months": 999
        }
    }
}

DEFAULT_BATCHES = {
    "batches": [],
    "next_id": 1
}

# ═══════════════════════════════════════════════════════════
# CONFIG-MANAGED DEFAULTS (NEW - for Admin Panel)
# ═══════════════════════════════════════════════════════════

DEFAULT_PERFUME_ACCORDS = {
    "accords": {
        "WOODY_BASE": {"name": "WOODY_BASE", "formula": "Sandalwood:50,Cedarwood:30,Vetiver:20", "notes": "Classic woody base accord", "category": "base"},
        "AMBER_BASE": {"name": "AMBER_BASE", "formula": "Labdanum:40,Vanilla:30,Benzoin:20,Patchouli:10", "notes": "Warm amber base", "category": "base"},
        "MUSK_BASE": {"name": "MUSK_BASE", "formula": "White Musk:60,Ambrette:25,Exaltolide:15", "notes": "Clean musk base", "category": "base"},
        "ORIENTAL_BASE": {"name": "ORIENTAL_BASE", "formula": "Vanilla:35,Benzoin:25,Labdanum:20,Tonka:20", "notes": "Rich oriental base", "category": "base"},
        "CHYPRE_BASE": {"name": "CHYPRE_BASE", "formula": "Oakmoss:30,Patchouli:25,Bergamot:25,Labdanum:20", "notes": "Classic chypre structure", "category": "base"},
        "FOUGERE_BASE": {"name": "FOUGERE_BASE", "formula": "Lavender:40,Oakmoss:25,Coumarin:20,Geranium:15", "notes": "Fougere family base", "category": "base"},
        "ALIEN_HEART": {"name": "ALIEN_HEART", "formula": "Jasmine Sambac:40,Cashmeran:30,Amber:30", "notes": "Alien perfume heart", "category": "heart"},
        "TOBACCO_VANILLE_HEART": {"name": "TOBACCO_VANILLE_HEART", "formula": "Tobacco:45,Vanilla:35,Cacao:20", "notes": "Tobacco Vanille heart", "category": "heart"},
        "NEROLI_HEART": {"name": "NEROLI_HEART", "formula": "Neroli:50,Orange Blossom:30,Petitgrain:20", "notes": "Neroli dominant heart", "category": "heart"},
        "ROSE_HEART": {"name": "ROSE_HEART", "formula": "Turkish Rose:60,Bulgarian Rose:25,Geranium:15", "notes": "Rose dominant heart", "category": "heart"},
        "CITRUS_TOP": {"name": "CITRUS_TOP", "formula": "Bergamot:50,Lemon:30,Grapefruit:20", "notes": "Fresh citrus top", "category": "top"},
        "AROMATIC_TOP": {"name": "AROMATIC_TOP", "formula": "Lavender:40,Rosemary:35,Sage:25", "notes": "Herbal aromatic top", "category": "top"}
    }
}

DEFAULT_DOSAGE_RULES = {
    "rules": [
        {
            "label": "weak",
            "display_name": "Weak / Light",
            "description": "Body mist, eau de cologne, subtle fragrances",
            "safe_start_min": 10.0,
            "safe_start_max": 15.0,
            "stronger_min": 20.0,
            "stronger_max": 25.0,
            "conservative": 8.0,
            "test_range": "8-12%",
            "warnings": "May need higher concentration for longevity"
        },
        {
            "label": "moderate",
            "display_name": "Moderate / Balanced",
            "description": "Eau de toilette, everyday fragrances",
            "safe_start_min": 12.0,
            "safe_start_max": 18.0,
            "stronger_min": 20.0,
            "stronger_max": 25.0,
            "conservative": 10.0,
            "test_range": "10-15%",
            "warnings": ""
        },
        {
            "label": "strong",
            "display_name": "Strong / Intense",
            "description": "Eau de parfum, potent fragrances",
            "safe_start_min": 15.0,
            "safe_start_max": 20.0,
            "stronger_min": 25.0,
            "stronger_max": 30.0,
            "conservative": 12.0,
            "test_range": "12-18%",
            "warnings": "Start lower and test before increasing"
        },
        {
            "label": "intense",
            "display_name": "Intense / Extrait",
            "description": "Parfum extrait, oil-heavy compositions",
            "safe_start_min": 20.0,
            "safe_start_max": 25.0,
            "stronger_min": 30.0,
            "stronger_max": 40.0,
            "conservative": 15.0,
            "test_range": "15-25%",
            "warnings": "High concentration - test carefully"
        },
        {
            "label": "oil-heavy",
            "display_name": "Oil-Heavy",
            "description": "High oil content, thick compositions",
            "safe_start_min": 18.0,
            "safe_start_max": 25.0,
            "stronger_min": 28.0,
            "stronger_max": 35.0,
            "conservative": 14.0,
            "test_range": "14-22%",
            "warnings": "May have maceration issues at high %"
        },
        {
            "label": "body-mist",
            "display_name": "Body Mist / Splash",
            "description": "Very light, refreshing splashes",
            "safe_start_min": 5.0,
            "safe_start_max": 10.0,
            "stronger_min": 12.0,
            "stronger_max": 15.0,
            "conservative": 4.0,
            "test_range": "4-8%",
            "warnings": "Very light - may not last long"
        }
    ],
    "keywords": {
        "strong": ["strong", "intense", "extrait", "oil-heavy", "potent", "heavy", "концентриран", "интензивен"],
        "weak": ["weak", "light", "body mist", "eau de cologne", "fresh", "subtle", "лек", "свеж"]
    }
}

DEFAULT_PRODUCTION_DEFAULTS = {
    "batch_prefix": "TAB",
    "experimental_prefix": "TEST",
    "default_batch_size": 24,
    "experimental_batch_size": 6,
    "default_tablet_weight": 30.0,
    "experimental_tablet_weight": 25.0,
    "default_operator": "Алекс",
    "currency": "BGN",
    "currency_symbol": "лв",
    "euro_rate": 1.95583,
    "packaging_sizes": [6, 12, 24, 48],
    "default_test_volume": 5.0,
    "test_volumes": [1, 2, 5, 10, 30]
}

DEFAULT_QC_RULES = {
    "burn_time": {
        "min_acceptable": 20,
        "target": 35,
        "max_acceptable": 60,
        "unit": "minutes"
    },
    "smoke_levels": {
        "none": {"label": "None", "score": 5, "description": "No visible smoke"},
        "low": {"label": "Low", "score": 4, "description": "Minimal smoke"},
        "medium": {"label": "Medium", "score": 3, "description": "Acceptable smoke"},
        "high": {"label": "High", "score": 2, "description": "Excessive smoke"},
        "extreme": {"label": "Extreme", "score": 1, "description": "Unacceptable smoke"}
    },
    "aroma_scale": {
        "1": {"label": "Very Weak", "description": "Barely detectable"},
        "2": {"label": "Weak", "description": "Subtle aroma"},
        "3": {"label": "Moderate", "description": "Balanced aroma"},
        "4": {"label": "Strong", "description": "Pronounced aroma"},
        "5": {"label": "Very Strong", "description": "Intense aroma"}
    },
    "pass_threshold": 3.0,
    "warn_threshold": 2.5
}

DEFAULT_SYSTEM_SETTINGS = {
    "backup_folder": os.path.expanduser("~/labos_backups"),
    "auto_backup": True,
    "backup_on_exit": False,
    "ui_scale": 1.0,
    "font_size": 10,
    "export_format": "json",
    "date_format": "%Y-%m-%d",
    "datetime_format": "%Y-%m-%d %H:%M"
}

# ═══════════════════════════════════════════════════════════
# BACKWARD COMPATIBILITY - Convert old PERFUME_ACCORDS format
# ═══════════════════════════════════════════════════════════

def get_perfume_accords():
    """Get perfume accords from config, with backward compatibility."""
    config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
    accords = config.get("accords", {})
    # Convert to old format for compatibility
    result = {}
    for name, data in accords.items():
        formula = data.get("formula", "")
        # Parse formula string to dict
        parsed = {}
        for part in formula.split(","):
            if ":" in part:
                k, v = part.rsplit(":", 1)
                try:
                    parsed[k.strip()] = float(v.strip())
                except:
                    pass
        result[name] = parsed
    return result

# ═══════════════════════════════════════════════════════════
# THEME
# ═══════════════════════════════════════════════════════════

class Theme:
    BG = "#0c0c0c"
    PANEL = "#161b22"
    PANEL2 = "#1f2630"
    FG = "#e6edf3"
    ACCENT = "#00ff44"
    ACCENT2 = "#ff0055"
    WARN = "#ffaa00"
    MUTED = "#8b949e"
    INFO = "#00d4ff"

    @classmethod
    def setup(cls, root):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=cls.BG, foreground=cls.FG)
        style.configure("TFrame", background=cls.BG)
        style.configure("TLabel", background=cls.BG, foreground=cls.FG, font=("Segoe UI", 10))
        style.configure("Treeview", background=cls.PANEL2, foreground=cls.FG, fieldbackground=cls.PANEL2)
        style.configure("Treeview.Heading", background=cls.PANEL, foreground=cls.ACCENT)
        style.map("Treeview", background=[("selected", cls.ACCENT)], foreground=[("selected", "#000000")])
        root.configure(bg=cls.BG)

# ═══════════════════════════════════════════════════════════
# INVENTORY MODULE
# ═══════════════════════════════════════════════════════════

class InventoryModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.config_data = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        self.suppliers = ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
        self.repellent_config = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)

        left = tk.Frame(self, bg=Theme.PANEL)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        header = tk.Frame(left, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        tk.Label(header, text="📦 MATERIAL DATABASE", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(side="left")
        tk.Button(header, text="➕ Нов материал", bg=Theme.ACCENT, fg="black", command=self.add_material).pack(side="right", padx=5)
        tk.Button(header, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_table).pack(side="right", padx=5)

        tree_frame = tk.Frame(left, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        columns = ("stock", "reserved", "available", "min", "status", "supplier", "cas", "flash")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        self.tree.heading("#0", text="Материал")
        self.tree.heading("stock", text="Общо")
        self.tree.heading("reserved", text="Резерв.")
        self.tree.heading("available", text="Налично")
        self.tree.heading("min", text="Мин.")
        self.tree.heading("status", text="Статус")
        self.tree.heading("supplier", text="Доставчик")
        self.tree.heading("cas", text="CAS")
        self.tree.heading("flash", text="Flash °C")

        for col in columns:
            self.tree.column(col, width=70, anchor="center", minwidth=50)
        self.tree.column("#0", width=200, minwidth=150)
        self.tree.column("supplier", width=120, minwidth=80)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        right = ttk.Notebook(self)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        calc_frame = tk.Frame(right, bg=Theme.PANEL, padx=10, pady=10)
        right.add(calc_frame, text=" Калкулатор ")
        calc_frame.grid_rowconfigure(2, weight=1)
        calc_frame.grid_columnconfigure(0, weight=1)

        tk.Label(calc_frame, text="Брой таблетки:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w")
        self.batch_calc_var = tk.IntVar(value=10)
        tk.Spinbox(calc_frame, from_=1, to=1000, textvariable=self.batch_calc_var, width=10).pack(anchor="w", pady=5)

        self.calc_result = scrolledtext.ScrolledText(calc_frame, height=20, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9), wrap=tk.WORD)
        self.calc_result.pack(fill="both", expand=True, pady=10)

        tk.Button(calc_frame, text="Изчисли", bg=Theme.ACCENT, fg="black", command=self.calc_batches).pack(anchor="w")

        sup_frame = tk.Frame(right, bg=Theme.PANEL, padx=10, pady=10)
        right.add(sup_frame, text=" Доставчици ")

        self.supplier_tree = ttk.Treeview(sup_frame, columns=("contact", "phone", "rating"), show="headings", height=10)
        self.supplier_tree.heading("#0", text="Име")
        self.supplier_tree.heading("contact", text="Имейл")
        self.supplier_tree.heading("phone", text="Телефон")
        self.supplier_tree.heading("rating", text="Рейтинг")
        self.supplier_tree.column("#0", width=100)
        self.supplier_tree.column("contact", width=120)
        self.supplier_tree.column("phone", width=100)
        self.supplier_tree.column("rating", width=60)
        self.supplier_tree.pack(fill="both", expand=True, pady=5)

        btn_frame = tk.Frame(sup_frame, bg=Theme.PANEL)
        btn_frame.pack(fill="x", pady=5)
        tk.Button(btn_frame, text="➕ Нов доставчик", bg=Theme.INFO, command=self.add_supplier).pack(side="left", padx=2)
        tk.Button(btn_frame, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_suppliers).pack(side="left", padx=2)

        self.refresh_table()
        self.refresh_suppliers()

    def refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        self.config_data = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        inv = self.config_data.get("items", {})

        for name, data in inv.items():
            stock = data.get("stock_g", 0)
            reserved = data.get("reserved_g", 0)
            available = stock - reserved
            min_stock = data.get("min_stock", 0)

            if available < min_stock:
                status = "❌ КРИТИЧНО"
                tag = "critical"
            elif available < min_stock * 1.5:
                status = "⚠️ НИСКО"
                tag = "low"
            else:
                status = "✅ OK"
                tag = "ok"

            self.tree.insert("", "end", text=name, values=(
                stock, reserved, available, min_stock, status,
                data.get("supplier", "-"),
                data.get("cas", "-"),
                data.get("flash_point", "-")
            ), tags=(tag,))

        self.tree.tag_configure("critical", foreground=Theme.ACCENT2)
        self.tree.tag_configure("low", foreground=Theme.WARN)
        self.tree.tag_configure("ok", foreground=Theme.ACCENT)

    def refresh_suppliers(self):
        self.supplier_tree.delete(*self.supplier_tree.get_children())
        self.suppliers = ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
        for sup in self.suppliers.get("suppliers", []):
            self.supplier_tree.insert("", "end", text=sup["name"], values=(
                sup.get("contact", "-"), sup.get("phone", "-"), sup.get("rating", "-")
            ))

    def calc_batches(self):
        try:
            n = int(self.batch_calc_var.get())
            if n < 1:
                n = 1
        except (ValueError, TypeError):
            n = 10

        rep = self.repellent_config.get("formula_versions", {}).get("Thasos v2.0", {})
        ingredients = rep.get("ingredients", {})
        inv = self.config_data.get("items", {})

        lines = [f"За {n} таблетки (30г):", "-" * 40]
        can_make = float('inf')
        limiting = ""
        total_cost = 0

        for name, info in ingredients.items():
            need_per_tab = info["g"] * 1.5
            total_need = need_per_tab * n
            available = inv.get(name, {}).get("stock_g", 0) - inv.get(name, {}).get("reserved_g", 0)
            cost = (total_need / 1000) * info.get("price_kg", 0)
            total_cost += cost

            if available > 0:
                possible = int(available / need_per_tab)
                if possible < can_make:
                    can_make = possible
                    limiting = name
                status = f"({possible} възможни)"
            else:
                status = "❌ НЯМА"
                can_make = 0

            lines.append(f"{name[:25]:<25} {total_need:>6.1f}г {status}")

        wax_cost = (0.35 * n * 1.5 / 1000) * 55
        total_cost += wax_cost

        lines.append("-" * 40)
        lines.append(f"Обща себестойност: {total_cost:.2f} лв")
        lines.append(f"На брой: {total_cost/n:.3f} лв ({total_cost/n*1.95583:.2f} €)")
        lines.append(f"Можеш да направиш: {can_make} партиди")
        if limiting:
            lines.append(f"Лимит: {limiting}")

        self.calc_result.delete("1.0", "end")
        self.calc_result.insert("1.0", "\n".join(lines))

    def add_material(self):
        win = tk.Toplevel(self)
        win.title("Нов материал")
        win.geometry("400x500")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        fields = [("Име:", "name", ""), ("CAS:", "cas", ""), ("Налично (г):", "stock_g", 0), 
                  ("Минимум (г):", "min_stock", 100), ("Цена лв/кг:", "price_kg", 0),
                  ("Flash Point:", "flash_point", ""), ("Плътност:", "density", ""),
                  ("Доставчик:", "supplier", ""), ("Бележки:", "notes", "")]

        entries = {}
        for label, key, default in fields:
            tk.Label(win, text=label, bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
            var = tk.StringVar(value=str(default))
            tk.Entry(win, textvariable=var, width=30).pack(anchor="w", padx=20)
            entries[key] = var

        tk.Label(win, text="Категория:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        cat_var = tk.StringVar(value="herbs")
        cats = list(self.repellent_config.get("categories", {}).keys())
        tk.OptionMenu(win, cat_var, *cats).pack(anchor="w", padx=20)

        def save():
            name = entries["name"].get().strip()
            if not name:
                messagebox.showerror("Грешка", "Моля въведете име")
                return
            try:
                self.config_data["items"][name] = {
                    "stock_g": float(entries["stock_g"].get() or 0),
                    "min_stock": float(entries["min_stock"].get() or 0),
                    "price_kg": float(entries["price_kg"].get() or 0),
                    "reserved_g": 0,
                    "cas": entries["cas"].get().strip(),
                    "flash_point": entries["flash_point"].get().strip() if entries["flash_point"].get().strip() else None,
                    "density": float(entries["density"].get() or 0) if entries["density"].get().strip() else None,
                    "supplier": entries["supplier"].get().strip() or "Unknown",
                    "notes": entries["notes"].get().strip(),
                    "category": cat_var.get()
                }
                ConfigManager.save("inventory.json", self.config_data)
                self.refresh_table()
                win.destroy()
            except ValueError:
                messagebox.showerror("Грешка", "Моля въведете валидни числа")

        tk.Button(win, text="Запази", bg=Theme.ACCENT, command=save).pack(pady=20)

    def add_supplier(self):
        win = tk.Toplevel(self)
        win.title("Нов доставчик")
        win.geometry("300x250")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        tk.Label(win, text="Име:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20)
        name_var = tk.StringVar()
        tk.Entry(win, textvariable=name_var).pack(anchor="w", padx=20, fill="x")

        tk.Label(win, text="Имейл:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20)
        email_var = tk.StringVar()
        tk.Entry(win, textvariable=email_var).pack(anchor="w", padx=20, fill="x")

        tk.Label(win, text="Телефон:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20)
        phone_var = tk.StringVar()
        tk.Entry(win, textvariable=phone_var).pack(anchor="w", padx=20, fill="x")

        tk.Label(win, text="Бележки:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20)
        notes_var = tk.StringVar()
        tk.Entry(win, textvariable=notes_var).pack(anchor="w", padx=20, fill="x")

        def save():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Грешка", "Моля въведете име")
                return
            self.suppliers["suppliers"].append({
                "name": name,
                "contact": email_var.get().strip(),
                "phone": phone_var.get().strip(),
                "rating": 5,
                "notes": notes_var.get().strip()
            })
            ConfigManager.save("suppliers.json", self.suppliers)
            self.refresh_suppliers()
            win.destroy()

        tk.Button(win, text="Запази", bg=Theme.ACCENT, command=save).pack(pady=10)

# ═══════════════════════════════════════════════════════════
# PRODUCTION MODULE
# ═══════════════════════════════════════════════════════════

class ProductionModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.batches = ConfigManager.load("batches.json", DEFAULT_BATCHES)
        self.repellent_config = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        self.inventory = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        self.prod_defaults = ConfigManager.load("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)

        left = tk.Frame(self, bg=Theme.PANEL)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.grid_rowconfigure(2, weight=1)
        left.grid_columnconfigure(0, weight=1)

        tk.Label(left, text="🏭 PRODUCTION", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL, fg=Theme.INFO).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        filt = tk.Frame(left, bg=Theme.PANEL, padx=10)
        filt.grid(row=1, column=0, sticky="ew")
        tk.Label(filt, text="Статус:", bg=Theme.PANEL, fg=Theme.MUTED).pack(side="left")
        self.filter_var = tk.StringVar(value="Всички")
        tk.OptionMenu(filt, self.filter_var, "Всички", "Mixing", "Pressing", "Drying", "QC", "Ready", command=lambda _: self.refresh_batch_list()).pack(side="left", padx=5)

        tree_frame = tk.Frame(left, bg=Theme.PANEL2)
        tree_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.batch_tree = ttk.Treeview(tree_frame, columns=("date", "qty", "status", "operator"), show="headings", height=15)
        self.batch_tree.heading("#0", text="Batch ID")
        self.batch_tree.heading("date", text="Дата")
        self.batch_tree.heading("qty", text="Брой")
        self.batch_tree.heading("status", text="Статус")
        self.batch_tree.heading("operator", text="Оператор")

        for col in ("date", "qty", "status", "operator"):
            self.batch_tree.column(col, width=80, minwidth=60)
        self.batch_tree.column("#0", width=120, minwidth=80)
        self.batch_tree.column("qty", width=60, anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.batch_tree.yview)
        self.batch_tree.configure(yscrollcommand=vsb.set)
        self.batch_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        btn_frame = tk.Frame(left, bg=Theme.PANEL, padx=10, pady=5)
        btn_frame.grid(row=3, column=0, sticky="ew")
        tk.Button(btn_frame, text="➕ Нова", bg=Theme.ACCENT, command=self.new_batch).pack(side="left", padx=2)
        tk.Button(btn_frame, text="🧪 Тестова", bg="#9b59b6", fg="white", command=lambda: self.new_batch(experimental=True)).pack(side="left", padx=2)
        tk.Button(btn_frame, text="🏷️ Етикет", bg="#4361ee", fg="white", command=self.generate_label).pack(side="left", padx=2)
        tk.Button(btn_frame, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_batch_list).pack(side="left", padx=2)

        self.batch_tree.bind("<<TreeviewSelect>>", self.on_batch_select)

        right = ttk.Notebook(self)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        details_frame = tk.Frame(right, bg=Theme.PANEL, padx=10, pady=10)
        right.add(details_frame, text=" Детайли ")
        details_frame.grid_rowconfigure(5, weight=1)
        details_frame.grid_columnconfigure(0, weight=1)

        self.workflow_frame = tk.Frame(details_frame, bg=Theme.PANEL)
        self.workflow_frame.grid(row=0, column=0, sticky="ew", pady=5)

        self.status_labels = {}
        for status, bg_name in [("Mixing", "Смесване"), ("Pressing", "Пресоване"), ("Drying", "Сушене"), ("QC", "Контрол"), ("Ready", "Готово")]:
            lbl = tk.Label(self.workflow_frame, text=bg_name, bg="#6c757d", fg="white", width=10, height=2, font=("Segoe UI", 9))
            lbl.pack(side="left", padx=2, fill="x", expand=True)
            self.status_labels[status] = lbl

        self.details_text = tk.Text(details_frame, height=8, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.details_text.grid(row=1, column=0, sticky="ew", pady=5)

        action_frame = tk.Frame(details_frame, bg=Theme.PANEL)
        action_frame.grid(row=2, column=0, sticky="ew", pady=5)

        for status, bg_name in [("Mixing", "Смесване"), ("Pressing", "Пресоване"), ("Drying", "Сушене"), ("QC", "Контрол"), ("Ready", "Готово")]:
            tk.Button(action_frame, text=f"→ {bg_name}", bg=Theme.PANEL2, fg=Theme.FG,
                     command=lambda s=status: self.update_status(s)).pack(side="left", padx=2, fill="x", expand=True)

        self.cost_frame = tk.Label(details_frame, text="💰 Себестойност: -", font=("Segoe UI", 10, "bold"), bg=Theme.PANEL, fg=Theme.WARN)
        self.cost_frame.grid(row=3, column=0, sticky="w", pady=5)

        self.burn_pred = tk.Label(details_frame, text="🔥 Прогноза: -", font=("Segoe UI", 10), bg=Theme.PANEL, fg=Theme.INFO)
        self.burn_pred.grid(row=4, column=0, sticky="w")

        self.log_text = scrolledtext.ScrolledText(details_frame, height=6, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.log_text.grid(row=5, column=0, sticky="nsew", pady=5)

        qc_frame = tk.Frame(right, bg=Theme.PANEL2, padx=10, pady=10)
        right.add(qc_frame, text=" QC ")

        tk.Label(qc_frame, text="QUALITY CONTROL", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL2, fg=Theme.ACCENT).pack(anchor="w")

        qc_grid = tk.Frame(qc_frame, bg=Theme.PANEL2)
        qc_grid.pack(fill="x", pady=10)

        tk.Label(qc_grid, text="Burn Time (мин):", bg=Theme.PANEL2, fg=Theme.FG).grid(row=0, column=0, sticky="w")
        self.qc_burn = tk.Entry(qc_grid, width=10)
        self.qc_burn.grid(row=0, column=1, padx=5)

        tk.Label(qc_grid, text="Smoke:", bg=Theme.PANEL2, fg=Theme.FG).grid(row=1, column=0, sticky="w", pady=5)
        self.qc_smoke = tk.StringVar(value="low")
        tk.OptionMenu(qc_grid, self.qc_smoke, "none", "low", "medium", "high").grid(row=1, column=1, sticky="w")

        tk.Label(qc_grid, text="Aroma (1-5):", bg=Theme.PANEL2, fg=Theme.FG).grid(row=2, column=0, sticky="w")
        self.qc_aroma = tk.IntVar(value=3)
        tk.Spinbox(qc_grid, from_=1, to=5, textvariable=self.qc_aroma, width=5).grid(row=2, column=1, sticky="w")

        tk.Label(qc_grid, text="Забележки:", bg=Theme.PANEL2, fg=Theme.FG).grid(row=3, column=0, sticky="w", pady=(10,0))
        self.qc_notes = tk.Text(qc_grid, height=3, width=40)
        self.qc_notes.grid(row=4, column=0, columnspan=2, pady=5)

        tk.Button(qc_frame, text="💾 Запази QC", bg=Theme.ACCENT, command=self.save_qc).pack(anchor="w", pady=10)

        self.current_batch_id = None
        self.refresh_batch_list()

    def predict_burn_time(self, formula_version):
        rep = self.repellent_config.get("formula_versions", {}).get(formula_version, {})
        ingredients = rep.get("ingredients", {})

        charcoal = sum(info["g"] for name, info in ingredients.items() if info.get("cat") == "charcoal")
        resin = sum(info["g"] for name, info in ingredients.items() if info.get("cat") == "resins")
        total = charcoal + resin

        if total == 0:
            return None

        charcoal_ratio = charcoal / total
        resin_ratio = resin / total
        base_time = 30 + (resin_ratio * 40) - (charcoal_ratio * 10)
        return max(20, min(60, base_time))

    def refresh_batch_list(self):
        self.batch_tree.delete(*self.batch_tree.get_children())
        self.batches = ConfigManager.load("batches.json", DEFAULT_BATCHES)
        filt = self.filter_var.get()

        for batch in self.batches.get("batches", []):
            status = batch.get("status", "")
            if filt == "Всички" or status == filt:
                tag = status.lower()
                self.batch_tree.insert("", "end", text=batch["id"], 
                                     values=(batch.get("date", "-")[:10], 
                                            batch.get("quantity", "-"),
                                            status,
                                            batch.get("operator", "-")),
                                     tags=(tag,))

        self.batch_tree.tag_configure("ready", foreground=Theme.ACCENT)

    def on_batch_select(self, event=None):
        sel = self.batch_tree.selection()
        if not sel:
            return

        batch_id = self.batch_tree.item(sel[0])["text"]
        self.current_batch_id = batch_id

        batch = next((b for b in self.batches["batches"] if b["id"] == batch_id), None)
        if not batch:
            return

        current_status = batch.get("status", "")
        for status, lbl in self.status_labels.items():
            if status == current_status:
                lbl.config(bg=Theme.ACCENT, fg="black")
            else:
                lbl.config(bg="#6c757d", fg="white")

        details = f"""ПАРТИДА: {batch['id']} {'🧪 ТЕСТОВА' if batch.get('experimental') else ''}
ДАТА: {batch.get('date', '-')}
БРОЙ: {batch.get('quantity', '-')} бр × {batch.get('weight', 30)}г
ОПЕРАТОР: {batch.get('operator', '-')}
СТАТУС: {batch.get('status', '-')}"""

        self.details_text.delete("1.0", "end")
        self.details_text.insert("1.0", details)

        self.log_text.delete("1.0", "end")
        for log in batch.get("log", []):
            self.log_text.insert("end", f"• {log}\n")

        qty = batch.get("quantity", 0)
        weight = batch.get("weight", 30)
        multiplier = weight / 20.0
        formula_ver = batch.get("formula_version", "Thasos v2.0")

        rep = self.repellent_config.get("formula_versions", {}).get(formula_ver, {})
        ingredients = rep.get("ingredients", {})

        total = sum(info["g"] * qty * multiplier * (info.get("price_kg", 0) / 1000) for info in ingredients.values())
        total += (0.35 * qty * multiplier / 1000) * 55

        cost_per = total / qty if qty > 0 else 0
        self.cost_frame.config(text=f"Обща: {total:.2f} лв | На брой: {cost_per:.3f} лв ({cost_per*1.95583:.2f} €)")

        pred = self.predict_burn_time(formula_ver)
        if pred:
            self.burn_pred.config(text=f"🔥 Прогноза горене: ~{pred:.0f} мин")

        qc = batch.get("qc", {})
        self.qc_burn.delete(0, "end")
        self.qc_burn.insert(0, qc.get("burn_time", ""))
        self.qc_smoke.set(qc.get("smoke", "low"))
        self.qc_aroma.set(qc.get("aroma", 3))
        self.qc_notes.delete("1.0", "end")
        self.qc_notes.insert("1.0", qc.get("notes", ""))

    def new_batch(self, experimental=False):
        win = tk.Toplevel(self)
        win.title("Нова партида")
        win.geometry("400x450")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        versions = list(self.repellent_config.get("formula_versions", {}).keys())
        if not versions:
            versions = ["Thasos v2.0"]

        defaults = self.prod_defaults

        tk.Label(win, text="🧪 ТЕСТОВА ПАРТИДА" if experimental else "НОВА ПАРТИДА", font=("Segoe UI", 14, "bold"), 
                bg=Theme.PANEL, fg="#9b59b6" if experimental else Theme.ACCENT).pack(pady=10)

        next_num = self.batches.get("next_id", 1)
        prefix = defaults.get("experimental_prefix", "TEST") if experimental else defaults.get("batch_prefix", "TAB")
        batch_id = f"{prefix}-{datetime.now().strftime('%Y%m%d')}-{next_num:03d}"

        tk.Label(win, text=f"ID: {batch_id}", bg=Theme.PANEL, fg=Theme.INFO, font=("Consolas", 12)).pack()

        tk.Label(win, text="Версия:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        ver_var = tk.StringVar(value=versions[0])
        opt_menu = tk.OptionMenu(win, ver_var, *versions)
        opt_menu.pack(anchor="w", padx=20, fill="x")

        tk.Label(win, text="Брой:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        default_qty = defaults.get("experimental_batch_size", 6) if experimental else defaults.get("default_batch_size", 24)
        qty_var = tk.IntVar(value=default_qty)
        tk.Spinbox(win, from_=1, to=1000, textvariable=qty_var, width=10).pack(anchor="w", padx=20)

        tk.Label(win, text="Тегло (г):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        default_weight = defaults.get("experimental_tablet_weight", 25.0) if experimental else defaults.get("default_tablet_weight", 30.0)
        weight_var = tk.DoubleVar(value=default_weight)
        tk.Entry(win, textvariable=weight_var, width=10).pack(anchor="w", padx=20)

        tk.Label(win, text="Оператор:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        op_var = tk.StringVar(value=defaults.get("default_operator", "Алекс"))
        tk.Entry(win, textvariable=op_var, width=20).pack(anchor="w", padx=20)

        def create():
            try:
                qty = qty_var.get()
                weight = weight_var.get()
                if qty < 1 or weight <= 0:
                    messagebox.showerror("Грешка", "Броят и теглото трябва да са положителни")
                    return

                new_batch = {
                    "id": batch_id,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "formula_version": ver_var.get(),
                    "quantity": qty,
                    "weight": weight,
                    "operator": op_var.get().strip() or "Unknown",
                    "status": "Mixing",
                    "experimental": experimental,
                    "log": [f"{datetime.now().strftime('%H:%M')} Създадена"],
                    "qc": {}
                }

                if not experimental:
                    inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
                    rep = self.repellent_config.get("formula_versions", {}).get(ver_var.get(), {})
                    ingredients = rep.get("ingredients", {})
                    multiplier = weight / 20.0

                    for name, info in ingredients.items():
                        need = info["g"] * qty * multiplier
                        if name in inv["items"]:
                            inv["items"][name]["reserved_g"] = inv["items"][name].get("reserved_g", 0) + need

                    ConfigManager.save("inventory.json", inv)
                    self.inventory = inv

                self.batches["batches"].append(new_batch)
                self.batches["next_id"] = next_num + 1
                ConfigManager.save("batches.json", self.batches)

                self.refresh_batch_list()
                win.destroy()
                messagebox.showinfo("Готово", f"Партида {batch_id} създадена!")
            except Exception as e:
                messagebox.showerror("Грешка", str(e))

        tk.Button(win, text="СЪЗДАЙ", bg=Theme.ACCENT if not experimental else "#9b59b6", 
                 fg="black", font=("Segoe UI", 12, "bold"), command=create).pack(pady=20)

    def update_status(self, new_status):
        if not self.current_batch_id:
            return

        for batch in self.batches["batches"]:
            if batch["id"] == self.current_batch_id:
                old = batch["status"]
                batch["status"] = new_status
                batch["log"].append(f"{datetime.now().strftime('%H:%M')} {old} → {new_status}")

                if new_status == "Ready" and not batch.get("experimental", False):
                    inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
                    rep = self.repellent_config.get("formula_versions", {}).get(batch.get("formula_version", ""), {})
                    ingredients = rep.get("ingredients", {})
                    multiplier = batch.get("weight", 30) / 20.0

                    for name, info in ingredients.items():
                        need = info["g"] * batch["quantity"] * multiplier
                        if name in inv["items"]:
                            inv["items"][name]["reserved_g"] = max(0, inv["items"][name].get("reserved_g", 0) - need)
                            inv["items"][name]["stock_g"] = max(0, inv["items"][name]["stock_g"] - need)

                    ConfigManager.save("inventory.json", inv)

                ConfigManager.save("batches.json", self.batches)
                self.refresh_batch_list()
                self.on_batch_select()
                break

    def save_qc(self):
        if not self.current_batch_id:
            return

        for batch in self.batches["batches"]:
            if batch["id"] == self.current_batch_id:
                batch["qc"] = {
                    "burn_time": self.qc_burn.get().strip(),
                    "smoke": self.qc_smoke.get(),
                    "aroma": self.qc_aroma.get(),
                    "notes": self.qc_notes.get("1.0", "end-1c").strip()
                }
                ConfigManager.save("batches.json", self.batches)
                messagebox.showinfo("Готово", "QC запазен!")
                break

    def generate_label(self):
        if not self.current_batch_id:
            messagebox.showwarning("Внимание", "Избери партида!")
            return

        batch = next((b for b in self.batches["batches"] if b["id"] == self.current_batch_id), None)
        if not batch:
            return

        try:
            _ensure_pil()
            from PIL import Image, ImageDraw, ImageFont
            _ensure_qrcode()
            import qrcode

            img = Image.new("RGB", (384, 576), "white")
            draw = ImageDraw.Draw(img)

            try:
                font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
                font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
            except:
                font_title = font = font_small = ImageFont.load_default()

            draw.text((10, 10), "THASOS REPELLENT", font=font_title, fill="black")
            draw.text((10, 40), f"Batch: {batch['id']}", font=font, fill="black")
            draw.text((10, 65), f"Date: {batch['date'][:10]}", font=font, fill="black")
            draw.text((10, 90), f"Qty: {batch['quantity']} pcs × {batch['weight']}g", font=font, fill="black")
            draw.text((10, 115), f"Operator: {batch['operator']}", font=font, fill="black")

            if batch.get("experimental"):
                draw.text((10, 140), "⚠️ EXPERIMENTAL", font=font, fill="red")

            qr_data = json.dumps({"batch": batch['id'], "date": batch['date'], "formula": batch.get('formula_version')})
            qr = qrcode.QRCode(box_size=4, border=2)
            qr.add_data(qr_data)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white")
            img.paste(qr_img, (220, 420))

            filename = filedialog.asksaveasfilename(defaultextension=".png", initialfile=f"label_{batch['id']}")
            if filename:
                img.save(filename)
                messagebox.showinfo("Готово", f"Етикет запазен: {filename}")
        except Exception as e:
            messagebox.showerror("Грешка", f"Неуспешно създаване на етикет: {str(e)}")

# ═══════════════════════════════════════════════════════════
# REPELLENT MODULE
# ═══════════════════════════════════════════════════════════

class RepellentModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.config = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)

        # Left panel - Formula and ingredients
        left = tk.Frame(self, bg=Theme.PANEL)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.grid_rowconfigure(2, weight=1)
        left.grid_columnconfigure(0, weight=1)

        # Header
        header = tk.Frame(left, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        tk.Label(header, text="🦟 REPELLENT LAB", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg=Theme.ACCENT).pack(side="left")
        tk.Button(header, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_tree).pack(side="right", padx=5)

        # Version selector
        ver_frame = tk.Frame(left, bg=Theme.PANEL, padx=10)
        ver_frame.grid(row=1, column=0, sticky="ew")
        tk.Label(ver_frame, text="Версия:", bg=Theme.PANEL, fg=Theme.FG).pack(side="left")

        versions = list(self.config.get("formula_versions", {}).keys())
        if not versions:
            versions = ["Thasos v2.0"]
        self.version_var = tk.StringVar(value=versions[-1])

        ver_menu = tk.OptionMenu(ver_frame, self.version_var, *versions, command=self.refresh_tree)
        ver_menu.pack(side="left", padx=5, fill="x", expand=True)

        # Treeview for ingredients
        tree_frame = tk.Frame(left, bg=Theme.PANEL2)
        tree_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(tree_frame, columns=("g", "price", "cat", "note"), show="headings", height=20)
        self.tree.heading("#0", text="Съставка")
        self.tree.heading("g", text="г/20г")
        self.tree.heading("price", text="лв/кг")
        self.tree.heading("cat", text="Кат.")
        self.tree.heading("note", text="Бележка")

        self.tree.column("#0", width=200, minwidth=150)
        for col in ("g", "price", "cat"):
            self.tree.column(col, width=70, anchor="center", minwidth=50)
        self.tree.column("note", width=120, minwidth=80)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        # Calculator frame
        calc_frame = tk.Frame(left, bg=Theme.PANEL, padx=10, pady=10)
        calc_frame.grid(row=3, column=0, sticky="ew")

        tk.Label(calc_frame, text="Брой таблетки:", bg=Theme.PANEL, fg=Theme.FG).pack(side="left")
        self.qty_var = tk.IntVar(value=24)
        qty_spin = tk.Spinbox(calc_frame, from_=1, to=1000, textvariable=self.qty_var, width=8)
        qty_spin.pack(side="left", padx=5)
        tk.Button(calc_frame, text="Изчисли", bg=Theme.ACCENT, fg="black", command=self.calculate).pack(side="left", padx=5)

        self.result_label = tk.Label(calc_frame, text="Общо: -", font=("Segoe UI", 11, "bold"), bg=Theme.PANEL, fg=Theme.ACCENT)
        self.result_label.pack(side="right", padx=10)

        # Right panel - Details and safety
        right = tk.Frame(self, bg=Theme.PANEL2, padx=10, pady=10)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        right.grid_rowconfigure(1, weight=1)
        right.grid_rowconfigure(3, weight=1)
        right.grid_columnconfigure(0, weight=1)

        tk.Label(right, text="МАТЕРИАЛ", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL2, fg=Theme.INFO).grid(row=0, column=0, sticky="w")

        self.details_text = tk.Text(right, height=12, bg=Theme.PANEL, fg=Theme.FG, font=("Consolas", 10), wrap=tk.WORD)
        self.details_text.grid(row=1, column=0, sticky="nsew", pady=5)

        tk.Label(right, text="⚠️ БЕЗОПАСНОСТ", font=("Segoe UI", 11, "bold"), bg=Theme.PANEL2, fg=Theme.WARN).grid(row=2, column=0, sticky="w", pady=(10,0))
        safety = scrolledtext.ScrolledText(right, height=8, bg=Theme.PANEL, fg=Theme.WARN, wrap=tk.WORD)
        safety.grid(row=3, column=0, sticky="nsew", pady=5)
        safety.insert("1.0", self.config.get("safety_notes", ""))
        safety.config(state="disabled")

        self.refresh_tree()
        self.tree.bind("<<TreeviewSelect>>", self.show_details)

    def refresh_tree(self, event=None):
        self.tree.delete(*self.tree.get_children())
        self.config = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        version = self.version_var.get()
        ver_data = self.config.get("formula_versions", {}).get(version, {})
        ingredients = ver_data.get("ingredients") or self.config.get("ingredients", {})

        for name, data in ingredients.items():
            cat = data.get("cat", "other")
            cat_info = self.config.get("categories", {}).get(cat, {})
            icon = cat_info.get("icon", "•")

            self.tree.insert("", "end", text=f"{icon} {name}", values=(
                f"{data['g']:.2f}",
                f"{data.get('price_kg', 0):.2f}",
                cat.upper(),
                data.get("note", "")
            ), tags=(cat,))

        self.tree.tag_configure("charcoal", foreground="#ff6b35")
        self.tree.tag_configure("herbs", foreground="#00cc36")
        self.tree.tag_configure("resins", foreground="#9b59b6")
        self.tree.tag_configure("waxes", foreground="#f1c40f")

    def show_details(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return

        item = self.tree.item(sel[0])
        name = item["text"][2:]

        version = self.version_var.get()
        ver_data = self.config.get("formula_versions", {}).get(version, {})
        ingredients = ver_data.get("ingredients") or self.config.get("ingredients", {})
        data = ingredients.get(name, {})

        if not data:
            self.details_text.delete("1.0", "end")
            self.details_text.insert("1.0", "Няма данни за тази съставка")
            return

        flash = data.get('flash_point')
        flash_str = f"{flash}°C" if flash is not None else "N/A"
        density = data.get('density')
        density_str = f"{density}" if density is not None else "N/A"

        details = f"""Име: {name}
CAS: {data.get('cas', 'N/A')}
Категория: {data.get('cat', '-')}
Количество: {data['g']}г на 20г таблетка
Цена: {data.get('price_kg', 0)} лв/кг
Плътност: {density_str}
Flash Point: {flash_str}
Бележка: {data.get('note', '-')}"""

        self.details_text.delete("1.0", "end")
        self.details_text.insert("1.0", details)

    def calculate(self):
        try:
            qty = self.qty_var.get()
            if qty < 1:
                qty = 1
                self.qty_var.set(1)
        except (ValueError, TypeError):
            messagebox.showerror("Грешка", "Моля въведете валидно число за брой таблетки")
            self.qty_var.set(24)
            return

        version = self.version_var.get()
        ver_data = self.config.get("formula_versions", {}).get(version, {})
        ingredients = ver_data.get("ingredients") or self.config.get("ingredients", {})

        if not ingredients:
            self.result_label.config(text="Няма данни за формула")
            return

        total_weight = 0
        total_cost = 0

        for name, data in ingredients.items():
            try:
                w = data["g"] * qty * 1.5
                total_weight += w
                cost = (w / 1000) * data.get("price_kg", 0)
                total_cost += cost
            except (KeyError, TypeError):
                continue

        wax = 0.35 * qty * 1.5
        total_weight += wax
        total_cost += (wax / 1000) * 55

        self.result_label.config(text=f"{total_weight:.0f}г | {total_cost:.2f} лв")

# ═══════════════════════════════════════════════════════════
# PERFUME MODULE
# ═══════════════════════════════════════════════════════════

class PerfumeModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.dosage_rules = ConfigManager.load("dosage_rules.json", DEFAULT_DOSAGE_RULES)
        self.prod_defaults = ConfigManager.load("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)

        left = tk.Frame(self, bg=Theme.PANEL)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.grid_rowconfigure(2, weight=2)
        left.grid_rowconfigure(4, weight=1)
        left.grid_columnconfigure(0, weight=1)

        tk.Label(left, text="🌸 PERFUME LAB", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg="#9b59b6").grid(row=0, column=0, sticky="w", padx=10, pady=10)

        form_frame = tk.Frame(left, bg=Theme.PANEL, padx=10)
        form_frame.grid(row=1, column=0, sticky="ew")
        tk.Label(form_frame, text="Формула (Ingredient:Percent,...):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w")

        self.formula_entry = tk.Entry(form_frame, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 10))
        self.formula_entry.pack(fill="x", pady=5)
        self.formula_entry.insert(0, "Sandalwood:40,Vanilla:25,Jasmine:20,Vetiver:15")

        ctrl_frame = tk.Frame(left, bg=Theme.PANEL)
        ctrl_frame.grid(row=2, column=0, sticky="ew", padx=10)

        tk.Label(ctrl_frame, text="Обем (ml):", bg=Theme.PANEL, fg=Theme.FG).pack(side="left")
        self.volume_var = tk.DoubleVar(value=10.0)
        tk.Entry(ctrl_frame, textvariable=self.volume_var, width=8).pack(side="left", padx=5)

        tk.Button(ctrl_frame, text="Изчисли", bg=Theme.ACCENT, command=self.calculate_perfume).pack(side="left", padx=5)
        tk.Button(ctrl_frame, text="Изчисти", bg=Theme.PANEL2, fg=Theme.FG, command=self.clear_perfume).pack(side="left", padx=5)

        test_frame = tk.Frame(left, bg=Theme.PANEL)
        test_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=5)
        tk.Label(test_frame, text="Бърз тест:", bg=Theme.PANEL, fg=Theme.MUTED).pack(side="left")
        test_volumes = self.prod_defaults.get("test_volumes", [5, 10, 30])
        for size in test_volumes[:3]:
            tk.Button(test_frame, text=f"{size}ml", bg=Theme.PANEL2, fg=Theme.FG,
                     command=lambda s=size: self.set_test_volume(s)).pack(side="left", padx=2)

        result_frame = tk.Frame(left, bg=Theme.PANEL2)
        result_frame.grid(row=4, column=0, sticky="nsew", padx=10, pady=5)
        result_frame.grid_rowconfigure(0, weight=1)
        result_frame.grid_columnconfigure(0, weight=1)

        self.result_text = scrolledtext.ScrolledText(result_frame, bg=Theme.PANEL, fg=Theme.FG, font=("Consolas", 10), wrap=tk.WORD)
        self.result_text.grid(row=0, column=0, sticky="nsew")

        right = tk.Frame(self, bg=Theme.PANEL2)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        right.grid_rowconfigure(1, weight=1)
        right.grid_rowconfigure(3, weight=1)
        right.grid_columnconfigure(0, weight=1)

        tk.Label(right, text="🔬 DOSAGE ASSISTANT", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL2, fg=Theme.INFO).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        input_frame = tk.LabelFrame(right, text="Clone Research Input", bg=Theme.PANEL2, fg=Theme.FG, padx=5, pady=5)
        input_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        input_frame.grid_rowconfigure(0, weight=1)
        input_frame.grid_columnconfigure(0, weight=1)

        self.dosage_input = scrolledtext.ScrolledText(input_frame, height=8, bg=Theme.PANEL, fg=Theme.FG, wrap=tk.WORD)
        self.dosage_input.grid(row=0, column=0, sticky="nsew")
        self.dosage_input.insert("1.0", "Perfume: Tobacco Vanille clone\nSource: Vendor description mentions 'strong, intense, long-lasting'\nSuggested: 15-20% concentration")

        tk.Button(right, text="Анализирай", bg=Theme.ACCENT, command=self.analyze_dosage).grid(row=2, column=0, sticky="w", padx=10, pady=5)

        output_frame = tk.LabelFrame(right, text="Резултат", bg=Theme.PANEL2, fg=Theme.FG, padx=5, pady=5)
        output_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=5)
        output_frame.grid_rowconfigure(0, weight=1)
        output_frame.grid_columnconfigure(0, weight=1)

        self.dosage_output = scrolledtext.ScrolledText(output_frame, bg=Theme.PANEL, fg=Theme.FG, wrap=tk.WORD, font=("Segoe UI", 9))
        self.dosage_output.grid(row=0, column=0, sticky="nsew")

        accord_frame = tk.Frame(right, bg=Theme.PANEL2)
        accord_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=5)
        tk.Label(accord_frame, text="Налични акорди:", bg=Theme.PANEL2, fg=Theme.MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        self.accord_label = tk.Label(accord_frame, text="", bg=Theme.PANEL2, fg=Theme.INFO, font=("Segoe UI", 8), wraplength=350)
        self.accord_label.pack(anchor="w")
        self.refresh_accord_list()

    def refresh_accord_list(self):
        accords = get_perfume_accords()
        accord_list = ", ".join(list(accords.keys())[:6]) + "..."
        self.accord_label.config(text=accord_list)

    def parse_formula(self, text):
        ingredients = {}
        accord_usage = []
        accords = get_perfume_accords()

        parts = text.split(',')
        for part in parts:
            part = part.strip()
            if ':' not in part:
                continue

            name, pct_str = part.rsplit(':', 1)
            name = name.strip()
            try:
                pct = float(pct_str.strip())
            except ValueError:
                continue

            if name in accords:
                accord_usage.append(name)
                accord_ing = accords[name]
                for ing_name, ing_pct in accord_ing.items():
                    actual_pct = pct * (ing_pct / 100)
                    if ing_name in ingredients:
                        ingredients[ing_name] += actual_pct
                    else:
                        ingredients[ing_name] = actual_pct
            else:
                if name in ingredients:
                    ingredients[name] += pct
                else:
                    ingredients[name] = pct

        return ingredients, accord_usage

    def calculate_perfume(self):
        formula_text = self.formula_entry.get()
        target_volume = self.volume_var.get()

        if not formula_text or target_volume <= 0:
            messagebox.showwarning("Внимание", "Моля въведете валидна формула и обем")
            return

        try:
            ingredients, accord_usage = self.parse_formula(formula_text)
        except Exception as e:
            messagebox.showerror("Грешка", f"Грешка във формулата: {str(e)}")
            return

        if not ingredients:
            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", "⚠️ Не са намерени валидни съставки")
            return

        total_pct = sum(ingredients.values())

        lines = []
        lines.append("=" * 50)
        lines.append(f"ФОРМУЛА: {formula_text[:50]}")
        lines.append(f"ЦЕЛЕВИ ОБЕМ: {target_volume:.1f} ml")
        lines.append(f"ОБЩО СЪСТАВКИ: {len(ingredients)}")
        if accord_usage:
            lines.append(f"ИЗПОЛЗВАНИ АКОРДИ: {', '.join(accord_usage)}")
        lines.append("=" * 50)

        sorted_ing = sorted(ingredients.items(), key=lambda x: x[1], reverse=True)

        lines.append(f"{'Съставка':<25} {'%':<8} {'ml':<10} {'µL':<10}")
        lines.append("-" * 50)

        total_ml = 0
        for name, pct in sorted_ing:
            ml = (pct / 100) * target_volume
            total_ml += ml
            ul = ml * 1000
            lines.append(f"{name:<25} {pct:<8.1f} {ml:<10.3f} {ul:<10.1f}")

        lines.append("-" * 50)
        lines.append(f"{'ОБЩО:':<25} {total_pct:<8.1f} {total_ml:<10.3f}")

        if abs(total_pct - 100) > 0.1:
            lines.append("")
            lines.append(f"⚠️ ВНИМАНИЕ: Общият процент е {total_pct:.1f}% (очаква се 100%)")
            if total_pct < 100:
                lines.append("   Добавете още съставки или коригирайте процентите")
            else:
                lines.append("   Намалете процентите на някои съставки")

        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", "\n".join(lines))

    def clear_perfume(self):
        self.formula_entry.delete(0, "end")
        self.result_text.delete("1.0", "end")
        self.volume_var.set(10.0)

    def set_test_volume(self, ml):
        self.volume_var.set(ml)
        self.calculate_perfume()

    def analyze_dosage(self):
        import re
        text = self.dosage_input.get("1.0", "end-1c")
        lines = text.lower().split('\n')

        perfume_name = ""
        concentration_suggestions = []
        strength_indicators = []

        # Load rules from config
        rules = self.dosage_rules.get("rules", [])
        keywords = self.dosage_rules.get("keywords", {})
        strong_words = keywords.get("strong", [])
        weak_words = keywords.get("weak", [])

        for line in lines:
            line = line.strip()
            if 'perfume:' in line or 'парфюм:' in line:
                perfume_name = line.split(':', 1)[1].strip()
            nums = re.findall(r'(\d+(?:\.\d+)?)\s*%', line)
            for n in nums:
                try:
                    concentration_suggestions.append(float(n))
                except:
                    pass

            for word in strong_words:
                if word in line:
                    strength_indicators.append(('strong', word))
            for word in weak_words:
                if word in line:
                    strength_indicators.append(('weak', word))

        output = []
        output.append("=" * 40)
        output.append(f"АНАЛИЗ: {perfume_name if perfume_name else 'Unknown'}")
        output.append("=" * 40)

        if concentration_suggestions:
            avg_conc = sum(concentration_suggestions) / len(concentration_suggestions)
            min_conc = min(concentration_suggestions)
            max_conc = max(concentration_suggestions)
            output.append(f"Намерени концентрации: {min_conc}% - {max_conc}%")
            output.append(f"Средна: {avg_conc:.1f}%")

            if max_conc - min_conc > 10:
                output.append("")
                output.append("⚠️ Голямо разминаване в предложенията!")
                output.append("   Препоръчваме 'start low and test' подход")
        else:
            output.append("Не са намерени конкретни концентрации")

        output.append("")
        output.append("СИЛА ИМПЕРЕСИЯ:")
        if strength_indicators:
            for type_, word in strength_indicators[:5]:
                emoji = "🔴" if type_ == 'strong' else "🟢"
                output.append(f"  {emoji} {word}")
        else:
            output.append("  Няма ясни индикатори")

        output.append("")
        output.append("ПРЕПОРЪЧИТЕЛНИ НИВА:")

        # Determine which rule to use
        if strength_indicators:
            strong_count = sum(1 for t, w in strength_indicators if t == 'strong')
            weak_count = sum(1 for t, w in strength_indicators if t == 'weak')

            if strong_count > weak_count:
                rule = next((r for r in rules if r["label"] == "strong"), rules[2] if len(rules) > 2 else None)
                output.append("Тип: Силен/Интензивен аромат")
                output.append("Стратегия: Започнете с по-ниска концентрация")
            elif weak_count > strong_count:
                rule = next((r for r in rules if r["label"] == "weak"), rules[0] if len(rules) > 0 else None)
                output.append("Тип: Лек/Свеж аромат")
                output.append("Стратегия: Можете да започнете по-високо")
            else:
                rule = next((r for r in rules if r["label"] == "moderate"), rules[1] if len(rules) > 1 else None)
                output.append("Тип: Балансиран аромат")
        else:
            rule = next((r for r in rules if r["label"] == "moderate"), rules[1] if len(rules) > 1 else None)

        if rule:
            conservative = rule.get("conservative", 10.0)
            safe_start = rule.get("safe_start_max", 18.0)
            stronger = rule.get("stronger_min", 20.0)
            warnings = rule.get("warnings", "")

            if concentration_suggestions:
                if max(concentration_suggestions) > 30:
                    output.append("")
                    output.append("❌ ПРЕДУПРЕЖДЕНИЕ: Намерени са екстремни концентрации >30%")
                    output.append("   Това може да е рисково или грешка в източника")
                    stronger = min(stronger, 25.0)

            output.append("")
            output.append(f"🔬 Консервативен тест: {conservative:.1f}%")
            output.append(f"✅ Безопасен старт:   {safe_start:.1f}%")
            output.append(f"💪 Силна версия:      {stronger:.1f}%")

            if warnings:
                output.append("")
                output.append(f"⚠️ {warnings}")

            output.append("")
            output.append("МЕТОДОЛОГИЯ:")
            output.append(f"1. Започнете с {conservative:.1f}% тестова партида")
            output.append("2. Оценете след 48ч макерация")
            output.append(f"3. Увеличете към {safe_start:.1f}% ако е необходимо")
            output.append("4. Силната версия само при нужда")

        self.dosage_output.delete("1.0", "end")
        self.dosage_output.insert("1.0", "\n".join(output))

# ═══════════════════════════════════════════════════════════
# ARCHITECT MODULE
# ═══════════════════════════════════════════════════════════

class ArchitectModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        left = tk.Frame(self, bg=Theme.PANEL)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.grid_rowconfigure(1, weight=1)
        left.grid_rowconfigure(3, weight=1)
        left.grid_columnconfigure(0, weight=1)

        tk.Label(left, text="⚗️ ARCHITECT", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg=Theme.INFO).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        form_frame = tk.LabelFrame(left, text="Mixing Protocol Input", bg=Theme.PANEL, fg=Theme.FG, padx=5, pady=5)
        form_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        form_frame.grid_rowconfigure(0, weight=1)
        form_frame.grid_columnconfigure(0, weight=1)

        self.arch_input = scrolledtext.ScrolledText(form_frame, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 10))
        self.arch_input.grid(row=0, column=0, sticky="nsew")
        self.arch_input.insert("1.0", "WOODY_BASE:40,ALIEN_HEART:30,Bergamot:30")

        ctrl_frame = tk.Frame(left, bg=Theme.PANEL)
        ctrl_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)

        tk.Label(ctrl_frame, text="Целеви обем (ml):", bg=Theme.PANEL, fg=Theme.FG).pack(side="left")
        self.arch_volume = tk.DoubleVar(value=5.0)
        tk.Entry(ctrl_frame, textvariable=self.arch_volume, width=8).pack(side="left", padx=5)

        tk.Button(ctrl_frame, text="Генерираи протокол", bg=Theme.ACCENT, command=self.generate_protocol).pack(side="left", padx=5)
        tk.Button(ctrl_frame, text="Изчисти", bg=Theme.PANEL2, fg=Theme.FG, command=self.clear_architect).pack(side="left", padx=5)

        accord_frame = tk.LabelFrame(left, text="Available Accords", bg=Theme.PANEL, fg=Theme.MUTED, padx=5, pady=5)
        accord_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=5)

        self.accord_text = scrolledtext.ScrolledText(accord_frame, bg=Theme.PANEL, fg=Theme.INFO, font=("Consolas", 9), height=8)
        self.accord_text.pack(fill="both", expand=True)
        self.refresh_accords()

        right = tk.Frame(self, bg=Theme.PANEL2)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        right.grid_rowconfigure(1, weight=1)
        right.grid_rowconfigure(3, weight=1)
        right.grid_columnconfigure(0, weight=1)

        tk.Label(right, text="MIXING STEPS", font=("Segoe UI", 14, "bold"), bg=Theme.PANEL2, fg=Theme.ACCENT).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        steps_frame = tk.LabelFrame(right, text="Step-by-Step Protocol", bg=Theme.PANEL2, fg=Theme.FG, padx=5, pady=5)
        steps_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        steps_frame.grid_rowconfigure(0, weight=1)
        steps_frame.grid_columnconfigure(0, weight=1)

        self.steps_text = scrolledtext.ScrolledText(steps_frame, bg=Theme.PANEL, fg=Theme.FG, font=("Consolas", 10), wrap=tk.WORD)
        self.steps_text.grid(row=0, column=0, sticky="nsew")

        summary_frame = tk.LabelFrame(right, text="Lab Summary", bg=Theme.PANEL2, fg=Theme.FG, padx=5, pady=5)
        summary_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)

        self.summary_text = scrolledtext.ScrolledText(summary_frame, height=6, bg=Theme.PANEL, fg=Theme.FG, font=("Consolas", 9))
        self.summary_text.pack(fill="both", expand=True)

    def refresh_accords(self):
        self.accord_text.config(state="normal")
        self.accord_text.delete("1.0", "end")
        accords_config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        accords = accords_config.get("accords", {})
        accord_lines = []
        for name, data in accords.items():
            formula = data.get("formula", "")
            accord_lines.append(f"{name}: {formula}")
        self.accord_text.insert("1.0", "\n".join(accord_lines))
        self.accord_text.config(state="disabled")

    def parse_formula(self, text):
        ingredients = {}
        accord_usage = []
        accords = get_perfume_accords()

        parts = text.split(',')
        for part in parts:
            part = part.strip()
            if ':' not in part:
                continue

            name, pct_str = part.rsplit(':', 1)
            name = name.strip()
            try:
                pct = float(pct_str.strip())
            except ValueError:
                continue

            if name in accords:
                accord_usage.append(name)
                accord_ing = accords[name]
                for ing_name, ing_pct in accord_ing.items():
                    actual_pct = pct * (ing_pct / 100)
                    if ing_name in ingredients:
                        ingredients[ing_name] += actual_pct
                    else:
                        ingredients[ing_name] = actual_pct
            else:
                if name in ingredients:
                    ingredients[name] += pct
                else:
                    ingredients[name] = pct

        return ingredients, accord_usage

    def generate_protocol(self):
        formula_text = self.arch_input.get("1.0", "end-1c")
        target_volume = self.arch_volume.get()

        if not formula_text or target_volume <= 0:
            messagebox.showwarning("Внимание", "Моля въведете валидна формула и обем")
            return

        try:
            ingredients, accord_usage = self.parse_formula(formula_text)
        except Exception as e:
            messagebox.showerror("Грешка", f"Грешка във формулата: {str(e)}")
            return

        if not ingredients:
            self.steps_text.delete("1.0", "end")
            self.steps_text.insert("1.0", "⚠️ Не са намерени валидни съставки")
            return

        total_pct = sum(ingredients.values())

        sorted_ing = sorted(ingredients.items(), key=lambda x: x[1], reverse=True)

        steps_lines = []
        steps_lines.append("=" * 50)
        steps_lines.append(f"MIXING PROTOCOL: {formula_text[:40]}")
        steps_lines.append(f"TARGET VOLUME: {target_volume:.1f} ml")
        steps_lines.append(f"EXPANDED INGREDIENTS: {len(ingredients)}")
        steps_lines.append("=" * 50)
        steps_lines.append("")

        for i, (name, pct) in enumerate(sorted_ing, 1):
            ml = (pct / 100) * target_volume
            ul = ml * 1000
            steps_lines.append(f"Step {i}:")
            steps_lines.append(f"  Add {name}")
            steps_lines.append(f"  Volume: {ml:.2f} ml ({ul:.0f} µL)")
            steps_lines.append(f"  Percentage: {pct:.1f}%")
            steps_lines.append("")

        summary_lines = []
        summary_lines.append("MIXING SUMMARY")
        summary_lines.append("-" * 30)
        summary_lines.append(f"Total ingredients: {len(ingredients)}")
        if accord_usage:
            summary_lines.append(f"Accords used: {', '.join(accord_usage)}")
            summary_lines.append("Expanded to individual materials")
        summary_lines.append(f"Target volume: {target_volume:.1f} ml")
        summary_lines.append(f"Formula total: {total_pct:.1f}%")

        if abs(total_pct - 100) > 0.1:
            summary_lines.append(f"⚠️ Warning: Total is {total_pct:.1f}%")

        summary_lines.append("")
        summary_lines.append("EQUIPMENT CHECK:")
        summary_lines.append("□ Clean beaker/vial")
        summary_lines.append("□ Precision pipette")
        summary_lines.append("□ Label prepared")
        summary_lines.append("□ Mixing rod/stirrer")

        self.steps_text.delete("1.0", "end")
        self.steps_text.insert("1.0", "\n".join(steps_lines))

        self.summary_text.delete("1.0", "end")
        self.summary_text.insert("1.0", "\n".join(summary_lines))

    def clear_architect(self):
        self.arch_input.delete("1.0", "end")
        self.steps_text.delete("1.0", "end")
        self.summary_text.delete("1.0", "end")
        self.arch_volume.set(5.0)

# ═══════════════════════════════════════════════════════════
# ADMIN / CONTROL PANEL MODULE
# ═══════════════════════════════════════════════════════════

class AdminModule(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=Theme.BG)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = tk.Frame(self, bg=Theme.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Label(header, text="⚙️ ADMIN / CONTROL PANEL", font=("Segoe UI", 16, "bold"), bg=Theme.PANEL, fg=Theme.ACCENT).pack(side="left", padx=10, pady=10)
        tk.Button(header, text="🔄 Reload All", bg=Theme.INFO, command=self.reload_all).pack(side="right", padx=5)
        tk.Button(header, text="💾 Backup Now", bg=Theme.ACCENT, command=self.trigger_backup).pack(side="right", padx=5)

        # Sub-notebook for admin sections
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # Create all admin sections
        self.create_materials_tab()
        self.create_categories_tab()
        self.create_repellent_formulas_tab()
        self.create_perfume_accords_tab()
        self.create_dosage_rules_tab()
        self.create_production_defaults_tab()
        self.create_qc_rules_tab()
        self.create_suppliers_tab()
        self.create_system_settings_tab()
        self.create_import_export_tab()

    def reload_all(self):
        """Reload all configurations from disk."""
        try:
            self.refresh_materials()
            self.refresh_categories()
            self.refresh_repellent_formulas()
            self.refresh_perfume_accords()
            self.refresh_dosage_rules()
            self.refresh_production_defaults()
            self.refresh_qc_rules()
            self.refresh_suppliers()
            self.refresh_system_settings()
            messagebox.showinfo("Готово", "Всички конфигурации са презаредени!")
        except Exception as e:
            messagebox.showerror("Грешка", f"Грешка при презареждане: {str(e)}")

    def trigger_backup(self):
        """Trigger immediate backup."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.expanduser(f"~/labos_backup_{timestamp}.zip")
            config_dir = ConfigManager.CONFIG_DIR

            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(config_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, config_dir)
                        zipf.write(file_path, arcname)

            messagebox.showinfo("Backup", f"Конфигурацията е запазена в:\n{backup_path}")
        except Exception as e:
            messagebox.showerror("Грешка", f"Backup неуспешен: {str(e)}")

    # ═══════════════════════════════════════════════════════════
    # MATERIALS TAB
    # ═══════════════════════════════════════════════════════════
    def create_materials_tab(self):
        self.materials_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.materials_frame, text=" Materials ")

        self.materials_frame.grid_rowconfigure(1, weight=1)
        self.materials_frame.grid_columnconfigure(0, weight=1)

        # Toolbar
        toolbar = tk.Frame(self.materials_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="➕ Add", bg=Theme.ACCENT, command=self.add_material).pack(side="left", padx=2)
        tk.Button(toolbar, text="✏️ Edit", bg=Theme.INFO, command=self.edit_material).pack(side="left", padx=2)
        tk.Button(toolbar, text="🗑️ Delete", bg=Theme.ACCENT2, fg="white", command=self.delete_material).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_materials).pack(side="left", padx=2)

        # Treeview
        tree_frame = tk.Frame(self.materials_frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        columns = ("stock", "min_stock", "price", "supplier", "cas", "density", "flash", "category")
        self.materials_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        self.materials_tree.heading("#0", text="Material Name")
        self.materials_tree.heading("stock", text="Stock (g)")
        self.materials_tree.heading("min_stock", text="Min Stock")
        self.materials_tree.heading("price", text="Price/kg")
        self.materials_tree.heading("supplier", text="Supplier")
        self.materials_tree.heading("cas", text="CAS")
        self.materials_tree.heading("density", text="Density")
        self.materials_tree.heading("flash", text="Flash °C")
        self.materials_tree.heading("category", text="Category")

        self.materials_tree.column("#0", width=200)
        for col in columns:
            self.materials_tree.column(col, width=80, anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.materials_tree.yview)
        self.materials_tree.configure(yscrollcommand=vsb.set)
        self.materials_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self.refresh_materials()

    def refresh_materials(self):
        self.materials_tree.delete(*self.materials_tree.get_children())
        inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        for name, data in inv.get("items", {}).items():
            self.materials_tree.insert("", "end", text=name, values=(
                data.get("stock_g", 0),
                data.get("min_stock", 0),
                data.get("price_kg", 0),
                data.get("supplier", "-"),
                data.get("cas", "-"),
                data.get("density", "-"),
                data.get("flash_point", "-"),
                data.get("category", "-")
            ))

    def add_material(self):
        self.edit_material_dialog()

    def edit_material(self):
        sel = self.materials_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Изберете материал за редактиране")
            return
        item = self.materials_tree.item(sel[0])
        name = item["text"]
        self.edit_material_dialog(name)

    def delete_material(self):
        sel = self.materials_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Изберете материал за изтриване")
            return
        item = self.materials_tree.item(sel[0])
        name = item["text"]

        if messagebox.askyesno("Потвърждение", f"Сигурни ли сте, че искате да изтриете '{name}'?"):
            inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
            if name in inv.get("items", {}):
                del inv["items"][name]
                ConfigManager.save("inventory.json", inv)
                self.refresh_materials()

    def edit_material_dialog(self, name=None):
        win = tk.Toplevel(self)
        win.title("Edit Material" if name else "Add Material")
        win.geometry("450x550")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        inv = ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        data = inv.get("items", {}).get(name, {}) if name else {}

        fields = [
            ("Name:", "name", name or ""),
            ("Stock (g):", "stock_g", data.get("stock_g", 0)),
            ("Min Stock (g):", "min_stock", data.get("min_stock", 100)),
            ("Price/kg:", "price_kg", data.get("price_kg", 0)),
            ("CAS:", "cas", data.get("cas", "")),
            ("Density:", "density", data.get("density", "")),
            ("Flash Point:", "flash_point", data.get("flash_point", "")),
            ("Supplier:", "supplier", data.get("supplier", "")),
            ("Notes:", "notes", data.get("notes", ""))
        ]

        entries = {}
        for label, key, default in fields:
            tk.Label(win, text=label, bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
            var = tk.StringVar(value=str(default) if default is not None else "")
            tk.Entry(win, textvariable=var, width=40).pack(anchor="w", padx=20)
            entries[key] = var

        # Category dropdown
        tk.Label(win, text="Category:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        cats = list(rep.get("categories", {}).keys())
        cat_var = tk.StringVar(value=data.get("category", cats[0] if cats else "herbs"))
        tk.OptionMenu(win, cat_var, *cats).pack(anchor="w", padx=20)

        def save():
            new_name = entries["name"].get().strip()
            if not new_name:
                messagebox.showerror("Грешка", "Името е задължително")
                return

            try:
                item_data = {
                    "stock_g": float(entries["stock_g"].get() or 0),
                    "min_stock": float(entries["min_stock"].get() or 0),
                    "price_kg": float(entries["price_kg"].get() or 0),
                    "cas": entries["cas"].get().strip(),
                    "density": float(entries["density"].get()) if entries["density"].get() else None,
                    "flash_point": float(entries["flash_point"].get()) if entries["flash_point"].get() else None,
                    "supplier": entries["supplier"].get().strip() or "Unknown",
                    "notes": entries["notes"].get().strip(),
                    "category": cat_var.get(),
                    "reserved_g": data.get("reserved_g", 0)
                }

                if name and name != new_name:
                    # Rename - delete old, add new
                    if name in inv.get("items", {}):
                        del inv["items"][name]

                inv["items"][new_name] = item_data
                ConfigManager.save("inventory.json", inv)
                self.refresh_materials()
                win.destroy()
            except ValueError as e:
                messagebox.showerror("Грешка", f"Невалидни данни: {e}")

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=20)

    # ═══════════════════════════════════════════════════════════
    # CATEGORIES TAB
    # ═══════════════════════════════════════════════════════════
    def create_categories_tab(self):
        self.categories_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.categories_frame, text=" Categories ")

        self.categories_frame.grid_rowconfigure(1, weight=1)
        self.categories_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.categories_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="➕ Add", bg=Theme.ACCENT, command=self.add_category).pack(side="left", padx=2)
        tk.Button(toolbar, text="✏️ Edit", bg=Theme.INFO, command=self.edit_category).pack(side="left", padx=2)
        tk.Button(toolbar, text="🗑️ Delete", bg=Theme.ACCENT2, fg="white", command=self.delete_category).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_categories).pack(side="left", padx=2)

        tree_frame = tk.Frame(self.categories_frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        columns = ("display_name", "icon", "hazard")
        self.categories_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        self.categories_tree.heading("#0", text="Key")
        self.categories_tree.heading("display_name", text="Display Name")
        self.categories_tree.heading("icon", text="Icon")
        self.categories_tree.heading("hazard", text="Hazard")

        self.categories_tree.column("#0", width=120)
        for col in columns:
            self.categories_tree.column(col, width=100)

        self.categories_tree.pack(fill="both", expand=True)
        self.refresh_categories()

    def refresh_categories(self):
        self.categories_tree.delete(*self.categories_tree.get_children())
        rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        for key, data in rep.get("categories", {}).items():
            self.categories_tree.insert("", "end", text=key, values=(
                data.get("name", ""),
                data.get("icon", ""),
                data.get("hazard", "")
            ))

    def add_category(self):
        self.edit_category_dialog()

    def edit_category(self):
        sel = self.categories_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Изберете категория")
            return
        key = self.categories_tree.item(sel[0])["text"]
        self.edit_category_dialog(key)

    def delete_category(self):
        sel = self.categories_tree.selection()
        if not sel:
            return
        key = self.categories_tree.item(sel[0])["text"]
        if messagebox.askyesno("Потвърждение", f"Изтриване на категория '{key}'?"):
            rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
            if "categories" in rep and key in rep["categories"]:
                del rep["categories"][key]
                ConfigManager.save("repellent.json", rep)
                self.refresh_categories()

    def edit_category_dialog(self, key=None):
        win = tk.Toplevel(self)
        win.title("Edit Category" if key else "Add Category")
        win.geometry("350x250")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        data = rep.get("categories", {}).get(key, {}) if key else {}

        tk.Label(win, text="Key:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        key_var = tk.StringVar(value=key or "")
        tk.Entry(win, textvariable=key_var, width=30).pack(anchor="w", padx=20)

        tk.Label(win, text="Display Name:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        name_var = tk.StringVar(value=data.get("name", ""))
        tk.Entry(win, textvariable=name_var, width=30).pack(anchor="w", padx=20)

        tk.Label(win, text="Icon:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        icon_var = tk.StringVar(value=data.get("icon", "•"))
        tk.Entry(win, textvariable=icon_var, width=10).pack(anchor="w", padx=20)

        tk.Label(win, text="Hazard:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        hazard_var = tk.StringVar(value=data.get("hazard", "none"))
        tk.OptionMenu(win, hazard_var, "none", "dust", "heat", "flammable").pack(anchor="w", padx=20)

        def save():
            k = key_var.get().strip()
            if not k:
                messagebox.showerror("Грешка", "Key е задължително")
                return

            if "categories" not in rep:
                rep["categories"] = {}

            # If renaming, delete old key
            if key and key != k and key in rep["categories"]:
                del rep["categories"][key]

            rep["categories"][k] = {
                "name": name_var.get().strip(),
                "icon": icon_var.get().strip(),
                "hazard": hazard_var.get()
            }
            ConfigManager.save("repellent.json", rep)
            self.refresh_categories()
            win.destroy()

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=20)

    # ═══════════════════════════════════════════════════════════
    # REPELLENT FORMULAS TAB
    # ═══════════════════════════════════════════════════════════
    def create_repellent_formulas_tab(self):
        self.rep_formulas_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.rep_formulas_frame, text=" Repellent Formulas ")

        self.rep_formulas_frame.grid_rowconfigure(1, weight=1)
        self.rep_formulas_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.rep_formulas_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="➕ Add Version", bg=Theme.ACCENT, command=self.add_formula_version).pack(side="left", padx=2)
        tk.Button(toolbar, text="✏️ Edit", bg=Theme.INFO, command=self.edit_formula_version).pack(side="left", padx=2)
        tk.Button(toolbar, text="🗑️ Delete", bg=Theme.ACCENT2, fg="white", command=self.delete_formula_version).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_repellent_formulas).pack(side="left", padx=2)

        # Split view
        paned = tk.PanedWindow(self.rep_formulas_frame, orient="horizontal")
        paned.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # Left - versions list
        left_frame = tk.Frame(paned, bg=Theme.PANEL2)
        paned.add(left_frame, width=250)

        self.formula_versions_tree = ttk.Treeview(left_frame, columns=("date", "parent"), show="headings", height=15)
        self.formula_versions_tree.heading("#0", text="Version")
        self.formula_versions_tree.heading("date", text="Date")
        self.formula_versions_tree.heading("parent", text="Parent")
        self.formula_versions_tree.column("#0", width=120)
        self.formula_versions_tree.column("date", width=80)
        self.formula_versions_tree.column("parent", width=80)
        self.formula_versions_tree.pack(fill="both", expand=True)
        self.formula_versions_tree.bind("<<TreeviewSelect>>", self.on_formula_select)

        # Right - ingredients
        right_frame = tk.Frame(paned, bg=Theme.PANEL)
        paned.add(right_frame, width=400)

        tk.Label(right_frame, text="Ingredients", font=("Segoe UI", 12, "bold"), bg=Theme.PANEL, fg=Theme.INFO).pack(anchor="w", padx=5, pady=5)

        columns = ("grams", "price", "category")
        self.formula_ing_tree = ttk.Treeview(right_frame, columns=columns, show="headings", height=12)
        self.formula_ing_tree.heading("#0", text="Ingredient")
        self.formula_ing_tree.heading("grams", text="Grams")
        self.formula_ing_tree.heading("price", text="Price/kg")
        self.formula_ing_tree.heading("category", text="Category")
        self.formula_ing_tree.pack(fill="both", expand=True, padx=5, pady=5)

        self.refresh_repellent_formulas()

    def refresh_repellent_formulas(self):
        self.formula_versions_tree.delete(*self.formula_versions_tree.get_children())
        rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        for ver, data in rep.get("formula_versions", {}).items():
            self.formula_versions_tree.insert("", "end", text=ver, values=(
                data.get("date", ""),
                data.get("parent", "-")
            ))

    def on_formula_select(self, event=None):
        sel = self.formula_versions_tree.selection()
        if not sel:
            return
        version = self.formula_versions_tree.item(sel[0])["text"]
        rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        ver_data = rep.get("formula_versions", {}).get(version, {})
        ingredients = ver_data.get("ingredients", {})

        self.formula_ing_tree.delete(*self.formula_ing_tree.get_children())
        for name, data in ingredients.items():
            self.formula_ing_tree.insert("", "end", text=name, values=(
                data.get("g", 0),
                data.get("price_kg", 0),
                data.get("cat", "-")
            ))

    def add_formula_version(self):
        self.edit_formula_dialog()

    def edit_formula_version(self):
        sel = self.formula_versions_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Изберете версия")
            return
        version = self.formula_versions_tree.item(sel[0])["text"]
        self.edit_formula_dialog(version)

    def delete_formula_version(self):
        sel = self.formula_versions_tree.selection()
        if not sel:
            return
        version = self.formula_versions_tree.item(sel[0])["text"]
        if messagebox.askyesno("Потвърждение", f"Изтриване на версия '{version}'?"):
            rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
            if "formula_versions" in rep and version in rep["formula_versions"]:
                del rep["formula_versions"][version]
                ConfigManager.save("repellent.json", rep)
                self.refresh_repellent_formulas()

    def edit_formula_dialog(self, version=None):
        win = tk.Toplevel(self)
        win.title("Edit Formula" if version else "Add Formula")
        win.geometry("500x600")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        rep = ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        ver_data = rep.get("formula_versions", {}).get(version, {}) if version else {}

        tk.Label(win, text="Version Name:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        ver_var = tk.StringVar(value=version or "")
        tk.Entry(win, textvariable=ver_var, width=40).pack(anchor="w", padx=20)

        tk.Label(win, text="Date:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        date_var = tk.StringVar(value=ver_data.get("date", datetime.now().strftime("%Y-%m-%d")))
        tk.Entry(win, textvariable=date_var, width=20).pack(anchor="w", padx=20)

        tk.Label(win, text="Changes/Notes:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        changes_text = tk.Text(win, height=3, width=50)
        changes_text.pack(anchor="w", padx=20)
        changes_text.insert("1.0", ver_data.get("changes", ""))

        tk.Label(win, text="Parent Version (optional):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        parent_var = tk.StringVar(value=ver_data.get("parent", ""))
        parents = [""] + list(rep.get("formula_versions", {}).keys())
        tk.OptionMenu(win, parent_var, *parents).pack(anchor="w", padx=20)

        tk.Label(win, text="Ingredients (JSON format):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        ing_text = scrolledtext.ScrolledText(win, height=15, width=55, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        ing_text.pack(anchor="w", padx=20, pady=5)

        # Show current ingredients as JSON
        ings = ver_data.get("ingredients", {})
        if ings:
            ing_text.insert("1.0", json.dumps(ings, indent=2, ensure_ascii=False))
        else:
            # Template
            template = {
                "Ingredient Name": {"g": 1.0, "price_kg": 10.0, "cat": "herbs", "note": "", "cas": "", "density": 0.5, "flash_point": None}
            }
            ing_text.insert("1.0", json.dumps(template, indent=2, ensure_ascii=False))

        def save():
            v = ver_var.get().strip()
            if not v:
                messagebox.showerror("Грешка", "Version name е задължително")
                return

            try:
                ingredients = json.loads(ing_text.get("1.0", "end-1c"))
            except json.JSONDecodeError as e:
                messagebox.showerror("Грешка", f"Невалиден JSON: {e}")
                return

            if "formula_versions" not in rep:
                rep["formula_versions"] = {}

            # If renaming, delete old
            if version and version != v and version in rep["formula_versions"]:
                del rep["formula_versions"][version]

            rep["formula_versions"][v] = {
                "date": date_var.get().strip(),
                "changes": changes_text.get("1.0", "end-1c").strip(),
                "ingredients": ingredients
            }
            if parent_var.get():
                rep["formula_versions"][v]["parent"] = parent_var.get()

            ConfigManager.save("repellent.json", rep)
            self.refresh_repellent_formulas()
            win.destroy()

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=10)

    # ═══════════════════════════════════════════════════════════
    # PERFUME ACCORDS TAB
    # ═══════════════════════════════════════════════════════════
    def create_perfume_accords_tab(self):
        self.accords_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.accords_frame, text=" Perfume Accords ")

        self.accords_frame.grid_rowconfigure(1, weight=1)
        self.accords_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.accords_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="➕ Add", bg=Theme.ACCENT, command=self.add_accord).pack(side="left", padx=2)
        tk.Button(toolbar, text="✏️ Edit", bg=Theme.INFO, command=self.edit_accord).pack(side="left", padx=2)
        tk.Button(toolbar, text="🗑️ Delete", bg=Theme.ACCENT2, fg="white", command=self.delete_accord).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_perfume_accords).pack(side="left", padx=2)

        tree_frame = tk.Frame(self.accords_frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        columns = ("formula", "category", "notes")
        self.accords_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        self.accords_tree.heading("#0", text="Accord Name")
        self.accords_tree.heading("formula", text="Formula")
        self.accords_tree.heading("category", text="Category")
        self.accords_tree.heading("notes", text="Notes")

        self.accords_tree.column("#0", width=150)
        self.accords_tree.column("formula", width=250)
        self.accords_tree.column("category", width=80)
        self.accords_tree.column("notes", width=150)

        self.accords_tree.pack(fill="both", expand=True)
        self.refresh_perfume_accords()

    def refresh_perfume_accords(self):
        self.accords_tree.delete(*self.accords_tree.get_children())
        config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        for name, data in config.get("accords", {}).items():
            self.accords_tree.insert("", "end", text=name, values=(
                data.get("formula", ""),
                data.get("category", ""),
                data.get("notes", "")
            ))

    def add_accord(self):
        self.edit_accord_dialog()

    def edit_accord(self):
        sel = self.accords_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Изберете акорд")
            return
        name = self.accords_tree.item(sel[0])["text"]
        self.edit_accord_dialog(name)

    def delete_accord(self):
        sel = self.accords_tree.selection()
        if not sel:
            return
        name = self.accords_tree.item(sel[0])["text"]
        if messagebox.askyesno("Потвърждение", f"Изтриване на акорд '{name}'?"):
            config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
            if "accords" in config and name in config["accords"]:
                del config["accords"][name]
                ConfigManager.save("perfume_accords.json", config)
                self.refresh_perfume_accords()

    def edit_accord_dialog(self, name=None):
        win = tk.Toplevel(self)
        win.title("Edit Accord" if name else "Add Accord")
        win.geometry("450x400")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        config = ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        data = config.get("accords", {}).get(name, {}) if name else {}

        tk.Label(win, text="Accord Name:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        name_var = tk.StringVar(value=name or "")
        tk.Entry(win, textvariable=name_var, width=40).pack(anchor="w", padx=20)

        tk.Label(win, text="Formula (Ingredient:Percent,...):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        formula_var = tk.StringVar(value=data.get("formula", ""))
        tk.Entry(win, textvariable=formula_var, width=50).pack(anchor="w", padx=20)
        tk.Label(win, text="Example: Sandalwood:50,Cedarwood:30,Vetiver:20", bg=Theme.PANEL, fg=Theme.MUTED, font=("Segoe UI", 8)).pack(anchor="w", padx=20)

        tk.Label(win, text="Category:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        cat_var = tk.StringVar(value=data.get("category", "base"))
        tk.OptionMenu(win, cat_var, "base", "heart", "top").pack(anchor="w", padx=20)

        tk.Label(win, text="Notes:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        notes_text = tk.Text(win, height=5, width=50)
        notes_text.pack(anchor="w", padx=20)
        notes_text.insert("1.0", data.get("notes", ""))

        def save():
            n = name_var.get().strip()
            if not n:
                messagebox.showerror("Грешка", "Името е задължително")
                return

            if "accords" not in config:
                config["accords"] = {}

            # If renaming, delete old
            if name and name != n and name in config["accords"]:
                del config["accords"][name]

            config["accords"][n] = {
                "name": n,
                "formula": formula_var.get().strip(),
                "category": cat_var.get(),
                "notes": notes_text.get("1.0", "end-1c").strip()
            }
            ConfigManager.save("perfume_accords.json", config)
            self.refresh_perfume_accords()
            win.destroy()

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=20)

    # ═══════════════════════════════════════════════════════════
    # DOSAGE RULES TAB
    # ═══════════════════════════════════════════════════════════
    def create_dosage_rules_tab(self):
        self.dosage_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.dosage_frame, text=" Dosage Rules ")

        self.dosage_frame.grid_rowconfigure(1, weight=1)
        self.dosage_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.dosage_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="➕ Add Rule", bg=Theme.ACCENT, command=self.add_dosage_rule).pack(side="left", padx=2)
        tk.Button(toolbar, text="✏️ Edit", bg=Theme.INFO, command=self.edit_dosage_rule).pack(side="left", padx=2)
        tk.Button(toolbar, text="🗑️ Delete", bg=Theme.ACCENT2, fg="white", command=self.delete_dosage_rule).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_dosage_rules).pack(side="left", padx=2)

        tree_frame = tk.Frame(self.dosage_frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        columns = ("display_name", "safe_start", "stronger", "test_range", "warnings")
        self.dosage_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        self.dosage_tree.heading("#0", text="Label")
        self.dosage_tree.heading("display_name", text="Display Name")
        self.dosage_tree.heading("safe_start", text="Safe Start %")
        self.dosage_tree.heading("stronger", text="Stronger %")
        self.dosage_tree.heading("test_range", text="Test Range")
        self.dosage_tree.heading("warnings", text="Warnings")

        self.dosage_tree.column("#0", width=100)
        self.dosage_tree.column("display_name", width=120)
        self.dosage_tree.column("safe_start", width=80)
        self.dosage_tree.column("stronger", width=80)
        self.dosage_tree.column("test_range", width=80)
        self.dosage_tree.column("warnings", width=150)

        self.dosage_tree.pack(fill="both", expand=True)
        self.refresh_dosage_rules()

    def refresh_dosage_rules(self):
        self.dosage_tree.delete(*self.dosage_tree.get_children())
        config = ConfigManager.load("dosage_rules.json", DEFAULT_DOSAGE_RULES)
        for rule in config.get("rules", []):
            self.dosage_tree.insert("", "end", text=rule.get("label", ""), values=(
                rule.get("display_name", ""),
                f"{rule.get('safe_start_min', 0)}-{rule.get('safe_start_max', 0)}",
                f"{rule.get('stronger_min', 0)}-{rule.get('stronger_max', 0)}",
                rule.get("test_range", ""),
                rule.get("warnings", "")[:30]
            ))

    def add_dosage_rule(self):
        self.edit_dosage_dialog()

    def edit_dosage_rule(self):
        sel = self.dosage_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Изберете правило")
            return
        label = self.dosage_tree.item(sel[0])["text"]
        self.edit_dosage_dialog(label)

    def delete_dosage_rule(self):
        sel = self.dosage_tree.selection()
        if not sel:
            return
        label = self.dosage_tree.item(sel[0])["text"]
        if messagebox.askyesno("Потвърждение", f"Изтриване на правило '{label}'?"):
            config = ConfigManager.load("dosage_rules.json", DEFAULT_DOSAGE_RULES)
            config["rules"] = [r for r in config.get("rules", []) if r.get("label") != label]
            ConfigManager.save("dosage_rules.json", config)
            self.refresh_dosage_rules()

    def edit_dosage_dialog(self, label=None):
        win = tk.Toplevel(self)
        win.title("Edit Dosage Rule" if label else "Add Dosage Rule")
        win.geometry("450x600")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        config = ConfigManager.load("dosage_rules.json", DEFAULT_DOSAGE_RULES)
        rule = next((r for r in config.get("rules", []) if r.get("label") == label), {}) if label else {}

        fields = [
            ("Label (key):", "label", rule.get("label", "")),
            ("Display Name:", "display_name", rule.get("display_name", "")),
            ("Description:", "description", rule.get("description", "")),
            ("Safe Start Min %:", "safe_start_min", rule.get("safe_start_min", 10)),
            ("Safe Start Max %:", "safe_start_max", rule.get("safe_start_max", 15)),
            ("Stronger Min %:", "stronger_min", rule.get("stronger_min", 20)),
            ("Stronger Max %:", "stronger_max", rule.get("stronger_max", 25)),
            ("Conservative %:", "conservative", rule.get("conservative", 8)),
            ("Test Range:", "test_range", rule.get("test_range", "8-12%")),
            ("Warnings:", "warnings", rule.get("warnings", ""))
        ]

        entries = {}
        for lbl, key, default in fields:
            tk.Label(win, text=lbl, bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
            var = tk.StringVar(value=str(default))
            tk.Entry(win, textvariable=var, width=40).pack(anchor="w", padx=20)
            entries[key] = var

        def save():
            l = entries["label"].get().strip()
            if not l:
                messagebox.showerror("Грешка", "Label е задължително")
                return

            # Remove old if editing
            if label and label != l:
                config["rules"] = [r for r in config.get("rules", []) if r.get("label") != label]
            else:
                config["rules"] = [r for r in config.get("rules", []) if r.get("label") != l]

            new_rule = {
                "label": l,
                "display_name": entries["display_name"].get().strip(),
                "description": entries["description"].get().strip(),
                "safe_start_min": float(entries["safe_start_min"].get() or 0),
                "safe_start_max": float(entries["safe_start_max"].get() or 0),
                "stronger_min": float(entries["stronger_min"].get() or 0),
                "stronger_max": float(entries["stronger_max"].get() or 0),
                "conservative": float(entries["conservative"].get() or 0),
                "test_range": entries["test_range"].get().strip(),
                "warnings": entries["warnings"].get().strip()
            }
            config["rules"].append(new_rule)
            ConfigManager.save("dosage_rules.json", config)
            self.refresh_dosage_rules()
            win.destroy()

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=20)

    # ═══════════════════════════════════════════════════════════
    # PRODUCTION DEFAULTS TAB
    # ═══════════════════════════════════════════════════════════
    def create_production_defaults_tab(self):
        self.prod_defaults_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.prod_defaults_frame, text=" Production Defaults ")

        self.prod_defaults_frame.grid_rowconfigure(1, weight=1)
        self.prod_defaults_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.prod_defaults_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="💾 Save", bg=Theme.ACCENT, command=self.save_production_defaults).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Reload", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_production_defaults).pack(side="left", padx=2)
        tk.Button(toolbar, text="↩️ Reset to Defaults", bg=Theme.WARN, command=self.reset_production_defaults).pack(side="left", padx=2)

        # Form frame
        form_frame = tk.Frame(self.prod_defaults_frame, bg=Theme.PANEL2, padx=20, pady=20)
        form_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.prod_entries = {}
        fields = [
            ("Batch Prefix:", "batch_prefix", "TAB"),
            ("Experimental Prefix:", "experimental_prefix", "TEST"),
            ("Default Batch Size:", "default_batch_size", 24),
            ("Experimental Batch Size:", "experimental_batch_size", 6),
            ("Default Tablet Weight (g):", "default_tablet_weight", 30.0),
            ("Experimental Tablet Weight (g):", "experimental_tablet_weight", 25.0),
            ("Default Operator:", "default_operator", "Алекс"),
            ("Currency:", "currency", "BGN"),
            ("Currency Symbol:", "currency_symbol", "лв"),
            ("Euro Rate:", "euro_rate", 1.95583),
            ("Packaging Sizes (comma-separated):", "packaging_sizes", "6,12,24,48"),
            ("Default Test Volume (ml):", "default_test_volume", 5.0),
            ("Test Volumes (comma-separated):", "test_volumes", "1,2,5,10,30")
        ]

        for i, (label, key, default) in enumerate(fields):
            tk.Label(form_frame, text=label, bg=Theme.PANEL2, fg=Theme.FG).grid(row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar()
            entry = tk.Entry(form_frame, textvariable=var, width=30)
            entry.grid(row=i, column=1, sticky="w", padx=10, pady=5)
            self.prod_entries[key] = var

        self.refresh_production_defaults()

    def refresh_production_defaults(self):
        config = ConfigManager.load("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)
        for key, var in self.prod_entries.items():
            value = config.get(key, "")
            if isinstance(value, list):
                var.set(",".join(str(v) for v in value))
            else:
                var.set(str(value))

    def save_production_defaults(self):
        try:
            config = {
                "batch_prefix": self.prod_entries["batch_prefix"].get().strip(),
                "experimental_prefix": self.prod_entries["experimental_prefix"].get().strip(),
                "default_batch_size": int(self.prod_entries["default_batch_size"].get()),
                "experimental_batch_size": int(self.prod_entries["experimental_batch_size"].get()),
                "default_tablet_weight": float(self.prod_entries["default_tablet_weight"].get()),
                "experimental_tablet_weight": float(self.prod_entries["experimental_tablet_weight"].get()),
                "default_operator": self.prod_entries["default_operator"].get().strip(),
                "currency": self.prod_entries["currency"].get().strip(),
                "currency_symbol": self.prod_entries["currency_symbol"].get().strip(),
                "euro_rate": float(self.prod_entries["euro_rate"].get()),
                "packaging_sizes": [int(x.strip()) for x in self.prod_entries["packaging_sizes"].get().split(",") if x.strip()],
                "default_test_volume": float(self.prod_entries["default_test_volume"].get()),
                "test_volumes": [int(x.strip()) for x in self.prod_entries["test_volumes"].get().split(",") if x.strip()]
            }
            ConfigManager.save("production_defaults.json", config)
            messagebox.showinfo("Готово", "Production defaults saved!")
        except ValueError as e:
            messagebox.showerror("Грешка", f"Невалидни данни: {e}")

    def reset_production_defaults(self):
        if messagebox.askyesno("Потвърждение", "Сигурни ли сте, че искате да върнете стойностите по подразбиране?"):
            ConfigManager.save("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)
            self.refresh_production_defaults()

    # ═══════════════════════════════════════════════════════════
    # QC RULES TAB
    # ═══════════════════════════════════════════════════════════
    def create_qc_rules_tab(self):
        self.qc_rules_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.qc_rules_frame, text=" QC Rules ")

        self.qc_rules_frame.grid_rowconfigure(1, weight=1)
        self.qc_rules_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.qc_rules_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="💾 Save", bg=Theme.ACCENT, command=self.save_qc_rules).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Reload", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_qc_rules).pack(side="left", padx=2)
        tk.Button(toolbar, text="↩️ Reset", bg=Theme.WARN, command=self.reset_qc_rules).pack(side="left", padx=2)

        # Notebook for QC sub-sections
        qc_nb = ttk.Notebook(self.qc_rules_frame)
        qc_nb.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # Burn Time Frame
        burn_frame = tk.Frame(qc_nb, bg=Theme.PANEL2, padx=20, pady=20)
        qc_nb.add(burn_frame, text=" Burn Time ")

        self.qc_burn_entries = {}
        burn_fields = [
            ("Min Acceptable (min):", "min_acceptable", 20),
            ("Target (min):", "target", 35),
            ("Max Acceptable (min):", "max_acceptable", 60)
        ]
        for i, (label, key, default) in enumerate(burn_fields):
            tk.Label(burn_frame, text=label, bg=Theme.PANEL2, fg=Theme.FG).grid(row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar(value=str(default))
            tk.Entry(burn_frame, textvariable=var, width=15).grid(row=i, column=1, sticky="w", padx=10, pady=5)
            self.qc_burn_entries[key] = var

        # Smoke Levels Frame
        smoke_frame = tk.Frame(qc_nb, bg=Theme.PANEL2, padx=20, pady=20)
        qc_nb.add(smoke_frame, text=" Smoke Levels ")

        tk.Label(smoke_frame, text="Smoke levels are predefined (none, low, medium, high)", bg=Theme.PANEL2, fg=Theme.MUTED).pack(anchor="w", pady=5)

        # Aroma Scale Frame
        aroma_frame = tk.Frame(qc_nb, bg=Theme.PANEL2, padx=20, pady=20)
        qc_nb.add(aroma_frame, text=" Aroma Scale ")

        self.qc_aroma_entries = {}
        for i in range(1, 6):
            tk.Label(aroma_frame, text=f"Level {i}:", bg=Theme.PANEL2, fg=Theme.FG).grid(row=i-1, column=0, sticky="w", pady=3)
            var = tk.StringVar()
            tk.Entry(aroma_frame, textvariable=var, width=30).grid(row=i-1, column=1, sticky="w", padx=10, pady=3)
            self.qc_aroma_entries[str(i)] = var

        # Thresholds Frame
        thresh_frame = tk.Frame(qc_nb, bg=Theme.PANEL2, padx=20, pady=20)
        qc_nb.add(thresh_frame, text=" Thresholds ")

        self.qc_thresh_entries = {}
        thresh_fields = [
            ("Pass Threshold:", "pass_threshold", 3.0),
            ("Warn Threshold:", "warn_threshold", 2.5)
        ]
        for i, (label, key, default) in enumerate(thresh_fields):
            tk.Label(thresh_frame, text=label, bg=Theme.PANEL2, fg=Theme.FG).grid(row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar(value=str(default))
            tk.Entry(thresh_frame, textvariable=var, width=15).grid(row=i, column=1, sticky="w", padx=10, pady=5)
            self.qc_thresh_entries[key] = var

        self.refresh_qc_rules()

    def refresh_qc_rules(self):
        config = ConfigManager.load("qc_rules.json", DEFAULT_QC_RULES)
        # Burn time
        burn = config.get("burn_time", {})
        for key, var in self.qc_burn_entries.items():
            var.set(str(burn.get(key, "")))
        # Aroma scale
        aroma = config.get("aroma_scale", {})
        for key, var in self.qc_aroma_entries.items():
            data = aroma.get(key, {})
            var.set(data.get("label", ""))
        # Thresholds
        for key, var in self.qc_thresh_entries.items():
            var.set(str(config.get(key, "")))

    def save_qc_rules(self):
        try:
            config = {
                "burn_time": {
                    "min_acceptable": int(self.qc_burn_entries["min_acceptable"].get()),
                    "target": int(self.qc_burn_entries["target"].get()),
                    "max_acceptable": int(self.qc_burn_entries["max_acceptable"].get()),
                    "unit": "minutes"
                },
                "smoke_levels": {
                    "none": {"label": "None", "score": 5, "description": "No visible smoke"},
                    "low": {"label": "Low", "score": 4, "description": "Minimal smoke"},
                    "medium": {"label": "Medium", "score": 3, "description": "Acceptable smoke"},
                    "high": {"label": "High", "score": 2, "description": "Excessive smoke"},
                    "extreme": {"label": "Extreme", "score": 1, "description": "Unacceptable smoke"}
                },
                "aroma_scale": {},
                "pass_threshold": float(self.qc_thresh_entries["pass_threshold"].get()),
                "warn_threshold": float(self.qc_thresh_entries["warn_threshold"].get())
            }
            for i in range(1, 6):
                key = str(i)
                label = self.qc_aroma_entries[key].get().strip()
                if label:
                    config["aroma_scale"][key] = {"label": label, "description": ""}
            ConfigManager.save("qc_rules.json", config)
            messagebox.showinfo("Готово", "QC rules saved!")
        except ValueError as e:
            messagebox.showerror("Грешка", f"Невалидни данни: {e}")

    def reset_qc_rules(self):
        if messagebox.askyesno("Потвърждение", "Върнете QC правилата по подразбиране?"):
            ConfigManager.save("qc_rules.json", DEFAULT_QC_RULES)
            self.refresh_qc_rules()

    # ═══════════════════════════════════════════════════════════
    # SUPPLIERS TAB
    # ═══════════════════════════════════════════════════════════
    def create_suppliers_tab(self):
        self.suppliers_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.suppliers_frame, text=" Suppliers ")

        self.suppliers_frame.grid_rowconfigure(1, weight=1)
        self.suppliers_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.suppliers_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="➕ Add", bg=Theme.ACCENT, command=self.add_supplier).pack(side="left", padx=2)
        tk.Button(toolbar, text="✏️ Edit", bg=Theme.INFO, command=self.edit_supplier).pack(side="left", padx=2)
        tk.Button(toolbar, text="🗑️ Delete", bg=Theme.ACCENT2, fg="white", command=self.delete_supplier).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Refresh", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_suppliers).pack(side="left", padx=2)

        tree_frame = tk.Frame(self.suppliers_frame, bg=Theme.PANEL2)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        columns = ("contact", "phone", "rating", "notes")
        self.suppliers_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        self.suppliers_tree.heading("#0", text="Name")
        self.suppliers_tree.heading("contact", text="Contact")
        self.suppliers_tree.heading("phone", text="Phone")
        self.suppliers_tree.heading("rating", text="Rating")
        self.suppliers_tree.heading("notes", text="Notes")

        self.suppliers_tree.column("#0", width=120)
        self.suppliers_tree.column("contact", width=150)
        self.suppliers_tree.column("phone", width=120)
        self.suppliers_tree.column("rating", width=60)
        self.suppliers_tree.column("notes", width=200)

        self.suppliers_tree.pack(fill="both", expand=True)
        self.refresh_suppliers()

    def refresh_suppliers(self):
        self.suppliers_tree.delete(*self.suppliers_tree.get_children())
        config = ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
        for sup in config.get("suppliers", []):
            self.suppliers_tree.insert("", "end", text=sup.get("name", ""), values=(
                sup.get("contact", ""),
                sup.get("phone", ""),
                sup.get("rating", ""),
                sup.get("notes", "")
            ))

    def add_supplier(self):
        self.edit_supplier_dialog()

    def edit_supplier(self):
        sel = self.suppliers_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Изберете доставчик")
            return
        name = self.suppliers_tree.item(sel[0])["text"]
        self.edit_supplier_dialog(name)

    def delete_supplier(self):
        sel = self.suppliers_tree.selection()
        if not sel:
            return
        name = self.suppliers_tree.item(sel[0])["text"]
        if messagebox.askyesno("Потвърждение", f"Изтриване на доставчик '{name}'?"):
            config = ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
            config["suppliers"] = [s for s in config.get("suppliers", []) if s.get("name") != name]
            ConfigManager.save("suppliers.json", config)
            self.refresh_suppliers()

    def edit_supplier_dialog(self, name=None):
        win = tk.Toplevel(self)
        win.title("Edit Supplier" if name else "Add Supplier")
        win.geometry("350x300")
        win.configure(bg=Theme.PANEL)
        win.transient(self)
        win.grab_set()

        config = ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
        sup = next((s for s in config.get("suppliers", []) if s.get("name") == name), {}) if name else {}

        tk.Label(win, text="Name:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        name_var = tk.StringVar(value=name or "")
        tk.Entry(win, textvariable=name_var, width=35).pack(anchor="w", padx=20)

        tk.Label(win, text="Contact (email):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        contact_var = tk.StringVar(value=sup.get("contact", ""))
        tk.Entry(win, textvariable=contact_var, width=35).pack(anchor="w", padx=20)

        tk.Label(win, text="Phone:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        phone_var = tk.StringVar(value=sup.get("phone", ""))
        tk.Entry(win, textvariable=phone_var, width=35).pack(anchor="w", padx=20)

        tk.Label(win, text="Rating (1-5):", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        rating_var = tk.IntVar(value=sup.get("rating", 5))
        tk.Spinbox(win, from_=1, to=5, textvariable=rating_var, width=5).pack(anchor="w", padx=20)

        tk.Label(win, text="Notes:", bg=Theme.PANEL, fg=Theme.FG).pack(anchor="w", padx=20, pady=(10,0))
        notes_text = tk.Text(win, height=3, width=35)
        notes_text.pack(anchor="w", padx=20)
        notes_text.insert("1.0", sup.get("notes", ""))

        def save():
            n = name_var.get().strip()
            if not n:
                messagebox.showerror("Грешка", "Името е задължително")
                return

            # Remove old if editing
            if name and name != n:
                config["suppliers"] = [s for s in config.get("suppliers", []) if s.get("name") != name]
            else:
                config["suppliers"] = [s for s in config.get("suppliers", []) if s.get("name") != n]

            new_sup = {
                "name": n,
                "contact": contact_var.get().strip(),
                "phone": phone_var.get().strip(),
                "rating": rating_var.get(),
                "notes": notes_text.get("1.0", "end-1c").strip()
            }
            config["suppliers"].append(new_sup)
            ConfigManager.save("suppliers.json", config)
            self.refresh_suppliers()
            win.destroy()

        tk.Button(win, text="Save", bg=Theme.ACCENT, command=save).pack(pady=20)

    # ═══════════════════════════════════════════════════════════
    # SYSTEM SETTINGS TAB
    # ═══════════════════════════════════════════════════════════
    def create_system_settings_tab(self):
        self.sys_settings_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.sys_settings_frame, text=" System Settings ")

        self.sys_settings_frame.grid_rowconfigure(1, weight=1)
        self.sys_settings_frame.grid_columnconfigure(0, weight=1)

        toolbar = tk.Frame(self.sys_settings_frame, bg=Theme.PANEL)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(toolbar, text="💾 Save", bg=Theme.ACCENT, command=self.save_system_settings).pack(side="left", padx=2)
        tk.Button(toolbar, text="🔄 Reload", bg=Theme.PANEL2, fg=Theme.FG, command=self.refresh_system_settings).pack(side="left", padx=2)
        tk.Button(toolbar, text="↩️ Reset", bg=Theme.WARN, command=self.reset_system_settings).pack(side="left", padx=2)
        tk.Button(toolbar, text="📂 Open Config Dir", bg=Theme.INFO, command=self.open_config_dir).pack(side="left", padx=2)

        # Form frame
        form_frame = tk.Frame(self.sys_settings_frame, bg=Theme.PANEL2, padx=20, pady=20)
        form_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.sys_entries = {}
        fields = [
            ("Backup Folder:", "backup_folder", os.path.expanduser("~/labos_backups")),
            ("Auto Backup:", "auto_backup", "True"),
            ("Backup on Exit:", "backup_on_exit", "False"),
            ("UI Scale:", "ui_scale", "1.0"),
            ("Font Size:", "font_size", "10"),
            ("Export Format:", "export_format", "json"),
            ("Date Format:", "date_format", "%Y-%m-%d"),
            ("Datetime Format:", "datetime_format", "%Y-%m-%d %H:%M")
        ]

        for i, (label, key, default) in enumerate(fields):
            tk.Label(form_frame, text=label, bg=Theme.PANEL2, fg=Theme.FG).grid(row=i, column=0, sticky="w", pady=5)
            var = tk.StringVar()
            entry = tk.Entry(form_frame, textvariable=var, width=40)
            entry.grid(row=i, column=1, sticky="w", padx=10, pady=5)
            self.sys_entries[key] = var

        self.refresh_system_settings()

    def refresh_system_settings(self):
        config = ConfigManager.load("system_settings.json", DEFAULT_SYSTEM_SETTINGS)
        for key, var in self.sys_entries.items():
            value = config.get(key, "")
            if isinstance(value, bool):
                var.set(str(value))
            else:
                var.set(str(value))

    def save_system_settings(self):
        try:
            config = {
                "backup_folder": self.sys_entries["backup_folder"].get().strip(),
                "auto_backup": self.sys_entries["auto_backup"].get().lower() == "true",
                "backup_on_exit": self.sys_entries["backup_on_exit"].get().lower() == "true",
                "ui_scale": float(self.sys_entries["ui_scale"].get()),
                "font_size": int(self.sys_entries["font_size"].get()),
                "export_format": self.sys_entries["export_format"].get().strip(),
                "date_format": self.sys_entries["date_format"].get().strip(),
                "datetime_format": self.sys_entries["datetime_format"].get().strip()
            }
            ConfigManager.save("system_settings.json", config)
            messagebox.showinfo("Готово", "System settings saved!")
        except ValueError as e:
            messagebox.showerror("Грешка", f"Невалидни данни: {e}")

    def reset_system_settings(self):
        if messagebox.askyesno("Потвърждение", "Върнете системните настройки по подразбиране?"):
            ConfigManager.save("system_settings.json", DEFAULT_SYSTEM_SETTINGS)
            self.refresh_system_settings()

    def open_config_dir(self):
        import subprocess
        path = ConfigManager.CONFIG_DIR
        if sys.platform == 'linux':
            subprocess.run(['xdg-open', path])
        elif sys.platform == 'darwin':
            subprocess.run(['open', path])
        elif sys.platform == 'win32':
            os.startfile(path)

    # ═══════════════════════════════════════════════════════════
    # IMPORT / EXPORT / BACKUP TAB
    # ═══════════════════════════════════════════════════════════
    def create_import_export_tab(self):
        self.import_export_frame = tk.Frame(self.notebook, bg=Theme.PANEL)
        self.notebook.add(self.import_export_frame, text=" Import/Export ")

        # Export Section
        export_frame = tk.LabelFrame(self.import_export_frame, text=" Export ", bg=Theme.PANEL, fg=Theme.FG, padx=10, pady=10)
        export_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(export_frame, text="📦 Export All Configs (ZIP)", bg=Theme.ACCENT, command=self.export_all_configs).pack(side="left", padx=5)
        tk.Button(export_frame, text="📄 Export Single Config", bg=Theme.INFO, command=self.export_single_config).pack(side="left", padx=5)

        # Import Section
        import_frame = tk.LabelFrame(self.import_export_frame, text=" Import ", bg=Theme.PANEL, fg=Theme.FG, padx=10, pady=10)
        import_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(import_frame, text="📦 Import All Configs (ZIP)", bg=Theme.WARN, command=self.import_all_configs).pack(side="left", padx=5)
        tk.Button(import_frame, text="📄 Import Single Config", bg=Theme.INFO, command=self.import_single_config).pack(side="left", padx=5)

        # Backup Section
        backup_frame = tk.LabelFrame(self.import_export_frame, text=" Backup ", bg=Theme.PANEL, fg=Theme.FG, padx=10, pady=10)
        backup_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(backup_frame, text="💾 Create Backup Now", bg=Theme.ACCENT, command=self.trigger_backup).pack(side="left", padx=5)
        tk.Button(backup_frame, text="📂 Open Backup Folder", bg=Theme.PANEL2, fg=Theme.FG, command=self.open_backup_folder).pack(side="left", padx=5)

        # Info Section
        info_frame = tk.LabelFrame(self.import_export_frame, text=" Config Files ", bg=Theme.PANEL, fg=Theme.FG, padx=10, pady=10)
        info_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.config_files_text = scrolledtext.ScrolledText(info_frame, bg=Theme.PANEL2, fg=Theme.FG, font=("Consolas", 9))
        self.config_files_text.pack(fill="both", expand=True)
        self.refresh_config_files_info()

    def refresh_config_files_info(self):
        self.config_files_text.delete("1.0", "end")
        config_dir = ConfigManager.CONFIG_DIR
        lines = [f"Config Directory: {config_dir}", "=" * 50, ""]

        if os.path.exists(config_dir):
            files = sorted(os.listdir(config_dir))
            for f in files:
                filepath = os.path.join(config_dir, f)
                size = os.path.getsize(filepath)
                lines.append(f"{f:<30} {size:>10} bytes")
        else:
            lines.append("Config directory does not exist yet.")

        self.config_files_text.insert("1.0", "\n".join(lines))

    def export_all_configs(self):
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = filedialog.asksaveasfilename(
                defaultextension=".zip",
                initialfile=f"labos_export_{timestamp}.zip",
                filetypes=[("ZIP files", "*.zip")]
            )
            if not filename:
                return

            config_dir = ConfigManager.CONFIG_DIR
            with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(config_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, config_dir)
                        zipf.write(file_path, arcname)

            messagebox.showinfo("Готово", f"Експортирано в:\n{filename}")
        except Exception as e:
            messagebox.showerror("Грешка", f"Експортът неуспешен: {str(e)}")

    def export_single_config(self):
        try:
            config_dir = ConfigManager.CONFIG_DIR
            if not os.path.exists(config_dir):
                messagebox.showwarning("Внимание", "Няма конфигурационни файлове")
                return

            files = [f for f in os.listdir(config_dir) if f.endswith('.json')]
            if not files:
                messagebox.showwarning("Внимание", "Няма JSON конфигурационни файлове")
                return

            win = tk.Toplevel(self)
            win.title("Select Config to Export")
            win.geometry("300x200")
            win.configure(bg=Theme.PANEL)
            win.transient(self)
            win.grab_set()

            tk.Label(win, text="Select file:", bg=Theme.PANEL, fg=Theme.FG).pack(pady=10)
            selected = tk.StringVar(value=files[0])
            tk.OptionMenu(win, selected, *files).pack(pady=5)

            def do_export():
                src = os.path.join(config_dir, selected.get())
                dest = filedialog.asksaveasfilename(
                    defaultextension=".json",
                    initialfile=selected.get()
                )
                if dest:
                    shutil.copy2(src, dest)
                    messagebox.showinfo("Готово", f"Експортирано в:\n{dest}")
                win.destroy()

            tk.Button(win, text="Export", bg=Theme.ACCENT, command=do_export).pack(pady=20)
        except Exception as e:
            messagebox.showerror("Грешка", f"Експортът неуспешен: {str(e)}")

    def import_all_configs(self):
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("ZIP files", "*.zip")]
            )
            if not filename:
                return

            if not messagebox.askyesno("Потвърждение", 
                "Това ще замени всички текущи конфигурации!\n\n"
                "Препоръчваме първо да направите backup.\n\n"
                "Продължи?"):
                return

            config_dir = ConfigManager.CONFIG_DIR
            ConfigManager.ensure_dir()

            with zipfile.ZipFile(filename, 'r') as zipf:
                zipf.extractall(config_dir)

            messagebox.showinfo("Готово", "Конфигурациите са импортирани!\nМоля, рестартирайте приложението.")
            self.refresh_config_files_info()
        except Exception as e:
            messagebox.showerror("Грешка", f"Импортът неуспешен: {str(e)}")

    def import_single_config(self):
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json")]
            )
            if not filename:
                return

            # Get filename
            basename = os.path.basename(filename)

            if not messagebox.askyesno("Потвърждение", 
                f"Това ще замени '{basename}'!\n\nПродължи?"):
                return

            config_dir = ConfigManager.CONFIG_DIR
            ConfigManager.ensure_dir()
            dest = os.path.join(config_dir, basename)
            shutil.copy2(filename, dest)

            messagebox.showinfo("Готово", f"'{basename}' е импортиран!")
            self.refresh_config_files_info()
        except Exception as e:
            messagebox.showerror("Грешка", f"Импортът неуспешен: {str(e)}")

    def open_backup_folder(self):
        config = ConfigManager.load("system_settings.json", DEFAULT_SYSTEM_SETTINGS)
        backup_folder = config.get("backup_folder", os.path.expanduser("~/labos_backups"))
        if not os.path.exists(backup_folder):
            os.makedirs(backup_folder)

        import subprocess
        if sys.platform == 'linux':
            subprocess.run(['xdg-open', backup_folder])
        elif sys.platform == 'darwin':
            subprocess.run(['open', backup_folder])
        elif sys.platform == 'win32':
            os.startfile(backup_folder)

# ═══════════════════════════════════════════════════════════
# MAIN APPLICATION
# ═══════════════════════════════════════════════════════════

class LabOS(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Laboratory OS v10.3 – Admin Edition")
        self.geometry("1400x800")
        self.minsize(1200, 700)

        Theme.setup(self)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        menubar = tk.Menu(self)
        self.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Система", menu=file_menu)
        file_menu.add_command(label="Config папка", command=self.open_config_dir)
        file_menu.add_command(label="Backup configs", command=self.backup_configs)
        file_menu.add_separator()
        file_menu.add_command(label="Изход", command=self.quit)

        nb = ttk.Notebook(self)
        nb.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        nb.add(RepellentModule(nb), text=" 🦟 Repellent ")
        nb.add(PerfumeModule(nb), text=" 🌸 Perfume ")
        nb.add(ProductionModule(nb), text=" 🏭 Production ")
        nb.add(InventoryModule(nb), text=" 📦 Inventory ")
        nb.add(ArchitectModule(nb), text=" ⚗️ Architect ")
        nb.add(AdminModule(nb), text=" ⚙️ Admin ")

        status = tk.Frame(self, bg=Theme.PANEL, height=25)
        status.grid(row=1, column=0, sticky="ew")
        tk.Label(status, text=f"v10.3 Admin Edition | Config: ~/.labos_configs/ | Desktop Optimized", 
                bg=Theme.PANEL, fg=Theme.MUTED, anchor="w").pack(side="left", padx=10)

        self.init_configs()

    def init_configs(self):
        """Initialize all config files with defaults if they don't exist."""
        ConfigManager.load("repellent.json", DEFAULT_REPELLENT_CONFIG)
        ConfigManager.load("perfume.json", {})
        ConfigManager.load("architect.json", {})
        ConfigManager.load("inventory.json", DEFAULT_INVENTORY)
        ConfigManager.load("suppliers.json", DEFAULT_SUPPLIERS)
        ConfigManager.load("batches.json", DEFAULT_BATCHES)
        ConfigManager.load("perfume_accords.json", DEFAULT_PERFUME_ACCORDS)
        ConfigManager.load("dosage_rules.json", DEFAULT_DOSAGE_RULES)
        ConfigManager.load("production_defaults.json", DEFAULT_PRODUCTION_DEFAULTS)
        ConfigManager.load("qc_rules.json", DEFAULT_QC_RULES)
        ConfigManager.load("system_settings.json", DEFAULT_SYSTEM_SETTINGS)

    def open_config_dir(self):
        import subprocess
        path = ConfigManager.CONFIG_DIR
        if sys.platform == 'linux':
            subprocess.run(['xdg-open', path])
        elif sys.platform == 'darwin':
            subprocess.run(['open', path])
        elif sys.platform == 'win32':
            os.startfile(path)

    def backup_configs(self):
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.expanduser(f"~/labos_backup_{timestamp}.zip")
            config_dir = ConfigManager.CONFIG_DIR

            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(config_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, config_dir)
                        zipf.write(file_path, arcname)

            messagebox.showinfo("Backup", f"Конфигурацията е запазена в:\n{backup_path}")
        except Exception as e:
            messagebox.showerror("Грешка", f"Backup неуспешен: {str(e)}")

def main():
    safe_startup()

if __name__ == "__main__":
    main()
-e 


========================================
