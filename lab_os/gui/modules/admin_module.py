# -*- coding: utf-8 -*-
"""
Admin Module
============
Comprehensive admin/control-panel for Laboratory OS.
Provides centralized configuration management for all application settings.

Sections:
- Company Settings
- Product Types Configuration
- Workflow Management
- Materials Database
- Theme & UI Settings
- System Configuration
- QC Rules Editor
- Import/Export Tools
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
import json
import copy

from lab_os.gui.base_module import BaseModule
from lab_os.core import get_settings, ConfigManager, ProductType
from lab_os.services import get_material_service
from lab_os.domain import Material, MaterialLot, InventoryItem, MaterialCategory, MaterialGrade, ProductFamily


class SettingsEditor(ttk.Frame):
    """Base class for settings editors."""
    
    def __init__(self, parent, config_key: str, **kwargs):
        super().__init__(parent, **kwargs)
        self.config_key = config_key
        self.settings = get_settings()
        self._modified = False
        self._original_data = None
        
    def load(self):
        """Load settings from config."""
        self._original_data = self.settings.get_all(self.config_key)
        self._populate_ui(self._original_data)
        self._modified = False
    
    def save(self) -> bool:
        """Save settings to config."""
        if not self._modified:
            return True
        
        data = self._collect_ui_data()
        if self.settings.update_all(self.config_key, data, validate=True):
            self._modified = False
            self._original_data = data
            return True
        return False
    
    def reset(self):
        """Reset to original values."""
        if self._original_data:
            self._populate_ui(self._original_data)
            self._modified = False
    
    def is_modified(self) -> bool:
        """Check if settings have been modified."""
        return self._modified
    
    def mark_modified(self):
        """Mark settings as modified."""
        self._modified = True
    
    def _populate_ui(self, data: Dict):
        """Override: Populate UI with data."""
        raise NotImplementedError
    
    def _collect_ui_data(self) -> Dict:
        """Override: Collect data from UI."""
        raise NotImplementedError


class CompanySettingsEditor(SettingsEditor):
    """Editor for company settings."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, "company", **kwargs)
        self._create_ui()
    
    def _create_ui(self):
        """Create company settings UI."""
        # Create scrollable frame
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scroll_frame = ttk.Frame(canvas)
        
        self.scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Company Info Section
        info_frame = ttk.LabelFrame(self.scroll_frame, text="Company Information", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(info_frame, text="Company Name:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.name_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.name_var, width=40).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(info_frame, text="Legal Name:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.legal_name_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.legal_name_var, width=40).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(info_frame, text="Tax ID:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.tax_id_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.tax_id_var, width=20).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(info_frame, text="Registration #:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.reg_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.reg_var, width=20).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        # Address Section
        addr_frame = ttk.LabelFrame(self.scroll_frame, text="Address", padding=10)
        addr_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(addr_frame, text="Street:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.street_var = tk.StringVar()
        ttk.Entry(addr_frame, textvariable=self.street_var, width=40).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(addr_frame, text="City:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.city_var = tk.StringVar()
        ttk.Entry(addr_frame, textvariable=self.city_var, width=20).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(addr_frame, text="Postal Code:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.postal_var = tk.StringVar()
        ttk.Entry(addr_frame, textvariable=self.postal_var, width=10).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(addr_frame, text="Country:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.country_var = tk.StringVar(value="Bulgaria")
        ttk.Entry(addr_frame, textvariable=self.country_var, width=20).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        # Contact Section
        contact_frame = ttk.LabelFrame(self.scroll_frame, text="Contact", padding=10)
        contact_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(contact_frame, text="Phone:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.phone_var = tk.StringVar()
        ttk.Entry(contact_frame, textvariable=self.phone_var, width=20).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(contact_frame, text="Email:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.email_var = tk.StringVar()
        ttk.Entry(contact_frame, textvariable=self.email_var, width=30).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(contact_frame, text="Website:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.website_var = tk.StringVar()
        ttk.Entry(contact_frame, textvariable=self.website_var, width=30).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        # Branding Section
        brand_frame = ttk.LabelFrame(self.scroll_frame, text="Branding", padding=10)
        brand_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(brand_frame, text="Primary Color:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.primary_color_var = tk.StringVar(value="#58a6ff")
        color_frame = ttk.Frame(brand_frame)
        color_frame.grid(row=0, column=1, sticky=tk.W, padx=5)
        ttk.Entry(color_frame, textvariable=self.primary_color_var, width=10).pack(side=tk.LEFT)
        self.color_preview = tk.Label(color_frame, text="   ", bg=self.primary_color_var.get())
        self.color_preview.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(brand_frame, text="Default Language:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.lang_var = tk.StringVar(value="bg")
        ttk.Combobox(brand_frame, textvariable=self.lang_var, values=["bg", "en"], width=10).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        # Bind modification tracking
        for var in [self.name_var, self.legal_name_var, self.tax_id_var, self.reg_var,
                    self.street_var, self.city_var, self.postal_var, self.country_var,
                    self.phone_var, self.email_var, self.website_var, 
                    self.primary_color_var, self.lang_var]:
            var.trace_add("write", lambda *args: self.mark_modified())
    
    def _populate_ui(self, data: Dict):
        """Populate UI with company data."""
        self.name_var.set(data.get("name", ""))
        self.legal_name_var.set(data.get("legal_name", ""))
        self.tax_id_var.set(data.get("tax_id", ""))
        self.reg_var.set(data.get("registration_number", ""))
        
        addr = data.get("address", {})
        self.street_var.set(addr.get("street", ""))
        self.city_var.set(addr.get("city", ""))
        self.postal_var.set(addr.get("postal_code", ""))
        self.country_var.set(addr.get("country", "Bulgaria"))
        
        contact = data.get("contact", {})
        self.phone_var.set(contact.get("phone", ""))
        self.email_var.set(contact.get("email", ""))
        self.website_var.set(contact.get("website", ""))
        
        branding = data.get("branding", {})
        self.primary_color_var.set(branding.get("primary_color", "#58a6ff"))
        self.lang_var.set(branding.get("default_language", "bg"))
    
    def _collect_ui_data(self) -> Dict:
        """Collect company data from UI."""
        return {
            "name": self.name_var.get(),
            "legal_name": self.legal_name_var.get(),
            "tax_id": self.tax_id_var.get(),
            "registration_number": self.reg_var.get(),
            "address": {
                "street": self.street_var.get(),
                "city": self.city_var.get(),
                "postal_code": self.postal_var.get(),
                "country": self.country_var.get()
            },
            "contact": {
                "phone": self.phone_var.get(),
                "email": self.email_var.get(),
                "website": self.website_var.get()
            },
            "branding": {
                "primary_color": self.primary_color_var.get(),
                "default_language": self.lang_var.get()
            }
        }


class ProductTypesEditor(SettingsEditor):
    """Editor for product types configuration."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, "products", **kwargs)
        self._create_ui()
    
    def _create_ui(self):
        """Create product types UI."""
        # Split pane
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left: Product types list
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="Product Types", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=5)
        
        self.pt_list = ttk.Treeview(left_frame, columns=("ID", "Name", "Enabled"), show="headings", height=10)
        self.pt_list.heading("ID", text="ID")
        self.pt_list.heading("Name", text="Name")
        self.pt_list.heading("Enabled", text="Enabled")
        self.pt_list.pack(fill=tk.BOTH, expand=True)
        
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Add", command=self._add_product_type).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Remove", command=self._remove_product_type).pack(side=tk.LEFT, padx=2)
        
        # Right: Details
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=2)
        
        details_frame = ttk.LabelFrame(right_frame, text="Product Type Details", padding=10)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Label(details_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.pt_id_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.pt_id_var, width=20).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(details_frame, text="Display Name (BG):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.pt_name_bg_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.pt_name_bg_var, width=30).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(details_frame, text="Display Name (EN):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.pt_name_en_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.pt_name_en_var, width=30).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(details_frame, text="Icon:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.pt_icon_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.pt_icon_var, width=5).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(details_frame, text="Batch Prefix:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.pt_prefix_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.pt_prefix_var, width=10).grid(row=4, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(details_frame, text="Operator Title:").grid(row=5, column=0, sticky=tk.W, pady=2)
        self.pt_operator_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.pt_operator_var, width=20).grid(row=5, column=1, sticky=tk.W, padx=5)
        
        self.pt_enabled_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(details_frame, text="Enabled", variable=self.pt_enabled_var).grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Bind selection
        self.pt_list.bind("<<TreeviewSelect>>", self._on_pt_select)
    
    def _populate_ui(self, data: Dict):
        """Populate UI with product types data."""
        # Clear list
        for item in self.pt_list.get_children():
            self.pt_list.delete(item)
        
        # Populate list
        for pt in data.get("product_types", []):
            self.pt_list.insert("", tk.END, values=(
                pt.get("id", ""),
                pt.get("display_name", ""),
                "Yes" if pt.get("enabled", True) else "No"
            ))
    
    def _collect_ui_data(self) -> Dict:
        """Collect product types data from UI."""
        # This is simplified - would need proper data collection
        return self._original_data or {}
    
    def _on_pt_select(self, event):
        """Handle product type selection."""
        selection = self.pt_list.selection()
        if selection:
            item = self.pt_list.item(selection[0])
            pt_id = item["values"][0]
            # Load details for selected product type
            pass
    
    def _add_product_type(self):
        """Add new product type."""
        pass
    
    def _remove_product_type(self):
        """Remove selected product type."""
        pass


class SystemSettingsEditor(SettingsEditor):
    """Editor for system settings."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, "system", **kwargs)
        self._create_ui()
    
    def _create_ui(self):
        """Create system settings UI."""
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scroll_frame = ttk.Frame(canvas)
        
        self.scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Paths Section
        paths_frame = ttk.LabelFrame(self.scroll_frame, text="Paths", padding=10)
        paths_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(paths_frame, text="Config Directory:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.config_dir_var = tk.StringVar()
        ttk.Entry(paths_frame, textvariable=self.config_dir_var, width=40).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(paths_frame, text="Export Directory:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.export_dir_var = tk.StringVar()
        ttk.Entry(paths_frame, textvariable=self.export_dir_var, width=40).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        # Label Settings Section
        label_frame = ttk.LabelFrame(self.scroll_frame, text="Label Settings", padding=10)
        label_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(label_frame, text="DPI:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.dpi_var = tk.StringVar(value="300")
        ttk.Spinbox(label_frame, from_=72, to=1200, textvariable=self.dpi_var, width=10).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(label_frame, text="Width (mm):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.label_width_var = tk.StringVar(value="50")
        ttk.Spinbox(label_frame, from_=20, to=100, textvariable=self.label_width_var, width=10).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(label_frame, text="Height (mm):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.label_height_var = tk.StringVar(value="70")
        ttk.Spinbox(label_frame, from_=20, to=150, textvariable=self.label_height_var, width=10).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        # Batch Defaults Section
        batch_frame = ttk.LabelFrame(self.scroll_frame, text="Batch Defaults", padding=10)
        batch_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(batch_frame, text="Default Operator:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.operator_var = tk.StringVar(value="Алекс")
        ttk.Entry(batch_frame, textvariable=self.operator_var, width=20).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(batch_frame, text="Default Batch Size:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.batch_size_var = tk.StringVar(value="24")
        ttk.Spinbox(batch_frame, from_=1, to=1000, textvariable=self.batch_size_var, width=10).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        # UI Settings Section
        ui_frame = ttk.LabelFrame(self.scroll_frame, text="UI Settings", padding=10)
        ui_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(ui_frame, text="UI Scale:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.ui_scale_var = tk.StringVar(value="1.0")
        ttk.Spinbox(ui_frame, from_=0.5, to=2.0, increment=0.1, textvariable=self.ui_scale_var, width=10).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        # Bind modification tracking
        for var in [self.config_dir_var, self.export_dir_var, self.dpi_var, 
                    self.label_width_var, self.label_height_var, self.operator_var,
                    self.batch_size_var, self.ui_scale_var]:
            var.trace_add("write", lambda *args: self.mark_modified())
    
    def _populate_ui(self, data: Dict):
        """Populate UI with system data."""
        paths = data.get("paths", {})
        self.config_dir_var.set(paths.get("config_dir", "~/.labos_configs"))
        self.export_dir_var.set(paths.get("export_dir", "~/labos_exports"))
        
        label = data.get("label", {})
        self.dpi_var.set(str(label.get("dpi", 300)))
        self.label_width_var.set(str(label.get("width_mm", 50)))
        self.label_height_var.set(str(label.get("height_mm", 70)))
        
        batch = data.get("batch", {})
        self.operator_var.set(batch.get("default_operator", "Алекс"))
        self.batch_size_var.set(str(batch.get("default_batch_size", 24)))
        
        ui = data.get("ui", {})
        self.ui_scale_var.set(str(ui.get("ui_scale", 1.0)))
    
    def _collect_ui_data(self) -> Dict:
        """Collect system data from UI."""
        return {
            "paths": {
                "config_dir": self.config_dir_var.get(),
                "export_dir": self.export_dir_var.get()
            },
            "label": {
                "dpi": int(self.dpi_var.get()),
                "width_mm": float(self.label_width_var.get()),
                "height_mm": float(self.label_height_var.get())
            },
            "batch": {
                "default_operator": self.operator_var.get(),
                "default_batch_size": int(self.batch_size_var.get())
            },
            "ui": {
                "ui_scale": float(self.ui_scale_var.get())
            }
        }


class MaterialManagementEditor(ttk.Frame):
    """Editor for material and inventory management."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.material_service = get_material_service()
        self._modified = False
        self._create_ui()
        self._load_data()
    
    def _create_ui(self):
        """Create material management UI."""
        # Main paned window
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left: Material list
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        # Search/filter
        filter_frame = ttk.Frame(left_frame)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(filter_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="🔍", width=3, command=self._search).pack(side=tk.LEFT)
        
        # Material list
        list_frame = ttk.LabelFrame(left_frame, text="Materials", padding=5)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        cols = ("ID", "Name", "Category", "Stock", "Status")
        self.material_list = ttk.Treeview(list_frame, columns=cols, show="headings", height=15)
        for col in cols:
            self.material_list.heading(col, text=col)
            self.material_list.column(col, width=80)
        self.material_list.column("ID", width=60)
        self.material_list.column("Name", width=120)
        
        scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.material_list.yview)
        self.material_list.configure(yscrollcommand=scroll.set)
        
        self.material_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Material list buttons
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Add", command=self._add_material).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Edit", command=self._edit_material).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Delete", command=self._delete_material).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Refresh", command=self._load_data).pack(side=tk.LEFT, padx=2)
        
        # Right: Details panel
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=2)
        
        # Material details
        details_frame = ttk.LabelFrame(right_frame, text="Material Details", padding=10)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Basic info
        basic_frame = ttk.Frame(details_frame)
        basic_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(basic_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.detail_id = ttk.Label(basic_frame, text="-")
        self.detail_id.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(basic_frame, text="Name:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.detail_name = ttk.Label(basic_frame, text="-")
        self.detail_name.grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(basic_frame, text="Variant:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.detail_variant = ttk.Label(basic_frame, text="-")
        self.detail_variant.grid(row=2, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(basic_frame, text="Category:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.detail_category = ttk.Label(basic_frame, text="-")
        self.detail_category.grid(row=3, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(basic_frame, text="Grade:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.detail_grade = ttk.Label(basic_frame, text="-")
        self.detail_grade.grid(row=4, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(basic_frame, text="Form:").grid(row=5, column=0, sticky=tk.W, pady=2)
        self.detail_form = ttk.Label(basic_frame, text="-")
        self.detail_form.grid(row=5, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(basic_frame, text="CAS:").grid(row=6, column=0, sticky=tk.W, pady=2)
        self.detail_cas = ttk.Label(basic_frame, text="-")
        self.detail_cas.grid(row=6, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(basic_frame, text="Supplier:").grid(row=7, column=0, sticky=tk.W, pady=2)
        self.detail_supplier = ttk.Label(basic_frame, text="-")
        self.detail_supplier.grid(row=7, column=1, sticky=tk.W, padx=5)
        
        # Inventory info
        inv_frame = ttk.LabelFrame(right_frame, text="Inventory", padding=10)
        inv_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(inv_frame, text="Total Stock:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.detail_stock = ttk.Label(inv_frame, text="-")
        self.detail_stock.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(inv_frame, text="Available:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.detail_available = ttk.Label(inv_frame, text="-")
        self.detail_available.grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(inv_frame, text="Status:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.detail_status = ttk.Label(inv_frame, text="-")
        self.detail_status.grid(row=2, column=1, sticky=tk.W, padx=5)
        
        # Compatible products
        compat_frame = ttk.LabelFrame(right_frame, text="Compatible Products", padding=10)
        compat_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.detail_compat = ttk.Label(compat_frame, text="-", wraplength=300)
        self.detail_compat.pack(anchor=tk.W)
        
        # Actions
        action_frame = ttk.Frame(right_frame)
        action_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(action_frame, text="Add Lot", command=self._add_lot).pack(side=tk.LEFT, padx=2)
        ttk.Button(action_frame, text="View Lots", command=self._view_lots).pack(side=tk.LEFT, padx=2)
        
        # Bind selection
        self.material_list.bind("<<TreeviewSelect>>", self._on_material_select)
        self.search_var.trace_add("write", lambda *args: self._search())
    
    def _load_data(self):
        """Load material data into the list."""
        # Clear list
        for item in self.material_list.get_children():
            self.material_list.delete(item)
        
        # Get all materials
        materials = self.material_service.get_all_materials()
        
        for material in materials:
            if not material.is_active:
                continue
            
            # Get inventory info
            inv = self.material_service.get_inventory_item(material.id)
            stock = f"{inv.total_quantity:.1f} {inv.unit}" if inv else "N/A"
            status = "⚠️ Low" if (inv and inv.is_low_stock) else "✓ OK"
            
            self.material_list.insert("", tk.END, values=(
                material.id,
                material.canonical_name,
                material.category.value,
                stock,
                status
            ), tags=(material.id,))
    
    def _search(self):
        """Search materials."""
        query = self.search_var.get().strip()
        if not query:
            self._load_data()
            return
        
        # Clear list
        for item in self.material_list.get_children():
            self.material_list.delete(item)
        
        # Search
        results = self.material_service.search_materials(query)
        
        for material in results:
            inv = self.material_service.get_inventory_item(material.id)
            stock = f"{inv.total_quantity:.1f} {inv.unit}" if inv else "N/A"
            status = "⚠️ Low" if (inv and inv.is_low_stock) else "✓ OK"
            
            self.material_list.insert("", tk.END, values=(
                material.id,
                material.canonical_name,
                material.category.value,
                stock,
                status
            ), tags=(material.id,))
    
    def _on_material_select(self, event):
        """Handle material selection."""
        selection = self.material_list.selection()
        if not selection:
            return
        
        item = self.material_list.item(selection[0])
        material_id = item["values"][0]
        material = self.material_service.get_material(material_id)
        
        if material:
            self._show_material_details(material)
    
    def _show_material_details(self, material: Material):
        """Display material details."""
        self.detail_id.config(text=material.id)
        self.detail_name.config(text=material.canonical_name)
        self.detail_variant.config(text=material.variant or "-")
        self.detail_category.config(text=material.category.value)
        self.detail_grade.config(text=material.grade.value)
        self.detail_form.config(text=material.form.value)
        self.detail_cas.config(text=material.cas_number or "-")
        self.detail_supplier.config(text=material.supplier or "-")
        
        # Inventory
        inv = self.material_service.get_inventory_item(material.id)
        if inv:
            self.detail_stock.config(text=f"{inv.total_quantity:.1f} {inv.unit}")
            self.detail_available.config(text=f"{inv.available_quantity:.1f} {inv.unit}")
            status_text = "⚠️ Low Stock" if inv.is_low_stock else "✓ In Stock"
            if inv.needs_reorder:
                status_text += " (Reorder)"
            self.detail_status.config(text=status_text)
        else:
            self.detail_stock.config(text="N/A")
            self.detail_available.config(text="N/A")
            self.detail_status.config(text="No Inventory")
        
        # Compatible products
        compat = ", ".join(f.value for f in material.compatible_families) if material.compatible_families else "All"
        self.detail_compat.config(text=compat)
    
    def _add_material(self):
        """Open dialog to add new material."""
        MaterialDialog(self, mode="add")
    
    def _edit_material(self):
        """Open dialog to edit selected material."""
        selection = self.material_list.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a material to edit")
            return
        
        item = self.material_list.item(selection[0])
        material_id = item["values"][0]
        material = self.material_service.get_material(material_id)
        
        if material:
            MaterialDialog(self, mode="edit", material=material)
    
    def _delete_material(self):
        """Delete selected material."""
        selection = self.material_list.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a material to delete")
            return
        
        item = self.material_list.item(selection[0])
        material_id = item["values"][0]
        material = self.material_service.get_material(material_id)
        
        if not material:
            return
        
        if messagebox.askyesno("Confirm Delete", 
                               f"Delete material '{material.canonical_name}'?\n\n"
                               "This will mark it as inactive."):
            self.material_service.delete_material(material_id)
            self._load_data()
            messagebox.showinfo("Deleted", f"Material '{material.canonical_name}' has been deactivated.")
    
    def _add_lot(self):
        """Open dialog to add a lot to selected material."""
        selection = self.material_list.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a material first")
            return
        
        item = self.material_list.item(selection[0])
        material_id = item["values"][0]
        LotDialog(self, material_id=material_id)
    
    def _view_lots(self):
        """View lots for selected material."""
        selection = self.material_list.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a material first")
            return
        
        item = self.material_list.item(selection[0])
        material_id = item["values"][0]
        LotsViewDialog(self, material_id=material_id)


class MaterialDialog(tk.Toplevel):
    """Dialog for adding/editing materials."""
    
    def __init__(self, parent, mode: str = "add", material: Material = None):
        super().__init__(parent)
        self.parent = parent
        self.mode = mode
        self.material = material
        self.material_service = get_material_service()
        
        self.title("Add Material" if mode == "add" else "Edit Material")
        self.geometry("450x550")
        self.minsize(400, 500)
        
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        
        if material:
            self._populate_fields()
        
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_ui(self):
        """Create dialog UI."""
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Material Information", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W, pady=(0, 10))
        
        # Form fields
        form_frame = ttk.Frame(frame)
        form_frame.pack(fill=tk.X, pady=5)
        
        # ID
        ttk.Label(form_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, pady=3)
        self.id_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.id_var, width=30).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        # Name
        ttk.Label(form_frame, text="Name:").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.name_var, width=30).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        # Variant
        ttk.Label(form_frame, text="Variant:").grid(row=2, column=0, sticky=tk.W, pady=3)
        self.variant_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.variant_var, width=30).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        # Category
        ttk.Label(form_frame, text="Category:").grid(row=3, column=0, sticky=tk.W, pady=3)
        self.category_var = tk.StringVar(value="essential_oil")
        ttk.Combobox(form_frame, textvariable=self.category_var, 
                    values=[c.value for c in MaterialCategory], width=28).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        # Grade
        ttk.Label(form_frame, text="Grade:").grid(row=4, column=0, sticky=tk.W, pady=3)
        self.grade_var = tk.StringVar(value="technical")
        ttk.Combobox(form_frame, textvariable=self.grade_var,
                    values=[g.value for g in MaterialGrade], width=28).grid(row=4, column=1, sticky=tk.W, padx=5)
        
        # Form
        ttk.Label(form_frame, text="Form:").grid(row=5, column=0, sticky=tk.W, pady=3)
        self.form_var = tk.StringVar(value="liquid")
        ttk.Combobox(form_frame, textvariable=self.form_var,
                    values=["solid", "liquid", "powder", "paste", "gas"], width=28).grid(row=5, column=1, sticky=tk.W, padx=5)
        
        # CAS
        ttk.Label(form_frame, text="CAS #:").grid(row=6, column=0, sticky=tk.W, pady=3)
        self.cas_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.cas_var, width=30).grid(row=6, column=1, sticky=tk.W, padx=5)
        
        # Supplier
        ttk.Label(form_frame, text="Supplier:").grid(row=7, column=0, sticky=tk.W, pady=3)
        self.supplier_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.supplier_var, width=30).grid(row=7, column=1, sticky=tk.W, padx=5)
        
        # Purity
        ttk.Label(form_frame, text="Purity %:").grid(row=8, column=0, sticky=tk.W, pady=3)
        self.purity_var = tk.StringVar(value="")
        ttk.Entry(form_frame, textvariable=self.purity_var, width=30).grid(row=8, column=1, sticky=tk.W, padx=5)
        
        # Checkboxes
        self.natural_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="Natural", variable=self.natural_var).pack(anchor=tk.W, pady=2)
        
        self.organic_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Organic", variable=self.organic_var).pack(anchor=tk.W, pady=2)
        
        # Compatible products
        compat_frame = ttk.LabelFrame(frame, text="Compatible Products", padding=10)
        compat_frame.pack(fill=tk.X, pady=10)
        
        self.compat_vars = {}
        for family in ProductFamily:
            var = tk.BooleanVar(value=False)
            self.compat_vars[family.value] = var
            ttk.Checkbutton(compat_frame, text=family.value.replace('_', ' ').title(), 
                          variable=var).pack(anchor=tk.W)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_frame, text="Save", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)
    
    def _populate_fields(self):
        """Populate fields with material data."""
        if not self.material:
            return
        
        self.id_var.set(self.material.id)
        self.name_var.set(self.material.canonical_name)
        self.variant_var.set(self.material.variant)
        self.category_var.set(self.material.category.value)
        self.grade_var.set(self.material.grade.value)
        self.form_var.set(self.material.form.value)
        self.cas_var.set(self.material.cas_number or "")
        self.supplier_var.set(self.material.supplier or "")
        self.purity_var.set(str(self.material.purity_percent) if self.material.purity_percent else "")
        self.natural_var.set(self.material.is_natural)
        self.organic_var.set(self.material.is_organic)
        
        for family in self.material.compatible_families:
            if family.value in self.compat_vars:
                self.compat_vars[family.value].set(True)
    
    def _save(self):
        """Save the material."""
        try:
            # Get compatible families
            compatible = set()
            for family_value, var in self.compat_vars.items():
                if var.get():
                    compatible.add(ProductFamily(family_value))
            
            # Parse purity
            purity = None
            if self.purity_var.get().strip():
                purity = float(self.purity_var.get())
            
            material = Material(
                id=self.id_var.get().strip(),
                canonical_name=self.name_var.get().strip(),
                variant=self.variant_var.get().strip(),
                category=MaterialCategory(self.category_var.get()),
                grade=MaterialGrade(self.grade_var.get()),
                form=MaterialForm(self.form_var.get()),
                compatible_families=compatible,
                purity_percent=purity,
                is_natural=self.natural_var.get(),
                is_organic=self.organic_var.get(),
                supplier=self.supplier_var.get().strip() or None,
                cas_number=self.cas_var.get().strip() or None,
            )
            
            if self.mode == "add":
                success = self.material_service.add_material(material)
                if not success:
                    messagebox.showerror("Error", f"Material with ID '{material.id}' already exists")
                    return
            else:
                success = self.material_service.update_material(material)
                if not success:
                    messagebox.showerror("Error", f"Material '{material.id}' not found")
                    return
            
            self.parent._load_data()
            self.destroy()
            messagebox.showinfo("Success", f"Material '{material.canonical_name}' saved successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save material:\n{str(e)}")


class LotDialog(tk.Toplevel):
    """Dialog for adding a lot to a material."""
    
    def __init__(self, parent, material_id: str):
        super().__init__(parent)
        self.parent = parent
        self.material_id = material_id
        self.material_service = get_material_service()
        
        material = self.material_service.get_material(material_id)
        self.title(f"Add Lot - {material.canonical_name if material else material_id}")
        self.geometry("400x350")
        
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_ui(self):
        """Create dialog UI."""
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Lot Information", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W, pady=(0, 10))
        
        # Form
        form_frame = ttk.Frame(frame)
        form_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(form_frame, text="Lot ID:").grid(row=0, column=0, sticky=tk.W, pady=3)
        self.lot_id_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.lot_id_var, width=25).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(form_frame, text="Quantity:").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.quantity_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.quantity_var, width=25).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(form_frame, text="Unit:").grid(row=2, column=0, sticky=tk.W, pady=3)
        self.unit_var = tk.StringVar(value="g")
        ttk.Combobox(form_frame, textvariable=self.unit_var, values=["g", "kg", "ml", "l"], width=23).grid(row=2, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(form_frame, text="COA Reference:").grid(row=3, column=0, sticky=tk.W, pady=3)
        self.coa_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.coa_var, width=25).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(form_frame, text="Expiry Date:").grid(row=4, column=0, sticky=tk.W, pady=3)
        self.expiry_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.expiry_var, width=25).grid(row=4, column=1, sticky=tk.W, padx=5)
        ttk.Label(form_frame, text="(YYYY-MM-DD)").grid(row=4, column=2, sticky=tk.W)
        
        ttk.Label(form_frame, text="Storage Location:").grid(row=5, column=0, sticky=tk.W, pady=3)
        self.location_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.location_var, width=25).grid(row=5, column=1, sticky=tk.W, padx=5)
        
        self.qc_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="QC Passed", variable=self.qc_var).pack(anchor=tk.W, pady=5)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_frame, text="Add Lot", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)
    
    def _save(self):
        """Save the lot."""
        try:
            from datetime import datetime
            
            lot = MaterialLot(
                lot_id=self.lot_id_var.get().strip(),
                material_id=self.material_id,
                quantity=float(self.quantity_var.get()),
                unit=self.unit_var.get(),
                supplier_lot=self.coa_var.get().strip() or None,
                expiry_date=datetime.strptime(self.expiry_var.get(), "%Y-%m-%d") if self.expiry_var.get() else None,
                storage_location=self.location_var.get().strip() or "",
                coa_available=bool(self.coa_var.get().strip()),
                qc_passed=self.qc_var.get(),
            )
            
            success = self.material_service.add_lot(self.material_id, lot)
            if success:
                self.parent._load_data()
                self.destroy()
                messagebox.showinfo("Success", "Lot added successfully")
            else:
                messagebox.showerror("Error", "Failed to add lot. Material not found.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add lot:\n{str(e)}")


class LotsViewDialog(tk.Toplevel):
    """Dialog for viewing lots of a material."""
    
    def __init__(self, parent, material_id: str):
        super().__init__(parent)
        self.parent = parent
        self.material_id = material_id
        self.material_service = get_material_service()
        
        material = self.material_service.get_material(material_id)
        self.title(f"Lots - {material.canonical_name if material else material_id}")
        self.geometry("500x350")
        
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        self._load_lots()
        
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_ui(self):
        """Create dialog UI."""
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Lots list
        cols = ("Lot ID", "Quantity", "Expiry", "QC", "Status")
        self.lots_list = ttk.Treeview(frame, columns=cols, show="headings", height=12)
        for col in cols:
            self.lots_list.heading(col, text=col)
            self.lots_list.column(col, width=80)
        self.lots_list.column("Lot ID", width=100)
        
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.lots_list.yview)
        self.lots_list.configure(yscrollcommand=scroll.set)
        
        self.lots_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Close button
        ttk.Button(frame, text="Close", command=self.destroy).pack(pady=10)
    
    def _load_lots(self):
        """Load lots for the material."""
        inv = self.material_service.get_inventory_item(self.material_id)
        if not inv:
            return
        
        for lot in inv.lots:
            expiry = lot.expiry_date.strftime("%Y-%m-%d") if lot.expiry_date else "N/A"
            qc = "✓" if lot.qc_passed else "✗" if lot.qc_passed is False else "?"
            status = "Expired" if lot.is_expired else f"{lot.days_until_expiry}d" if lot.days_until_expiry else "Active"
            
            self.lots_list.insert("", tk.END, values=(
                lot.lot_id,
                f"{lot.quantity:.1f} {lot.unit}",
                expiry,
                qc,
                status
            ))


class ImportExportPanel(ttk.Frame):
    """Panel for import/export operations."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.settings = get_settings()
        self._create_ui()
    
    def _create_ui(self):
        """Create import/export UI."""
        # Export Section
        export_frame = ttk.LabelFrame(self, text="Export Settings", padding=10)
        export_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(export_frame, text="Export all configuration to a single file.").pack(anchor=tk.W, pady=5)
        
        btn_frame = ttk.Frame(export_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame, text="Export All Settings...", command=self._export_all).pack(side=tk.LEFT, padx=5)
        
        # Import Section
        import_frame = ttk.LabelFrame(self, text="Import Settings", padding=10)
        import_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(import_frame, text="Import settings from a previously exported file.").pack(anchor=tk.W, pady=5)
        ttk.Label(import_frame, text="⚠️ This will overwrite existing settings!", foreground="#f85149").pack(anchor=tk.W, pady=5)
        
        btn_frame2 = ttk.Frame(import_frame)
        btn_frame2.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame2, text="Import Settings...", command=self._import_all).pack(side=tk.LEFT, padx=5)
        
        # Reset Section
        reset_frame = ttk.LabelFrame(self, text="Reset Settings", padding=10)
        reset_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(reset_frame, text="Reset all settings to factory defaults.").pack(anchor=tk.W, pady=5)
        ttk.Label(reset_frame, text="⚠️ This cannot be undone!", foreground="#f85149").pack(anchor=tk.W, pady=5)
        
        btn_frame3 = ttk.Frame(reset_frame)
        btn_frame3.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame3, text="Reset to Defaults...", command=self._reset_defaults).pack(side=tk.LEFT, padx=5)
        
        # Backup Section
        backup_frame = ttk.LabelFrame(self, text="Backup", padding=10)
        backup_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(backup_frame, text="Create a backup of all configuration files.").pack(anchor=tk.W, pady=5)
        
        btn_frame4 = ttk.Frame(backup_frame)
        btn_frame4.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame4, text="Create Backup...", command=self._create_backup).pack(side=tk.LEFT, padx=5)
    
    def _export_all(self):
        """Export all settings."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            title="Export Settings"
        )
        if filepath:
            try:
                self.settings.export_all(filepath)
                messagebox.showinfo("Success", f"Settings exported to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export settings:\n{str(e)}")
    
    def _import_all(self):
        """Import settings."""
        if not messagebox.askyesno("Confirm Import", 
                                   "This will overwrite all existing settings.\n\nContinue?"):
            return
        
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json")],
            title="Import Settings"
        )
        if filepath:
            try:
                if self.settings.import_all(filepath):
                    messagebox.showinfo("Success", "Settings imported successfully!\n\nPlease restart the application for changes to take full effect.")
                else:
                    messagebox.showerror("Error", "Failed to import settings. Some values may be invalid.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import settings:\n{str(e)}")
    
    def _reset_defaults(self):
        """Reset to defaults."""
        if not messagebox.askyesno("Confirm Reset", 
                                   "This will reset ALL settings to factory defaults.\n\nThis cannot be undone!\n\nContinue?"):
            return
        
        try:
            for config_key in self.settings.get_config_keys():
                self.settings.reset_to_defaults(config_key)
            messagebox.showinfo("Success", "All settings have been reset to defaults.\n\nPlease restart the application.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to reset settings:\n{str(e)}")
    
    def _create_backup(self):
        """Create backup."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".zip",
            filetypes=[("ZIP files", "*.zip")],
            title="Create Backup"
        )
        if filepath:
            try:
                backup_path = ConfigManager.backup_all(filepath)
                messagebox.showinfo("Success", f"Backup created:\n{backup_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create backup:\n{str(e)}")


class AdminModule(BaseModule):
    """
    Comprehensive admin/control-panel module for Laboratory OS.
    
    Provides centralized configuration management for:
    - Company settings
    - Product types
    - Workflows
    - Materials
    - Theme & UI
    - System settings
    - QC rules
    - Import/Export
    """
    
    MODULE_NAME = "Admin"
    MODULE_ICON = "⚙️"
    MODULE_DESCRIPTION = "System configuration and administration"
    
    def __init__(self, parent, context, **kwargs):
        self.settings = get_settings()
        self._editors: Dict[str, SettingsEditor] = {}
        super().__init__(parent, context, **kwargs)
    
    def _create_content(self) -> None:
        """Create main content area - calls _create_ui for module content."""
        self.content = tk.Frame(self, bg=self.cget("bg"))
        self.content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self._create_ui()

    def _create_ui(self):
        """Create the admin module UI."""
        # Toolbar
        toolbar = ttk.Frame(self.content)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Save All", command=self._save_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Reload", command=self._reload_all).pack(side=tk.LEFT, padx=5)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        ttk.Label(toolbar, text="⚠️ Changes require save and may require restart", 
                 foreground="#f85149").pack(side=tk.LEFT)
        
        # Main notebook
        self.notebook = ttk.Notebook(self.content)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Company Settings Tab
        self.company_editor = CompanySettingsEditor(self.notebook)
        self.notebook.add(self.company_editor, text="Company")
        self._editors["company"] = self.company_editor
        
        # Product Types Tab
        self.products_editor = ProductTypesEditor(self.notebook)
        self.notebook.add(self.products_editor, text="Product Types")
        self._editors["products"] = self.products_editor
        
        # System Settings Tab
        self.system_editor = SystemSettingsEditor(self.notebook)
        self.notebook.add(self.system_editor, text="System")
        self._editors["system"] = self.system_editor
        
        # Materials Tab
        self.materials_editor = MaterialManagementEditor(self.notebook)
        self.notebook.add(self.materials_editor, text="Materials")
        
        # Import/Export Tab
        self.import_export = ImportExportPanel(self.notebook)
        self.notebook.add(self.import_export, text="Import/Export")
        
        # Load initial data
        self._reload_all()
    
    def _save_all(self):
        """Save all modified settings."""
        saved = []
        failed = []
        
        for name, editor in self._editors.items():
            if editor.is_modified():
                if editor.save():
                    saved.append(name)
                else:
                    failed.append(name)
        
        if saved:
            messagebox.showinfo("Success", f"Saved: {', '.join(saved)}")
        if failed:
            messagebox.showerror("Error", f"Failed to save: {', '.join(failed)}")
        if not saved and not failed:
            messagebox.showinfo("Info", "No changes to save")
    
    def _reload_all(self):
        """Reload all settings from disk."""
        self.settings.reload()
        for editor in self._editors.values():
            editor.load()
    
    def on_activate(self):
        """Called when module is activated."""
        self._reload_all()
    
    def get_toolbar_actions(self) -> List[Dict[str, Any]]:
        """Get toolbar actions for this module."""
        return [
            {"label": "Save All", "command": self._save_all, "icon": "💾"},
            {"label": "Reload", "command": self._reload_all, "icon": "🔄"},
        ]
