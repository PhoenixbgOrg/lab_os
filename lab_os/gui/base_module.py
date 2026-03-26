# -*- coding: utf-8 -*-
"""
Base module class for all GUI modules.
Provides common functionality and consistent styling.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Any

from lab_os.core import Theme, AppContext, get_context


class BaseModule(tk.Frame):
    """
    Base class for all application modules.
    
    Provides:
    - Consistent styling
    - Access to app context
    - Common UI utilities
    - Error handling
    """
    
    # Module metadata (override in subclasses)
    MODULE_NAME = "Base Module"
    MODULE_ICON = "📋"
    MODULE_DESCRIPTION = "Base module description"
    
    def __init__(self, parent: tk.Widget, context: Optional[AppContext] = None):
        """
        Initialize base module.
        
        Args:
            parent: Parent widget
            context: Optional app context (uses global if not provided)
        """
        super().__init__(parent, bg=Theme.BG)
        
        self.context = context or get_context()
        self._setup_layout()
        self._create_header()
        self._create_content()
        self._create_footer()
    
    def _setup_layout(self) -> None:
        """Setup module layout. Override in subclasses."""
        self.grid_rowconfigure(1, weight=1)  # Content area expands
        self.grid_columnconfigure(0, weight=1)
    
    def _create_header(self) -> None:
        """Create module header. Override in subclasses."""
        self.header = tk.Frame(self, bg=Theme.PANEL, padx=10, pady=10)
        self.header.grid(row=0, column=0, sticky="ew")
        
        self.title_label = tk.Label(
            self.header,
            text=f"{self.MODULE_ICON} {self.MODULE_NAME}",
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_HEADER, "bold"),
            bg=Theme.PANEL,
            fg=Theme.ACCENT
        )
        self.title_label.pack(side="left")
        
        if self.MODULE_DESCRIPTION:
            self.desc_label = tk.Label(
                self.header,
                text=self.MODULE_DESCRIPTION,
                font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL),
                bg=Theme.PANEL,
                fg=Theme.FG_SECONDARY
            )
            self.desc_label.pack(side="left", padx=(20, 0))
    
    def _create_content(self) -> None:
        """Create main content area. Override in subclasses."""
        self.content = tk.Frame(self, bg=Theme.BG)
        self.content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
    
    def _create_footer(self) -> None:
        """Create module footer. Override in subclasses."""
        pass  # Optional footer
    
    def show_error(self, message: str, title: str = "Грешка") -> None:
        """Show error message dialog."""
        messagebox.showerror(title, message)
    
    def show_warning(self, message: str, title: str = "Внимание") -> None:
        """Show warning message dialog."""
        messagebox.showwarning(title, message)
    
    def show_info(self, message: str, title: str = "Информация") -> None:
        """Show info message dialog."""
        messagebox.showinfo(title, message)
    
    def ask_yes_no(self, message: str, title: str = "Потвърждение") -> bool:
        """Ask yes/no question."""
        return messagebox.askyesno(title, message)
    
    def create_toolbar_button(self, 
                              parent: tk.Widget,
                              text: str,
                              command: callable,
                              icon: str = "",
                              bg: Optional[str] = None) -> tk.Button:
        """Create a styled toolbar button."""
        btn_text = f"{icon} {text}" if icon else text
        btn = tk.Button(
            parent,
            text=btn_text,
            command=command,
            bg=bg or Theme.ACCENT,
            fg=Theme.BG if bg == Theme.ACCENT else Theme.FG,
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL),
            padx=10,
            pady=5,
            cursor="hand2"
        )
        return btn
    
    def create_labeled_entry(self,
                             parent: tk.Widget,
                             label: str,
                             variable: Any,
                             width: int = 20) -> tk.Entry:
        """Create a labeled entry field."""
        frame = tk.Frame(parent, bg=parent.cget("bg"))
        frame.pack(fill="x", pady=5)
        
        lbl = tk.Label(
            frame,
            text=label,
            bg=parent.cget("bg"),
            fg=Theme.FG,
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL),
            width=15,
            anchor="w"
        )
        lbl.pack(side="left")
        
        entry = tk.Entry(
            frame,
            textvariable=variable,
            width=width,
            bg=Theme.PANEL2,
            fg=Theme.FG,
            insertbackground=Theme.FG,
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_NORMAL)
        )
        entry.pack(side="left", padx=(10, 0))
        
        return entry
    
    def refresh(self) -> None:
        """Refresh module data. Override in subclasses."""
        pass
    
    def on_activate(self) -> None:
        """Called when module is activated. Override in subclasses."""
        self.refresh()
    
    def on_deactivate(self) -> None:
        """Called when module is deactivated. Override in subclasses."""
        pass
