# -*- coding: utf-8 -*-
"""
Tablet Module GUI
=================
Repellent tablet production module with:
- Formula browser with ingredient details
- Batch calculator with cost tracking
- Workflow tracking
- QC recording
- Label generation
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import Optional, Dict, List, Any
from datetime import datetime

from lab_os.gui.base_module import BaseModule
from lab_os.gui.dialogs import LabelPreviewDialog, ExportDialog
from lab_os.services.tablet_service import TabletService, get_tablet_service
from lab_os.domain.tablet_models import (
    TabletFormula, TabletBatch, TabletWorkflowStage,
    IngredientCategory, QCData
)
from lab_os.core import ProductType


class FormulaBrowser(ttk.Frame):
    """Browser for tablet formulas with ingredient details."""
    
    def __init__(self, parent, service: TabletService, **kwargs):
        super().__init__(parent, **kwargs)
        self.service = service
        self.selected_formula: Optional[str] = None
        
        self._create_ui()
    
    def _create_ui(self):
        """Create the formula browser UI."""
        # Left: Formula list
        list_frame = ttk.LabelFrame(self, text="Формули", padding=5)
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        self.formula_list = ttk.Treeview(
            list_frame,
            columns=("Version", "Date"),
            show="headings",
            height=10
        )
        self.formula_list.heading("#0", text="Име")
        self.formula_list.heading("Version", text="Версия")
        self.formula_list.heading("Date", text="Дата")
        self.formula_list.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(list_frame, text="Обнови", command=self._load_formulas).pack(fill=tk.X, pady=5)
        
        # Right: Ingredient details
        details_frame = ttk.LabelFrame(self, text="Съставки", padding=5)
        details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Ingredient tree
        self.ing_tree = ttk.Treeview(
            details_frame,
            columns=("g/tablet", "Price", "Category", "Note"),
            show="headings",
            height=15
        )
        self.ing_tree.heading("#0", text="Съставка")
        self.ing_tree.heading("g/tablet", text="г/таблетка")
        self.ing_tree.heading("Price", text="лв/кг")
        self.ing_tree.heading("Category", text="Кат.")
        self.ing_tree.heading("Note", text="Бележка")
        
        self.ing_tree.column("#0", width=200)
        self.ing_tree.column("g/tablet", width=80, anchor="center")
        self.ing_tree.column("Price", width=60, anchor="center")
        self.ing_tree.column("Category", width=60, anchor="center")
        self.ing_tree.column("Note", width=150)
        
        self.ing_tree.pack(fill=tk.BOTH, expand=True)
        
        # Category colors
        self.ing_tree.tag_configure("charcoal", foreground="#ff6b35")
        self.ing_tree.tag_configure("herbs", foreground="#00cc36")
        self.ing_tree.tag_configure("resins", foreground="#9b59b6")
        self.ing_tree.tag_configure("binders", foreground="#3498db")
        self.ing_tree.tag_configure("waxes", foreground="#f1c40f")
        
        # Formula info
        self.info_text = scrolledtext.ScrolledText(
            details_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 9),
            height=5
        )
        self.info_text.pack(fill=tk.X, pady=5)
        
        # Load formulas
        self._load_formulas()
        
        # Bind selection
        self.formula_list.bind("<<TreeviewSelect>>", self._on_formula_select)
    
    def _load_formulas(self):
        """Load formulas into list."""
        for item in self.formula_list.get_children():
            self.formula_list.delete(item)
        
        for formula in self.service.get_all_formulas():
            self.formula_list.insert(
                "",
                tk.END,
                text=formula.name,
                values=(formula.version, formula.date),
                tags=(formula.name,)
            )
    
    def _on_formula_select(self, event):
        """Handle formula selection."""
        selection = self.formula_list.selection()
        if not selection:
            return
        
        item = self.formula_list.item(selection[0])
        formula_name = item["text"]
        self.selected_formula = formula_name
        
        self._show_formula_details(formula_name)
    
    def _show_formula_details(self, formula_name: str):
        """Display formula ingredient details."""
        formula = self.service.get_formula(formula_name)
        if not formula:
            return
        
        # Clear ingredient tree
        for item in self.ing_tree.get_children():
            self.ing_tree.delete(item)
        
        # Add ingredients
        for name, ing in formula.ingredients.items():
            self.ing_tree.insert(
                "",
                tk.END,
                text=name,
                values=(
                    f"{ing.g_per_tablet:.2f}",
                    f"{ing.price_kg:.2f}",
                    ing.category.value.upper(),
                    ing.note
                ),
                tags=(ing.category.value,)
            )
        
        # Update info
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert(tk.END, f"Формула: {formula.name}\n")
        self.info_text.insert(tk.END, f"Версия: {formula.version}\n")
        self.info_text.insert(tk.END, f"Дата: {formula.date}\n")
        self.info_text.insert(tk.END, f"Промени: {formula.changes}\n")
        self.info_text.insert(tk.END, f"Общо съставки: {len(formula.ingredients)}\n")
        self.info_text.insert(tk.END, f"Тегло на таблетка: {formula.total_weight_g:.1f}г")
    
    def get_selected_formula(self) -> Optional[str]:
        """Get selected formula name."""
        return self.selected_formula


class BatchCalculator(ttk.Frame):
    """Batch calculator for tablet production."""
    
    def __init__(self, parent, service: TabletService, **kwargs):
        super().__init__(parent, **kwargs)
        self.service = service
        
        self._create_ui()
    
    def _create_ui(self):
        """Create calculator UI."""
        # Formula selection
        select_frame = ttk.Frame(self)
        select_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(select_frame, text="Формула:").pack(side=tk.LEFT)
        
        self.formula_var = tk.StringVar()
        self.formula_combo = ttk.Combobox(
            select_frame,
            textvariable=self.formula_var,
            values=self.service.get_formula_names(),
            width=30,
            state="readonly"
        )
        self.formula_combo.pack(side=tk.LEFT, padx=5)
        
        # Quantity
        qty_frame = ttk.Frame(self)
        qty_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(qty_frame, text="Брой таблетки:").pack(side=tk.LEFT)
        self.qty_var = tk.IntVar(value=24)
        ttk.Spinbox(qty_frame, from_=1, to=1000, textvariable=self.qty_var, width=8).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(qty_frame, text="С отпадък (1.5x):").pack(side=tk.LEFT, padx=(20, 0))
        self.waste_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(qty_frame, variable=self.waste_var).pack(side=tk.LEFT)
        
        # Calculate button
        ttk.Button(self, text="Изчисли", command=self._calculate).pack(anchor=tk.W, padx=5, pady=5)
        
        # Results
        result_frame = ttk.LabelFrame(self, text="Резултати", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            height=20
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
    
    def _calculate(self):
        """Calculate batch requirements."""
        formula_name = self.formula_var.get()
        if not formula_name:
            messagebox.showwarning("Грешка", "Моля изберете формула")
            return
        
        quantity = self.qty_var.get()
        include_waste = self.waste_var.get()
        
        calc = self.service.calculate_batch(formula_name, quantity, include_waste)
        if not calc:
            messagebox.showerror("Грешка", "Неуспешно изчисление")
            return
        
        # Display results
        self.result_text.delete("1.0", tk.END)
        
        self.result_text.insert(tk.END, "═" * 40 + "\n")
        self.result_text.insert(tk.END, f"  {calc.formula.name}\n")
        self.result_text.insert(tk.END, "═" * 40 + "\n\n")
        
        self.result_text.insert(tk.END, "КОЛИЧЕСТВА\n")
        self.result_text.insert(tk.END, "─" * 30 + "\n")
        self.result_text.insert(tk.END, f"Брой таблетки: {calc.quantity}\n")
        self.result_text.insert(tk.END, f"Коефициент на отпадък: {calc.waste_factor:.1f}x\n\n")
        
        self.result_text.insert(tk.END, "СЪСТАВКИ\n")
        self.result_text.insert(tk.END, "─" * 30 + "\n")
        
        for name, weight in calc.ingredient_weights.items():
            self.result_text.insert(tk.END, f"{name}: {weight:.1f}г\n")
        
        self.result_text.insert(tk.END, f"\nВосък (стартер): {calc.wax_g:.1f}г\n\n")
        
        self.result_text.insert(tk.END, "ОБЩО\n")
        self.result_text.insert(tk.END, "─" * 30 + "\n")
        self.result_text.insert(tk.END, f"Общо тегло: {calc.total_weight_g:.0f}г\n")
        self.result_text.insert(tk.END, f"Обща стойност: {calc.total_cost_lv:.2f} лв\n")
        self.result_text.insert(tk.END, f"Цена на таблетка: {calc.cost_per_tablet:.2f} лв\n")
        self.result_text.insert(tk.END, f"Приблизително време на горене: ~{calc.estimated_burn_time_min} мин\n")
    
    def set_formula(self, formula_name: str):
        """Set formula selection."""
        self.formula_var.set(formula_name)


class BatchManager(ttk.Frame):
    """Batch management with workflow tracking."""
    
    def __init__(self, parent, service: TabletService, **kwargs):
        super().__init__(parent, **kwargs)
        self.service = service
        self.selected_batch: Optional[str] = None
        
        self._create_ui()
    
    def _create_ui(self):
        """Create batch manager UI."""
        # Left: Batch list
        list_frame = ttk.LabelFrame(self, text="Партиди", padding=5)
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        self.batch_list = ttk.Treeview(
            list_frame,
            columns=("Formula", "Qty", "Stage", "Days"),
            show="headings",
            height=15
        )
        self.batch_list.heading("#0", text="Партида")
        self.batch_list.heading("Formula", text="Формула")
        self.batch_list.heading("Qty", text="Брой")
        self.batch_list.heading("Stage", text="Етап")
        self.batch_list.heading("Days", text="Дни")
        self.batch_list.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(list_frame, text="Обнови", command=self._refresh_batches).pack(fill=tk.X, pady=5)
        
        # Right: Batch details
        details_frame = ttk.LabelFrame(self, text="Детайли", padding=10)
        details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.details_text = scrolledtext.ScrolledText(
            details_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            height=15
        )
        self.details_text.pack(fill=tk.BOTH, expand=True)
        
        # Controls
        controls_frame = ttk.Frame(details_frame)
        controls_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(controls_frame, text="Следващ етап", command=self._advance_stage).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Запиши QC", command=self._record_qc).pack(side=tk.LEFT, padx=5)
        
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
                text=batch_id,
                values=(
                    batch.formula.name,
                    batch.quantity,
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
        batch_id = item["text"]
        self.selected_batch = batch_id
        
        self._show_batch_details(batch_id)
    
    def _show_batch_details(self, batch_id: str):
        """Display batch details."""
        status = self.service.get_batch_status(batch_id)
        if not status:
            return
        
        self.details_text.delete("1.0", tk.END)
        
        self.details_text.insert(tk.END, f"Партида: {status['batch_id']}\n")
        self.details_text.insert(tk.END, f"Формула: {status['formula_name']}\n")
        self.details_text.insert(tk.END, f"Брой: {status['quantity']}\n")
        self.details_text.insert(tk.END, f"Текущ етап: {status['current_stage']}\n")
        self.details_text.insert(tk.END, f"Дни в производство: {status['days_in_production']}\n\n")
        
        calc = status.get('calculations')
        if calc:
            self.details_text.insert(tk.END, "─" * 30 + "\n")
            self.details_text.insert(tk.END, "ИЗЧИСЛЕНИЯ\n")
            self.details_text.insert(tk.END, f"Общо тегло: {calc['total_weight_g']:.0f}г\n")
            self.details_text.insert(tk.END, f"Обща стойност: {calc['total_cost_lv']:.2f} лв\n")
            self.details_text.insert(tk.END, f"Цена на таблетка: {calc['cost_per_tablet']:.2f} лв\n")
            self.details_text.insert(tk.END, f"Време на горене: ~{calc['estimated_burn_time_min']} мин\n\n")
        
        qc = status.get('qc')
        if qc:
            self.details_text.insert(tk.END, "─" * 30 + "\n")
            self.details_text.insert(tk.END, "КАЧЕСТВЕН КОНТРОЛ\n")
            self.details_text.insert(tk.END, f"Време на горене: {qc['burn_time']} мин\n")
            self.details_text.insert(tk.END, f"Пушек: {qc['smoke']}\n")
            self.details_text.insert(tk.END, f"Аромат: {qc['aroma']}/5\n")
            self.details_text.insert(tk.END, f"Преминал: {'Да' if qc['passed'] else 'Не'}\n")
    
    def _advance_stage(self):
        """Advance batch to next stage."""
        if not self.selected_batch:
            messagebox.showwarning("Грешка", "Моля изберете партида")
            return
        
        if self.service.advance_workflow(self.selected_batch):
            self._refresh_batches()
            self._show_batch_details(self.selected_batch)
        else:
            messagebox.showinfo("Информация", "Партида е в краен етап")
    
    def _record_qc(self):
        """Open QC dialog."""
        if not self.selected_batch:
            messagebox.showwarning("Грешка", "Моля изберете партида")
            return
        
        dialog = QCDialog(self, self.service, self.selected_batch)
        dialog.grab_set()
    
    def add_batch(self, batch: TabletBatch):
        """Add a batch to the display."""
        self._refresh_batches()


class QCDialog(tk.Toplevel):
    """Dialog for recording QC results."""
    
    def __init__(self, parent, service: TabletService, batch_id: str):
        super().__init__(parent)
        self.service = service
        self.batch_id = batch_id
        
        self.title("Качествен контрол")
        self.geometry("350x300")
        
        self._create_ui()
    
    def _create_ui(self):
        """Create QC dialog UI."""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="QC Резултати", font=("Segoe UI", 12, "bold")).pack(pady=10)
        
        # Burn time
        ttk.Label(frame, text="Време на горене (мин):").pack(anchor=tk.W, pady=2)
        self.burn_var = tk.IntVar(value=45)
        ttk.Spinbox(frame, from_=0, to=120, textvariable=self.burn_var, width=10).pack(anchor=tk.W)
        
        # Smoke
        ttk.Label(frame, text="Пушек:").pack(anchor=tk.W, pady=2)
        self.smoke_var = tk.StringVar(value="low")
        ttk.Combobox(frame, textvariable=self.smoke_var, values=["low", "medium", "high"], width=15).pack(anchor=tk.W)
        
        # Aroma
        ttk.Label(frame, text="Аромат (1-5):").pack(anchor=tk.W, pady=2)
        self.aroma_var = tk.IntVar(value=4)
        ttk.Scale(frame, from_=1, to=5, variable=self.aroma_var, orient=tk.HORIZONTAL, length=200).pack(anchor=tk.W)
        
        # Notes
        ttk.Label(frame, text="Бележки:").pack(anchor=tk.W, pady=(10, 2))
        self.notes_text = scrolledtext.ScrolledText(frame, height=3, wrap=tk.WORD)
        self.notes_text.pack(fill=tk.X)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(btn_frame, text="Запиши", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Отказ", command=self.destroy).pack(side=tk.RIGHT)
    
    def _save(self):
        """Save QC results."""
        self.service.record_qc(
            self.batch_id,
            burn_time=self.burn_var.get(),
            smoke=self.smoke_var.get(),
            aroma=self.aroma_var.get(),
            notes=self.notes_text.get("1.0", tk.END).strip()
        )
        self.destroy()


class TabletModule(BaseModule):
    """
    Main tablet/repellent production module.
    
    Features:
    - Formula browser with ingredient details
    - Batch calculator with cost tracking
    - Workflow tracking
    - QC recording
    - Label generation
    """
    
    MODULE_NAME = "Tablets"
    MODULE_ICON = "🦟"
    MODULE_DESCRIPTION = "Repellent tablet production and workflow management"
    
    def __init__(self, parent, context, **kwargs):
        self.service = get_tablet_service()
        super().__init__(parent, context, **kwargs)
    
    def _create_content(self) -> None:
        """Create main content area - calls _create_ui for module content."""
        self.content = tk.Frame(self, bg=self.cget("bg"))
        self.content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self._create_ui()

    def _create_ui(self):
        """Create the tablet module UI."""
        # Toolbar
        toolbar = ttk.Frame(self.content)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Нова партида", command=self._new_batch).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Генерирай етикет", command=self._generate_label).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Експортирай", command=self._export_batch).pack(side=tk.LEFT, padx=5)
        
        # Main notebook
        self.notebook = ttk.Notebook(self.content)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Formula browser tab
        self.formula_browser = FormulaBrowser(self.notebook, self.service)
        self.notebook.add(self.formula_browser, text="Формули")
        
        # Calculator tab
        self.calculator = BatchCalculator(self.notebook, self.service)
        self.notebook.add(self.calculator, text="Калкулатор")
        
        # Batch manager tab
        self.batch_manager = BatchManager(self.notebook, self.service)
        self.notebook.add(self.batch_manager, text="Партиди")
    
    def _new_batch(self):
        """Create new batch from selected formula."""
        formula_name = self.formula_browser.get_selected_formula()
        if not formula_name:
            messagebox.showwarning("Грешка", "Моля изберете формула от таб 'Формули'")
            self.notebook.select(self.formula_browser)
            return
        
        # Generate batch ID
        batch_id = f"TAB-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        # Create batch (default 24 tablets)
        batch = self.service.create_batch(
            batch_id=batch_id,
            formula_name=formula_name,
            quantity=24,
            operator=""
        )
        
        if batch:
            self.batch_manager.add_batch(batch)
            self.notebook.select(self.batch_manager)
            messagebox.showinfo("Успех", f"Партида {batch_id} е създадена!")
        else:
            messagebox.showerror("Грешка", "Неуспешно създаване на партида")
    
    def _generate_label(self):
        """Generate label for selected batch."""
        selected = self.batch_manager.selected_batch
        if not selected:
            messagebox.showwarning("Грешка", "Моля изберете партида от таб 'Партиди'")
            self.notebook.select(self.batch_manager)
            return
        
        batch = self.service.get_batch(selected)
        if not batch:
            messagebox.showerror("Грешка", f"Не е намерена партида {selected}")
            return
        
        batch_data = self._batch_to_label_data(batch)
        
        try:
            dialog = LabelPreviewDialog(
                parent=self,
                batch_data=batch_data,
                product_type=ProductType.TABLET,
                title=f"Етикет - {batch.formula.name}"
            )
            dialog.wait_window()
        except Exception as e:
            messagebox.showerror("Грешка", f"Неуспешно генериране на етикет:\n{str(e)}")
    
    def _batch_to_label_data(self, batch: TabletBatch) -> Dict[str, Any]:
        """Convert TabletBatch to label data dictionary."""
        calc = batch.calculation
        
        return {
            "batch_id": batch.batch_id,
            "date": batch.created_at.strftime("%Y-%m-%d %H:%M"),
            "product_type": ProductType.TABLET.value,
            
            # Main info
            "id": batch.batch_id,
            "formula_version": batch.formula.name,
            
            # Quantity
            "quantity": batch.quantity,
            "weight": f"{batch.formula.total_weight_g:.1f}",
            
            # Production
            "operator": batch.operator or "",
            "status": batch.current_stage.display_name,
            
            # QC (conditional)
            "qc": batch.qc is not None,
            "qc_burn_time": batch.qc.burn_time_min if batch.qc else "",
            "qc_smoke": batch.qc.smoke if batch.qc else "",
            "qc_aroma": batch.qc.aroma if batch.qc else "",
            
            # Experimental flag
            "experimental": batch.experimental,
        }
    
    def _export_batch(self):
        """Export selected batch data."""
        selected = self.batch_manager.selected_batch
        if not selected:
            messagebox.showwarning("Грешка", "Моля изберете партида от таб 'Партиди'")
            self.notebook.select(self.batch_manager)
            return
        
        batch = self.service.get_batch(selected)
        if not batch:
            messagebox.showerror("Грешка", f"Не е намерена партида {selected}")
            return
        
        batch_data = batch.to_dict()
        batch_data["product_type"] = ProductType.TABLET.value
        
        try:
            dialog = ExportDialog(
                parent=self,
                batch_data=batch_data,
                product_type=ProductType.TABLET,
                title=f"Експорт - {batch.formula.name}"
            )
            dialog.wait_window()
        except Exception as e:
            messagebox.showerror("Грешка", f"Неуспешен експорт:\n{str(e)}")
    
    def on_activate(self):
        """Called when module is activated."""
        self.batch_manager._refresh_batches()
    
    def get_toolbar_actions(self) -> List[Dict[str, Any]]:
        """Get toolbar actions for this module."""
        return [
            {"label": "Нова партида", "command": self._new_batch, "icon": "🦟"},
            {"label": "Генерирай етикет", "command": self._generate_label, "icon": "🏷️"},
            {"label": "Експортирай", "command": self._export_batch, "icon": "📤"},
        ]
