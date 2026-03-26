# -*- coding: utf-8 -*-
"""
Product-specific label schema implementations.
"""

from .label_schema import LabelSchema, LabelSection, LabelField
from lab_os.core import ProductType


class TabletLabelSchema(LabelSchema):
    """Label schema for repellent tablets."""
    
    product_type = ProductType.TABLET
    
    def _build_schema(self) -> None:
        # Main info section
        main_section = LabelSection(
            name="main",
            title=None,
            order=0
        )
        main_section.fields = [
            LabelField("id", "Партида", required=True, order=0),
            LabelField("date", "Дата", required=True, order=1, 
                      formatter=lambda v: v[:10] if v else ""),
            LabelField("formula_version", "Формула", required=True, order=2),
        ]
        self.sections.append(main_section)
        
        # Quantity section
        qty_section = LabelSection(
            name="quantity",
            order=1
        )
        qty_section.fields = [
            LabelField("quantity", "Количество", required=True, order=0,
                      formatter=lambda v: f"{v} бр" if v else ""),
            LabelField("weight", "Тегло", required=True, order=1,
                      formatter=lambda v: f"{v}г всеки" if v else ""),
        ]
        self.sections.append(qty_section)
        
        # Production section
        prod_section = LabelSection(
            name="production",
            order=2
        )
        prod_section.fields = [
            LabelField("operator", "Оператор", required=True, order=0),
            LabelField("status", "Статус", required=False, order=1),
        ]
        self.sections.append(prod_section)
        
        # QC section (conditional)
        qc_section = LabelSection(
            name="qc",
            title="Качествен контрол",
            order=3,
            conditional=lambda batch: bool(batch.get("qc"))
        )
        qc_section.fields = [
            LabelField("qc_burn_time", "Време на горене", order=0,
                      formatter=lambda v: f"{v} мин" if v else ""),
            LabelField("qc_smoke", "Пушек", order=1),
            LabelField("qc_aroma", "Аромат", order=2),
        ]
        self.sections.append(qc_section)
        
        # Warning section
        warning_section = LabelSection(
            name="warnings",
            title="⚠️ ВНИМАНИЕ",
            order=4,
            conditional=lambda batch: not batch.get("experimental", False)
        )
        warning_section.fields = [
            LabelField("safety_notes", "", order=0,
                      formatter=lambda v: "Запалими материали! Работи в проветриво помещение."),
        ]
        self.sections.append(warning_section)
        
        # Experimental warning
        exp_section = LabelSection(
            name="experimental",
            order=5,
            conditional=lambda batch: batch.get("experimental", False)
        )
        exp_section.fields = [
            LabelField("experimental", "", order=0,
                      formatter=lambda v: "⚠️ ТЕСТОВА ПАРТИДА" if v else ""),
        ]
        self.sections.append(exp_section)
    
    def get_title(self, batch_data: dict) -> str:
        """Get tablet-specific title."""
        formula = batch_data.get("formula_version", "")
        if "Thasos" in formula:
            return "THASOS REPELLENT"
        return "REPELLENT TABLETS"


class PerfumeLabelSchema(LabelSchema):
    """
    Enhanced label schema for perfumes and fragrances.
    
    Features:
    - Full ingredient disclosure with accord breakdown
    - Olfactory pyramid visualization
    - Concentration badge
    - Maturation information
    """
    
    product_type = ProductType.PERFUME
    
    def _build_schema(self) -> None:
        # Main info section
        main_section = LabelSection(
            name="main",
            order=0
        )
        main_section.fields = [
            LabelField("brand", "Марка", required=True, order=0),
            LabelField("perfume_name", "Парфюм", required=True, order=1),
            LabelField("batch_id", "Партида", required=True, order=2),
            LabelField("date", "Бутилиран", required=True, order=3,
                      formatter=lambda v: v[:10] if v else ""),
        ]
        self.sections.append(main_section)
        
        # Concentration & Volume section
        vol_section = LabelSection(
            name="volume",
            title="Спецификации",
            order=1
        )
        vol_section.fields = [
            LabelField("concentration", "Концентрация", required=True, order=0),
            LabelField("volume_ml", "Обем", required=True, order=1,
                      formatter=lambda v: f"{v} мл" if v else ""),
            LabelField("fragrance_volume", "Чист аромат", order=2,
                      formatter=lambda v: f"{v} мл" if v else ""),
        ]
        self.sections.append(vol_section)
        
        # Olfactory pyramid section
        pyramid_section = LabelSection(
            name="pyramid",
            title="Олфакторна пирамида",
            order=2
        )
        pyramid_section.fields = [
            LabelField("top_notes", "Връхни нотки", order=0),
            LabelField("heart_notes", "Средни нотки", order=1),
            LabelField("base_notes", "Базови нотки", order=2),
        ]
        self.sections.append(pyramid_section)
        
        # Full ingredients section
        ing_section = LabelSection(
            name="ingredients",
            title="Съставки",
            order=3,
            conditional=lambda batch: bool(batch.get("show_full_ingredients", True))
        )
        ing_section.fields = [
            LabelField("ingredients_list", "", order=0),
        ]
        self.sections.append(ing_section)
        
        # Accord expansion section
        accord_section = LabelSection(
            name="accords",
            title="Използвани акорди",
            order=4,
            conditional=lambda batch: bool(batch.get("accords_used"))
        )
        accord_section.fields = [
            LabelField("accords_used", "", order=0),
        ]
        self.sections.append(accord_section)
        
        # Maturation section
        mat_section = LabelSection(
            name="maturation",
            title="Отлежаване",
            order=5,
            conditional=lambda batch: bool(batch.get("maturation_weeks"))
        )
        mat_section.fields = [
            LabelField("maturation_weeks", "Седмици отлежаване", order=0,
                      formatter=lambda v: f"{v} седмици" if v else ""),
            LabelField("maturation_complete", "Статус", order=1),
        ]
        self.sections.append(mat_section)
        
        # Production section
        prod_section = LabelSection(
            name="production",
            order=6
        )
        prod_section.fields = [
            LabelField("operator", "Парфюмер", required=True, order=0),
            LabelField("crafted_by", "Изработка", order=1),
        ]
        self.sections.append(prod_section)
        
        # Evaluation section
        eval_section = LabelSection(
            name="evaluation",
            title="Оценка",
            order=7,
            conditional=lambda batch: bool(batch.get("evaluation_score"))
        )
        eval_section.fields = [
            LabelField("evaluation_score", "Обща оценка", order=0,
                      formatter=lambda v: f"{v}/5" if v else ""),
            LabelField("evaluation_rating", "Рейтинг", order=1),
        ]
        self.sections.append(eval_section)
        
        # Safety section
        safety_section = LabelSection(
            name="safety",
            title="⚠️ Безопасност",
            order=8
        )
        safety_section.fields = [
            LabelField("alcohol_content", "Алкохол", order=0,
                      formatter=lambda v: f"{v}%" if v else ""),
            LabelField("safety_warnings", "Предупреждения", order=1),
        ]
        self.sections.append(safety_section)
    
    def get_title(self, batch_data: dict) -> str:
        """Get perfume-specific title."""
        name = batch_data.get("perfume_name", "")
        if name:
            return name.upper()
        return "FRAGRANCE"
    
    def format_ingredients_for_label(self, ingredients: list, max_items: int = 10) -> str:
        """
        Format ingredients list for label display.
        
        Args:
            ingredients: List of ingredient dicts with 'name' and 'percentage'
            max_items: Maximum number of ingredients to show
            
        Returns:
            Formatted ingredients string
        """
        if not ingredients:
            return ""
        
        # Sort by percentage descending
        sorted_ing = sorted(ingredients, key=lambda x: x.get("percentage", 0), reverse=True)
        
        # Take top items
        top_ing = sorted_ing[:max_items]
        
        # Format each ingredient
        parts = []
        for ing in top_ing:
            name = ing.get("name", "")
            pct = ing.get("percentage", 0)
            parts.append(f"{name} ({pct:.1f}%)")
        
        return ", ".join(parts)
    
    def format_pyramid_notes(self, notes: list, note_type: str) -> str:
        """
        Format olfactory pyramid notes for display.
        
        Args:
            notes: List of note dicts with 'name' and 'percentage'
            note_type: Type of notes (top/heart/base)
            
        Returns:
            Formatted notes string
        """
        if not notes:
            return ""
        
        # Sort by percentage descending
        sorted_notes = sorted(notes, key=lambda x: x.get("percentage", 0), reverse=True)
        
        # Take top 4 notes
        top_notes = sorted_notes[:4]
        
        # Format
        parts = [n.get("name", "") for n in top_notes]
        return ", ".join(parts)


class CandleLabelSchema(LabelSchema):
    """
    Enhanced label schema for candles with full production details.
    
    Features:
    - Safety warnings (required by law)
    - Wax type and blend info
    - Fragrance details with load percentage
    - Wick specifications
    - Vessel information
    - Cure status
    - Burn instructions
    - QC information
    """
    
    product_type = ProductType.CANDLE
    label_size = (576, 800)  # Taller for candle safety info
    margin = 12
    line_spacing = 6
    
    def _build_schema(self) -> None:
        # === BRAND & PRODUCT SECTION ===
        brand_section = LabelSection(name="brand", order=0)
        brand_section.fields = [
            LabelField("brand_name", "Марка", required=True, order=0),
            LabelField("candle_name", "Свещ", required=True, order=1),
            LabelField("fragrance_name", "Аромат", order=2),
        ]
        self.sections.append(brand_section)
        
        # === SPECIFICATIONS SECTION ===
        specs_section = LabelSection(name="specs", title="Спецификации", order=1)
        specs_section.fields = [
            LabelField("wax_type", "Вид восък", required=True, order=0),
            LabelField("wax_blend_ratio", "Съотношение", order=1),
            LabelField("net_weight", "Нетно тегло", required=True, order=2,
                      formatter=lambda v: f"{v}г" if v else ""),
            LabelField("vessel_size", "Размер съд", order=3),
            LabelField("wick_type", "Вид фитил", order=4),
        ]
        self.sections.append(specs_section)
        
        # === FRAGRANCE SECTION ===
        frag_section = LabelSection(name="fragrance", title="Аромат", order=2)
        frag_section.fields = [
            LabelField("fragrance_name_detail", "Име", order=0),
            LabelField("fragrance_family", "Семейство", order=1),
            LabelField("fragrance_load", "Натоварване", order=2,
                      formatter=lambda v: f"{v}%" if v else ""),
            LabelField("scent_notes", "Нотки", order=3),
        ]
        self.sections.append(frag_section)
        
        # === BATCH & PRODUCTION SECTION ===
        batch_section = LabelSection(name="batch", title="Производство", order=3)
        batch_section.fields = [
            LabelField("batch_id", "Партида", required=True, order=0),
            LabelField("pour_date", "Дата на изливане", required=True, order=1),
            LabelField("operator", "Свещар", order=2),
            LabelField("cure_status", "Отлежаване", order=3),
        ]
        self.sections.append(batch_section)
        
        # === BURN INFO SECTION ===
        burn_section = LabelSection(name="burn", title="Време на горене", order=4)
        burn_section.fields = [
            LabelField("estimated_burn_time", "Приблизително", order=0,
                      formatter=lambda v: f"~{v} часа" if v else ""),
            LabelField("first_burn_instruction", "Първо запалване", order=1),
        ]
        self.sections.append(burn_section)
        
        # === SAFETY WARNINGS SECTION (REQUIRED) ===
        safety_section = LabelSection(name="safety", title="⚠️ Предупреждения", order=5)
        safety_section.fields = [
            LabelField("warning_burn_sight", "", order=0,
                      formatter=lambda v: "Запалвайте само под наблюдение"),
            LabelField("warning_trim_wick", "", order=1,
                      formatter=lambda v: "Подрязвайте фитила до 6мм преди всяко запалване"),
            LabelField("warning_max_burn", "", order=2,
                      formatter=lambda v: "Не горете повече от 4 часа наведнъж"),
            LabelField("warning_keep_clear", "", order=3,
                      formatter=lambda v: "Дръжте далеч от запалими материали"),
            LabelField("warning_children", "", order=4,
                      formatter=lambda v: "Дръжте далеч от деца и домашни любимци"),
            LabelField("warning_discontinue", "", order=5,
                      formatter=lambda v: "Спрете употреба когато остане 1.5см восък"),
        ]
        self.sections.append(safety_section)
        
        # === COMPANY INFO SECTION ===
        company_section = LabelSection(name="company", order=6)
        company_section.fields = [
            LabelField("company_name", "Производител", order=0),
            LabelField("company_website", "Уебсайт", order=1),
            LabelField("made_in", "Произход", order=2),
        ]
        self.sections.append(company_section)
        
        # === QC SECTION (conditional) ===
        qc_section = LabelSection(name="qc", title="Качествен контрол", order=7,
                                 conditional=lambda batch: bool(batch.get("qc_passed")))
        qc_section.fields = [
            LabelField("qc_date", "Дата на QC", order=0),
            LabelField("qc_inspector", "Инспектор", order=1),
            LabelField("hot_throw_score", "Hot Throw", order=2,
                      formatter=lambda v: f"{v}/5" if v else ""),
            LabelField("cold_throw_score", "Cold Throw", order=3,
                      formatter=lambda v: f"{v}/5" if v else ""),
        ]
        self.sections.append(qc_section)
    
    def get_title(self, batch_data: dict) -> str:
        """Get candle-specific title."""
        name = batch_data.get("candle_name", "")
        if name:
            return name.upper()
        return "ARTISAN CANDLE"
    
    def generate_label_data(self, batch, brand: str = "Atelier Candles", 
                           company: str = "", website: str = "", 
                           made_in: str = "Bulgaria") -> dict:
        """
        Generate complete label data from a candle batch.
        
        Args:
            batch: CandleBatch instance
            brand: Brand name
            company: Company name
            website: Company website
            made_in: Country of origin
            
        Returns:
            Dictionary with all label field values
        """
        from lab_os.domain.candle_models import CandleBatch
        
        if not isinstance(batch, CandleBatch):
            return {}
        
        formula = batch.formula
        
        # Format dates
        pour_date = batch.pour_time.strftime("%Y-%m-%d") if batch.pour_time else batch.created_at.strftime("%Y-%m-%d")
        
        # Cure status
        cure_status = ""
        if batch.cure_record:
            cure_status = batch.cure_record.status_text
        
        # First burn instruction
        first_burn = "Оставете да гори 2-3 часа за първи път"
        
        return {
            # Brand & Product
            "brand_name": brand,
            "candle_name": formula.name,
            "fragrance_name": formula.fragrance_name,
            
            # Specifications
            "wax_type": formula.wax_type.display_name,
            "wax_blend_ratio": "",  # If custom blend
            "net_weight": f"{formula.target_weight_g:.0f}",
            "vessel_size": formula.vessel_type.display_name if formula.vessel_type else "",
            "wick_type": formula.wick_type.display_name if formula.wick_type else "",
            
            # Fragrance
            "fragrance_name_detail": formula.fragrance_name,
            "fragrance_family": "",  # Would come from fragrance library
            "fragrance_load": f"{formula.fragrance_load_percent:.0f}",
            "scent_notes": "",  # Would come from fragrance library
            
            # Batch & Production
            "batch_id": batch.batch_id,
            "pour_date": pour_date,
            "operator": batch.operator,
            "cure_status": cure_status,
            
            # Burn Info
            "estimated_burn_time": str(formula.estimated_burn_time_hours),
            "first_burn_instruction": first_burn,
            
            # Company
            "company_name": company or brand,
            "company_website": website,
            "made_in": made_in,
            
            # QC
            "qc_passed": batch.qc_passed,
            "qc_date": batch.qc_date.strftime("%Y-%m-%d") if batch.qc_date else "",
            "qc_inspector": batch.qc_inspector,
            "hot_throw_score": batch.hot_throw_score,
            "cold_throw_score": batch.cold_throw_score,
        }
