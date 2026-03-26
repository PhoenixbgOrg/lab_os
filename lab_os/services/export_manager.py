# -*- coding: utf-8 -*-
"""
Export management service - handles all data export formats.
"""

import os
import json
import csv
import zipfile
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
from pathlib import Path


class ExportManager:
    """
    Centralized export management.
    
    Supports:
    - JSON export (full data)
    - CSV export (tabular data)
    - ZIP export (bundled configs)
    - Label images (PNG)
    - PDF reports (future)
    """
    
    def __init__(self, export_dir: Optional[str] = None):
        """
        Initialize export manager.
        
        Args:
            export_dir: Directory for exports (defaults to ~/labos_exports)
        """
        if export_dir is None:
            export_dir = os.path.expanduser("~/labos_exports")
        self.export_dir = export_dir
        self._ensure_dir()
    
    def _ensure_dir(self) -> None:
        """Ensure export directory exists."""
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir, mode=0o755)
    
    def export_json(self, 
                    data: Dict[str, Any], 
                    filename: Optional[str] = None,
                    indent: int = 2) -> str:
        """
        Export data to JSON file.
        
        Args:
            data: Data to export
            filename: Optional filename (auto-generated if not provided)
            indent: JSON indentation
            
        Returns:
            Path to exported file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"export_{timestamp}.json"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False, default=str)
        
        return filepath
    
    def export_csv(self,
                   data: List[Dict[str, Any]],
                   filename: Optional[str] = None,
                   fieldnames: Optional[List[str]] = None) -> str:
        """
        Export data to CSV file.
        
        Args:
            data: List of dictionaries to export
            filename: Optional filename
            fieldnames: Optional column order
            
        Returns:
            Path to exported file
        """
        if not data:
            raise ValueError("No data to export")
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"export_{timestamp}.csv"
        
        if fieldnames is None:
            fieldnames = list(data[0].keys())
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        
        return filepath
    
    def export_configs_zip(self, 
                           config_dir: str,
                           filename: Optional[str] = None) -> str:
        """
        Export all configuration files as ZIP.
        
        Args:
            config_dir: Directory containing config files
            filename: Optional filename
            
        Returns:
            Path to exported ZIP file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"labos_backup_{timestamp}.zip"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with zipfile.ZipFile(filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(config_dir):
                for file in files:
                    if file.endswith('.json'):
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, config_dir)
                        zipf.write(file_path, arcname)
        
        return filepath
    
    def export_batch_report(self,
                            batch_data: Dict[str, Any],
                            filename: Optional[str] = None) -> str:
        """
        Export a batch report with full details.
        
        Args:
            batch_data: Batch data dictionary
            filename: Optional filename
            
        Returns:
            Path to exported file
        """
        if filename is None:
            batch_id = batch_data.get("id", "unknown")
            filename = f"batch_report_{batch_id}.json"
        
        # Enhance batch data with metadata
        report = {
            "report_type": "batch",
            "generated_at": datetime.now().isoformat(),
            "batch": batch_data,
        }
        
        return self.export_json(report, filename)
    
    def export_inventory_report(self,
                                inventory_data: Dict[str, Any],
                                filename: Optional[str] = None) -> str:
        """
        Export inventory report.
        
        Args:
            inventory_data: Inventory data
            filename: Optional filename
            
        Returns:
            Path to exported file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"inventory_report_{timestamp}.json"
        
        # Convert items to list for easier processing
        items = inventory_data.get("items", {})
        items_list = [
            {"name": name, **data}
            for name, data in items.items()
        ]
        
        report = {
            "report_type": "inventory",
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_items": len(items_list),
                "low_stock_items": sum(1 for i in items_list if i.get("stock_g", 0) < i.get("min_stock", 0)),
            },
            "items": items_list
        }
        
        return self.export_json(report, filename)
    
    def export_batches_csv(self,
                           batches: List[Dict[str, Any]],
                           filename: Optional[str] = None) -> str:
        """
        Export batches to CSV.
        
        Args:
            batches: List of batch dictionaries
            filename: Optional filename
            
        Returns:
            Path to exported file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"batches_{timestamp}.csv"
        
        # Flatten batch data for CSV
        flat_batches = []
        for batch in batches:
            flat_batch = {
                "id": batch.get("id"),
                "date": batch.get("date"),
                "product_type": batch.get("product_type"),
                "formula_version": batch.get("formula_version"),
                "quantity": batch.get("quantity"),
                "weight": batch.get("weight"),
                "operator": batch.get("operator"),
                "status": batch.get("status"),
                "experimental": batch.get("experimental", False),
            }
            flat_batches.append(flat_batch)
        
        return self.export_csv(flat_batches, filename, [
            "id", "date", "product_type", "formula_version", "quantity",
            "weight", "operator", "status", "experimental"
        ])
    
    def list_exports(self) -> List[Dict[str, Any]]:
        """List all exported files."""
        exports = []
        
        if os.path.exists(self.export_dir):
            for filename in os.listdir(self.export_dir):
                filepath = os.path.join(self.export_dir, filename)
                if os.path.isfile(filepath):
                    stat = os.stat(filepath)
                    exports.append({
                        "filename": filename,
                        "path": filepath,
                        "size": stat.st_size,
                        "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    })
        
        return sorted(exports, key=lambda x: x["created"], reverse=True)
    
    def delete_export(self, filename: str) -> bool:
        """Delete an exported file."""
        filepath = os.path.join(self.export_dir, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False
