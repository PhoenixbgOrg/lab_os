# Candle Export and Label Readiness

**Version:** 1.0  
**Date:** 2026-03-26  
**Purpose:** Define candle-specific export formats and label requirements

---

## Label Requirements

### Required Label Elements (Safety & Compliance)

#### 1. Product Identity
- Candle name/fragrance
- Brand name
- Net weight (oz or g)

#### 2. Safety Warnings (Required by Law in Most Regions)
```
⚠️ BURN WITHIN SIGHT
⚠️ KEEP AWAY FROM FLAMMABLE OBJECTS
⚠️ KEEP AWAY FROM CHILDREN AND PETS
⚠️ TRIM WICK TO 1/4" BEFORE EACH BURN
⚠️ DO NOT BURN MORE THAN 4 HOURS AT A TIME
⚠️ DISCONTINUE USE WHEN 1/2" WAX REMAINS
```

#### 3. Manufacturer Information
- Company name
- Batch/lot number
- Production date
- Country of origin

#### 4. Optional but Recommended
- Burn time estimate
- Fragrance notes
- Wax type
- Website/social media

---

## Enhanced CandleLabelSchema

```python
class CandleLabelSchema(LabelSchema):
    """
    Enhanced label schema for candles with full production details.
    
    Features:
    - Safety warnings (required)
    - Wax type and blend info
    - Fragrance details
    - Wick specifications
    - Vessel information
    - Cure status
    - Burn instructions
    """
    
    product_type = ProductType.CANDLE
    label_size = (576, 768)  # Larger for candle safety info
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
                      formatter=lambda v: f"{v}g" if v else ""),
            LabelField("vessel_size", "Размер съд", order=3),
            LabelField("wick_type", "Вид фитил", order=4),
        ]
        self.sections.append(specs_section)
        
        # === FRAGRANCE SECTION ===
        frag_section = LabelSection(name="fragrance", title="Аромат", order=2)
        frag_section.fields = [
            LabelField("fragrance_name", "Име", order=0),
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
        ]
        self.sections.append(qc_section)
```

---

## Label Data Generation

```python
def generate_candle_label_data(
    batch: CandleBatch,
    brand: str = "Atelier Candles",
    company: str = "",
    website: str = "",
    made_in: str = "Bulgaria"
) -> Dict[str, Any]:
    """
    Generate complete label data for a candle batch.
    
    Args:
        batch: The candle batch
        brand: Brand name
        company: Company name
        website: Company website
        made_in: Country of origin
        
    Returns:
        Dictionary with all label field values
    """
    formula = batch.formula
    
    # Format dates
    pour_date = batch.pour_time.strftime("%Y-%m-%d") if batch.pour_time else batch.created_at.strftime("%Y-%m-%d")
    
    # Cure status
    cure_status = ""
    if batch.cure_record:
        if batch.cure_record.is_complete:
            cure_status = f"Отлежала {formula.cure_days} дни"
        else:
            cure_status = f"Отлежава ({batch.cure_record.progress_percent:.0f}%)"
    
    # First burn instruction
    first_burn = f"Оставете да гори 2-3 часа за първи път"
    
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
        "qc_inspector": "",
    }
```

---

## Export Formats

### 1. JSON Export (Full Data)

```python
def export_batch_to_json(batch: CandleBatch) -> Dict:
    """Export complete batch data to JSON format."""
    
    return {
        "batch_id": batch.batch_id,
        "product_type": "candle",
        "created_at": batch.created_at.isoformat(),
        "operator": batch.operator,
        
        "formula": {
            "name": batch.formula.name,
            "wax_type": batch.formula.wax_type.name,
            "wax_display": batch.formula.wax_type.display_name,
            "fragrance_name": batch.formula.fragrance_name,
            "fragrance_load_percent": batch.formula.fragrance_load_percent,
            "wick_type": batch.formula.wick_type.name if batch.formula.wick_type else None,
            "vessel_type": batch.formula.vessel_type.name if batch.formula.vessel_type else None,
            "target_weight_g": batch.formula.target_weight_g,
            "vessel_count": batch.formula.vessel_count,
        },
        
        "calculations": {
            "wax_weight_g": batch.formula.wax_weight_g,
            "fragrance_weight_g": batch.formula.fragrance_weight_g,
            "batch_total_weight_g": batch.formula.batch_total_weight_g,
            "estimated_burn_time_hours": batch.formula.estimated_burn_time_hours,
        },
        
        "production": {
            "current_stage": batch.current_stage.display_name,
            "melt_temperature_f": batch.melt_temperature,
            "pour_temperature_f": batch.pour_temperature,
            "pour_time": batch.pour_time.isoformat() if batch.pour_time else None,
            "cool_complete_time": batch.cool_complete_time.isoformat() if batch.cool_complete_time else None,
        },
        
        "cure": {
            "start_date": batch.cure_record.start_date.isoformat() if batch.cure_record else None,
            "expected_days": batch.formula.cure_days,
            "progress_percent": batch.cure_record.progress_percent if batch.cure_record else 0,
            "is_complete": batch.cure_record.is_complete if batch.cure_record else False,
            "can_burn": batch.cure_record.can_burn if batch.cure_record else False,
        },
        
        "qc": {
            "passed": batch.qc_passed,
            "date": batch.qc_date.isoformat() if batch.qc_date else None,
            "notes": batch.qc_notes,
            "hot_throw_score": batch.hot_throw_score,
            "cold_throw_score": batch.cold_throw_score,
            "actual_burn_time": batch.actual_burn_time,
        },
        
        "stage_history": [
            {
                "stage": stage.display_name,
                "timestamp": ts.isoformat(),
                "notes": notes
            }
            for stage, ts, notes in batch.stage_history
        ]
    }
```

### 2. CSV Export (Batch Summary)

```python
def export_batches_to_csv(batches: List[CandleBatch]) -> str:
    """Export batch summary to CSV format."""
    
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "Batch ID", "Date", "Formula", "Wax Type", "Fragrance",
        "FO Load %", "Vessels", "Weight/candle", "Total Weight",
        "Stage", "Cure %", "QC Passed", "Est. Burn Time"
    ])
    
    # Data rows
    for batch in batches:
        formula = batch.formula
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
            formula.batch_total_weight_g,
            batch.current_stage.display_name,
            f"{cure_pct:.0f}%",
            "Yes" if batch.qc_passed else "No",
            f"{formula.estimated_burn_time_hours}h"
        ])
    
    return output.getvalue()
```

### 3. Production Report (PDF/HTML)

```python
def generate_production_report(batch: CandleBatch) -> Dict:
    """Generate detailed production report."""
    
    return {
        "title": f"Production Report: {batch.batch_id}",
        "generated_at": datetime.now().isoformat(),
        
        "batch_summary": {
            "id": batch.batch_id,
            "created": batch.created_at.strftime("%Y-%m-%d %H:%M"),
            "operator": batch.operator,
            "current_stage": batch.current_stage.display_name,
            "days_in_production": batch.days_in_production,
        },
        
        "formula_details": {
            "name": batch.formula.name,
            "description": batch.formula.description,
            "wax": batch.formula.wax_type.display_name,
            "fragrance": batch.formula.fragrance_name,
            "fragrance_load": f"{batch.formula.fragrance_load_percent}%",
            "wick": batch.formula.wick_type.display_name if batch.formula.wick_type else "Not specified",
            "vessel": batch.formula.vessel_type.display_name if batch.formula.vessel_type else "Not specified",
        },
        
        "materials_list": {
            "wax": f"{batch.formula.wax_weight_g:.1f}g",
            "fragrance_oil": f"{batch.formula.fragrance_weight_g:.1f}g",
            "vessels": batch.formula.vessel_count,
            "wicks": batch.formula.vessel_count,
        },
        
        "production_timeline": [
            {
                "stage": stage.display_name,
                "completed": ts.strftime("%Y-%m-%d %H:%M"),
                "notes": notes
            }
            for stage, ts, notes in batch.stage_history
        ],
        
        "temperature_log": {
            "melt": f"{batch.melt_temperature}°F" if batch.melt_temperature else "Not recorded",
            "pour": f"{batch.pour_temperature}°F" if batch.pour_temperature else "Not recorded",
            "room": f"{batch.room_temperature}°F" if batch.room_temperature else "Not recorded",
        },
        
        "cure_status": {
            "started": batch.cure_record.start_date.strftime("%Y-%m-%d") if batch.cure_record else "Not started",
            "expected_days": batch.formula.cure_days,
            "progress": f"{batch.cure_record.progress_percent:.0f}%" if batch.cure_record else "0%",
            "can_burn": "Yes" if (batch.cure_record and batch.cure_record.can_burn) else "No",
        },
        
        "quality_control": {
            "passed": "Yes" if batch.qc_passed else "No",
            "date": batch.qc_date.strftime("%Y-%m-%d") if batch.qc_date else "Pending",
            "notes": batch.qc_notes or "No notes",
            "hot_throw": f"{batch.hot_throw_score}/5" if batch.hot_throw_score else "Not tested",
            "cold_throw": f"{batch.cold_throw_score}/5" if batch.cold_throw_score else "Not tested",
        },
        
        "cost_estimate": {
            "note": "Cost calculation requires material prices",
            "wax_cost": "TBD",
            "fragrance_cost": "TBD",
            "vessel_cost": "TBD",
            "wick_cost": "TBD",
            "total": "TBD",
        }
    }
```

---

## Export Manager Integration

```python
class CandleExportManager:
    """Export manager for candle batches."""
    
    def __init__(self, export_dir: str = "~/labos_exports"):
        self.export_dir = os.path.expanduser(export_dir)
        os.makedirs(self.export_dir, exist_ok=True)
    
    def export_batch_json(self, batch: CandleBatch, filename: str = None) -> str:
        """Export batch to JSON file."""
        if filename is None:
            filename = f"{batch.batch_id}.json"
        
        filepath = os.path.join(self.export_dir, filename)
        data = export_batch_to_json(batch)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def export_batch_csv(self, batches: List[CandleBatch], filename: str = None) -> str:
        """Export batches to CSV file."""
        if filename is None:
            filename = f"candle_batches_{datetime.now().strftime('%Y%m%d')}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        csv_data = export_batches_to_csv(batches)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(csv_data)
        
        return filepath
    
    def export_production_report(self, batch: CandleBatch, filename: str = None) -> str:
        """Export production report to JSON."""
        if filename is None:
            filename = f"{batch.batch_id}_report.json"
        
        filepath = os.path.join(self.export_dir, filename)
        data = generate_production_report(batch)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def export_label_data(self, batch: CandleBatch, filename: str = None) -> str:
        """Export label data for external printing."""
        if filename is None:
            filename = f"{batch.batch_id}_label.json"
        
        filepath = os.path.join(self.export_dir, filename)
        data = generate_candle_label_data(batch)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
```

---

## Label Print Specifications

### Standard Candle Label Sizes

| Size | Dimensions | Use Case |
|------|------------|----------|
| Small | 2" × 3" | 4 oz tins, small jars |
| Medium | 2.5" × 3.5" | 8 oz jars, standard containers |
| Large | 3" × 4" | 12-16 oz jars, large containers |
| Wrap | 2" × 8" | Tin wraps, jar wraps |

### Label Layout Example (Medium)

```
┌─────────────────────────────┐
│  ATELIER CANDLES            │  <- Brand
│  ═══════════════════════    │
│  LAVENDER DREAMS            │  <- Candle Name
│  ─────────────────────      │
│  Wax: Soy (Golden 464)      │  <- Specs
│  Weight: 227g (8 oz)        │
│  Wick: CD-8                 │
│  Est. Burn: ~45 hours       │
│                             │
│  Batch: CAN-20250326-001    │  <- Batch Info
│  Poured: 2026-03-26         │
│                             │
│  ⚠️ SAFETY WARNINGS:        │  <- Required
│  • Burn within sight        │
│  • Trim wick to 6mm         │
│  • Max 4 hours per burn     │
│  • Keep from children       │
│                             │
│  Made in Bulgaria           │  <- Origin
└─────────────────────────────┘
```

---

## Integration with LabelGenerator

```python
from lab_os.services import LabelGenerator

def generate_candle_label_image(batch: CandleBatch, output_path: str = None):
    """Generate candle label as PNG image."""
    
    # Get label data
    label_data = generate_candle_label_data(batch)
    
    # Get schema
    from lab_os.domain import LabelSchemaRegistry
    schema = LabelSchemaRegistry.get_schema(ProductType.CANDLE)
    
    # Generate label
    generator = LabelGenerator()
    image = generator.generate_label(label_data, schema)
    
    if output_path:
        image.save(output_path)
    
    return image
```

---

*End of Candle Export and Label Readiness Specification*
