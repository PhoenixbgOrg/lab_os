"""
Perfume Service
===============
Core service for perfume formula parsing, accord expansion, and calculations.
Ported and enhanced from perfume_recipe_builder_linux_gui.py
"""

import re
from typing import Dict, List, Optional, Tuple, Set
from dataclasses import dataclass
from datetime import datetime

from lab_os.domain.perfume_models import (
    Formula, Ingredient, Accord, PerfumeBatch, MaturationRecord,
    EvaluationScores, ConcentrationType, NoteType, WorkflowStage,
    ACCORD_LIBRARY, get_note_for_ingredient, get_maturation_weeks
)


@dataclass
class ParseResult:
    """Result of formula parsing."""
    success: bool
    ingredients: List[Ingredient]
    errors: List[str]
    warnings: List[str]
    total_percentage: float = 0.0


@dataclass
class ExpansionResult:
    """Result of accord expansion."""
    expanded_ingredients: List[Ingredient]
    expansion_log: List[str]
    accord_count: int = 0
    ingredient_count: int = 0


class FormulaParser:
    """Parse perfume formula text into structured ingredients."""
    
    # Formula syntax patterns
    LINE_PATTERN = re.compile(r'^\s*([^:#]+?)\s*:\s*([\d.]+)\s*(?:#.*)?$')
    COMMENT_PATTERN = re.compile(r'#.*$')
    
    def __init__(self, accord_library: Optional[Dict[str, Accord]] = None):
        self.accord_library = accord_library or ACCORD_LIBRARY
    
    def parse(self, formula_text: str) -> ParseResult:
        """
        Parse formula text into ingredients.
        
        Syntax:
            IngredientName: Percentage  # Comment
            
        Example:
            Bergamot: 15
            Rose: 20
            WOODY_BASE: 25
            Sandalwood: 10
        """
        ingredients = []
        errors = []
        warnings = []
        
        if not formula_text or not formula_text.strip():
            return ParseResult(
                success=False,
                ingredients=[],
                errors=["Formula is empty"],
                warnings=[]
            )
        
        lines = formula_text.strip().split('\n')
        line_num = 0
        
        for line in lines:
            line_num += 1
            line = line.strip()
            
            # Skip empty lines and pure comments
            if not line or line.startswith('#'):
                continue
            
            # Parse line
            match = self.LINE_PATTERN.match(line)
            if not match:
                errors.append(f"Line {line_num}: Invalid syntax '{line}'")
                continue
            
            name = match.group(1).strip()
            percent_str = match.group(2).strip()
            
            # Validate name
            if not name:
                errors.append(f"Line {line_num}: Missing ingredient name")
                continue
            
            # Parse percentage
            try:
                percentage = float(percent_str)
            except ValueError:
                errors.append(f"Line {line_num}: Invalid percentage '{percent_str}'")
                continue
            
            # Validate percentage
            if percentage < 0:
                errors.append(f"Line {line_num}: Negative percentage not allowed")
                continue
            if percentage > 100:
                errors.append(f"Line {line_num}: Percentage cannot exceed 100")
                continue
            
            # Check if it's an accord
            is_accord = name.upper() in self.accord_library
            
            # Create ingredient
            ingredient = Ingredient(
                name=name,
                percentage=percentage,
                note_type=get_note_for_ingredient(name) if not is_accord else None,
                is_accord=is_accord
            )
            ingredients.append(ingredient)
        
        # Calculate total
        total = sum(ing.percentage for ing in ingredients)
        
        # Check for duplicate ingredients
        seen_names = set()
        for ing in ingredients:
            if ing.name in seen_names:
                warnings.append(f"Duplicate ingredient: {ing.name}")
            seen_names.add(ing.name)
        
        # Validate total percentage
        if total > 100.1:
            warnings.append(f"Total percentage ({total:.1f}%) exceeds 100%")
        elif total < 99.9:
            warnings.append(f"Total percentage ({total:.1f}%) is less than 100%")
        
        return ParseResult(
            success=len(errors) == 0,
            ingredients=ingredients,
            errors=errors,
            warnings=warnings,
            total_percentage=total
        )
    
    def parse_with_expansion(self, formula_text: str) -> Tuple[ParseResult, ExpansionResult]:
        """Parse formula and expand all accords."""
        parse_result = self.parse(formula_text)
        
        if not parse_result.success:
            return parse_result, ExpansionResult([], [], 0, 0)
        
        expansion = self.expand_accords(parse_result.ingredients)
        return parse_result, expansion
    
    def expand_accords(self, ingredients: List[Ingredient]) -> ExpansionResult:
        """
        Expand accord ingredients into their constituent parts.
        
        Example:
            WOODY_BASE: 25% -> Sandalwood: 12.5%, Cedarwood: 7.5%, Vetiver: 5%
        """
        expanded = []
        expansion_log = []
        accord_count = 0
        
        for ingredient in ingredients:
            if ingredient.is_accord:
                accord_name = ingredient.name.upper()
                if accord_name in self.accord_library:
                    accord = self.accord_library[accord_name]
                    accord_count += 1
                    
                    expansion_log.append(
                        f"Expanding {ingredient.name} ({ingredient.percentage}%)"
                    )
                    
                    # Expand accord
                    expanded_parts = accord.expand(ingredient.percentage)
                    expanded.extend(expanded_parts)
                    
                    for part in expanded_parts:
                        expansion_log.append(
                            f"  -> {part.name}: {part.percentage:.2f}%"
                        )
                else:
                    expansion_log.append(
                        f"WARNING: Unknown accord '{ingredient.name}'"
                    )
                    # Keep as-is if accord not found
                    expanded.append(ingredient)
            else:
                expanded.append(ingredient)
        
        # Merge duplicate ingredients
        merged = self._merge_duplicates(expanded)
        
        return ExpansionResult(
            expanded_ingredients=merged,
            expansion_log=expansion_log,
            accord_count=accord_count,
            ingredient_count=len(merged)
        )
    
    def _merge_duplicates(self, ingredients: List[Ingredient]) -> List[Ingredient]:
        """Merge ingredients with the same name, summing percentages."""
        merged: Dict[str, Ingredient] = {}
        
        for ing in ingredients:
            if ing.name in merged:
                # Sum percentages
                existing = merged[ing.name]
                existing.percentage += ing.percentage
                # Track that this was expanded from multiple sources
                if ing.expanded_from:
                    if existing.expanded_from:
                        existing.expanded_from += f", {ing.expanded_from}"
                    else:
                        existing.expanded_from = ing.expanded_from
            else:
                merged[ing.name] = Ingredient(
                    name=ing.name,
                    percentage=ing.percentage,
                    note_type=ing.note_type or get_note_for_ingredient(ing.name),
                    is_accord=False,
                    expanded_from=ing.expanded_from
                )
        
        return list(merged.values())


class PerfumeService:
    """
    Main service for perfume operations.
    Handles formula parsing, batch creation, workflow management.
    """
    
    def __init__(self):
        self.parser = FormulaParser()
        self.accord_library = ACCORD_LIBRARY
        self.batches: Dict[str, PerfumeBatch] = {}
        self.formulas: Dict[str, Formula] = {}
    
    # ==================== Formula Operations ====================
    
    def create_formula(
        self,
        name: str,
        formula_text: str,
        concentration: ConcentrationType,
        target_volume_ml: float,
        description: str = "",
        creator: str = ""
    ) -> Tuple[Optional[Formula], List[str], List[str]]:
        """
        Create a complete formula from text.
        
        Returns:
            (Formula object, errors, warnings)
        """
        # Parse and expand
        parse_result, expansion = self.parser.parse_with_expansion(formula_text)
        
        errors = parse_result.errors[:]
        warnings = parse_result.warnings[:]
        
        if not parse_result.success:
            return None, errors, warnings
        
        # Add expansion log as info (not error)
        # warnings.extend(expansion.expansion_log)
        
        # Organize by pyramid
        top_notes = []
        heart_notes = []
        base_notes = []
        
        for ing in expansion.expanded_ingredients:
            note = ing.note_type or get_note_for_ingredient(ing.name)
            if note == NoteType.TOP:
                top_notes.append(ing)
            elif note == NoteType.HEART:
                heart_notes.append(ing)
            else:
                base_notes.append(ing)
        
        formula = Formula(
            name=name,
            concentration=concentration,
            target_volume_ml=target_volume_ml,
            ingredients=expansion.expanded_ingredients,
            description=description,
            creator=creator,
            top_notes=top_notes,
            heart_notes=heart_notes,
            base_notes=base_notes
        )
        
        # Validate pyramid balance
        pyramid = formula.pyramid_balance
        if pyramid['top'] > 40:
            warnings.append(f"High top note percentage ({pyramid['top']:.1f}%) - may be too volatile")
        if pyramid['base'] < 15:
            warnings.append(f"Low base note percentage ({pyramid['base']:.1f}%) - may lack longevity")
        
        # Store formula
        self.formulas[name] = formula
        
        return formula, errors, warnings
    
    def validate_formula(self, formula: Formula) -> Tuple[bool, List[str]]:
        """
        Validate a formula for production readiness.
        
        Returns:
            (is_valid, list of issues)
        """
        issues = []
        
        # Check percentage balance
        if not formula.is_balanced:
            issues.append(f"Formula must total 100% (currently {formula.total_percentage:.1f}%)")
        
        # Check minimum ingredients
        if len(formula.ingredients) < 3:
            issues.append("Formula should have at least 3 ingredients")
        
        # Check pyramid balance
        pyramid = formula.pyramid_balance
        if pyramid['top'] > 35:
            issues.append("Top notes exceed 35% - may evaporate too quickly")
        if pyramid['base'] < 10:
            issues.append("Base notes below 10% - may lack staying power")
        
        # Check for common issues
        top_total = sum(ing.percentage for ing in formula.top_notes)
        if top_total > 30:
            issues.append("High top note concentration detected")
        
        return len(issues) == 0, issues
    
    def get_formula_breakdown(self, formula: Formula) -> Dict:
        """Get detailed formula breakdown for display."""
        breakdown = {
            'name': formula.name,
            'concentration': formula.concentration.display_name,
            'target_volume': formula.target_volume_ml,
            'fragrance_volume': formula.fragrance_volume_ml,
            'alcohol_volume': formula.alcohol_volume_ml,
            'total_percentage': formula.total_percentage,
            'is_balanced': formula.is_balanced,
            'pyramid': formula.pyramid_balance,
            'ingredients': []
        }
        
        for ing in formula.ingredients:
            volume = ing.volume_ml(formula.target_volume_ml)
            fragrance_volume = ing.volume_ml(formula.fragrance_volume_ml)
            
            breakdown['ingredients'].append({
                'name': ing.name,
                'percentage': ing.percentage,
                'volume_ml': volume,
                'fragrance_volume_ml': fragrance_volume,
                'note_type': ing.note_type.display_name if ing.note_type else "Unknown",
                'expanded_from': ing.expanded_from or ""
            })
        
        return breakdown
    
    # ==================== Batch Operations ====================
    
    def create_batch(
        self,
        batch_id: str,
        formula: Formula,
        vessel_id: str = "",
        storage_location: str = ""
    ) -> PerfumeBatch:
        """Create a new perfume batch."""
        batch = PerfumeBatch(
            batch_id=batch_id,
            formula=formula,
            vessel_id=vessel_id,
            storage_location=storage_location
        )
        self.batches[batch_id] = batch
        return batch
    
    def start_macration(self, batch_id: str, weeks: Optional[int] = None):
        """Start maturation for a batch."""
        batch = self.batches.get(batch_id)
        if not batch:
            raise ValueError(f"Batch {batch_id} not found")
        
        if weeks is None:
            weeks = get_maturation_weeks(batch.formula.concentration)
        
        batch.maturation = MaturationRecord(
            start_date=datetime.now(),
            expected_weeks=weeks
        )
    
    def record_evaluation(
        self,
        batch_id: str,
        scores: EvaluationScores
    ):
        """Record evaluation scores for a batch."""
        batch = self.batches.get(batch_id)
        if not batch:
            raise ValueError(f"Batch {batch_id} not found")
        
        scores.evaluated_at = datetime.now()
        batch.evaluation = scores
    
    def advance_workflow(self, batch_id: str, notes: str = ""):
        """Advance batch to next workflow stage."""
        batch = self.batches.get(batch_id)
        if not batch:
            raise ValueError(f"Batch {batch_id} not found")
        
        batch.advance_stage(notes)
        
        # Auto-start maceration when reaching that stage
        if batch.current_stage == WorkflowStage.MACERATION and not batch.maturation:
            self.start_macration(batch_id)
    
    def complete_qc(self, batch_id: str, passed: bool, notes: str = ""):
        """Complete quality control for a batch."""
        batch = self.batches.get(batch_id)
        if not batch:
            raise ValueError(f"Batch {batch_id} not found")
        
        batch.qc_passed = passed
        batch.qc_notes = notes
        batch.qc_date = datetime.now()
    
    def get_batch_status(self, batch_id: str) -> Optional[Dict]:
        """Get comprehensive batch status."""
        batch = self.batches.get(batch_id)
        if not batch:
            return None
        
        status = {
            'batch_id': batch.batch_id,
            'formula_name': batch.formula.name,
            'current_stage': batch.current_stage.display_name,
            'stage_order': batch.current_stage.order,
            'days_in_production': batch.days_in_production,
            'is_complete': batch.is_complete,
            'created_at': batch.created_at.isoformat(),
        }
        
        # Maturation status
        if batch.maturation:
            status['maturation'] = {
                'progress_percent': batch.maturation.progress_percent,
                'days_remaining': batch.maturation.days_remaining,
                'is_complete': batch.maturation.is_complete,
                'expected_weeks': batch.maturation.expected_weeks
            }
        
        # Evaluation
        if batch.evaluation:
            status['evaluation'] = {
                'overall_score': batch.evaluation.overall_score,
                'rating': batch.evaluation.rating,
                'evaluated_at': batch.evaluation.evaluated_at.isoformat() if batch.evaluation.evaluated_at else None
            }
        
        # QC
        status['qc'] = {
            'passed': batch.qc_passed,
            'qc_date': batch.qc_date.isoformat() if batch.qc_date else None
        }
        
        return status
    
    # ==================== Accord Operations ====================
    
    def get_accord_list(self) -> List[Dict]:
        """Get list of all available accords."""
        return [
            {
                'name': accord.name,
                'description': accord.description,
                'category': accord.category.display_name if accord.category else "Unknown",
                'ingredient_count': len(accord.ingredients),
                'ingredients': accord.ingredients
            }
            for accord in self.accord_library.values()
        ]
    
    def get_accord(self, name: str) -> Optional[Accord]:
        """Get a specific accord by name."""
        return self.accord_library.get(name.upper())
    
    def preview_expansion(self, formula_text: str) -> ExpansionResult:
        """Preview accord expansion without creating formula."""
        parse_result = self.parser.parse(formula_text)
        if not parse_result.success:
            return ExpansionResult([], parse_result.errors, 0, 0)
        
        return self.parser.expand_accords(parse_result.ingredients)


# Singleton instance
_perfume_service: Optional[PerfumeService] = None


def get_perfume_service() -> PerfumeService:
    """Get or create the singleton perfume service."""
    global _perfume_service
    if _perfume_service is None:
        _perfume_service = PerfumeService()
    return _perfume_service
