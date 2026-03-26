# -*- coding: utf-8 -*-
"""
Export Dialog
=============
Reusable dialog for exporting batch data in multiple formats.

Features:
- Export to JSON (full data)
- Export to CSV (tabular data)
- Export label as PNG/PDF
- Export complete batch report
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime

from lab_os.services import ExportManager
from lab_os.core import ProductType


class ExportDialog(tk.Toplevel):
    """
    Dialog for exporting batch data in various formats.
    
    Args:
        parent: Parent widget
        batch_data: Dictionary of batch data to export
        product_type: Product type for format selection
        title: Dialog title (optional)
    """
    
    def __init__(self, parent, batch_data: Dict[str, Any], 
                 product_type: ProductType, title: str = "Export Batch"):
        super().__init__(parent)
        
        self.batch_data = batch_data
        self.product_type = product_type
        self.title(title)
        
        # Initialize services
        self.export_manager = ExportManager()
        
        # Window setup
        self.geometry("500x450")
        self.minsize(400, 350)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_ui(self):
        """Create the dialog UI."""
        # Main frame
        main_frame = ttk.Frame(self, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(
            main_frame, 
            text=f"Export: {self._get_batch_name()}",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor=tk.W, pady=(0, 10))
        
        # Batch info
        info_frame = ttk.LabelFrame(main_frame, text="Batch Information", padding=10)
        info_frame.pack(fill=tk.X, pady=5)
        
        batch_id = self.batch_data.get("batch_id") or self.batch_data.get("id", "N/A")
        date = self.batch_data.get("date", "N/A")
        
        ttk.Label(info_frame, text=f"Batch ID: {batch_id}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"Date: {date}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"Product Type: {self.product_type.value}").pack(anchor=tk.W)
        
        # Export options
        options_frame = ttk.LabelFrame(main_frame, text="Export Options", padding=10)
        options_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Export format selection
        ttk.Label(options_frame, text="Select export format:").pack(anchor=tk.W, pady=(0, 5))
        
        self.export_format = tk.StringVar(value="json")
        
        formats = [
            ("json", "JSON (Full Data)", "Complete batch data in JSON format"),
            ("csv", "CSV (Tabular)", "Flattened data for spreadsheet import"),
            ("png", "Label Image (PNG)", "Printable label image with QR code"),
            ("report", "Batch Report", "Formatted report with metadata"),
        ]
        
        for value, label, desc in formats:
            frame = ttk.Frame(options_frame)
            frame.pack(fill=tk.X, pady=2)
            
            rb = ttk.Radiobutton(frame, text=label, variable=self.export_format, 
                                value=value)
            rb.pack(side=tk.LEFT)
            
            ttk.Label(frame, text=f" - {desc}", font=("Segoe UI", 8), 
                     foreground="gray").pack(side=tk.LEFT)
        
        # Filename
        filename_frame = ttk.Frame(main_frame)
        filename_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(filename_frame, text="Filename:").pack(side=tk.LEFT)
        
        self.filename_var = tk.StringVar(value=self._suggest_filename())
        ttk.Entry(filename_frame, textvariable=self.filename_var, width=30).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(filename_frame, text="Browse...", command=self._browse_location).pack(side=tk.LEFT)
        
        # Export location
        self.location_var = tk.StringVar(value=self.export_manager.export_dir)
        ttk.Label(main_frame, text="Export to:", font=("Segoe UI", 8)).pack(anchor=tk.W)
        ttk.Label(main_frame, textvariable=self.location_var, font=("Segoe UI", 8), 
                 foreground="gray").pack(anchor=tk.W)
        
        # Button frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_frame, text="Export", command=self._do_export).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, pady=(10, 0))
    
    def _get_batch_name(self) -> str:
        """Get a display name for the batch."""
        name = (self.batch_data.get("perfume_name") or 
                self.batch_data.get("candle_name") or 
                self.batch_data.get("formula_version") or 
                self.batch_data.get("batch_id") or 
                self.batch_data.get("id", "Unknown"))
        return name
    
    def _suggest_filename(self) -> str:
        """Suggest a filename based on batch data."""
        batch_id = self.batch_data.get("batch_id") or self.batch_data.get("id", "batch")
        timestamp = datetime.now().strftime('%Y%m%d')
        return f"{batch_id}_{timestamp}"
    
    def _browse_location(self):
        """Browse for export location."""
        directory = filedialog.askdirectory(
            initialdir=self.location_var.get(),
            title="Select Export Directory"
        )
        if directory:
            self.location_var.set(directory)
            # Update export manager with new directory
            self.export_manager = ExportManager(export_dir=directory)
    
    def _do_export(self):
        """Perform the export."""
        export_format = self.export_format.get()
        filename = self.filename_var.get().strip()
        
        if not filename:
            messagebox.showerror("Error", "Please enter a filename")
            return
        
        try:
            self.status_var.set("Exporting...")
            self.update_idletasks()
            
            if export_format == "json":
                filepath = self._export_json(filename)
            elif export_format == "csv":
                filepath = self._export_csv(filename)
            elif export_format == "png":
                filepath = self._export_png(filename)
            elif export_format == "report":
                filepath = self._export_report(filename)
            else:
                raise ValueError(f"Unknown export format: {export_format}")
            
            self.status_var.set(f"Exported: {filepath}")
            messagebox.showinfo("Success", f"Exported to:\n{filepath}")
            self.destroy()
            
        except Exception as e:
            self.status_var.set(f"Error: {str(e)}")
            messagebox.showerror("Export Error", f"Failed to export:\n{str(e)}")
    
    def _export_json(self, filename: str) -> str:
        """Export as JSON."""
        if not filename.endswith('.json'):
            filename += '.json'
        
        # Enhance with metadata
        data = {
            "export_metadata": {
                "exported_at": datetime.now().isoformat(),
                "product_type": self.product_type.value,
                "export_format": "json"
            },
            "batch_data": self.batch_data
        }
        
        return self.export_manager.export_json(data, filename)
    
    def _export_csv(self, filename: str) -> str:
        """Export as CSV."""
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        # Flatten batch data for CSV
        flat_data = self._flatten_batch_data()
        
        return self.export_manager.export_csv([flat_data], filename)
    
    def _export_png(self, filename: str) -> str:
        """Export label as PNG image."""
        if not filename.endswith('.png'):
            filename += '.png'
        
        try:
            from lab_os.services.label_generator import LabelGenerator
            
            generator = LabelGenerator()
            filepath = generator.generate_label(
                self.batch_data,
                output_path=os.path.join(self.export_manager.export_dir, filename)
            )
            return filepath
        except ImportError as e:
            raise ImportError(f"PNG export requires Pillow and qrcode: {e}")
    
    def _export_report(self, filename: str) -> str:
        """Export as formatted batch report."""
        if not filename.endswith('.json'):
            filename += '.json'
        
        return self.export_manager.export_batch_report(self.batch_data, filename)
    
    def _flatten_batch_data(self) -> Dict[str, Any]:
        """Flatten nested batch data for CSV export."""
        flat = {
            "batch_id": self.batch_data.get("batch_id") or self.batch_data.get("id"),
            "date": self.batch_data.get("date"),
            "product_type": self.product_type.value,
        }
        
        # Add product-specific fields
        if self.product_type == ProductType.PERFUME:
            flat.update({
                "perfume_name": self.batch_data.get("perfume_name"),
                "concentration": self.batch_data.get("concentration"),
                "volume_ml": self.batch_data.get("volume_ml"),
                "operator": self.batch_data.get("operator"),
            })
        elif self.product_type == ProductType.CANDLE:
            flat.update({
                "candle_name": self.batch_data.get("candle_name"),
                "wax_type": self.batch_data.get("wax_type"),
                "fragrance_load": self.batch_data.get("fragrance_load"),
                "operator": self.batch_data.get("operator"),
            })
        elif self.product_type == ProductType.TABLET:
            flat.update({
                "formula_version": self.batch_data.get("formula_version"),
                "quantity": self.batch_data.get("quantity"),
                "weight": self.batch_data.get("weight"),
                "operator": self.batch_data.get("operator"),
            })
        
        return flat


class BatchExportDialog(tk.Toplevel):
    """
    Dialog for exporting multiple batches at once.
    
    Args:
        parent: Parent widget
        batches: List of batch data dictionaries
        product_type: Product type
        title: Dialog title (optional)
    """
    
    def __init__(self, parent, batches: List[Dict[str, Any]], 
                 product_type: ProductType, title: str = "Export Batches"):
        super().__init__(parent)
        
        self.batches = batches
        self.product_type = product_type
        self.title(title)
        
        # Initialize services
        self.export_manager = ExportManager()
        
        # Window setup
        self.geometry("500x500")
        self.minsize(400, 400)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_ui(self):
        """Create the dialog UI."""
        main_frame = ttk.Frame(self, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(
            main_frame, 
            text=f"Export {len(self.batches)} Batches",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor=tk.W, pady=(0, 10))
        
        # Batch list
        list_frame = ttk.LabelFrame(main_frame, text="Batches to Export", padding=5)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Scrollable list
        scroll = ttk.Scrollbar(list_frame)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.batch_list = tk.Listbox(list_frame, yscrollcommand=scroll.set, height=10)
        self.batch_list.pack(fill=tk.BOTH, expand=True)
        scroll.config(command=self.batch_list.yview)
        
        # Populate list
        for batch in self.batches:
            batch_id = batch.get("batch_id") or batch.get("id", "Unknown")
            name = (batch.get("perfume_name") or 
                   batch.get("candle_name") or 
                   batch.get("formula_version", ""))
            display = f"{batch_id}"
            if name:
                display += f" - {name}"
            self.batch_list.insert(tk.END, display)
        
        # Export options
        options_frame = ttk.LabelFrame(main_frame, text="Export Options", padding=10)
        options_frame.pack(fill=tk.X, pady=10)
        
        self.export_format = tk.StringVar(value="csv")
        
        ttk.Radiobutton(options_frame, text="CSV (All batches in one file)", 
                       variable=self.export_format, value="csv").pack(anchor=tk.W)
        ttk.Radiobutton(options_frame, text="JSON (Array of batches)", 
                       variable=self.export_format, value="json").pack(anchor=tk.W)
        ttk.Radiobutton(options_frame, text="Individual JSON files (ZIP)", 
                       variable=self.export_format, value="zip").pack(anchor=tk.W)
        
        # Filename
        filename_frame = ttk.Frame(main_frame)
        filename_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(filename_frame, text="Filename:").pack(side=tk.LEFT)
        
        timestamp = datetime.now().strftime('%Y%m%d')
        self.filename_var = tk.StringVar(value=f"batches_{timestamp}")
        ttk.Entry(filename_frame, textvariable=self.filename_var, width=30).pack(side=tk.LEFT, padx=5)
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_frame, text="Export All", command=self._do_export).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)
        
        # Status
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN).pack(fill=tk.X, pady=(10, 0))
    
    def _do_export(self):
        """Perform the batch export."""
        export_format = self.export_format.get()
        filename = self.filename_var.get().strip()
        
        if not filename:
            messagebox.showerror("Error", "Please enter a filename")
            return
        
        try:
            self.status_var.set("Exporting...")
            self.update_idletasks()
            
            if export_format == "csv":
                filepath = self._export_csv(filename)
            elif export_format == "json":
                filepath = self._export_json(filename)
            elif export_format == "zip":
                filepath = self._export_zip(filename)
            else:
                raise ValueError(f"Unknown format: {export_format}")
            
            self.status_var.set(f"Exported: {filepath}")
            messagebox.showinfo("Success", f"Exported to:\n{filepath}")
            self.destroy()
            
        except Exception as e:
            self.status_var.set(f"Error: {str(e)}")
            messagebox.showerror("Export Error", f"Failed to export:\n{str(e)}")
    
    def _export_csv(self, filename: str) -> str:
        """Export all batches as CSV."""
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        # Flatten all batches
        flat_batches = []
        for batch in self.batches:
            dialog = ExportDialog.__new__(ExportDialog)
            dialog.batch_data = batch
            dialog.product_type = self.product_type
            flat_batches.append(dialog._flatten_batch_data())
        
        return self.export_manager.export_csv(flat_batches, filename)
    
    def _export_json(self, filename: str) -> str:
        """Export all batches as JSON array."""
        if not filename.endswith('.json'):
            filename += '.json'
        
        data = {
            "export_metadata": {
                "exported_at": datetime.now().isoformat(),
                "product_type": self.product_type.value,
                "batch_count": len(self.batches),
                "export_format": "json_array"
            },
            "batches": self.batches
        }
        
        return self.export_manager.export_json(data, filename)
    
    def _export_zip(self, filename: str) -> str:
        """Export as ZIP of individual JSON files."""
        import os
        import zipfile
        import json
        
        if not filename.endswith('.zip'):
            filename += '.zip'
        
        filepath = os.path.join(self.export_manager.export_dir, filename)
        
        with zipfile.ZipFile(filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for batch in self.batches:
                batch_id = batch.get("batch_id") or batch.get("id", "unknown")
                json_data = json.dumps(batch, indent=2, default=str)
                zipf.writestr(f"{batch_id}.json", json_data)
        
        return filepath
