# -*- coding: utf-8 -*-
"""
Candle Service
==============
Core service for candle formula creation, batch management, and calculations.
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from datetime import datetime
import json

from lab_os.domain.candle_models import (
    CandleFormula, CandleBatch, CureRecord, CandleWorkflowStage,
    WaxType, WickType, VesselType,
    calculate_fragrance_weights, get_recommended_wicks, estimate_burn_time
)


@dataclass
class FormulaValidationResult:
    """Result of formula validation."""
    is_valid: bool
    errors: List[str]
    warnings: List[str]


@dataclass
class BatchCalculationResult:
    """Result of batch calculations."""
    wax_weight_g: float
    fragrance_weight_g: float
    total_weight_g: float
    per_candle_wax_g: float
    per_candle_fragrance_g: float
    estimated_burn_time_hours: int
    cure_days: int
    recommended_pour_temp_f: int
    recommended_wicks: List[WickType]


class CandleService:
    """
    Main service for candle operations.
    Handles formula creation, batch management, workflow tracking.
    """
    
    def __init__(self):
        self.batches: Dict[str, CandleBatch] = {}
        self.formulas: Dict[str, CandleFormula] = {}
        self._initialize_default_formulas()
    
    def _initialize_default_formulas(self):
        """Initialize some default candle formulas."""
        defaults = [
            CandleFormula(
                name="Classic Soy Lavender",
                wax_type=WaxType.SOY_GOLDEN_464,
                fragrance_load_percent=8.0,
                fragrance_name="Lavender Essential Oil",
                wick_type=WickType.CD_8,
                vessel_type=VesselType.JAR_8_OZ,
                target_weight_g=200,
                vessel_count=6,
                description="Classic lavender scent in soy wax"
            ),
            CandleFormula(
                name="Coconut Vanilla",
                wax_type=WaxType.COCONUT_C3,
                fragrance_load_percent=10.0,
                fragrance_name="Vanilla Bean",
                wick_type=WickType.ECO_8,
                vessel_type=VesselType.JAR_9_OZ,
                target_weight_g=227,
                vessel_count=6,
                description="Rich vanilla in coconut wax"
            ),
            CandleFormula(
                name="Beeswax Unscented",
                wax_type=WaxType.BEESWHITE,
                fragrance_load_percent=0.0,
                fragrance_name="Unscented",
                wick_type=WickType.CD_6,
                vessel_type=VesselType.JAR_6_OZ,
                target_weight_g=150,
                vessel_count=8,
                description="Pure beeswax, no fragrance"
            ),
        ]
        
        for formula in defaults:
            self.formulas[formula.name] = formula
    
    # ==================== Formula Operations ====================
    
    def create_formula(
        self,
        name: str,
        wax_type: WaxType,
        fragrance_load_percent: float,
        fragrance_name: str,
        wick_type: Optional[WickType] = None,
        vessel_type: Optional[VesselType] = None,
        target_weight_g: float = 200.0,
        vessel_count: int = 1,
        description: str = "",
        colorant: Optional[str] = None,
        additives: List[str] = None
    ) -> Tuple[CandleFormula, FormulaValidationResult]:
        """
        Create and validate a new candle formula.
        
        Returns:
            (Formula object, validation result)
        """
        formula = CandleFormula(
            name=name,
            wax_type=wax_type,
            fragrance_load_percent=fragrance_load_percent,
            fragrance_name=fragrance_name,
            wick_type=wick_type,
            vessel_type=vessel_type,
            target_weight_g=target_weight_g,
            vessel_count=vessel_count,
            description=description,
            colorant=colorant,
            additives=additives or []
        )
        
        # Validate
        validation = self.validate_formula(formula)
        
        if validation.is_valid:
            self.formulas[name] = formula
        
        return formula, validation
    
    def validate_formula(self, formula: CandleFormula) -> FormulaValidationResult:
        """
        Validate a candle formula.
        
        Returns:
            FormulaValidationResult with is_valid, errors, warnings
        """
        errors = []
        warnings = []
        
        # Validate fragrance load
        valid, msg = formula.validate_fragrance_load()
        if not valid:
            errors.append(msg)
        
        # Check for common issues
        if formula.fragrance_load_percent > formula.wax_type.max_fragrance_percent - 2:
            warnings.append(f"Fragrance load near maximum for {formula.wax_type.display_name}")
        
        if formula.vessel_count < 1:
            errors.append("Vessel count must be at least 1")
        
        if formula.target_weight_g < 50:
            warnings.append("Target weight seems low (< 50g)")
        
        # Wick/vessel compatibility
        if formula.wick_type and formula.vessel_type:
            if not formula.wick_type.is_suitable_for(formula.vessel_type.diameter_in):
                warnings.append(
                    f"Wick {formula.wick_type.display_name} may not be optimal for "
                    f"{formula.vessel_type.diameter_in}\" vessel"
                )
        
        # Recommend wick if not specified
        if not formula.wick_type and formula.vessel_type:
            recommendations = formula.recommend_wicks()
            if recommendations:
                wick_names = ", ".join(w.display_name for w in recommendations[:2])
                warnings.append(f"Consider wick: {wick_names}")
        
        return FormulaValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )
    
    def calculate_batch(self, formula: CandleFormula) -> BatchCalculationResult:
        """Calculate batch weights and estimates."""
        weights = calculate_fragrance_weights(
            formula.vessel_count,
            formula.target_weight_g,
            formula.fragrance_load_percent
        )
        
        recommended_wicks = formula.recommend_wicks()
        
        return BatchCalculationResult(
            wax_weight_g=weights["wax_g"],
            fragrance_weight_g=weights["fragrance_g"],
            total_weight_g=weights["total_g"],
            per_candle_wax_g=weights["per_candle_wax_g"],
            per_candle_fragrance_g=weights["per_candle_fragrance_g"],
            estimated_burn_time_hours=formula.estimated_burn_time_hours,
            cure_days=formula.cure_days,
            recommended_pour_temp_f=formula.recommended_pour_temp_f,
            recommended_wicks=recommended_wicks
        )
    
    def get_formula(self, name: str) -> Optional[CandleFormula]:
        """Get a formula by name."""
        return self.formulas.get(name)
    
    def get_all_formulas(self) -> List[CandleFormula]:
        """Get all formulas."""
        return list(self.formulas.values())
    
    def delete_formula(self, name: str) -> bool:
        """Delete a formula. Returns True if deleted."""
        if name in self.formulas:
            del self.formulas[name]
            return True
        return False
    
    # ==================== Batch Operations ====================
    
    def create_batch(
        self,
        batch_id: str,
        formula: CandleFormula,
        operator: str = "",
        vessel_ids: List[str] = None
    ) -> CandleBatch:
        """Create a new candle batch."""
        batch = CandleBatch(
            batch_id=batch_id,
            formula=formula,
            operator=operator,
            vessel_ids=vessel_ids or []
        )
        self.batches[batch_id] = batch
        return batch
    
    def get_batch(self, batch_id: str) -> Optional[CandleBatch]:
        """Get a batch by ID."""
        return self.batches.get(batch_id)
    
    def get_all_batches(self) -> List[CandleBatch]:
        """Get all batches."""
        return list(self.batches.values())
    
    def get_batches_by_stage(self, stage: CandleWorkflowStage) -> List[CandleBatch]:
        """Get batches at a specific workflow stage."""
        return [b for b in self.batches.values() if b.current_stage == stage]
    
    def get_batches_curing(self) -> List[CandleBatch]:
        """Get batches currently in cure."""
        return [
            b for b in self.batches.values() 
            if b.cure_record and not b.cure_record.is_complete
        ]
    
    def advance_workflow(self, batch_id: str, notes: str = "") -> bool:
        """Advance batch to next workflow stage."""
        batch = self.batches.get(batch_id)
        if not batch:
            return False
        
        batch.advance_stage(notes)
        
        # Auto-start cure when reaching cure stage
        if batch.current_stage == CandleWorkflowStage.CURE_REST and not batch.cure_record:
            batch.start_cure()
        
        return True
    
    def record_temperatures(
        self,
        batch_id: str,
        melt_temp: Optional[float] = None,
        pour_temp: Optional[float] = None,
        room_temp: Optional[float] = None
    ) -> bool:
        """Record production temperatures."""
        batch = self.batches.get(batch_id)
        if not batch:
            return False
        
        if melt_temp is not None:
            batch.melt_temperature = melt_temp
        if pour_temp is not None:
            batch.pour_temperature = pour_temp
        if room_temp is not None:
            batch.room_temperature = room_temp
        
        return True
    
    def record_pour(self, batch_id: str, temperature_f: float, notes: str = "") -> bool:
        """Record pour completion."""
        batch = self.batches.get(batch_id)
        if not batch:
            return False
        
        batch.pour_temperature = temperature_f
        batch.pour_time = datetime.now()
        
        return True
    
    def record_qc(
        self,
        batch_id: str,
        passed: bool,
        notes: str = "",
        inspector: str = "",
        hot_throw: int = None,
        cold_throw: int = None
    ) -> bool:
        """Record quality control results."""
        batch = self.batches.get(batch_id)
        if not batch:
            return False
        
        batch.record_qc(passed, notes, inspector, hot_throw, cold_throw)
        return True
    
    def get_batch_status(self, batch_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive batch status."""
        batch = self.batches.get(batch_id)
        if not batch:
            return None
        
        calc = self.calculate_batch(batch.formula)
        
        status = {
            "batch_id": batch.batch_id,
            "formula_name": batch.formula.name,
            "current_stage": batch.current_stage.display_name,
            "stage_order": batch.current_stage.order,
            "stage_description": batch.current_stage.description,
            "days_in_production": batch.days_in_production,
            "is_complete": batch.is_complete,
            "can_burn": batch.can_burn,
            "operator": batch.operator,
            
            # Calculations
            "calculations": {
                "wax_weight_g": calc.wax_weight_g,
                "fragrance_weight_g": calc.fragrance_weight_g,
                "total_weight_g": calc.total_weight_g,
                "estimated_burn_time_hours": calc.estimated_burn_time_hours,
                "cure_days": calc.cure_days,
                "recommended_pour_temp_f": calc.recommended_pour_temp_f,
            },
            
            # Temperatures
            "temperatures": {
                "melt_f": batch.melt_temperature,
                "pour_f": batch.pour_temperature,
                "room_f": batch.room_temperature,
            },
        }
        
        # Cure status
        if batch.cure_record:
            status["cure"] = {
                "progress_percent": batch.cure_record.progress_percent,
                "days_remaining": batch.cure_record.days_remaining,
                "is_complete": batch.cure_record.is_complete,
                "expected_days": batch.cure_record.expected_days,
                "status_text": batch.cure_record.status_text,
            }
        else:
            status["cure"] = {
                "progress_percent": 0,
                "days_remaining": batch.formula.cure_days,
                "is_complete": False,
                "expected_days": batch.formula.cure_days,
                "status_text": "Not started",
            }
        
        # QC
        status["qc"] = {
            "passed": batch.qc_passed,
            "date": batch.qc_date.isoformat() if batch.qc_date else None,
            "inspector": batch.qc_inspector,
            "notes": batch.qc_notes,
            "hot_throw": batch.hot_throw_score,
            "cold_throw": batch.cold_throw_score,
        }
        
        # Stage history
        status["stage_history"] = [
            {
                "stage": stage.display_name,
                "timestamp": ts.isoformat(),
                "notes": notes
            }
            for stage, ts, notes in batch.stage_history
        ]
        
        return status
    
    # ==================== Library Access ====================
    
    def get_wax_types(self) -> List[WaxType]:
        """Get all available wax types."""
        return list(WaxType)
    
    def get_wick_types(self) -> List[WickType]:
        """Get all available wick types."""
        return list(WickType)
    
    def get_vessel_types(self) -> List[VesselType]:
        """Get all available vessel types."""
        return list(VesselType)
    
    def get_workflow_stages(self) -> List[CandleWorkflowStage]:
        """Get all workflow stages."""
        return list(CandleWorkflowStage)
    
    def recommend_wicks_for_vessel(self, vessel_diameter_in: float) -> List[WickType]:
        """Get wick recommendations for vessel diameter."""
        return get_recommended_wicks(vessel_diameter_in)
    
    # ==================== Export Operations ====================
    
    def export_batch_json(self, batch_id: str) -> Optional[str]:
        """Export batch to JSON string."""
        batch = self.batches.get(batch_id)
        if not batch:
            return None
        
        return json.dumps(batch.to_dict(), indent=2, ensure_ascii=False)
    
    def export_all_batches_csv(self) -> str:
        """Export all batches to CSV format."""
        import io
        import csv
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            "Batch ID", "Date", "Formula", "Wax Type", "Fragrance",
            "FO Load %", "Vessels", "Weight/candle", "Total Weight",
            "Stage", "Cure %", "QC Passed", "Est. Burn Time"
        ])
        
        # Data rows
        for batch in self.batches.values():
            formula = batch.formula
            calc = self.calculate_batch(formula)
            cure_pct = batch.cure_record.progress_percent if batch.cure_record else 0
            
            writer.writerow([
                batch.batch_id,
                batch.created_at.strftime("%Y-%m-%d"),
                formula.name,
                formula.wax_type.display_name,
                formula.fragrance_name,
                formula.fragrance_load_percent,
                formula.vessel_count,
                formula.target_weight_g,
                calc.total_weight_g,
                batch.current_stage.display_name,
                f"{cure_pct:.0f}%",
                "Yes" if batch.qc_passed else "No",
                f"{calc.estimated_burn_time_hours}h"
            ])
        
        return output.getvalue()


# Singleton instance
_candle_service: Optional[CandleService] = None


def get_candle_service() -> CandleService:
    """Get or create the singleton candle service."""
    global _candle_service
    if _candle_service is None:
        _candle_service = CandleService()
    return _candle_service
