# -*- coding: utf-8 -*-
"""
Settings Manager
================
Centralized settings management with validation and caching.
Provides a unified interface for accessing and modifying all
application configuration with proper validation.
"""

import os
import re
import json
import copy
from typing import Dict, Any, List, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime

from .config_manager import ConfigManager


@dataclass
class ValidationRule:
    """Validation rule for a setting."""
    path: str  # Dot-notation path (e.g., "label.dpi")
    validator: Callable[[Any], bool]
    error_message: str = "Invalid value"


class SettingsManager:
    """
    Centralized settings management with validation and caching.
    
    Features:
    - Dot-notation access to nested settings
    - Validation on set operations
    - Caching for performance
    - Change notifications
    - Import/export support
    """
    
    _instance: Optional['SettingsManager'] = None
    _cache: Dict[str, Any] = {}
    _validators: Dict[str, ValidationRule] = {}
    _change_listeners: List[Callable[[str, Any, Any], None]] = []
    
    # Configuration file mapping
    CONFIG_FILES = {
        'company': 'company.json',
        'products': 'products.json',
        'workflows': 'workflows.json',
        'materials': 'materials.json',
        'theme': 'theme.json',
        'system': 'system.json',
        'qc_rules': 'qc_rules.json',
    }
    
    def __new__(cls) -> 'SettingsManager':
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_validators()
            cls._instance._load_all()
        return cls._instance
    
    def _init_validators(self) -> None:
        """Initialize validation rules."""
        self._validators = {
            # Theme validators
            'theme.colors.bg': ValidationRule(
                'theme.colors.bg',
                lambda v: isinstance(v, str) and re.match(r'^#[0-9a-fA-F]{6}$', v),
                "Color must be in hex format (#RRGGBB)"
            ),
            'theme.fonts.size_normal': ValidationRule(
                'theme.fonts.size_normal',
                lambda v: isinstance(v, int) and 8 <= v <= 24,
                "Font size must be between 8 and 24"
            ),
            
            # Label validators
            'system.label.dpi': ValidationRule(
                'system.label.dpi',
                lambda v: isinstance(v, int) and 72 <= v <= 1200,
                "DPI must be between 72 and 1200"
            ),
            'system.label.width_mm': ValidationRule(
                'system.label.width_mm',
                lambda v: isinstance(v, (int, float)) and 20 <= v <= 100,
                "Width must be between 20 and 100 mm"
            ),
            'system.label.height_mm': ValidationRule(
                'system.label.height_mm',
                lambda v: isinstance(v, (int, float)) and 20 <= v <= 150,
                "Height must be between 20 and 150 mm"
            ),
            
            # UI validators
            'system.ui.ui_scale': ValidationRule(
                'system.ui.ui_scale',
                lambda v: isinstance(v, (int, float)) and 0.5 <= v <= 2.0,
                "UI scale must be between 0.5 and 2.0"
            ),
            
            # Batch validators
            'system.batch.default_batch_size': ValidationRule(
                'system.batch.default_batch_size',
                lambda v: isinstance(v, int) and 1 <= v <= 1000,
                "Batch size must be between 1 and 1000"
            ),
            
            # Wax validators
            'products.wax_types.*.min_fragrance_percent': ValidationRule(
                'products.wax_types.*.min_fragrance_percent',
                lambda v: isinstance(v, (int, float)) and 0 <= v <= 20,
                "Fragrance percent must be between 0 and 20"
            ),
            'products.wax_types.*.max_fragrance_percent': ValidationRule(
                'products.wax_types.*.max_fragrance_percent',
                lambda v: isinstance(v, (int, float)) and 0 <= v <= 20,
                "Fragrance percent must be between 0 and 20"
            ),
            'products.wax_types.*.cure_days': ValidationRule(
                'products.wax_types.*.cure_days',
                lambda v: isinstance(v, int) and 1 <= v <= 30,
                "Cure days must be between 1 and 30"
            ),
            'products.wax_types.*.pour_temp_f': ValidationRule(
                'products.wax_types.*.pour_temp_f',
                lambda v: isinstance(v, int) and 100 <= v <= 250,
                "Pour temperature must be between 100°F and 250°F"
            ),
        }
    
    def _load_all(self) -> None:
        """Load all configuration files into cache."""
        for config_key, filename in self.CONFIG_FILES.items():
            self._cache[config_key] = ConfigManager.load(filename)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get setting value by dot-notation key.
        
        Args:
            key: Dot-notation path (e.g., "system.label.dpi")
            default: Default value if key not found
            
        Returns:
            Setting value or default
            
        Example:
            >>> settings.get("system.label.dpi")
            300
            >>> settings.get("company.name")
            "Atelier Laboratory"
        """
        keys = key.split('.')
        value = self._cache.get(keys[0], {})
        
        for k in keys[1:]:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value if value is not None else default
    
    def set(self, key: str, value: Any, validate: bool = True) -> bool:
        """
        Set setting value with optional validation.
        
        Args:
            key: Dot-notation path
            value: New value
            validate: Whether to validate the value
            
        Returns:
            True if set successfully, False otherwise
            
        Example:
            >>> settings.set("system.label.dpi", 300)
            True
        """
        # Validate if requested
        if validate and not self._validate(key, value):
            return False
        
        # Get old value for notification
        old_value = self.get(key)
        
        # Update cache
        keys = key.split('.')
        config_key = keys[0]
        
        if config_key not in self._cache:
            self._cache[config_key] = {}
        
        # Navigate to parent and set value
        parent = self._cache[config_key]
        for k in keys[1:-1]:
            if k not in parent:
                parent[k] = {}
            parent = parent[k]
        
        if keys[-1]:
            parent[keys[-1]] = value
        
        # Save to file
        self._save_config(config_key)
        
        # Notify listeners
        self._notify_change(key, old_value, value)
        
        return True
    
    def _validate(self, key: str, value: Any) -> bool:
        """
        Validate a setting value.
        
        Args:
            key: Setting key
            value: Value to validate
            
        Returns:
            True if valid, False otherwise
        """
        # Check exact match
        if key in self._validators:
            return self._validators[key].validator(value)
        
        # Check wildcard patterns
        for pattern, rule in self._validators.items():
            if '*' in pattern:
                regex_pattern = pattern.replace('*', r'[^.]+')
                if re.match(regex_pattern + r'$', key):
                    return rule.validator(value)
        
        # No validator found, assume valid
        return True
    
    def get_validation_error(self, key: str) -> Optional[str]:
        """Get validation error message for a key."""
        if key in self._validators:
            return self._validators[key].error_message
        
        # Check wildcard patterns
        for pattern, rule in self._validators.items():
            if '*' in pattern:
                regex_pattern = pattern.replace('*', r'[^.]+')
                if re.match(regex_pattern + r'$', key):
                    return rule.error_message
        
        return None
    
    def _save_config(self, config_key: str) -> None:
        """Save a configuration to its file."""
        if config_key in self.CONFIG_FILES:
            filename = self.CONFIG_FILES[config_key]
            ConfigManager.save(filename, self._cache[config_key])
    
    def _notify_change(self, key: str, old_value: Any, new_value: Any) -> None:
        """Notify all change listeners."""
        for listener in self._change_listeners:
            try:
                listener(key, old_value, new_value)
            except Exception as e:
                print(f"Error notifying listener: {e}")
    
    def add_change_listener(self, callback: Callable[[str, Any, Any], None]) -> None:
        """Add a change listener callback."""
        self._change_listeners.append(callback)
    
    def remove_change_listener(self, callback: Callable[[str, Any, Any], None]) -> None:
        """Remove a change listener callback."""
        if callback in self._change_listeners:
            self._change_listeners.remove(callback)
    
    def get_all(self, config_key: str) -> Dict[str, Any]:
        """Get all settings for a configuration."""
        return copy.deepcopy(self._cache.get(config_key, {}))
    
    def update_all(self, config_key: str, data: Dict[str, Any], validate: bool = True) -> bool:
        """
        Update all settings for a configuration.
        
        Args:
            config_key: Configuration key (e.g., "company", "system")
            data: New configuration data
            validate: Whether to validate values
            
        Returns:
            True if updated successfully
        """
        if validate:
            # Validate all values
            for key, value in self._flatten_dict(data):
                full_key = f"{config_key}.{key}"
                if not self._validate(full_key, value):
                    return False
        
        self._cache[config_key] = copy.deepcopy(data)
        self._save_config(config_key)
        return True
    
    def _flatten_dict(self, d: Dict, parent_key: str = '') -> List[tuple]:
        """Flatten a nested dictionary."""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}.{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key))
            else:
                items.append((new_key, v))
        return items
    
    def reload(self, config_key: Optional[str] = None) -> None:
        """
        Reload configuration from disk.
        
        Args:
            config_key: Specific config to reload, or None for all
        """
        if config_key:
            if config_key in self.CONFIG_FILES:
                filename = self.CONFIG_FILES[config_key]
                self._cache[config_key] = ConfigManager.load(filename)
        else:
            self._load_all()
    
    def export_all(self, export_path: str) -> str:
        """
        Export all configurations to a single JSON file.
        
        Args:
            export_path: Path for export file
            
        Returns:
            Path to exported file
        """
        export_data = {
            "_export_version": "1.0",
            "_exported_at": datetime.now().isoformat(),
            "_application": "Laboratory OS",
            "configs": copy.deepcopy(self._cache)
        }
        
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return export_path
    
    def import_all(self, import_path: str, validate: bool = True) -> bool:
        """
        Import all configurations from a single JSON file.
        
        Args:
            import_path: Path to import file
            validate: Whether to validate imported values
            
        Returns:
            True if imported successfully
        """
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            configs = import_data.get('configs', {})
            
            for config_key, data in configs.items():
                if config_key in self.CONFIG_FILES:
                    if validate:
                        if not self.update_all(config_key, data, validate=True):
                            return False
                    else:
                        self._cache[config_key] = copy.deepcopy(data)
                        self._save_config(config_key)
            
            return True
            
        except Exception as e:
            print(f"Error importing settings: {e}")
            return False
    
    def reset_to_defaults(self, config_key: str) -> bool:
        """
        Reset a configuration to its default values.
        
        Args:
            config_key: Configuration to reset
            
        Returns:
            True if reset successfully
        """
        if config_key in self.CONFIG_FILES:
            filename = self.CONFIG_FILES[config_key]
            if filename in ConfigManager.DEFAULTS:
                defaults = copy.deepcopy(ConfigManager.DEFAULTS[filename])
                self._cache[config_key] = defaults
                ConfigManager.save(filename, defaults)
                return True
        return False
    
    def get_config_keys(self) -> List[str]:
        """Get list of available configuration keys."""
        return list(self.CONFIG_FILES.keys())
    
    def get_config_filename(self, config_key: str) -> Optional[str]:
        """Get filename for a configuration key."""
        return self.CONFIG_FILES.get(config_key)


# Convenience function for getting settings manager instance
def get_settings() -> SettingsManager:
    """Get the singleton SettingsManager instance."""
    return SettingsManager()
