# -*- coding: utf-8 -*-
"""
Application context - shared state and services across all modules.
Provides centralized access to common functionality.
"""

from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AppContext:
    """
    Shared application context.
    
    Provides:
    - Current user information
    - Active batch tracking
    - Event notification system
    - Cached data
    - Service references
    """
    
    # User information
    current_user: str = "default"
    user_role: str = "operator"
    
    # Active batch tracking
    active_batch_id: Optional[str] = None
    active_product_type: Optional[str] = None
    
    # Application state
    is_dirty: bool = False  # Unsaved changes
    last_backup: Optional[datetime] = None
    
    # Event handlers (module_name -> list of callbacks)
    _event_handlers: Dict[str, List[Callable]] = field(default_factory=dict)
    
    # Cached data
    _cache: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize event handler dict."""
        if self._event_handlers is None:
            self._event_handlers = {}
        if self._cache is None:
            self._cache = {}
    
    # Event System
    def subscribe(self, event: str, callback: Callable) -> None:
        """Subscribe to an event."""
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(callback)
    
    def unsubscribe(self, event: str, callback: Callable) -> None:
        """Unsubscribe from an event."""
        if event in self._event_handlers:
            if callback in self._event_handlers[event]:
                self._event_handlers[event].remove(callback)
    
    def emit(self, event: str, **kwargs) -> None:
        """Emit an event to all subscribers."""
        if event in self._event_handlers:
            for callback in self._event_handlers[event]:
                try:
                    callback(**kwargs)
                except Exception as e:
                    print(f"Event handler error for {event}: {e}")
    
    # Cache System
    def cache_set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Set a cached value.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (None = no expiry)
        """
        expires = None
        if ttl is not None:
            from datetime import timedelta
            expires = datetime.now() + timedelta(seconds=ttl)
        
        self._cache[key] = {
            "value": value,
            "expires": expires,
            "created": datetime.now()
        }
    
    def cache_get(self, key: str, default: Any = None) -> Any:
        """Get a cached value, returning default if expired or missing."""
        if key not in self._cache:
            return default
        
        entry = self._cache[key]
        if entry["expires"] is not None and datetime.now() > entry["expires"]:
            del self._cache[key]
            return default
        
        return entry["value"]
    
    def cache_clear(self) -> None:
        """Clear all cached values."""
        self._cache.clear()
    
    def cache_invalidate(self, prefix: str) -> None:
        """Invalidate all cache entries with given prefix."""
        keys_to_delete = [k for k in self._cache.keys() if k.startswith(prefix)]
        for key in keys_to_delete:
            del self._cache[key]
    
    # Batch Management
    def set_active_batch(self, batch_id: str, product_type: str) -> None:
        """Set the currently active batch."""
        self.active_batch_id = batch_id
        self.active_product_type = product_type
        self.emit("batch_changed", batch_id=batch_id, product_type=product_type)
    
    def clear_active_batch(self) -> None:
        """Clear the active batch."""
        old_id = self.active_batch_id
        self.active_batch_id = None
        self.active_product_type = None
        if old_id:
            self.emit("batch_cleared", batch_id=old_id)
    
    # Dirty State Management
    def mark_dirty(self) -> None:
        """Mark application as having unsaved changes."""
        self.is_dirty = True
        self.emit("state_changed", dirty=True)
    
    def mark_clean(self) -> None:
        """Mark application as having no unsaved changes."""
        self.is_dirty = False
        self.emit("state_changed", dirty=False)
    
    # User Management
    def set_user(self, username: str, role: str = "operator") -> None:
        """Set current user."""
        old_user = self.current_user
        self.current_user = username
        self.user_role = role
        self.emit("user_changed", username=username, role=role, old_user=old_user)
    
    def has_permission(self, permission: str) -> bool:
        """Check if current user has a permission."""
        roles = {
            "operator": ["view", "create_batch", "edit_own"],
            "supervisor": ["view", "create_batch", "edit_own", "edit_all", "qc"],
            "admin": ["view", "create_batch", "edit_own", "edit_all", "qc", "admin", "delete"],
        }
        user_perms = roles.get(self.user_role, [])
        return permission in user_perms


# Global context instance (singleton pattern)
_context: Optional[AppContext] = None


def get_context() -> AppContext:
    """Get the global application context."""
    global _context
    if _context is None:
        _context = AppContext()
    return _context


def reset_context() -> None:
    """Reset the global application context."""
    global _context
    _context = AppContext()
