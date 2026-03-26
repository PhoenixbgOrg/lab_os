# -*- coding: utf-8 -*-
"""
Tablet Service
==============
Service layer for repellent tablet production.

Features:
- Formula management
- Batch creation and tracking
- Production workflow
- QC recording
"""

from typing import Dict, List, Optional, Any
from datetime import datetime

from lab_os.domain.tablet_models import (
    TabletFormula, TabletBatch, TabletBatchCalculation,
    TabletWorkflowStage, QCData, IngredientCategory,
    DEFAULT_FORMULAS
)
from lab_os.core import ConfigManager


class TabletService:
    """Service for tablet production management."""
    
    _instance: Optional['TabletService'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.formulas: Dict[str, TabletFormula] = {}
        self.batches: Dict[str, TabletBatch] = {}
        
        self._load_formulas()
        self._initialized = True
    
    def _load_formulas(self):
        """Load formulas from config or use defaults."""
        config = ConfigManager.load("tablet_formulas.json", {})
        
        if config:
            # Load from config
            for name, data in config.get("formulas", {}).items():
                self.formulas[name] = self._dict_to_formula(name, data)
        else:
            # Use defaults
            self.formulas = DEFAULT_FORMULAS.copy()
            self._save_formulas()
    
    def _save_formulas(self):
        """Save formulas to config."""
        config = {
            "formulas": {
                name: self._formula_to_dict(formula)
                for name, formula in self.formulas.items()
            }
        }
        ConfigManager.save("tablet_formulas.json", config)
    
    def _dict_to_formula(self, name: str, data: Dict) -> TabletFormula:
        """Convert dict to TabletFormula."""
        from lab_os.domain.tablet_models import TabletIngredient
        
        ingredients = {}
        for ing_name, ing_data in data.get("ingredients", {}).items():
            ingredients[ing_name] = TabletIngredient(
                name=ing_name,
                g_per_tablet=ing_data.get("g", 0),
                price_kg=ing_data.get("price_kg", 0),
                category=IngredientCategory(ing_data.get("cat", "other")),
                cas=ing_data.get("cas", "N/A"),
                density=ing_data.get("density"),
                flash_point=ing_data.get("flash_point"),
                note=ing_data.get("note", "")
            )
        
        return TabletFormula(
            name=name,
            version=data.get("version", "1.0"),
            date=data.get("date", ""),
            changes=data.get("changes", ""),
            ingredients=ingredients,
            parent=data.get("parent")
        )
    
    def _formula_to_dict(self, formula: TabletFormula) -> Dict:
        """Convert TabletFormula to dict."""
        return {
            "version": formula.version,
            "date": formula.date,
            "changes": formula.changes,
            "parent": formula.parent,
            "ingredients": {
                name: {
                    "g": ing.g_per_tablet,
                    "price_kg": ing.price_kg,
                    "cat": ing.category.value,
                    "cas": ing.cas,
                    "density": ing.density,
                    "flash_point": ing.flash_point,
                    "note": ing.note
                }
                for name, ing in formula.ingredients.items()
            }
        }
    
    def get_formula(self, name: str) -> Optional[TabletFormula]:
        """Get a formula by name."""
        return self.formulas.get(name)
    
    def get_all_formulas(self) -> List[TabletFormula]:
        """Get all formulas."""
        return list(self.formulas.values())
    
    def get_formula_names(self) -> List[str]:
        """Get list of formula names."""
        return list(self.formulas.keys())
    
    def calculate_batch(self, formula_name: str, quantity: int, include_waste: bool = True) -> Optional[TabletBatchCalculation]:
        """Calculate batch requirements."""
        formula = self.get_formula(formula_name)
        if not formula:
            return None
        return formula.calculate_batch(quantity, include_waste)
    
    def create_batch(self, batch_id: str, formula_name: str, quantity: int, 
                     operator: str = "", experimental: bool = False) -> Optional[TabletBatch]:
        """Create a new batch."""
        formula = self.get_formula(formula_name)
        if not formula:
            return None
        
        batch = TabletBatch(
            batch_id=batch_id,
            formula=formula,
            quantity=quantity,
            operator=operator,
            experimental=experimental
        )
        
        self.batches[batch_id] = batch
        return batch
    
    def get_batch(self, batch_id: str) -> Optional[TabletBatch]:
        """Get a batch by ID."""
        return self.batches.get(batch_id)
    
    def get_all_batches(self) -> List[TabletBatch]:
        """Get all batches."""
        return list(self.batches.values())
    
    def advance_workflow(self, batch_id: str) -> bool:
        """Advance batch to next workflow stage."""
        batch = self.get_batch(batch_id)
        if batch:
            return batch.advance_stage()
        return False
    
    def record_qc(self, batch_id: str, burn_time: int, smoke: str, 
                  aroma: int, notes: str = "", inspector: str = "") -> bool:
        """Record QC data for a batch."""
        batch = self.get_batch(batch_id)
        if batch:
            batch.record_qc(burn_time, smoke, aroma, notes, inspector)
            return True
        return False
    
    def get_batch_status(self, batch_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive batch status."""
        batch = self.get_batch(batch_id)
        if not batch:
            return None
        
        return {
            "batch_id": batch.batch_id,
            "formula_name": batch.formula.name,
            "quantity": batch.quantity,
            "operator": batch.operator,
            "current_stage": batch.current_stage.display_name,
            "stage_description": batch.current_stage.description,
            "days_in_production": batch.days_in_production,
            "experimental": batch.experimental,
            "calculations": {
                "total_weight_g": batch.calculation.total_weight_g if batch.calculation else 0,
                "total_cost_lv": batch.calculation.total_cost_lv if batch.calculation else 0,
                "cost_per_tablet": batch.calculation.cost_per_tablet if batch.calculation else 0,
                "estimated_burn_time_min": batch.calculation.estimated_burn_time_min if batch.calculation else 0
            } if batch.calculation else None,
            "qc": {
                "burn_time": batch.qc.burn_time_min if batch.qc else None,
                "smoke": batch.qc.smoke if batch.qc else None,
                "aroma": batch.qc.aroma if batch.qc else None,
                "passed": batch.qc.passed if batch.qc else False
            } if batch.qc else None
        }


# Singleton instance
_tablet_service: Optional[TabletService] = None


def get_tablet_service() -> TabletService:
    """Get the singleton tablet service instance."""
    global _tablet_service
    if _tablet_service is None:
        _tablet_service = TabletService()
    return _tablet_service
