"""
Perfume Module GUI
==================
Serious perfume production module with:
- Formula editor with accord expansion
- Olfactory pyramid visualization
- Batch management and workflow tracking
- Maturation monitoring
- Evaluation scoring
- Label generation
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import Optional, Dict, List, Any
from datetime import datetime

from lab_os.gui.base_module import BaseModule
from lab_os.gui.dialogs import LabelPreviewDialog, ExportDialog
from lab_os.services.perfume_service import PerfumeService, get_perfume_service
from lab_os.domain.perfume_models import (
    ConcentrationType, NoteType, WorkflowStage, Formula, PerfumeBatch,
    EvaluationScores, get_maturation_weeks
)
from lab_os.domain.perfume_label_schema import PerfumeLabelSchema
from lab_os.core import ProductType


class FormulaEditor(ttk.Frame):
    """Formula editor with live preview and accord expansion."""
    
    def __init__(self, parent, service: PerfumeService, **kwargs):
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
        
        # Concentration
        conc_frame = ttk.Frame(input_frame)
        conc_frame.pack(fill=tk.X, pady=2)
        ttk.Label(conc_frame, text="Concentration:").pack(side=tk.LEFT)
        self.conc_var = tk.StringVar(value="EDP")
        conc_combo = ttk.Combobox(
            conc_frame, 
            textvariable=self.conc_var,
            values=[c.name for c in ConcentrationType],
            width=15,
            state="readonly"
        )
        conc_combo.pack(side=tk.LEFT, padx=5)
        
        # Volume
        vol_frame = ttk.Frame(input_frame)
        vol_frame.pack(fill=tk.X, pady=2)
        ttk.Label(vol_frame, text="Volume (ml):").pack(side=tk.LEFT)
        self.volume_var = tk.StringVar(value="100")
        ttk.Entry(vol_frame, textvariable=self.volume_var, width=10).pack(side=tk.LEFT, padx=5)
        
        # Formula text
        ttk.Label(input_frame, text="Formula (Ingredient: Percentage):").pack(anchor=tk.W, pady=(10, 2))
        
        self.formula_text = scrolledtext.ScrolledText(
            input_frame, 
            width=40, 
            height=20,
            wrap=tk.WORD,
            font=("Consolas", 10)
        )
        self.formula_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Example button
        ttk.Button(
            input_frame, 
            text="Load Example Formula",
            command=self._load_example
        ).pack(anchor=tk.W, pady=5)
        
        # Parse button
        ttk.Button(
            input_frame,
            text="Parse & Preview",
            command=self._parse_formula
        ).pack(anchor=tk.W, pady=5)
        
        # Right side: Preview
        preview_frame = ttk.LabelFrame(self, text="Preview & Breakdown", padding=10)
        preview_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Preview notebook
        self.preview_notebook = ttk.Notebook(preview_frame)
        self.preview_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Ingredients tab
        self.ingredients_frame = ttk.Frame(self.preview_notebook)
        self.preview_notebook.add(self.ingredients_frame, text="Ingredients")
        
        self.ingredients_tree = ttk.Treeview(
            self.ingredients_frame,
            columns=("Name", "%", "ml", "Note", "From"),
            show="headings"
        )
        self.ingredients_tree.heading("Name", text="Ingredient")
        self.ingredients_tree.heading("%", text="%")
        self.ingredients_tree.heading("ml", text="ml")
        self.ingredients_tree.heading("Note", text="Note Type")
        self.ingredients_tree.heading("From", text="Expanded From")
        self.ingredients_tree.pack(fill=tk.BOTH, expand=True)
        
        # Pyramid tab
        self.pyramid_frame = ttk.Frame(self.preview_notebook)
        self.preview_notebook.add(self.pyramid_frame, text="Pyramid")
        
        self.pyramid_text = scrolledtext.ScrolledText(
            self.pyramid_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10)
        )
        self.pyramid_text.pack(fill=tk.BOTH, expand=True)
        
        # Expansion log tab
        self.log_frame = ttk.Frame(self.preview_notebook)
        self.preview_notebook.add(self.log_frame, text="Expansion Log")
        
        self.log_text = scrolledtext.ScrolledText(
            self.log_frame,
            wrap=tk.WORD,
            font=("Consolas", 9)
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Summary
        self.summary_var = tk.StringVar(value="Enter formula and click Parse")
        ttk.Label(preview_frame, textvariable=self.summary_var, font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=5)
    
    def _load_example(self):
        """Load an example formula."""
        example = """# Classic Woody Floral Formula
Bergamot: 12
CITRUS_TOP: 8
Rose: 15
Jasmine: 10
FLORAL_HEART: 10
Cardamom: 5
Sandalwood: 12
Cedarwood: 8
WOODY_BASE: 15
Vanilla: 5
"""
        self.name_var.set("Bois de Rose")
        self.conc_var.set("EDP")
        self.volume_var.set("100")
        self.formula_text.delete("1.0", tk.END)
        self.formula_text.insert("1.0", example)
    
    def _parse_formula(self):
        """Parse the formula and update preview."""
        formula_text = self.formula_text.get("1.0", tk.END)
        
        # Parse with expansion
        parse_result, expansion = self.service.parser.parse_with_expansion(formula_text)
        
        # Clear displays
        for item in self.ingredients_tree.get_children():
            self.ingredients_tree.delete(item)
        self.pyramid_text.delete("1.0", tk.END)
        self.log_text.delete("1.0", tk.END)
        
        # Show errors if any
        if parse_result.errors:
            self.summary_var.set(f"ERRORS: {'; '.join(parse_result.errors)}")
            return
        
        # Show expansion log
        for log_entry in expansion.expansion_log:
            self.log_text.insert(tk.END, log_entry + "\n")
        
        # Get volume
        try:
            volume = float(self.volume_var.get())
        except ValueError:
            volume = 100.0
        
        # Get concentration
        conc_name = self.conc_var.get()
        concentration = ConcentrationType[conc_name]
        
        # Calculate fragrance volume
        fragrance_volume = volume * (concentration.default_percent / 100.0)
        
        # Organize by pyramid
        top_notes = []
        heart_notes = []
        base_notes = []
        
        for ing in expansion.expanded_ingredients:
            note_type = ing.note_type or NoteType.HEART
            if note_type == NoteType.TOP:
                top_notes.append(ing)
            elif note_type == NoteType.HEART:
                heart_notes.append(ing)
            else:
                base_notes.append(ing)
            
            # Add to tree
            vol = (ing.percentage / 100.0) * fragrance_volume
            from_accord = ing.expanded_from or ""
            
            self.ingredients_tree.insert(
                "",
                tk.END,
                values=(
                    ing.name,
                    f"{ing.percentage:.2f}",
                    f"{vol:.2f}",
                    note_type.display_name,
                    from_accord
                )
            )
        
        # Update pyramid display
        self.pyramid_text.insert(tk.END, "═" * 40 + "\n")
        self.pyramid_text.insert(tk.END, "  OLFACTORY PYRAMID\n")
        self.pyramid_text.insert(tk.END, "═" * 40 + "\n\n")
        
        top_total = sum(ing.percentage for ing in top_notes)
        heart_total = sum(ing.percentage for ing in heart_notes)
        base_total = sum(ing.percentage for ing in base_notes)
        
        self.pyramid_text.insert(tk.END, f"▲ TOP NOTES ({top_total:.1f}%)\n")
        self.pyramid_text.insert(tk.END, f"   {NoteType.TOP.duration}\n")
        for ing in sorted(top_notes, key=lambda x: x.percentage, reverse=True):
            self.pyramid_text.insert(tk.END, f"   • {ing.name}: {ing.percentage:.1f}%\n")
        
        self.pyramid_text.insert(tk.END, f"\n◆ HEART NOTES ({heart_total:.1f}%)\n")
        self.pyramid_text.insert(tk.END, f"   {NoteType.HEART.duration}\n")
        for ing in sorted(heart_notes, key=lambda x: x.percentage, reverse=True):
            self.pyramid_text.insert(tk.END, f"   • {ing.name}: {ing.percentage:.1f}%\n")
        
        self.pyramid_text.insert(tk.END, f"\n▼ BASE NOTES ({base_total:.1f}%)\n")
        self.pyramid_text.insert(tk.END, f"   {NoteType.BASE.duration}\n")
        for ing in sorted(base_notes, key=lambda x: x.percentage, reverse=True):
            self.pyramid_text.insert(tk.END, f"   • {ing.name}: {ing.percentage:.1f}%\n")
        
        # Update summary
        total_pct = parse_result.total_percentage
        accord_count = expansion.accord_count
        ing_count = expansion.ingredient_count
        
        self.summary_var.set(
            f"Total: {total_pct:.1f}% | Accords: {accord_count} | "
            f"Ingredients: {ing_count} | Fragrance: {fragrance_volume:.1f}ml | "
            f"Alcohol: {volume - fragrance_volume:.1f}ml"
        )
    
    def get_formula_data(self) -> Optional[Dict]:
        """Get formula data for creation."""
        name = self.name_var.get().strip()
        if not name:
            return None
        
        return {
            "name": name,
            "formula_text": self.formula_text.get("1.0", tk.END),
            "concentration": ConcentrationType[self.conc_var.get()],
            "target_volume_ml": float(self.volume_var.get() or 100)
        }


class BatchManager(ttk.Frame):
    """Batch management with workflow tracking."""
    
    def __init__(self, parent, service: PerfumeService, **kwargs):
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
        
        # Batch info
        self.details_text = scrolledtext.ScrolledText(
            details_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            height=15
        )
        self.details_text.pack(fill=tk.BOTH, expand=True)
        
        # Workflow controls
        controls_frame = ttk.Frame(details_frame)
        controls_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            controls_frame,
            text="Advance Stage",
            command=self._advance_stage
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            controls_frame,
            text="Record Evaluation",
            command=self._record_evaluation
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            controls_frame,
            text="QC Complete",
            command=self._qc_complete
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
        
        self.details_text.delete("1.0", tk.END)
        
        self.details_text.insert(tk.END, f"Batch: {status['batch_id']}\n")
        self.details_text.insert(tk.END, f"Formula: {status['formula_name']}\n")
        self.details_text.insert(tk.END, f"Current Stage: {status['current_stage']}\n")
        self.details_text.insert(tk.END, f"Days in Production: {status['days_in_production']}\n\n")
        
        if 'maturation' in status:
            mat = status['maturation']
            self.details_text.insert(tk.END, "─" * 30 + "\n")
            self.details_text.insert(tk.END, "MATURATION\n")
            self.details_text.insert(tk.END, f"Progress: {mat['progress_percent']:.0f}%\n")
            self.details_text.insert(tk.END, f"Days Remaining: {mat['days_remaining']}\n")
            self.details_text.insert(tk.END, f"Complete: {'Yes' if mat['is_complete'] else 'No'}\n\n")
        
        if 'evaluation' in status:
            ev = status['evaluation']
            self.details_text.insert(tk.END, "─" * 30 + "\n")
            self.details_text.insert(tk.END, "EVALUATION\n")
            self.details_text.insert(tk.END, f"Overall Score: {ev['overall_score']:.1f}/5\n")
            self.details_text.insert(tk.END, f"Rating: {ev['rating']}\n\n")
        
        self.details_text.insert(tk.END, "─" * 30 + "\n")
        self.details_text.insert(tk.END, f"QC Passed: {'Yes' if status['qc']['passed'] else 'No'}\n")
    
    def _advance_stage(self):
        """Advance batch to next stage."""
        if not self.selected_batch:
            messagebox.showwarning("No Selection", "Please select a batch first")
            return
        
        self.service.advance_workflow(self.selected_batch)
        self._refresh_batches()
        self._show_batch_details(self.selected_batch)
    
    def _record_evaluation(self):
        """Open evaluation dialog."""
        if not self.selected_batch:
            messagebox.showwarning("No Selection", "Please select a batch first")
            return
        
        dialog = EvaluationDialog(self, self.service, self.selected_batch)
        dialog.grab_set()
    
    def _qc_complete(self):
        """Mark QC as complete."""
        if not self.selected_batch:
            messagebox.showwarning("No Selection", "Please select a batch first")
            return
        
        self.service.complete_qc(self.selected_batch, True, "Approved")
        self._refresh_batches()
        self._show_batch_details(self.selected_batch)
    
    def add_batch(self, batch: PerfumeBatch):
        """Add a batch to the display."""
        self._refresh_batches()


class EvaluationDialog(tk.Toplevel):
    """Dialog for recording evaluation scores."""
    
    def __init__(self, parent, service: PerfumeService, batch_id: str):
        super().__init__(parent)
        self.service = service
        self.batch_id = batch_id
        
        self.title("Record Evaluation")
        self.geometry("400x500")
        
        self._create_ui()
    
    def _create_ui(self):
        """Create evaluation dialog UI."""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Evaluation Scores (1-5)", font=("Segoe UI", 12, "bold")).pack(pady=10)
        
        self.score_vars = {}
        criteria = [
            ("longevity", "Longevity"),
            ("sillage", "Sillage/Projection"),
            ("balance", "Balance"),
            ("complexity", "Complexity"),
            ("originality", "Originality"),
            ("commercial_potential", "Commercial Potential")
        ]
        
        for key, label in criteria:
            row = ttk.Frame(frame)
            row.pack(fill=tk.X, pady=5)
            
            ttk.Label(row, text=label, width=20).pack(side=tk.LEFT)
            
            var = tk.IntVar(value=3)
            self.score_vars[key] = var
            
            scale = ttk.Scale(row, from_=1, to=5, variable=var, orient=tk.HORIZONTAL, length=150)
            scale.pack(side=tk.LEFT, padx=5)
            
            ttk.Label(row, textvariable=var, width=3).pack(side=tk.LEFT)
        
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
        """Save evaluation."""
        scores = EvaluationScores(
            longevity=self.score_vars["longevity"].get(),
            sillage=self.score_vars["sillage"].get(),
            balance=self.score_vars["balance"].get(),
            complexity=self.score_vars["complexity"].get(),
            originality=self.score_vars["originality"].get(),
            commercial_potential=self.score_vars["commercial_potential"].get(),
            notes=self.notes_text.get("1.0", tk.END).strip()
        )
        
        self.service.record_evaluation(self.batch_id, scores)
        self.destroy()


class AccordBrowser(ttk.Frame):
    """Browser for pre-defined accords."""
    
    def __init__(self, parent, service: PerfumeService, **kwargs):
        super().__init__(parent, **kwargs)
        self.service = service
        
        self._create_ui()
    
    def _create_ui(self):
        """Create accord browser UI."""
        # Accord list
        list_frame = ttk.LabelFrame(self, text="Available Accords", padding=5)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.accord_list = ttk.Treeview(
            list_frame,
            columns=("Name", "Category", "Ingredients"),
            show="headings"
        )
        self.accord_list.heading("Name", text="Accord Name")
        self.accord_list.heading("Category", text="Category")
        self.accord_list.heading("Ingredients", text="# Ingredients")
        self.accord_list.pack(fill=tk.BOTH, expand=True)
        
        # Details
        details_frame = ttk.LabelFrame(self, text="Accord Details", padding=5)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.details_text = scrolledtext.ScrolledText(
            details_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10)
        )
        self.details_text.pack(fill=tk.BOTH, expand=True)
        
        # Load accords
        self._load_accords()
        
        # Bind selection
        self.accord_list.bind("<<TreeviewSelect>>", self._on_select)
    
    def _load_accords(self):
        """Load accord library."""
        for accord_info in self.service.get_accord_list():
            self.accord_list.insert(
                "",
                tk.END,
                values=(
                    accord_info["name"],
                    accord_info["category"],
                    accord_info["ingredient_count"]
                )
            )
    
    def _on_select(self, event):
        """Handle accord selection."""
        selection = self.accord_list.selection()
        if not selection:
            return
        
        item = self.accord_list.item(selection[0])
        accord_name = item["values"][0]
        
        accord = self.service.get_accord(accord_name)
        if not accord:
            return
        
        self.details_text.delete("1.0", tk.END)
        
        self.details_text.insert(tk.END, f"Accord: {accord.name}\n")
        self.details_text.insert(tk.END, f"Description: {accord.description}\n")
        self.details_text.insert(tk.END, f"Category: {accord.category.display_name if accord.category else 'Unknown'}\n\n")
        
        self.details_text.insert(tk.END, "Composition:\n")
        for ing_name, percent in accord.ingredients.items():
            self.details_text.insert(tk.END, f"  • {ing_name}: {percent}%\n")
        
        self.details_text.insert(tk.END, f"\nUsage in formula:\n")
        self.details_text.insert(tk.END, f"  {accord.name}: XX\n")


class PerfumeModule(BaseModule):
    """
    Main perfume production module.
    
    Features:
    - Formula editor with accord expansion
    - Batch creation and workflow tracking
    - Olfactory pyramid visualization
    - Maturation monitoring
    - Label generation
    """
    
    MODULE_NAME = "Perfume"
    MODULE_ICON = "🌸"
    MODULE_DESCRIPTION = "Perfume formulation and production workflow"
    
    def __init__(self, parent, context, **kwargs):
        self.service = get_perfume_service()
        super().__init__(parent, context, **kwargs)
    
    def _create_content(self) -> None:
        """Create main content area - calls _create_ui for module content."""
        self.content = tk.Frame(self, bg=self.cget("bg"))
        self.content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self._create_ui()

    def _create_ui(self):
        """Create the perfume module UI."""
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
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        ttk.Button(
            toolbar,
            text="Browse Accords",
            command=self._show_accord_browser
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
        
        # Accord browser tab
        self.accord_browser = AccordBrowser(self.notebook, self.service)
        self.notebook.add(self.accord_browser, text="Accord Library")
    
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
        formula, errors, warnings = self.service.create_formula(
            name=formula_data["name"],
            formula_text=formula_data["formula_text"],
            concentration=formula_data["concentration"],
            target_volume_ml=formula_data["target_volume_ml"]
        )
        
        if errors:
            messagebox.showerror("Formula Error", "\n".join(errors))
            return
        
        if warnings:
            if not messagebox.askyesno("Warnings", "\n".join(warnings) + "\n\nContinue anyway?"):
                return
        
        # Generate batch ID
        batch_id = f"PERF-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        # Create batch
        batch = self.service.create_batch(batch_id, formula)
        
        # Update batch manager
        self.batch_manager.add_batch(batch)
        self.notebook.select(self.batch_manager)
        
        messagebox.showinfo("Batch Created", f"Batch {batch_id} created successfully!")
    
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
                product_type=ProductType.PERFUME,
                title=f"Label Preview - {batch.formula.name}"
            )
            dialog.wait_window()
        except Exception as e:
            messagebox.showerror("Label Error", f"Failed to generate label:\n{str(e)}")
    
    def _batch_to_label_data(self, batch: PerfumeBatch) -> Dict[str, Any]:
        """Convert PerfumeBatch to label data dictionary."""
        formula = batch.formula
        
        # Build ingredients list
        ingredients_list = ""
        if hasattr(formula, 'ingredients') and formula.ingredients:
            parts = []
            for ing in sorted(formula.ingredients, key=lambda x: x.percentage, reverse=True)[:10]:
                parts.append(f"{ing.name} ({ing.percentage:.1f}%)")
            ingredients_list = ", ".join(parts)
        
        # Build pyramid notes from formula
        top_notes = ""
        heart_notes = ""
        base_notes = ""
        
        if hasattr(formula, 'ingredients') and formula.ingredients:
            top = [i for i in formula.ingredients if i.note_type == NoteType.TOP]
            heart = [i for i in formula.ingredients if i.note_type == NoteType.HEART]
            base = [i for i in formula.ingredients if i.note_type == NoteType.BASE]
            
            top_notes = ", ".join([i.name for i in sorted(top, key=lambda x: x.percentage, reverse=True)[:4]])
            heart_notes = ", ".join([i.name for i in sorted(heart, key=lambda x: x.percentage, reverse=True)[:4]])
            base_notes = ", ".join([i.name for i in sorted(base, key=lambda x: x.percentage, reverse=True)[:4]])
        
        # Get evaluation data
        evaluation_score = ""
        evaluation_rating = ""
        if batch.evaluation:
            evaluation_score = f"{batch.evaluation.overall_score:.1f}"
            evaluation_rating = batch.evaluation.rating
        
        # Get maturation data
        maturation_weeks = ""
        maturation_complete = ""
        if batch.maturation:
            maturation_weeks = str(batch.maturation.weeks_planned)
            maturation_complete = "Complete" if batch.maturation.is_complete else "In Progress"
        
        return {
            "batch_id": batch.batch_id,
            "date": batch.created_at.strftime("%Y-%m-%d %H:%M"),
            "product_type": ProductType.PERFUME.value,
            
            # Brand & Product
            "brand": "Atelier Parfum",
            "perfume_name": formula.name,
            
            # Concentration & Volume
            "concentration": formula.concentration.display_name if formula.concentration else "EDP",
            "volume_ml": str(formula.target_volume_ml),
            "fragrance_volume": f"{formula.fragrance_volume_ml:.1f}" if hasattr(formula, 'fragrance_volume_ml') else "",
            "alcohol_content": f"{100 - (formula.concentration.default_percent if formula.concentration else 20):.0f}" if formula.concentration else "80",
            
            # Pyramid
            "top_notes": top_notes,
            "heart_notes": heart_notes,
            "base_notes": base_notes,
            
            # Ingredients
            "ingredients_list": ingredients_list,
            "show_full_ingredients": True,
            
            # Production
            "operator": batch.operator or "",
            "crafted_by": "Handcrafted in small batches",
            
            # Maturation
            "maturation_weeks": maturation_weeks,
            "maturation_complete": maturation_complete,
            
            # Evaluation
            "evaluation_score": evaluation_score,
            "evaluation_rating": evaluation_rating,
            
            # Safety
            "safety_warnings": "Flammable. Keep away from heat and flame.",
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
                product_type=ProductType.PERFUME,
                title=f"Export Batch - {batch.formula.name}"
            )
            dialog.wait_window()
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to open export dialog:\n{str(e)}")
    
    def _batch_to_export_data(self, batch: PerfumeBatch) -> Dict[str, Any]:
        """Convert PerfumeBatch to export data dictionary."""
        formula = batch.formula
        
        return {
            "batch_id": batch.batch_id,
            "date": batch.created_at.isoformat(),
            "product_type": ProductType.PERFUME.value,
            "formula_version": formula.name,
            
            # Formula details
            "perfume_name": formula.name,
            "concentration": formula.concentration.name if formula.concentration else "EDP",
            "volume_ml": formula.target_volume_ml,
            "operator": batch.operator,
            "status": batch.current_stage.name if batch.current_stage else "UNKNOWN",
            
            # Ingredients
            "ingredients": [
                {"name": ing.name, "percentage": ing.percentage, "note_type": ing.note_type.name if ing.note_type else None}
                for ing in (formula.ingredients if hasattr(formula, 'ingredients') else [])
            ],
            
            # Workflow
            "current_stage": batch.current_stage.display_name if batch.current_stage else "Unknown",
            "days_in_production": batch.days_in_production,
            
            # Maturation
            "maturation": {
                "weeks_planned": batch.maturation.weeks_planned if batch.maturation else None,
                "is_complete": batch.maturation.is_complete if batch.maturation else False,
            } if batch.maturation else None,
            
            # Evaluation
            "evaluation": {
                "overall_score": batch.evaluation.overall_score if batch.evaluation else None,
                "rating": batch.evaluation.rating if batch.evaluation else None,
            } if batch.evaluation else None,
            
            # QC
            "qc_passed": batch.qc_passed,
            "qc_date": batch.qc_date.isoformat() if batch.qc_date else None,
        }
    
    def _show_accord_browser(self):
        """Show accord browser."""
        self.notebook.select(self.accord_browser)
    
    def on_activate(self):
        """Called when module is activated."""
        self.batch_manager._refresh_batches()
    
    def get_toolbar_actions(self) -> List[Dict[str, Any]]:
        """Get toolbar actions for this module."""
        return [
            {"label": "New Formula", "command": self._new_formula, "icon": "📋"},
            {"label": "Create Batch", "command": self._create_batch, "icon": "⚗️"},
            {"label": "Generate Label", "command": self._generate_label, "icon": "🏷️"},
            {"label": "Export Batch", "command": self._export_batch, "icon": "📤"},
        ]
