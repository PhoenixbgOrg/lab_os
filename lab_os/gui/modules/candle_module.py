# -*- coding: utf-8 -*-
"""
Candle Module GUI
=================
Serious candle production module with:
- Formula editor with wax/wick/vessel selection
- Batch calculator with fragrance load calculations
- Workflow tracking with temperature logging
- Cure monitoring
- QC recording
- Label generation
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import Optional, Dict, List, Any
from datetime import datetime

from lab_os.gui.base_module import BaseModule
from lab_os.gui.dialogs import LabelPreviewDialog, ExportDialog
from lab_os.services.candle_service import CandleService, get_candle_service
from lab_os.domain.candle_models import (
    WaxType, WickType, VesselType, CandleWorkflowStage,
    CandleFormula, CandleBatch, calculate_fragrance_weights
)
from lab_os.core import ProductType


class FormulaEditor(ttk.Frame):
    """Formula editor for candle recipes."""
    
    def __init__(self, parent, service: CandleService, **kwargs):
        super().__init__(parent, **kwargs)
        self.service = service
        
        self._create_ui()
    
    def _create_ui(self):
        """Create the formula editor UI."""
        # Left side: Formula input
        input_frame = ttk.LabelFrame(self, text="Formula Definition", padding=10)
        input_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Formula name
        name_frame = ttk.Frame(input_frame)
        name_frame.pack(fill=tk.X, pady=2)
        ttk.Label(name_frame, text="Name:").pack(side=tk.LEFT)
        self.name_var = tk.StringVar()
        ttk.Entry(name_frame, textvariable=self.name_var, width=30).pack(side=tk.LEFT, padx=5)
        
        # Wax type
        wax_frame = ttk.Frame(input_frame)
        wax_frame.pack(fill=tk.X, pady=2)
        ttk.Label(wax_frame, text="Wax Type:").pack(side=tk.LEFT)
        self.wax_var = tk.StringVar(value=WaxType.SOY_GOLDEN_464.name)
        wax_combo = ttk.Combobox(
            wax_frame, 
            textvariable=self.wax_var,
            values=[w.name for w in WaxType],
            width=25,
            state="readonly"
        )
        wax_combo.pack(side=tk.LEFT, padx=5)
        wax_combo.bind("<<ComboboxSelected>>", self._on_wax_changed)
        
        # Fragrance
        frag_frame = ttk.Frame(input_frame)
        frag_frame.pack(fill=tk.X, pady=2)
        ttk.Label(frag_frame, text="Fragrance:").pack(side=tk.LEFT)
        self.fragrance_var = tk.StringVar(value="Lavender")
        ttk.Entry(frag_frame, textvariable=self.fragrance_var, width=20).pack(side=tk.LEFT, padx=5)
        
        # Fragrance load
        load_frame = ttk.Frame(input_frame)
        load_frame.pack(fill=tk.X, pady=2)
        ttk.Label(load_frame, text="FO Load (%):").pack(side=tk.LEFT)
        self.load_var = tk.StringVar(value="8")
        load_spin = ttk.Spinbox(load_frame, from_=0, to=15, textvariable=self.load_var, width=5)
        load_spin.pack(side=tk.LEFT, padx=5)
        self.load_range_var = tk.StringVar(value="Range: 6-10%")
        ttk.Label(load_frame, textvariable=self.load_range_var).pack(side=tk.LEFT, padx=5)
        
        # Wick type
        wick_frame = ttk.Frame(input_frame)
        wick_frame.pack(fill=tk.X, pady=2)
        ttk.Label(wick_frame, text="Wick Type:").pack(side=tk.LEFT)
        self.wick_var = tk.StringVar()
        self.wick_combo = ttk.Combobox(
            wick_frame, 
            textvariable=self.wick_var,
            values=[w.name for w in WickType],
            width=20,
            state="readonly"
        )
        self.wick_combo.pack(side=tk.LEFT, padx=5)
        
        # Vessel type
        vessel_frame = ttk.Frame(input_frame)
        vessel_frame.pack(fill=tk.X, pady=2)
        ttk.Label(vessel_frame, text="Vessel:").pack(side=tk.LEFT)
        self.vessel_var = tk.StringVar(value=VesselType.JAR_8_OZ.name)
        vessel_combo = ttk.Combobox(
            vessel_frame, 
            textvariable=self.vessel_var,
            values=[v.name for v in VesselType],
            width=20,
            state="readonly"
        )
        vessel_combo.pack(side=tk.LEFT, padx=5)
        vessel_combo.bind("<<ComboboxSelected>>", self._on_vessel_changed)
        
        # Target weight
        weight_frame = ttk.Frame(input_frame)
        weight_frame.pack(fill=tk.X, pady=2)
        ttk.Label(weight_frame, text="Target Weight (g):").pack(side=tk.LEFT)
        self.weight_var = tk.StringVar(value="200")
        ttk.Entry(weight_frame, textvariable=self.weight_var, width=8).pack(side=tk.LEFT, padx=5)
        
        # Vessel count
        count_frame = ttk.Frame(input_frame)
        count_frame.pack(fill=tk.X, pady=2)
        ttk.Label(count_frame, text="# of Candles:").pack(side=tk.LEFT)
        self.count_var = tk.StringVar(value="6")
        ttk.Entry(count_frame, textvariable=self.count_var, width=8).pack(side=tk.LEFT, padx=5)
        
        # Description
        ttk.Label(input_frame, text="Description:").pack(anchor=tk.W, pady=(10, 2))
        self.desc_text = scrolledtext.ScrolledText(
            input_frame, 
            width=30, 
            height=4,
            wrap=tk.WORD
        )
        self.desc_text.pack(fill=tk.X, pady=5)
        
        # Buttons
        btn_frame = ttk.Frame(input_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="Load Example", command=self._load_example).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Calculate", command=self._calculate).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Save Formula", command=self._save_formula).pack(side=tk.LEFT, padx=5)
        
        # Right side: Preview
        preview_frame = ttk.LabelFrame(self, text="Batch Calculation", padding=10)
        preview_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.calc_text = scrolledtext.ScrolledText(
            preview_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            height=25
        )
        self.calc_text.pack(fill=tk.BOTH, expand=True)
        
        # Initialize
        self._on_wax_changed()
        self._on_vessel_changed()
    
    def _on_wax_changed(self, event=None):
        """Handle wax type change."""
        wax_name = self.wax_var.get()
        try:
            wax = WaxType[wax_name]
            self.load_range_var.set(f"Range: {wax.min_fragrance_percent}-{wax.max_fragrance_percent}%")
        except KeyError:
            pass
    
    def _on_vessel_changed(self, event=None):
        """Handle vessel change - update wick recommendations."""
        vessel_name = self.vessel_var.get()
        try:
            vessel = VesselType[vessel_name]
            if vessel.diameter_in > 0:
                recommendations = self.service.recommend_wicks_for_vessel(vessel.diameter_in)
                if recommendations:
                    # Update wick combo with recommendations first
                    wick_names = [w.name for w in recommendations] + [w.name for w in WickType if w not in recommendations]
                    self.wick_combo['values'] = wick_names
                    self.wick_var.set(recommendations[0].name)
        except KeyError:
            pass
    
    def _load_example(self):
        """Load an example formula."""
        self.name_var.set("Lavender Dreams")
        self.wax_var.set(WaxType.SOY_GOLDEN_464.name)
        self.fragrance_var.set("Lavender Essential Oil")
        self.load_var.set("8")
        self.wick_var.set(WickType.CD_8.name)
        self.vessel_var.set(VesselType.JAR_8_OZ.name)
        self.weight_var.set("200")
        self.count_var.set("6")
        self.desc_text.delete("1.0", tk.END)
        self.desc_text.insert("1.0", "Relaxing lavender scent in natural soy wax")
        self._on_wax_changed()
        self._calculate()
    
    def _calculate(self):
        """Calculate batch weights."""
        try:
            wax = WaxType[self.wax_var.get()]
            wick = WickType[self.wick_var.get()] if self.wick_var.get() else None
            vessel = VesselType[self.vessel_var.get()] if self.vessel_var.get() else None
            
            formula = CandleFormula(
                name=self.name_var.get() or "Unnamed",
                wax_type=wax,
                fragrance_load_percent=float(self.load_var.get()),
                fragrance_name=self.fragrance_var.get(),
                wick_type=wick,
                vessel_type=vessel,
                target_weight_g=float(self.weight_var.get()),
                vessel_count=int(self.count_var.get()),
                description=self.desc_text.get("1.0", tk.END).strip()
            )
            
            calc = self.service.calculate_batch(formula)
            validation = self.service.validate_formula(formula)
            
            # Display results
            self.calc_text.delete("1.0", tk.END)
            
            self.calc_text.insert(tk.END, "═" * 40 + "\n")
            self.calc_text.insert(tk.END, f"  {formula.name.upper()}\n")
            self.calc_text.insert(tk.END, "═" * 40 + "\n\n")
            
            self.calc_text.insert(tk.END, "FORMULA SPECIFICATIONS\n")
            self.calc_text.insert(tk.END, "─" * 30 + "\n")
            self.calc_text.insert(tk.END, f"Wax: {wax.display_name}\n")
            self.calc_text.insert(tk.END, f"Fragrance: {formula.fragrance_name}\n")
            self.calc_text.insert(tk.END, f"FO Load: {formula.fragrance_load_percent}%\n")
            self.calc_text.insert(tk.END, f"Wick: {wick.display_name if wick else 'Not set'}\n")
            self.calc_text.insert(tk.END, f"Vessel: {vessel.display_name if vessel else 'Not set'}\n\n")
            
            self.calc_text.insert(tk.END, "BATCH CALCULATION\n")
            self.calc_text.insert(tk.END, "─" * 30 + "\n")
            self.calc_text.insert(tk.END, f"Number of Candles: {formula.vessel_count}\n")
            self.calc_text.insert(tk.END, f"Target per Candle: {formula.target_weight_g:.0f}g\n")
            self.calc_text.insert(tk.END, f"\nTotal Wax Needed: {calc.wax_weight_g:.1f}g\n")
            self.calc_text.insert(tk.END, f"Total Fragrance Oil: {calc.fragrance_weight_g:.1f}g\n")
            self.calc_text.insert(tk.END, f"Grand Total: {calc.total_weight_g:.1f}g\n\n")
            
            self.calc_text.insert(tk.END, "PER CANDLE\n")
            self.calc_text.insert(tk.END, "─" * 30 + "\n")
            self.calc_text.insert(tk.END, f"Wax: {calc.per_candle_wax_g:.1f}g\n")
            self.calc_text.insert(tk.END, f"Fragrance: {calc.per_candle_fragrance_g:.1f}g\n")
            self.calc_text.insert(tk.END, f"Total: {formula.target_weight_g:.1f}g\n\n")
            
            self.calc_text.insert(tk.END, "PRODUCTION GUIDANCE\n")
            self.calc_text.insert(tk.END, "─" * 30 + "\n")
            self.calc_text.insert(tk.END, f"Melt Temperature: {wax.melt_temp_f}°F\n")
            self.calc_text.insert(tk.END, f"Pour Temperature: {wax.pour_temp_f}°F\n")
            self.calc_text.insert(tk.END, f"Cure Time: {calc.cure_days} days\n")
            self.calc_text.insert(tk.END, f"Est. Burn Time: ~{calc.estimated_burn_time_hours} hours\n\n")
            
            if calc.recommended_wicks:
                self.calc_text.insert(tk.END, "WICK RECOMMENDATIONS\n")
                self.calc_text.insert(tk.END, "─" * 30 + "\n")
                for i, w in enumerate(calc.recommended_wicks[:3], 1):
                    self.calc_text.insert(tk.END, f"{i}. {w.display_name}\n")
                self.calc_text.insert(tk.END, "\n")
            
            if validation.errors:
                self.calc_text.insert(tk.END, "⚠️ ERRORS\n")
                self.calc_text.insert(tk.END, "─" * 30 + "\n")
                for e in validation.errors:
                    self.calc_text.insert(tk.END, f"• {e}\n")
                self.calc_text.insert(tk.END, "\n")
            
            if validation.warnings:
                self.calc_text.insert(tk.END, "⚡ WARNINGS\n")
                self.calc_text.insert(tk.END, "─" * 30 + "\n")
                for w in validation.warnings:
                    self.calc_text.insert(tk.END, f"• {w}\n")
            
        except Exception as e:
            self.calc_text.delete("1.0", tk.END)
            self.calc_text.insert(tk.END, f"Error: {str(e)}\n")
    
    def _save_formula(self):
        """Save the current formula."""
        try:
            wax = WaxType[self.wax_var.get()]
            wick = WickType[self.wick_var.get()] if self.wick_var.get() else None
            vessel = VesselType[self.vessel_var.get()] if self.vessel_var.get() else None
            
            formula, validation = self.service.create_formula(
                name=self.name_var.get() or f"Formula {datetime.now().strftime('%H%M%S')}",
                wax_type=wax,
                fragrance_load_percent=float(self.load_var.get()),
                fragrance_name=self.fragrance_var.get(),
                wick_type=wick,
                vessel_type=vessel,
                target_weight_g=float(self.weight_var.get()),
                vessel_count=int(self.count_var.get()),
                description=self.desc_text.get("1.0", tk.END).strip()
            )
            
            if validation.is_valid:
                messagebox.showinfo("Success", f"Formula '{formula.name}' saved!")
            else:
                messagebox.showwarning("Validation Issues", "\n".join(validation.warnings))
                
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def get_formula_data(self) -> Optional[Dict]:
        """Get formula data for batch creation."""
        name = self.name_var.get().strip()
        if not name:
            return None
        
        try:
            return {
                "name": name,
                "wax_type": WaxType[self.wax_var.get()],
                "fragrance_load_percent": float(self.load_var.get()),
                "fragrance_name": self.fragrance_var.get(),
                "wick_type": WickType[self.wick_var.get()] if self.wick_var.get() else None,
                "vessel_type": VesselType[self.vessel_var.get()] if self.vessel_var.get() else None,
                "target_weight_g": float(self.weight_var.get()),
                "vessel_count": int(self.count_var.get()),
            }
        except (KeyError, ValueError):
            return None


class BatchManager(ttk.Frame):
    """Batch management with workflow tracking."""
    
    def __init__(self, parent, service: CandleService, **kwargs):
        super().__init__(parent, **kwargs)
        self.service = service
        self.selected_batch: Optional[str] = None
        
        self._create_ui()
    
    def _create_ui(self):
        """Create batch manager UI."""
        # Left: Batch list
        list_frame = ttk.LabelFrame(self, text="Batches", padding=5)
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        self.batch_list = ttk.Treeview(
            list_frame,
            columns=("ID", "Formula", "Stage", "Days"),
            show="headings",
            height=15
        )
        self.batch_list.heading("ID", text="Batch ID")
        self.batch_list.heading("Formula", text="Formula")
        self.batch_list.heading("Stage", text="Stage")
        self.batch_list.heading("Days", text="Days")
        self.batch_list.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(
            list_frame,
            text="Refresh",
            command=self._refresh_batches
        ).pack(fill=tk.X, pady=5)
        
        # Right: Batch details
        details_frame = ttk.LabelFrame(self, text="Batch Details", padding=10)
        details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Details notebook
        self.details_notebook = ttk.Notebook(details_frame)
        self.details_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Status tab
        status_frame = ttk.Frame(self.details_notebook)
        self.details_notebook.add(status_frame, text="Status")
        
        self.status_text = scrolledtext.ScrolledText(
            status_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            height=15
        )
        self.status_text.pack(fill=tk.BOTH, expand=True)
        
        # Temperature tab
        temp_frame = ttk.Frame(self.details_notebook)
        self.details_notebook.add(temp_frame, text="Temperatures")
        
        ttk.Label(temp_frame, text="Melt Temperature (°F):").pack(anchor=tk.W, pady=2)
        self.melt_temp_var = tk.StringVar()
        ttk.Entry(temp_frame, textvariable=self.melt_temp_var, width=10).pack(anchor=tk.W)
        
        ttk.Label(temp_frame, text="Pour Temperature (°F):").pack(anchor=tk.W, pady=2)
        self.pour_temp_var = tk.StringVar()
        ttk.Entry(temp_frame, textvariable=self.pour_temp_var, width=10).pack(anchor=tk.W)
        
        ttk.Label(temp_frame, text="Room Temperature (°F):").pack(anchor=tk.W, pady=2)
        self.room_temp_var = tk.StringVar()
        ttk.Entry(temp_frame, textvariable=self.room_temp_var, width=10).pack(anchor=tk.W)
        
        ttk.Button(temp_frame, text="Record Temperatures", command=self._record_temps).pack(anchor=tk.W, pady=10)
        
        # Cure tab
        cure_frame = ttk.Frame(self.details_notebook)
        self.details_notebook.add(cure_frame, text="Cure")
        
        self.cure_text = scrolledtext.ScrolledText(
            cure_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10)
        )
        self.cure_text.pack(fill=tk.BOTH, expand=True)
        
        # Controls
        controls_frame = ttk.Frame(details_frame)
        controls_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            controls_frame,
            text="Advance Stage",
            command=self._advance_stage
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            controls_frame,
            text="Record QC",
            command=self._record_qc
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            controls_frame,
            text="Start Cure",
            command=self._start_cure
        ).pack(side=tk.LEFT, padx=5)
        
        # Bind selection
        self.batch_list.bind("<<TreeviewSelect>>", self._on_batch_select)
    
    def _refresh_batches(self):
        """Refresh batch list."""
        for item in self.batch_list.get_children():
            self.batch_list.delete(item)
        
        for batch_id, batch in self.service.batches.items():
            self.batch_list.insert(
                "",
                tk.END,
                values=(
                    batch_id,
                    batch.formula.name,
                    batch.current_stage.display_name,
                    batch.days_in_production
                )
            )
    
    def _on_batch_select(self, event):
        """Handle batch selection."""
        selection = self.batch_list.selection()
        if not selection:
            return
        
        item = self.batch_list.item(selection[0])
        batch_id = item["values"][0]
        self.selected_batch = batch_id
        
        self._show_batch_details(batch_id)
    
    def _show_batch_details(self, batch_id: str):
        """Display batch details."""
        status = self.service.get_batch_status(batch_id)
        if not status:
            return
        
        # Status tab
        self.status_text.delete("1.0", tk.END)
        
        self.status_text.insert(tk.END, f"Batch: {status['batch_id']}\n")
        self.status_text.insert(tk.END, f"Formula: {status['formula_name']}\n")
        self.status_text.insert(tk.END, f"Current Stage: {status['current_stage']}\n")
        self.status_text.insert(tk.END, f"Description: {status['stage_description']}\n")
        self.status_text.insert(tk.END, f"Days in Production: {status['days_in_production']}\n\n")
        
        calc = status['calculations']
        self.status_text.insert(tk.END, "─" * 30 + "\n")
        self.status_text.insert(tk.END, "BATCH CALCULATION\n")
        self.status_text.insert(tk.END, f"Wax: {calc['wax_weight_g']:.1f}g\n")
        self.status_text.insert(tk.END, f"Fragrance: {calc['fragrance_weight_g']:.1f}g\n")
        self.status_text.insert(tk.END, f"Total: {calc['total_weight_g']:.1f}g\n")
        self.status_text.insert(tk.END, f"Est. Burn Time: ~{calc['estimated_burn_time_hours']} hours\n")
        self.status_text.insert(tk.END, f"Cure Time: {calc['cure_days']} days\n")
        self.status_text.insert(tk.END, f"Pour Temp: {calc['recommended_pour_temp_f']}°F\n\n")
        
        # Cure tab
        self.cure_text.delete("1.0", tk.END)
        cure = status['cure']
        self.cure_text.insert(tk.END, "CURE STATUS\n")
        self.cure_text.insert(tk.END, "─" * 30 + "\n")
        self.cure_text.insert(tk.END, f"Progress: {cure['progress_percent']:.0f}%\n")
        self.cure_text.insert(tk.END, f"Days Remaining: {cure['days_remaining']}\n")
        self.cure_text.insert(tk.END, f"Expected Days: {cure['expected_days']}\n")
        self.cure_text.insert(tk.END, f"Complete: {'Yes' if cure['is_complete'] else 'No'}\n")
        self.cure_text.insert(tk.END, f"Can Burn: {'Yes' if status['can_burn'] else 'No'}\n")
        self.cure_text.insert(tk.END, f"\nStatus: {cure['status_text']}\n")
    
    def _record_temps(self):
        """Record temperatures for batch."""
        if not self.selected_batch:
            messagebox.showwarning("No Selection", "Please select a batch first")
            return
        
        try:
            melt = float(self.melt_temp_var.get()) if self.melt_temp_var.get() else None
            pour = float(self.pour_temp_var.get()) if self.pour_temp_var.get() else None
            room = float(self.room_temp_var.get()) if self.room_temp_var.get() else None
            
            self.service.record_temperatures(self.selected_batch, melt, pour, room)
            messagebox.showinfo("Success", "Temperatures recorded!")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid temperature values")
    
    def _advance_stage(self):
        """Advance batch to next stage."""
        if not self.selected_batch:
            messagebox.showwarning("No Selection", "Please select a batch first")
            return
        
        self.service.advance_workflow(self.selected_batch)
        self._refresh_batches()
        self._show_batch_details(self.selected_batch)
    
    def _start_cure(self):
        """Start cure for batch."""
        if not self.selected_batch:
            messagebox.showwarning("No Selection", "Please select a batch first")
            return
        
        batch = self.service.get_batch(self.selected_batch)
        if batch and batch.start_cure():
            messagebox.showinfo("Success", "Cure started!")
            self._show_batch_details(self.selected_batch)
        else:
            messagebox.showwarning("Cannot Start", "Batch must reach 'Cool/Set' stage first")
    
    def _record_qc(self):
        """Open QC dialog."""
        if not self.selected_batch:
            messagebox.showwarning("No Selection", "Please select a batch first")
            return
        
        dialog = QCDialog(self, self.service, self.selected_batch)
        dialog.grab_set()
    
    def add_batch(self, batch: CandleBatch):
        """Add a batch to the display."""
        self._refresh_batches()


class QCDialog(tk.Toplevel):
    """Dialog for recording QC results."""
    
    def __init__(self, parent, service: CandleService, batch_id: str):
        super().__init__(parent)
        self.service = service
        self.batch_id = batch_id
        
        self.title("Record QC")
        self.geometry("400x500")
        
        self._create_ui()
    
    def _create_ui(self):
        """Create QC dialog UI."""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Quality Control", font=("Segoe UI", 12, "bold")).pack(pady=10)
        
        # Pass/Fail
        self.passed_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="QC Passed", variable=self.passed_var).pack(anchor=tk.W, pady=5)
        
        # Hot throw
        ttk.Label(frame, text="Hot Throw Score (1-5):").pack(anchor=tk.W, pady=2)
        self.hot_throw_var = tk.IntVar(value=3)
        ttk.Scale(frame, from_=1, to=5, variable=self.hot_throw_var, orient=tk.HORIZONTAL, length=200).pack(anchor=tk.W)
        
        # Cold throw
        ttk.Label(frame, text="Cold Throw Score (1-5):").pack(anchor=tk.W, pady=2)
        self.cold_throw_var = tk.IntVar(value=3)
        ttk.Scale(frame, from_=1, to=5, variable=self.cold_throw_var, orient=tk.HORIZONTAL, length=200).pack(anchor=tk.W)
        
        # Inspector
        ttk.Label(frame, text="Inspector:").pack(anchor=tk.W, pady=2)
        self.inspector_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.inspector_var, width=20).pack(anchor=tk.W)
        
        # Notes
        ttk.Label(frame, text="Notes:").pack(anchor=tk.W, pady=(20, 5))
        self.notes_text = scrolledtext.ScrolledText(frame, height=5, wrap=tk.WORD)
        self.notes_text.pack(fill=tk.X)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(btn_frame, text="Save", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)
    
    def _save(self):
        """Save QC results."""
        self.service.record_qc(
            self.batch_id,
            passed=self.passed_var.get(),
            notes=self.notes_text.get("1.0", tk.END).strip(),
            inspector=self.inspector_var.get(),
            hot_throw=self.hot_throw_var.get(),
            cold_throw=self.cold_throw_var.get()
        )
        self.destroy()


class FormulaBrowser(ttk.Frame):
    """Browser for saved formulas."""
    
    def __init__(self, parent, service: CandleService, **kwargs):
        super().__init__(parent, **kwargs)
        self.service = service
        
        self._create_ui()
    
    def _create_ui(self):
        """Create formula browser UI."""
        # Formula list
        list_frame = ttk.LabelFrame(self, text="Saved Formulas", padding=5)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.formula_list = ttk.Treeview(
            list_frame,
            columns=("Name", "Wax", "FO Load", "Vessels"),
            show="headings"
        )
        self.formula_list.heading("Name", text="Name")
        self.formula_list.heading("Wax", text="Wax Type")
        self.formula_list.heading("FO Load", text="FO Load")
        self.formula_list.heading("Vessels", text="Vessels")
        self.formula_list.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(list_frame, text="Refresh", command=self._load_formulas).pack(fill=tk.X, pady=5)
        
        # Details
        details_frame = ttk.LabelFrame(self, text="Formula Details", padding=5)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.details_text = scrolledtext.ScrolledText(
            details_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10)
        )
        self.details_text.pack(fill=tk.BOTH, expand=True)
        
        # Load formulas
        self._load_formulas()
        
        # Bind selection
        self.formula_list.bind("<<TreeviewSelect>>", self._on_select)
    
    def _load_formulas(self):
        """Load formulas into list."""
        for item in self.formula_list.get_children():
            self.formula_list.delete(item)
        
        for formula in self.service.get_all_formulas():
            self.formula_list.insert(
                "",
                tk.END,
                values=(
                    formula.name,
                    formula.wax_type.display_name,
                    f"{formula.fragrance_load_percent}%",
                    formula.vessel_count
                )
            )
    
    def _on_select(self, event):
        """Handle formula selection."""
        selection = self.formula_list.selection()
        if not selection:
            return
        
        item = self.formula_list.item(selection[0])
        formula_name = item["values"][0]
        
        formula = self.service.get_formula(formula_name)
        if not formula:
            return
        
        calc = self.service.calculate_batch(formula)
        
        self.details_text.delete("1.0", tk.END)
        
        self.details_text.insert(tk.END, f"Formula: {formula.name}\n")
        self.details_text.insert(tk.END, f"Description: {formula.description}\n\n")
        
        self.details_text.insert(tk.END, "SPECIFICATIONS\n")
        self.details_text.insert(tk.END, "─" * 30 + "\n")
        self.details_text.insert(tk.END, f"Wax: {formula.wax_type.display_name}\n")
        self.details_text.insert(tk.END, f"Fragrance: {formula.fragrance_name}\n")
        self.details_text.insert(tk.END, f"FO Load: {formula.fragrance_load_percent}%\n")
        self.details_text.insert(tk.END, f"Wick: {formula.wick_type.display_name if formula.wick_type else 'Not set'}\n")
        self.details_text.insert(tk.END, f"Vessel: {formula.vessel_type.display_name if formula.vessel_type else 'Not set'}\n\n")
        
        self.details_text.insert(tk.END, "BATCH CALCULATION\n")
        self.details_text.insert(tk.END, "─" * 30 + "\n")
        self.details_text.insert(tk.END, f"Wax: {calc.wax_weight_g:.1f}g\n")
        self.details_text.insert(tk.END, f"Fragrance: {calc.fragrance_weight_g:.1f}g\n")
        self.details_text.insert(tk.END, f"Total: {calc.total_weight_g:.1f}g\n")
        self.details_text.insert(tk.END, f"Est. Burn: ~{calc.estimated_burn_time_hours} hours\n")
        self.details_text.insert(tk.END, f"Cure Time: {calc.cure_days} days\n")


class CandleModule(BaseModule):
    """
    Main candle production module.
    
    Features:
    - Formula editor with wax/wick/vessel selection
    - Batch calculator with fragrance load calculations
    - Workflow tracking with temperature logging
    - Cure monitoring
    - QC recording
    """
    
    MODULE_NAME = "Candles"
    MODULE_ICON = "🕯️"
    MODULE_DESCRIPTION = "Candle production and workflow management"
    
    def __init__(self, parent, context, **kwargs):
        self.service = get_candle_service()
        super().__init__(parent, context, **kwargs)
    
    def _create_content(self) -> None:
        """Create main content area - calls _create_ui for module content."""
        self.content = tk.Frame(self, bg=self.cget("bg"))
        self.content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self._create_ui()

    def _create_ui(self):
        """Create the candle module UI."""
        # Toolbar
        toolbar = ttk.Frame(self.content)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(
            toolbar,
            text="New Formula",
            command=self._new_formula
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            toolbar,
            text="Create Batch",
            command=self._create_batch
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            toolbar,
            text="Generate Label",
            command=self._generate_label
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            toolbar,
            text="Export Batch",
            command=self._export_batch
        ).pack(side=tk.LEFT, padx=5)
        
        # Main notebook
        self.notebook = ttk.Notebook(self.content)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Formula editor tab
        self.formula_editor = FormulaEditor(self.notebook, self.service)
        self.notebook.add(self.formula_editor, text="Formula Editor")
        
        # Batch manager tab
        self.batch_manager = BatchManager(self.notebook, self.service)
        self.notebook.add(self.batch_manager, text="Batch Management")
        
        # Formula browser tab
        self.formula_browser = FormulaBrowser(self.notebook, self.service)
        self.notebook.add(self.formula_browser, text="Saved Formulas")
    
    def _new_formula(self):
        """Clear formula editor for new formula."""
        self.notebook.select(self.formula_editor)
    
    def _create_batch(self):
        """Create batch from current formula."""
        formula_data = self.formula_editor.get_formula_data()
        if not formula_data:
            messagebox.showwarning("Invalid Formula", "Please enter a formula name")
            return
        
        # Create formula
        formula, validation = self.service.create_formula(**formula_data)
        
        if not validation.is_valid:
            messagebox.showerror("Formula Error", "\n".join(validation.errors))
            return
        
        if validation.warnings:
            if not messagebox.askyesno("Warnings", "\n".join(validation.warnings) + "\n\nContinue anyway?"):
                return
        
        # Generate batch ID
        batch_id = f"CAN-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        # Create batch
        batch = self.service.create_batch(
            batch_id=batch_id,
            formula=formula,
            operator=""
        )
        
        # Update batch manager
        self.batch_manager.add_batch(batch)
        self.notebook.select(self.batch_manager)
        
        messagebox.showinfo("Batch Created", f"Batch {batch_id} created successfully!\n\n"
                          f"Wax needed: {formula.wax_weight_g:.1f}g\n"
                          f"Fragrance needed: {formula.fragrance_weight_g:.1f}g")
    
    def _generate_label(self):
        """Generate label for selected batch."""
        # Get selected batch from batch manager
        selected = self.batch_manager.selected_batch
        if not selected:
            messagebox.showwarning("No Selection", "Please select a batch from the Batch Management tab first")
            self.notebook.select(self.batch_manager)
            return
        
        # Get batch data
        batch = self.service.get_batch(selected)
        if not batch:
            messagebox.showerror("Error", f"Could not find batch {selected}")
            return
        
        # Convert batch to label data format
        batch_data = self._batch_to_label_data(batch)
        
        # Open label preview dialog
        try:
            dialog = LabelPreviewDialog(
                parent=self,
                batch_data=batch_data,
                product_type=ProductType.CANDLE,
                title=f"Label Preview - {batch.formula.name}"
            )
            dialog.wait_window()
        except Exception as e:
            messagebox.showerror("Label Error", f"Failed to generate label:\n{str(e)}")
    
    def _batch_to_label_data(self, batch: CandleBatch) -> Dict[str, Any]:
        """Convert CandleBatch to label data dictionary."""
        formula = batch.formula
        calc = self.service.calculate_batch(formula)
        
        # Get cure status
        cure_status = ""
        if batch.cure_record:
            cure_status = batch.cure_record.status_text
        
        # Get pour date
        pour_date = batch.pour_time.strftime("%Y-%m-%d") if batch.pour_time else batch.created_at.strftime("%Y-%m-%d")
        
        return {
            "batch_id": batch.batch_id,
            "date": batch.created_at.strftime("%Y-%m-%d %H:%M"),
            "product_type": ProductType.CANDLE.value,
            
            # Brand & Product
            "brand_name": "Atelier Candles",
            "candle_name": formula.name,
            "fragrance_name": formula.fragrance_name,
            
            # Specifications
            "wax_type": formula.wax_type.display_name if formula.wax_type else "",
            "wax_blend_ratio": "",
            "net_weight": f"{formula.target_weight_g:.0f}",
            "vessel_size": formula.vessel_type.display_name if formula.vessel_type else "",
            "wick_type": formula.wick_type.display_name if formula.wick_type else "",
            
            # Fragrance
            "fragrance_name_detail": formula.fragrance_name,
            "fragrance_family": "",
            "fragrance_load": f"{formula.fragrance_load_percent:.0f}",
            "scent_notes": "",
            
            # Batch & Production
            "pour_date": pour_date,
            "operator": batch.operator or "",
            "cure_status": cure_status,
            
            # Burn Info
            "estimated_burn_time": str(formula.estimated_burn_time_hours) if hasattr(formula, 'estimated_burn_time_hours') else str(calc.estimated_burn_time_hours),
            "first_burn_instruction": "Оставете да гори 2-3 часа за първи път",
            
            # Company
            "company_name": "Atelier Candles",
            "company_website": "",
            "made_in": "Bulgaria",
            
            # QC
            "qc_passed": batch.qc_passed,
            "qc_date": batch.qc_date.strftime("%Y-%m-%d") if batch.qc_date else "",
            "qc_inspector": batch.qc_inspector or "",
            "hot_throw_score": batch.hot_throw_score if hasattr(batch, 'hot_throw_score') else "",
            "cold_throw_score": batch.cold_throw_score if hasattr(batch, 'cold_throw_score') else "",
        }
    
    def _export_batch(self):
        """Export selected batch data."""
        # Get selected batch from batch manager
        selected = self.batch_manager.selected_batch
        if not selected:
            messagebox.showwarning("No Selection", "Please select a batch from the Batch Management tab first")
            self.notebook.select(self.batch_manager)
            return
        
        # Get batch data
        batch = self.service.get_batch(selected)
        if not batch:
            messagebox.showerror("Error", f"Could not find batch {selected}")
            return
        
        # Convert to export format
        batch_data = self._batch_to_export_data(batch)
        
        # Open export dialog
        try:
            dialog = ExportDialog(
                parent=self,
                batch_data=batch_data,
                product_type=ProductType.CANDLE,
                title=f"Export Batch - {batch.formula.name}"
            )
            dialog.wait_window()
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to open export dialog:\n{str(e)}")
    
    def _batch_to_export_data(self, batch: CandleBatch) -> Dict[str, Any]:
        """Convert CandleBatch to export data dictionary."""
        formula = batch.formula
        calc = self.service.calculate_batch(formula)
        
        return {
            "batch_id": batch.batch_id,
            "date": batch.created_at.isoformat(),
            "product_type": ProductType.CANDLE.value,
            "formula_version": formula.name,
            
            # Formula details
            "candle_name": formula.name,
            "wax_type": formula.wax_type.name if formula.wax_type else "",
            "fragrance_load_percent": formula.fragrance_load_percent,
            "fragrance_name": formula.fragrance_name,
            "target_weight_g": formula.target_weight_g,
            "vessel_count": formula.vessel_count,
            "operator": batch.operator,
            "status": batch.current_stage.name if batch.current_stage else "UNKNOWN",
            
            # Calculations
            "calculations": {
                "wax_weight_g": calc.wax_weight_g,
                "fragrance_weight_g": calc.fragrance_weight_g,
                "total_weight_g": calc.total_weight_g,
                "per_candle_wax_g": calc.per_candle_wax_g,
                "per_candle_fragrance_g": calc.per_candle_fragrance_g,
                "cure_days": calc.cure_days,
                "estimated_burn_time_hours": calc.estimated_burn_time_hours,
            },
            
            # Workflow
            "current_stage": batch.current_stage.display_name if batch.current_stage else "Unknown",
            "days_in_production": batch.days_in_production,
            
            # Cure
            "cure": {
                "is_complete": batch.cure_record.is_complete if batch.cure_record else False,
                "progress_percent": batch.cure_record.progress_percent if batch.cure_record else 0,
            } if batch.cure_record else None,
            
            # QC
            "qc_passed": batch.qc_passed,
            "qc_date": batch.qc_date.isoformat() if batch.qc_date else None,
            "qc_inspector": batch.qc_inspector,
        }
    
    def on_activate(self):
        """Called when module is activated."""
        self.batch_manager._refresh_batches()
    
    def get_toolbar_actions(self) -> List[Dict[str, Any]]:
        """Get toolbar actions for this module."""
        return [
            {"label": "New Formula", "command": self._new_formula, "icon": "📋"},
            {"label": "Create Batch", "command": self._create_batch, "icon": "🕯️"},
            {"label": "Generate Label", "command": self._generate_label, "icon": "🏷️"},
            {"label": "Export Batch", "command": self._export_batch, "icon": "📤"},
        ]
