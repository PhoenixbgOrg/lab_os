# -*- coding: utf-8 -*-
"""
Material Service
================
Centralized material and inventory management.

Features:
- Material CRUD operations
- Product-aware material filtering
- Inventory tracking with lots
- Low stock alerts
"""

from typing import Dict, List, Optional, Set, Any
from datetime import datetime, timedelta

from lab_os.domain.material_models import (
    Material, MaterialLot, InventoryItem,
    MaterialCategory, MaterialGrade, ProductFamily,
    EXAMPLE_MATERIALS
)
from lab_os.core import ConfigManager


class MaterialService:
    """Service for material and inventory management."""
    
    _instance: Optional['MaterialService'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._materials: Dict[str, Material] = {}
        self._inventory: Dict[str, InventoryItem] = {}
        
        self._load_materials()
        self._initialized = True
    
    def _load_materials(self):
        """Load materials from config or use examples."""
        config = ConfigManager.load("materials.json", {})
        
        if config.get("materials"):
            for mat_id, data in config["materials"].items():
                try:
                    self._materials[mat_id] = Material.from_dict(data)
                except Exception as e:
                    print(f"Warning: Could not load material {mat_id}: {e}")
        else:
            # Use example materials
            self._materials = EXAMPLE_MATERIALS.copy()
            self._save_materials()
        
        # Load inventory with backward compatibility for old schema
        inventory_config = ConfigManager.load("inventory.json", {})
        for item_id, data in inventory_config.get("items", {}).items():
            try:
                # Handle old inventory data that may lack material_id field
                # In older schema, item_id was often the material_id
                material_id = data.get("material_id", item_id)
                if not material_id:
                    material_id = item_id

                self._inventory[item_id] = InventoryItem(
                    material_id=material_id,
                    total_quantity=data.get("total_quantity", 0),
                    unit=data.get("unit", "g"),
                    min_stock=data.get("min_stock", 0),
                    reorder_point=data.get("reorder_point", 0),
                )
            except Exception as e:
                print(f"Warning: Could not load inventory item {item_id}: {e}")
                # Skip corrupted items - don't crash the entire service
    
    def _save_materials(self):
        """Save materials to config."""
        config = {
            "materials": {
                mat_id: mat.to_dict()
                for mat_id, mat in self._materials.items()
            }
        }
        ConfigManager.save("materials.json", config)
    
    def _save_inventory(self):
        """Save inventory to config."""
        config = {
            "items": {
                item_id: {
                    "material_id": item.material_id,
                    "total_quantity": item.total_quantity,
                    "unit": item.unit,
                    "min_stock": item.min_stock,
                    "reorder_point": item.reorder_point,
                }
                for item_id, item in self._inventory.items()
            }
        }
        ConfigManager.save("inventory.json", config)
    
    # Material CRUD
    
    def get_material(self, material_id: str) -> Optional[Material]:
        """Get a material by ID."""
        return self._materials.get(material_id)
    
    def get_all_materials(self) -> List[Material]:
        """Get all materials."""
        return list(self._materials.values())
    
    def get_materials_by_category(self, category: MaterialCategory) -> List[Material]:
        """Get materials by category."""
        return [m for m in self._materials.values() if m.category == category]
    
    def get_materials_by_grade(self, grade: MaterialGrade) -> List[Material]:
        """Get materials by grade."""
        return [m for m in self._materials.values() if m.grade == grade]
    
    def add_material(self, material: Material) -> bool:
        """Add a new material."""
        if material.id in self._materials:
            return False
        
        self._materials[material.id] = material
        self._save_materials()
        return True
    
    def update_material(self, material: Material) -> bool:
        """Update an existing material."""
        if material.id not in self._materials:
            return False
        
        material.updated_at = datetime.now()
        self._materials[material.id] = material
        self._save_materials()
        return True
    
    def delete_material(self, material_id: str) -> bool:
        """Delete a material (soft delete - mark inactive)."""
        material = self._materials.get(material_id)
        if material:
            material.is_active = False
            self._save_materials()
            return True
        return False
    
    # Product-aware filtering
    
    def get_compatible_materials(self, family: ProductFamily) -> List[Material]:
        """Get materials compatible with a product family."""
        return [
            m for m in self._materials.values()
            if m.is_active and m.is_compatible_with(family)
        ]
    
    def get_compatible_materials_by_type(self, product_type: str) -> List[Material]:
        """Get materials compatible with a product type string."""
        try:
            family = ProductFamily(product_type)
            return self.get_compatible_materials(family)
        except ValueError:
            return []
    
    def validate_material_for_product(self, material_id: str, family: ProductFamily) -> tuple[bool, str]:
        """
        Validate if a material can be used in a product family.
        
        Returns:
            (is_valid, message)
        """
        material = self._materials.get(material_id)
        if not material:
            return False, f"Material {material_id} not found"
        
        if not material.is_active:
            return False, f"Material {material.canonical_name} is not active"
        
        if not material.is_compatible_with(family):
            compatible = ", ".join(f.value for f in material.compatible_families)
            return False, (
                f"Material {material.display_name} is not compatible with {family.value}. "
                f"Compatible with: {compatible}"
            )
        
        return True, "OK"
    
    # Inventory management
    
    def get_inventory_item(self, material_id: str) -> Optional[InventoryItem]:
        """Get inventory item for a material."""
        return self._inventory.get(material_id)
    
    def get_all_inventory(self) -> List[InventoryItem]:
        """Get all inventory items."""
        return list(self._inventory.values())
    
    def get_low_stock_items(self) -> List[InventoryItem]:
        """Get items with low stock."""
        return [item for item in self._inventory.values() if item.is_low_stock]
    
    def get_reorder_items(self) -> List[InventoryItem]:
        """Get items needing reorder."""
        return [item for item in self._inventory.values() if item.needs_reorder]
    
    def add_lot(self, material_id: str, lot: MaterialLot) -> bool:
        """Add a lot to inventory."""
        if material_id not in self._materials:
            return False
        
        if material_id not in self._inventory:
            material = self._materials[material_id]
            self._inventory[material_id] = InventoryItem(
                material_id=material_id,
                unit=material.default_unit
            )
        
        self._inventory[material_id].lots.append(lot)
        self._inventory[material_id].total_quantity += lot.quantity
        self._save_inventory()
        return True
    
    def consume_material(self, material_id: str, quantity: float, lot_id: Optional[str] = None) -> bool:
        """Consume material from inventory."""
        item = self._inventory.get(material_id)
        if not item:
            return False
        
        if lot_id:
            # Consume from specific lot
            for lot in item.lots:
                if lot.lot_id == lot_id and lot.quantity >= quantity:
                    lot.quantity -= quantity
                    item.total_quantity -= quantity
                    self._save_inventory()
                    return True
            return False
        else:
            # Consume from any active lot (FIFO)
            remaining = quantity
            for lot in sorted(item.lots, key=lambda l: l.received_date):
                if not lot.is_active or lot.is_expired:
                    continue
                
                consume = min(remaining, lot.quantity)
                lot.quantity -= consume
                remaining -= consume
                item.total_quantity -= consume
                
                if remaining <= 0:
                    self._save_inventory()
                    return True
            
            return False
    
    # Search and filtering
    
    def search_materials(self, query: str) -> List[Material]:
        """Search materials by name, CAS, or supplier."""
        query = query.lower()
        results = []
        
        for material in self._materials.values():
            if not material.is_active:
                continue
            
            if (query in material.canonical_name.lower() or
                query in material.variant.lower() or
                (material.cas_number and query in material.cas_number.lower()) or
                (material.supplier and query in material.supplier.lower())):
                results.append(material)
        
        return results
    
    def get_materials_needing_attention(self) -> Dict[str, List[Any]]:
        """Get materials needing attention (low stock, expired, QC issues)."""
        attention = {
            "low_stock": [],
            "expired_lots": [],
            "expiring_soon": [],
            "qc_failed": [],
        }
        
        for item in self._inventory.values():
            material = self._materials.get(item.material_id)
            if not material:
                continue
            
            if item.is_low_stock:
                attention["low_stock"].append({
                    "material": material,
                    "available": item.available_quantity,
                    "min_stock": item.min_stock
                })
            
            for lot in item.lots:
                if lot.is_expired:
                    attention["expired_lots"].append({
                        "material": material,
                        "lot": lot
                    })
                elif lot.days_until_expiry is not None and lot.days_until_expiry < 30:
                    attention["expiring_soon"].append({
                        "material": material,
                        "lot": lot,
                        "days": lot.days_until_expiry
                    })
                
                if lot.qc_passed is False:
                    attention["qc_failed"].append({
                        "material": material,
                        "lot": lot
                    })
        
        return attention


# Singleton instance
_material_service: Optional[MaterialService] = None


def get_material_service() -> MaterialService:
    """Get the singleton material service instance."""
    global _material_service
    if _material_service is None:
        _material_service = MaterialService()
    return _material_service
