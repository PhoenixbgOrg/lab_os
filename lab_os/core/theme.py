# -*- coding: utf-8 -*-
"""
UI theming and styling constants.
Centralized visual design system for the application.
"""

import tkinter as tk
from tkinter import ttk


class Theme:
    """
    Centralized UI theming system.
    
    Provides consistent colors, fonts, and styling across all modules.
    Supports both dark and light modes (currently dark default).
    """
    
    # Color Palette - Dark Mode (Default)
    BG = "#0e1117"              # Main background
    PANEL = "#161b22"           # Panel/card background
    PANEL2 = "#1f2630"          # Secondary panel
    PANEL_HOVER = "#2a3340"     # Hover state
    FG = "#e6edf3"              # Primary text
    FG_SECONDARY = "#8b949e"    # Secondary text
    ACCENT = "#58a6ff"          # Primary accent (blue)
    ACCENT_HOVER = "#79b8ff"    # Accent hover
    WARN = "#f85149"            # Warning/error (red)
    WARN_BG = "#3d1414"         # Warning background
    INFO = "#58a6ff"            # Info (blue)
    SUCCESS = "#3fb950"         # Success (green)
    SUCCESS_BG = "#143d1a"      # Success background
    MUTED = "#6e7681"           # Disabled/muted
    BORDER = "#30363d"          # Borders
    HIGHLIGHT = "#388bfd"       # Selection highlight
    
    # Font Settings
    FONT_FAMILY = "Segoe UI"
    FONT_SIZE_SMALL = 9
    FONT_SIZE_NORMAL = 10
    FONT_SIZE_LARGE = 12
    FONT_SIZE_TITLE = 14
    FONT_SIZE_HEADER = 16
    
    # Spacing
    PADDING_SMALL = 5
    PADDING_NORMAL = 10
    PADDING_LARGE = 20
    
    # Widget Sizes
    BUTTON_HEIGHT = 28
    ENTRY_HEIGHT = 28
    TREE_ROW_HEIGHT = 28
    
    @classmethod
    def setup(cls, root: tk.Tk) -> None:
        """
        Configure ttk styles for the application.
        
        Args:
            root: Root Tk window
        """
        style = ttk.Style(root)
        
        # Try to use clam theme as base
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        
        # Configure global styles
        style.configure(".", 
            background=cls.BG,
            foreground=cls.FG,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL))
        
        # Frame styles
        style.configure("TFrame", background=cls.BG)
        style.configure("Panel.TFrame", background=cls.PANEL)
        style.configure("Panel2.TFrame", background=cls.PANEL2)
        
        # Label styles
        style.configure("TLabel", 
            background=cls.BG, 
            foreground=cls.FG, 
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL))
        style.configure("Title.TLabel",
            background=cls.BG,
            foreground=cls.FG,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_TITLE, "bold"))
        style.configure("Header.TLabel",
            background=cls.BG,
            foreground=cls.ACCENT,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_HEADER, "bold"))
        style.configure("Muted.TLabel",
            background=cls.BG,
            foreground=cls.FG_SECONDARY,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL))
        
        # Button styles
        style.configure("TButton",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL),
            padding=6)
        style.configure("Accent.TButton",
            background=cls.ACCENT,
            foreground=cls.BG)
        style.map("Accent.TButton",
            background=[("active", cls.ACCENT_HOVER), ("pressed", cls.ACCENT)],
            foreground=[("active", cls.BG), ("pressed", cls.BG)])
        
        # Entry styles
        style.configure("TEntry",
            fieldbackground=cls.PANEL2,
            foreground=cls.FG,
            insertcolor=cls.FG,
            padding=6)
        
        # Notebook styles
        style.configure("TNotebook", 
            background=cls.BG,
            tabmargins=[2, 5, 2, 0])
        style.configure("TNotebook.Tab",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL, "bold"),
            padding=[10, 5],
            background=cls.PANEL,
            foreground=cls.FG)
        style.map("TNotebook.Tab",
            background=[("selected", cls.PANEL2), ("active", cls.PANEL_HOVER)],
            foreground=[("selected", cls.ACCENT)])
        
        # Treeview styles
        style.configure("Treeview",
            background=cls.PANEL2,
            foreground=cls.FG,
            fieldbackground=cls.PANEL2,
            rowheight=cls.TREE_ROW_HEIGHT)
        style.configure("Treeview.Heading",
            background=cls.PANEL,
            foreground=cls.FG,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL, "bold"))
        style.map("Treeview",
            background=[("selected", cls.ACCENT)],
            foreground=[("selected", cls.BG)])
        
        # Labelframe styles
        style.configure("TLabelframe",
            background=cls.PANEL,
            foreground=cls.FG)
        style.configure("TLabelframe.Label",
            background=cls.PANEL,
            foreground=cls.FG,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL, "bold"))
        
        # Combobox styles
        style.configure("TCombobox",
            fieldbackground=cls.PANEL2,
            foreground=cls.FG,
            background=cls.PANEL,
            arrowcolor=cls.FG)
        
        # Scrollbar styles
        style.configure("TScrollbar",
            background=cls.PANEL,
            troughcolor=cls.BG,
            bordercolor=cls.BORDER,
            arrowcolor=cls.FG)
        
        # Configure root window
        root.configure(bg=cls.BG)
    
    @classmethod
    def apply_to_widget(cls, widget: tk.Widget, style_name: str = "") -> None:
        """Apply theme to a specific widget."""
        if isinstance(widget, (tk.Frame, tk.LabelFrame)):
            widget.configure(bg=cls.PANEL if "Panel" in style_name else cls.BG)
        elif isinstance(widget, tk.Label):
            widget.configure(bg=cls.BG, fg=cls.FG)
        elif isinstance(widget, tk.Button):
            widget.configure(bg=cls.ACCENT, fg=cls.BG, activebackground=cls.ACCENT_HOVER)
        elif isinstance(widget, tk.Entry):
            widget.configure(bg=cls.PANEL2, fg=cls.FG, insertbackground=cls.FG)
        elif isinstance(widget, tk.Text):
            widget.configure(bg=cls.PANEL2, fg=cls.FG, insertbackground=cls.FG)
    
    @classmethod
    def get_color_for_status(cls, status: str) -> str:
        """Get color for a workflow status."""
        colors = {
            "mixing": cls.INFO,
            "pressing": cls.INFO,
            "drying": cls.INFO,
            "qc": cls.WARN,
            "ready": cls.SUCCESS,
            "experimental": cls.WARN,
            "error": cls.WARN,
        }
        return colors.get(status.lower(), cls.FG)
