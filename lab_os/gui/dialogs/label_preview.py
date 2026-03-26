# -*- coding: utf-8 -*-
"""
Label Preview Dialog
====================
Reusable dialog for previewing, printing, and saving labels.

Features:
- Display generated label image
- Zoom in/out controls
- Print label
- Save to file (PNG, PDF)
- Close/refresh
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, Any, Optional
from io import BytesIO

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from lab_os.services import LabelGenerator
from lab_os.domain import LabelSchemaRegistry
from lab_os.core import ProductType


class LabelPreviewDialog(tk.Toplevel):
    """
    Dialog for previewing and printing product labels.
    
    Args:
        parent: Parent widget
        batch_data: Dictionary of label field values
        product_type: Product type for schema selection
        title: Dialog title (optional)
    """
    
    def __init__(self, parent, batch_data: Dict[str, Any], 
                 product_type: ProductType, title: str = "Label Preview"):
        super().__init__(parent)
        
        self.batch_data = batch_data
        self.product_type = product_type
        self.title(title)
        
        # Initialize services
        self.label_generator = LabelGenerator()
        self.schema = LabelSchemaRegistry.get_schema(product_type)
        
        # Image state
        self.original_image: Optional[Image.Image] = None
        self.display_image: Optional[ImageTk.PhotoImage] = None
        self.zoom_level = 1.0
        
        # Window setup
        self.geometry("600x700")
        self.minsize(400, 500)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        self._generate_preview()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_ui(self):
        """Create the dialog UI."""
        # Main frame
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        product_name = self.batch_data.get(
            "perfume_name", 
            self.batch_data.get("candle_name", 
            self.batch_data.get("tablet_name", "Product"))
        )
        ttk.Label(
            title_frame, 
            text=f"Label Preview: {product_name}",
            font=("Segoe UI", 12, "bold")
        ).pack(side=tk.LEFT)
        
        # Image canvas with scrollbars
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Scrollbars
        h_scroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        v_scroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        
        # Canvas
        self.canvas = tk.Canvas(
            canvas_frame,
            bg="#2a2a2a",
            highlightthickness=1,
            highlightbackground="#555555",
            xscrollcommand=h_scroll.set,
            yscrollcommand=v_scroll.set
        )
        
        self.canvas.grid(row=0, column=0, sticky="nsew")
        h_scroll.grid(row=1, column=0, sticky="ew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        
        h_scroll.config(command=self.canvas.xview)
        v_scroll.config(command=self.canvas.yview)
        
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)
        
        # Zoom controls
        zoom_frame = ttk.Frame(main_frame)
        zoom_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(zoom_frame, text="Zoom:").pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(zoom_frame, text="-", width=3, 
                  command=self._zoom_out).pack(side=tk.LEFT, padx=2)
        
        self.zoom_var = tk.StringVar(value="100%")
        ttk.Label(zoom_frame, textvariable=self.zoom_var, width=8).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(zoom_frame, text="+", width=3,
                  command=self._zoom_in).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(zoom_frame, text="Fit", width=6,
                  command=self._zoom_fit).pack(side=tk.LEFT, padx=(10, 2))
        
        ttk.Button(zoom_frame, text="100%", width=6,
                  command=self._zoom_reset).pack(side=tk.LEFT, padx=2)
        
        # Info frame
        info_frame = ttk.LabelFrame(main_frame, text="Label Information", padding=5)
        info_frame.pack(fill=tk.X, pady=5)
        
        batch_id = self.batch_data.get("batch_id", "N/A")
        date = self.batch_data.get("date", "N/A")
        
        ttk.Label(info_frame, text=f"Batch: {batch_id}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"Date: {date}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"Product Type: {self.product_type.value}").pack(anchor=tk.W)
        
        # Button frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="Print...", command=self._print_label).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Save PNG...", command=self._save_png).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Save PDF...", command=self._save_pdf).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Refresh", command=self._generate_preview).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, pady=(5, 0))
    
    def _generate_preview(self):
        """Generate label image from batch data."""
        if not PIL_AVAILABLE:
            messagebox.showerror(
                "PIL Not Available",
                "PIL (Pillow) is required for label generation.\n"
                "Install with: pip install Pillow"
            )
            return
        
        try:
            self.status_var.set("Generating label...")
            self.update_idletasks()
            
            # Generate label image
            self.original_image = self.label_generator.generate_label(
                batch_data=self.batch_data,
                schema=self.schema
            )
            
            if self.original_image:
                self._update_display()
                self.status_var.set(f"Label generated: {self.original_image.size[0]}x{self.original_image.size[1]} px")
            else:
                self.status_var.set("Failed to generate label")
                messagebox.showerror("Error", "Failed to generate label image")
                
        except Exception as e:
            self.status_var.set(f"Error: {str(e)}")
            messagebox.showerror("Error", f"Failed to generate label:\n{str(e)}")
    
    def _update_display(self):
        """Update canvas with current zoom level."""
        if not self.original_image:
            return
        
        # Calculate new size
        new_width = int(self.original_image.size[0] * self.zoom_level)
        new_height = int(self.original_image.size[1] * self.zoom_level)
        
        # Resize image
        resized = self.original_image.resize((new_width, new_height), Image.LANCZOS)
        
        # Convert to PhotoImage
        self.display_image = ImageTk.PhotoImage(resized)
        
        # Update canvas
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.display_image)
        self.canvas.config(scrollregion=(0, 0, new_width, new_height))
        
        # Update zoom label
        self.zoom_var.set(f"{int(self.zoom_level * 100)}%")
    
    def _zoom_in(self):
        """Zoom in."""
        if self.zoom_level < 3.0:
            self.zoom_level *= 1.25
            self._update_display()
    
    def _zoom_out(self):
        """Zoom out."""
        if self.zoom_level > 0.25:
            self.zoom_level /= 1.25
            self._update_display()
    
    def _zoom_reset(self):
        """Reset zoom to 100%."""
        self.zoom_level = 1.0
        self._update_display()
    
    def _zoom_fit(self):
        """Fit image to canvas."""
        if not self.original_image:
            return
        
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        img_width, img_height = self.original_image.size
        
        # Calculate scale to fit
        scale_w = canvas_width / img_width
        scale_h = canvas_height / img_height
        self.zoom_level = min(scale_w, scale_h) * 0.9  # 90% of fit
        
        self._update_display()
    
    def _print_label(self):
        """Print the label."""
        if not self.original_image:
            messagebox.showwarning("No Image", "Please generate a label first")
            return
        
        try:
            # Save to temporary file and print
            import tempfile
            import os
            
            temp_path = tempfile.mktemp(suffix=".png")
            self.original_image.save(temp_path)
            
            # Platform-specific print
            import platform
            system = platform.system()
            
            if system == "Windows":
                os.startfile(temp_path, "print")
            elif system == "Darwin":  # macOS
                import subprocess
                subprocess.run(["lp", temp_path])
            else:  # Linux
                import subprocess
                subprocess.run(["lp", temp_path])
            
            self.status_var.set("Label sent to printer")
            
        except Exception as e:
            messagebox.showerror("Print Error", f"Failed to print:\n{str(e)}")
            self.status_var.set(f"Print error: {str(e)}")
    
    def _save_png(self):
        """Save label as PNG."""
        if not self.original_image:
            messagebox.showwarning("No Image", "Please generate a label first")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            title="Save Label as PNG"
        )
        
        if filepath:
            try:
                self.original_image.save(filepath, "PNG")
                self.status_var.set(f"Saved: {filepath}")
                messagebox.showinfo("Success", f"Label saved to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save:\n{str(e)}")
    
    def _save_pdf(self):
        """Save label as PDF."""
        if not self.original_image:
            messagebox.showwarning("No Image", "Please generate a label first")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Save Label as PDF"
        )
        
        if filepath:
            try:
                # Convert image to PDF
                if self.original_image.mode == 'RGBA':
                    # Convert RGBA to RGB for PDF
                    rgb_image = Image.new('RGB', self.original_image.size, (255, 255, 255))
                    rgb_image.paste(self.original_image, mask=self.original_image.split()[3])
                    rgb_image.save(filepath, "PDF", resolution=300.0)
                else:
                    self.original_image.save(filepath, "PDF", resolution=300.0)
                
                self.status_var.set(f"Saved: {filepath}")
                messagebox.showinfo("Success", f"Label saved to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save:\n{str(e)}")
