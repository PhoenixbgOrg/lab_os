# Perfume Formula and Accords Documentation

**Version:** 1.0  
**Date:** 2026-03-26  
**Scope:** Formula syntax, accord system, and calculation logic

---

## Overview

This document defines the perfume formula system, including syntax, accord expansion, and calculation logic for professional fragrance production.

---

## Formula Syntax

### Basic Format

Perfume formulas are defined using a simple text format:

```
Ingredient Name: Percentage
```

### Example Formula

```
# My Signature Perfume
Iso E Super: 18.0
Ambroxan: 10.0
Hedione: 12.0
Cashmeran: 6.0
Galaxolide: 8.0
Vanilla absolute: 7.0
Tonka Bean absolute: 6.0
Cardamom essential oil: 4.0
Pink Pepper essential oil: 3.0
Sandalwood essential oil: 8.0
Bergamot essential oil (FCF): 5.0
Jasmine absolute: 2.0
Benzoin resinoid: 3.0
Patchouli essential oil: 3.0
Vetiver essential oil: 2.0
Labdanum resinoid: 1.5
Cedarwood essential oil: 1.5
```

### Syntax Rules

| Element | Format | Example |
|---------|--------|---------|
| Ingredient name | Any text before `:` | `Iso E Super` |
| Percentage | Decimal number | `18.0`, `5.5` |
| Separator | Colon `:` | `Ingredient: Percent` |
| Comments | Lines starting with `#` | `# Top notes` |
| Empty lines | Ignored | |

### Parsing Algorithm

```python
def parse_formula(formula_text: str) -> List[FormulaIngredient]:
    """
    Parse formula text into ingredient list.
    
    Args:
        formula_text: Raw formula text
        
    Returns:
        List of FormulaIngredient objects
    """
    ingredients = []
    total_percent = 0.0
    
    for line in formula_text.strip().split("\n"):
        line = line.strip()
        
        # Skip empty lines and comments
        if not line or line.startswith("#"):
            continue
        
        # Parse ingredient:percent
        if ":" in line:
            parts = line.split(":", 1)
            name = parts[0].strip()
            percent = float(parts[1].strip())
            
            ingredients.append(FormulaIngredient(
                name=name,
                percentage=percent
            ))
            total_percent += percent
    
    return ingredients, total_percent
```

---

## Accord System

### What is an Accord?

An accord is a pre-defined blend of ingredients that function as a single unit in a formula. Accords simplify formula creation and ensure consistency.

### Accord Definition Format

```python
{
    "ACCORD_NAME": {
        "ingredient_1": percentage,
        "ingredient_2": percentage,
        ...
    }
}
```

### Predefined Accords

#### Base Accords

```python
BASE_ACCORDS = {
    "WOODY_BASE": {
        "Sandalwood": 50,
        "Cedarwood": 30,
        "Vetiver": 20
    },
    "AMBER_BASE": {
        "Labdanum": 40,
        "Vanilla": 30,
        "Benzoin": 20,
        "Patchouli": 10
    },
    "MUSK_BASE": {
        "White Musk": 60,
        "Ambrette": 25,
        "Exaltolide": 15
    },
    "ORIENTAL_BASE": {
        "Vanilla": 35,
        "Benzoin": 25,
        "Labdanum": 20,
        "Tonka": 20
    },
    "CHYPRE_BASE": {
        "Oakmoss": 30,
        "Patchouli": 25,
        "Bergamot": 25,
        "Labdanum": 20
    }
}
```

#### Heart Accords

```python
HEART_ACCORDS = {
    "JASMINE_ABSOLUTE": {
        "Jasmine Grandiflorum": 60,
        "Jasmine Sambac": 40
    },
    "ROSE_CENTIFOLIA": {
        "Rose Absolute": 70,
        "Geranium": 20,
        "Phenyl Ethyl Alcohol": 10
    },
    "ALIEN_HEART": {
        "Jasmine Sambac": 40,
        "Cashmeran": 30,
        "Amber": 30
    }
}
```

#### Top Accords

```python
TOP_ACCORDS = {
    "CITRUS_FRESH": {
        "Bergamot": 40,
        "Lemon": 30,
        "Grapefruit": 20,
        "Orange": 10
    },
    "AROMATIC_HERBS": {
        "Lavender": 40,
        "Rosemary": 30,
        "Sage": 20,
        "Thyme": 10
    }
}
```

### Accord Expansion Algorithm

```python
def expand_accords(
    ingredients: List[FormulaIngredient],
    accords_library: Dict[str, Dict[str, float]]
) -> Dict[str, float]:
    """
    Expand any accords in the ingredient list to their constituent parts.
    
    Args:
        ingredients: List of formula ingredients
        accords_library: Dictionary of defined accords
        
    Returns:
        Dictionary of expanded ingredient percentages
    """
    expanded = {}
    
    for ingredient in ingredients:
        name = ingredient.name
        percent = ingredient.percentage
        
        # Check if ingredient is an accord
        if name.upper() in accords_library:
            # Expand accord
            accord = accords_library[name.upper()]
            for child_name, child_percent in accord.items():
                # Calculate child's contribution
                child_total = percent * child_percent / 100.0
                expanded[child_name] = expanded.get(child_name, 0) + child_total
        else:
            # Regular ingredient
            expanded[name] = expanded.get(name, 0) + percent
    
    return expanded
```

### Example Expansion

**Input Formula:**
```
WOODY_BASE: 20.0
JASMINE_ABSOLUTE: 15.0
Ambroxan: 10.0
```

**After Expansion:**
```
Sandalwood: 10.0      (20% of WOODY_BASE * 50%)
Cedarwood: 6.0        (20% of WOODY_BASE * 30%)
Vetiver: 4.0          (20% of WOODY_BASE * 20%)
Jasmine Grandiflorum: 9.0   (15% of JASMINE_ABSOLUTE * 60%)
Jasmine Sambac: 6.0         (15% of JASMINE_ABSOLUTE * 40%)
Ambroxan: 10.0
```

---

## Volume and Concentration Calculations

### Concentration Types

| Type | Concentration | Description |
|------|---------------|-------------|
| Parfum | 20-30% | Highest concentration, longest lasting |
| EDP (Eau de Parfum) | 15-20% | Strong and long-lasting |
| EDT (Eau de Toilette) | 5-15% | Balanced strength |
| EDC (Eau de Cologne) | 2-5% | Light and refreshing |
| Body Spray | 1-3% | Very light, subtle |

### Volume Calculation

```python
def calculate_volumes(
    ingredients: List[FormulaIngredient],
    total_volume_ml: float,
    concentration_type: str
) -> Dict[str, float]:
    """
    Calculate volumes for each ingredient.
    
    Args:
        ingredients: Formula ingredients with percentages
        total_volume_ml: Target total volume
        concentration_type: Parfum/EDP/EDT/EDC
        
    Returns:
        Dictionary of ingredient volumes in ml
    """
    # Concentration percentages
    concentrations = {
        "Parfum": 0.25,
        "EDP": 0.15,
        "EDT": 0.10,
        "EDC": 0.05,
        "Body Spray": 0.02
    }
    
    concentration = concentrations.get(concentration_type, 0.15)
    
    # Calculate fragrance concentrate volume
    fragrance_volume = total_volume_ml * concentration
    
    # Calculate alcohol/carrier volume
    alcohol_volume = total_volume_ml - fragrance_volume
    
    # Calculate individual ingredient volumes
    volumes = {}
    for ingredient in ingredients:
        ingredient_volume = (ingredient.percentage / 100.0) * fragrance_volume
        volumes[ingredient.name] = ingredient_volume
    
    return {
        "ingredients": volumes,
        "fragrance_concentrate": fragrance_volume,
        "alcohol_carrier": alcohol_volume,
        "total": total_volume_ml
    }
```

### Example Calculation

**Input:**
- Formula total: 100%
- Target volume: 40 ml
- Concentration: EDP (15%)

**Calculation:**
```
Fragrance concentrate: 40 ml * 0.15 = 6 ml
Alcohol/carrier: 40 ml - 6 ml = 34 ml

Ingredient volumes (from 6 ml concentrate):
- Iso E Super (18%): 6 ml * 0.18 = 1.08 ml
- Ambroxan (10%): 6 ml * 0.10 = 0.60 ml
- Hedione (12%): 6 ml * 0.12 = 0.72 ml
...
```

---

## Olfactory Pyramid (Top/Heart/Base)

### Pyramid Levels

| Level | Evaporation | Duration | Notes |
|-------|-------------|----------|-------|
| Top | Fast | 15-30 min | First impression |
| Heart | Medium | 2-4 hours | Main character |
| Base | Slow | 4-8+ hours | Lasting impression |

### Ingredient Classification

```python
PYRAMID_CLASSIFICATION = {
    # Top Notes (fast evaporation)
    "top": [
        "Bergamot", "Lemon", "Lime", "Grapefruit", "Orange",
        "Peppermint", "Eucalyptus", "Basil", "Coriander"
    ],
    # Heart Notes (medium evaporation)
    "heart": [
        "Jasmine", "Rose", "Lily", "Ylang Ylang", "Geranium",
        "Neroli", "Lavender", "Cardamom", "Nutmeg"
    ],
    # Base Notes (slow evaporation)
    "base": [
        "Sandalwood", "Cedarwood", "Vetiver", "Patchouli",
        "Vanilla", "Benzoin", "Labdanum", "Musk", "Amber"
    ]
}
```

### Pyramid Analysis

```python
def analyze_pyramid(
    ingredients: List[FormulaIngredient]
) -> Dict[str, List[Tuple[str, float]]]:
    """
    Analyze formula by olfactory pyramid.
    
    Args:
        ingredients: Formula ingredients
        
    Returns:
        Dictionary with top/heart/base breakdown
    """
    pyramid = {"top": [], "heart": [], "base": []}
    
    for ingredient in ingredients:
        name = ingredient.name
        percent = ingredient.percentage
        
        # Check each pyramid level
        for level, ingredients_list in PYRAMID_CLASSIFICATION.items():
            if any(ing.lower() in name.lower() for ing in ingredients_list):
                pyramid[level].append((name, percent))
                break
        else:
            # Unclassified - put in heart by default
            pyramid["heart"].append((name, percent))
    
    return pyramid
```

---

## Cost Calculation

### Price Database

```python
INGREDIENT_PRICES = {
    # Price per ml in local currency
    "Iso E Super": 0.50,
    "Ambroxan": 2.00,
    "Hedione": 0.80,
    "Sandalwood essential oil": 1.50,
    "Jasmine absolute": 5.00,
    # ... more ingredients
}
```

### Cost Calculation

```python
def calculate_cost(
    volumes: Dict[str, float],
    prices: Dict[str, float]
) -> Dict[str, Any]:
    """
    Calculate formula cost.
    
    Args:
        volumes: Ingredient volumes in ml
        prices: Price per ml for each ingredient
        
    Returns:
        Cost breakdown
    """
    ingredient_costs = {}
    total_cost = 0.0
    
    for name, volume_ml in volumes.items():
        price_per_ml = prices.get(name, 0.0)
        cost = volume_ml * price_per_ml
        ingredient_costs[name] = {
            "volume_ml": volume_ml,
            "price_per_ml": price_per_ml,
            "total": cost
        }
        total_cost += cost
    
    return {
        "ingredients": ingredient_costs,
        "total": total_cost,
        "per_ml": total_cost / sum(volumes.values()) if volumes else 0
    }
```

---

## Formula Validation

### Validation Rules

```python
def validate_formula(
    ingredients: List[FormulaIngredient]
) -> List[str]:
    """
    Validate formula for common issues.
    
    Returns:
        List of validation messages (empty if valid)
    """
    messages = []
    total_percent = sum(i.percentage for i in ingredients)
    
    # Check total percentage
    if total_percent < 99.0 or total_percent > 101.0:
        messages.append(f"Warning: Total percentage is {total_percent}% (should be ~100%)")
    
    # Check for duplicate ingredients
    names = [i.name.lower() for i in ingredients]
    duplicates = set(n for n in names if names.count(n) > 1)
    if duplicates:
        messages.append(f"Warning: Duplicate ingredients: {duplicates}")
    
    # Check for very high percentages
    for ingredient in ingredients:
        if ingredient.percentage > 50:
            messages.append(f"Warning: {ingredient.name} is {ingredient.percentage}% (very high)")
    
    return messages
```

---

## Export Formats

### JSON Export

```json
{
    "formula_name": "My Signature Perfume",
    "version": "1.0",
    "created_at": "2026-03-26T10:30:00",
    "target_volume_ml": 40.0,
    "concentration": "EDP",
    "total_percentage": 100.0,
    "ingredients": [
        {
            "name": "Iso E Super",
            "percentage": 18.0,
            "volume_ml": 1.08,
            "pyramid_level": "heart",
            "is_accord": false
        }
    ],
    "accords_used": ["WOODY_BASE"],
    "expanded_ingredients": {
        "Sandalwood": 10.0,
        "Cedarwood": 6.0,
        ...
    },
    "pyramid_breakdown": {
        "top": [{"name": "Bergamot", "percentage": 5.0}],
        "heart": [{"name": "Iso E Super", "percentage": 18.0}],
        "base": [{"name": "Sandalwood", "percentage": 8.0}]
    },
    "cost_breakdown": {
        "total": 25.50,
        "per_ml": 0.64
    }
}
```

---

*End of Perfume Formula and Accords Documentation*
