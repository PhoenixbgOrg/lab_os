"""
Perfume Label Schema
====================
Product-aware label schema for perfume products with:
- Olfactory pyramid visualization
- Ingredient breakdown with accord expansion
- Concentration and volume display
- Maturation information
"""

from typing import Dict, List, Optional, Any
from datetime import datetime

from .label_schema import LabelSchema, LabelSection, LabelField
from .perfume_models import (
    Formula, PerfumeBatch, ConcentrationType, NoteType, WorkflowStage
)


class PerfumeLabelSchema(LabelSchema):
    """
    Enhanced label schema for perfume products.
    
    Features:
    - Full ingredient disclosure with accord breakdown
    - Olfactory pyramid section
    - Concentration badge
    - Maturation information
    - Evaluation scores
    """
    
    product_type = "perfume"
    label_size = (576, 768)  # Larger label for perfume
    margin = 12
    line_spacing = 6
    
    def _build_schema(self) -> None:
        """Build the perfume label schema with all sections."""
        
        # Header section - Brand and Product Name
        header_section = LabelSection(
            name="header",
            title=None,
            order=0
        )
        header_section.fields = [
            LabelField("brand", "Марка", required=True, order=0),
            LabelField("perfume_name", "Парфюм", required=True, order=1),
        ]
        self.sections.append(header_section)
        
        # Batch info section
        batch_section = LabelSection(
            name="batch",
            order=1
        )
        batch_section.fields = [
            LabelField("batch_id", "Партида", required=True, order=0),
            LabelField("date", "Дата", required=True, order=1,
                      formatter=lambda v: v[:10] if v else ""),
        ]
        self.sections.append(batch_section)
        
        # Concentration & Volume section
        volume_section = LabelSection(
            name="volume",
            title="Спецификации",
            order=2
        )
        volume_section.fields = [
            LabelField("concentration", "Концентрация", required=True, order=0),
            LabelField("volume_ml", "Обем", required=True, order=1,
                      formatter=lambda v: f"{v} мл" if v else ""),
            LabelField("fragrance_volume", "Чист аромат", order=2,
                      formatter=lambda v: f"{v} мл" if v else ""),
            LabelField("alcohol_volume", "Алкохол", order=3,
                      formatter=lambda v: f"{v} мл" if v else ""),
        ]
        self.sections.append(volume_section)
        
        # Olfactory pyramid section
        pyramid_section = LabelSection(
            name="pyramid",
            title="Олфакторна пирамида",
            order=3,
            conditional=lambda batch: bool(batch.get("show_pyramid", True))
        )
        pyramid_section.fields = [
            LabelField("top_notes", "Връхни нотки", order=0),
            LabelField("heart_notes", "Средни нотки", order=1),
            LabelField("base_notes", "Базови нотки", order=2),
        ]
        self.sections.append(pyramid_section)
        
        # Full ingredients section
        ingredients_section = LabelSection(
            name="ingredients",
            title="Съставки",
            order=4,
            conditional=lambda batch: bool(batch.get("show_ingredients", True))
        )
        ingredients_section.fields = [
            LabelField("ingredients_list", "", order=0),
        ]
        self.sections.append(ingredients_section)
        
        # Accord expansion section
        accord_section = LabelSection(
            name="accords",
            title="Използвани акорди",
            order=5,
            conditional=lambda batch: bool(batch.get("accords_used"))
        )
        accord_section.fields = [
            LabelField("accords_used", "", order=0),
        ]
        self.sections.append(accord_section)
        
        # Maturation section
        maturation_section = LabelSection(
            name="maturation",
            title="Отлежаване",
            order=6,
            conditional=lambda batch: bool(batch.get("maturation_weeks"))
        )
        maturation_section.fields = [
            LabelField("maturation_weeks", "Седмици", order=0,
                      formatter=lambda v: f"{v} седмици" if v else ""),
            LabelField("maturation_status", "Статус", order=1),
        ]
        self.sections.append(maturation_section)
        
        # Production section
        production_section = LabelSection(
            name="production",
            order=7
        )
        production_section.fields = [
            LabelField("operator", "Парфюмер", required=True, order=0),
            LabelField("crafted_by", "Изработка", order=1),
        ]
        self.sections.append(production_section)
        
        # Evaluation section
        evaluation_section = LabelSection(
            name="evaluation",
            title="Оценка",
            order=8,
            conditional=lambda batch: bool(batch.get("evaluation_score"))
        )
        evaluation_section.fields = [
            LabelField("evaluation_score", "Обща оценка", order=0,
                      formatter=lambda v: f"{v}/5" if v else ""),
            LabelField("evaluation_rating", "Рейтинг", order=1),
        ]
        self.sections.append(evaluation_section)
        
        # Safety section
        safety_section = LabelSection(
            name="safety",
            title="⚠️ Безопасност",
            order=9
        )
        safety_section.fields = [
            LabelField("alcohol_content", "Алкохол", order=0,
                      formatter=lambda v: f"{v}%" if v else ""),
            LabelField("safety_warnings", "Предупреждения", order=1),
        ]
        self.sections.append(safety_section)
    
    def get_title(self, batch_data: Dict[str, Any]) -> str:
        """Get perfume-specific title."""
        name = batch_data.get("perfume_name", "")
        if name:
            return name.upper()
        return "FRAGRANCE"
    
    def generate_label_data(
        self,
        batch: PerfumeBatch,
        brand: str = "Atelier Parfum",
        crafted_by: str = "",
        include_warnings: bool = True
    ) -> Dict[str, Any]:
        """
        Generate label data from a perfume batch.
        
        Args:
            batch: The perfume batch
            brand: Brand name to display
            crafted_by: Creator name
            include_warnings: Include standard warnings
            
        Returns:
            Dictionary of label field values
        """
        formula = batch.formula
        
        # Format notes for display
        top_notes_str = self._format_notes(formula.top_notes)
        heart_notes_str = self._format_notes(formula.heart_notes)
        base_notes_str = self._format_notes(formula.base_notes)
        
        # Format ingredients list
        ingredients_str = self._format_ingredients(formula)
        
        # Format concentration
        conc_display = formula.concentration.display_name
        
        # Format volume
        volume_str = f"{int(formula.target_volume_ml)}"
        fragrance_vol = f"{formula.fragrance_volume_ml:.1f}"
        alcohol_vol = f"{formula.alcohol_volume_ml:.1f}"
        
        # Calculate alcohol percentage
        alcohol_pct = 100 - formula.concentration.default_percent
        
        # Maturation info
        maturation_weeks = ""
        maturation_status = ""
        if batch.maturation:
            maturation_weeks = str(batch.maturation.expected_weeks)
            if batch.maturation.is_complete:
                maturation_status = "Завършено"
            else:
                maturation_status = f"{batch.maturation.progress_percent:.0f}%"
        
        # Evaluation
        eval_score = ""
        eval_rating = ""
        if batch.evaluation:
            eval_score = f"{batch.evaluation.overall_score:.1f}"
            eval_rating = batch.evaluation.rating
        
        # Warnings
        warnings_str = ""
        if include_warnings:
            warnings_str = "Запалимо. Само за външна употреба.\\nДалеч от деца."
        
        return {
            "brand": brand,
            "perfume_name": formula.name,
            "batch_id": batch.batch_id,
            "date": batch.created_at.strftime("%Y-%m-%d"),
            "concentration": conc_display,
            "volume_ml": volume_str,
            "fragrance_volume": fragrance_vol,
            "alcohol_volume": alcohol_vol,
            "alcohol_content": str(alcohol_pct),
            "top_notes": top_notes_str,
            "heart_notes": heart_notes_str,
            "base_notes": base_notes_str,
            "ingredients_list": ingredients_str,
            "maturation_weeks": maturation_weeks,
            "maturation_status": maturation_status,
            "operator": crafted_by,
            "crafted_by": f"Ръчно изработен от {crafted_by}" if crafted_by else "",
            "evaluation_score": eval_score,
            "evaluation_rating": eval_rating,
            "safety_warnings": warnings_str,
            "show_pyramid": True,
            "show_ingredients": True,
        }
    
    def _format_notes(self, notes: List[Any]) -> str:
        """Format notes list for display."""
        if not notes:
            return ""
        
        # Sort by percentage (descending)
        sorted_notes = sorted(notes, key=lambda x: x.percentage, reverse=True)
        
        # Take top 4 notes
        top_notes = sorted_notes[:4]
        
        # Format as "Note, Note, Note"
        parts = [note.name for note in top_notes]
        return ", ".join(parts)
    
    def _format_ingredients(self, formula: Formula) -> str:
        """Format full ingredients list for label."""
        if not formula.ingredients:
            return ""
        
        # Sort by percentage (descending)
        sorted_ing = sorted(formula.ingredients, key=lambda x: x.percentage, reverse=True)
        
        # Format as comma-separated list
        parts = []
        for ing in sorted_ing[:15]:  # Limit to 15 ingredients
            parts.append(f"{ing.name} ({ing.percentage:.1f}%)")
        
        return ", ".join(parts)
