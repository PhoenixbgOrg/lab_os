# -*- coding: utf-8 -*-
"""
Main application shell - unified entry point for Laboratory OS.
"""

import sys
import os
import traceback
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional, Dict, Type

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import (
    ProductType, 
    ConfigManager, 
    Theme, 
    get_context,
    Branding,
    APP_NAME,
    APP_VERSION,
    APP_DESCRIPTION,
)
from domain import LabelSchemaRegistry
from services import FontManager, LabelGenerator, ExportManager


class LabOSApp(tk.Tk):
    """
    Main Laboratory OS Application.
    
    Unified desktop application shell supporting:
    - Tablets, Perfumes, Candles, and more product families
    - Batch workflows with QC tracking
    - Product-aware label generation
    - JSON/CSV/ZIP export
    - Material/warehouse management
    - Admin panel
    
    Product Families:
        - Outdoor repellent tablets (Thasos)
        - Liquid perfumes (EDP/EDT)
        - Solid perfume sticks
        - Scented candles
        - Liquid car fresheners
        - Solid home fresheners
        - Functional rodent deterrent wax cubes
    """
    
    APP_NAME = APP_NAME
    APP_VERSION = APP_VERSION
    APP_DESCRIPTION = APP_DESCRIPTION
    
    def __init__(self):
        super().__init__()
        
        # Initialize core systems
        self._init_core()
        
        # Setup window
        self._setup_window()
        
        # Create menu
        self._create_menu()
        
        # Create main layout
        self._create_layout()
        
        # Initialize modules
        self._init_modules()
        
        # Setup event handlers
        self._setup_events()
    
    def _init_core(self) -> None:
        """Initialize core systems."""
        # Initialize schema registry
        LabelSchemaRegistry.initialize()
        
        # Initialize config files
        ConfigManager.initialize_all()
        
        # Create services
        self.font_manager = FontManager()
        self.label_generator = LabelGenerator(self.font_manager)
        self.export_manager = ExportManager()
        
        # Get app context
        self.context = get_context()
    
    def _setup_window(self) -> None:
        """Setup main window."""
        self.title(f"{self.APP_NAME} v{self.APP_VERSION}")
        self.geometry("1400x900")
        self.minsize(1200, 800)
        
        # Apply theme
        Theme.setup(self)
    
    def _create_menu(self) -> None:
        """Create application menu with clear, context-aware options."""
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        # File menu - Production operations
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="📁 Производство", menu=file_menu)
        file_menu.add_command(
            label="⚗️ Нова партида...", 
            command=self._on_new_batch,
            accelerator="Ctrl+N"
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="📤 Експорт настройки...", 
            command=self._on_export_config,
            accelerator="Ctrl+E"
        )
        file_menu.add_command(
            label="📥 Импорт настройки...", 
            command=self._on_import_config
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="📂 Отвори папка с настройки", 
            command=self._on_open_config_dir
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="🚪 Изход", 
            command=self._on_exit,
            accelerator="Alt+F4"
        )
        
        # View menu - Navigation
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="👁️ Изглед", menu=view_menu)
        view_menu.add_command(
            label="🔄 Обнови текущ модул", 
            command=self._on_refresh,
            accelerator="F5"
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="🦟 Таблети", 
            command=lambda: self._select_module("Tablets")
        )
        view_menu.add_command(
            label="🌸 Парфюми", 
            command=lambda: self._select_module("Perfume")
        )
        view_menu.add_command(
            label="🕯️ Свещи", 
            command=lambda: self._select_module("Candles")
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="⚙️ Администрация", 
            command=lambda: self._select_module("Admin")
        )
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="❓ Помощ", menu=help_menu)
        help_menu.add_command(
            label="📖 Ръководство...", 
            command=self._on_help
        )
        help_menu.add_separator()
        help_menu.add_command(
            label="ℹ️ Относно Laboratory OS", 
            command=self._on_about
        )
    
    def _create_layout(self) -> None:
        """Create main application layout with welcome screen and module tabs."""
        # Main container
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Create notebook for modules
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Welcome tab (shown first)
        self._create_welcome_tab()
        
        # Status bar with more info
        self.status_bar = tk.Frame(self, bg=Theme.PANEL, height=28)
        self.status_bar.grid(row=1, column=0, sticky="ew")
        
        # Left: Status message
        self.status_label = tk.Label(
            self.status_bar,
            text=f"{self.APP_NAME} v{self.APP_VERSION} | Изберете модул от менюто или разделите по-горе",
            bg=Theme.PANEL,
            fg=Theme.FG_SECONDARY,
            anchor="w",
            font=("Segoe UI", 9)
        )
        self.status_label.pack(side="left", padx=10, pady=3)
        
        # Right: Quick actions
        self.quick_actions = tk.Frame(self.status_bar, bg=Theme.PANEL)
        self.quick_actions.pack(side="right", padx=10)
        
        # Bind notebook tab change
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        
        # Bind keyboard shortcuts
        self.bind("<Control-n>", lambda e: self._on_new_batch())
        self.bind("<Control-e>", lambda e: self._on_export_config())
        self.bind("<F5>", lambda e: self._on_refresh())
    
    def _create_welcome_tab(self) -> None:
        """Create welcome/instruction tab."""
        welcome_frame = tk.Frame(self.notebook, bg=Theme.BG)
        
        # Title
        title_label = tk.Label(
            welcome_frame,
            text=f"🧪 {self.APP_NAME}",
            font=("Segoe UI", 24, "bold"),
            bg=Theme.BG,
            fg=Theme.ACCENT
        )
        title_label.pack(pady=(40, 10))
        
        # Subtitle
        subtitle_label = tk.Label(
            welcome_frame,
            text=self.APP_DESCRIPTION,
            font=("Segoe UI", 12),
            bg=Theme.BG,
            fg=Theme.FG_SECONDARY
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Instructions frame
        instructions_frame = tk.Frame(welcome_frame, bg=Theme.PANEL, padx=30, pady=20)
        instructions_frame.pack(pady=20)
        
        tk.Label(
            instructions_frame,
            text="📋 Бързо ръководство",
            font=("Segoe UI", 14, "bold"),
            bg=Theme.PANEL,
            fg=Theme.FG
        ).pack(anchor="w", pady=(0, 15))
        
        instructions = [
            ("🦟 Таблети", "Управление на репелентни таблети - формули, партиди, QC"),
            ("🌸 Парфюми", "Създаване на парфюми - формули, акорди, отлежаване"),
            ("🕯️ Свещи", "Производство на свещи - восък, фитил, аромат"),
            ("⚙️ Администрация", "Настройки на системата - фирма, продукти, система"),
        ]
        
        for icon_text, description in instructions:
            row = tk.Frame(instructions_frame, bg=Theme.PANEL)
            row.pack(fill="x", pady=5)
            
            tk.Label(
                row,
                text=icon_text,
                font=("Segoe UI", 11, "bold"),
                bg=Theme.PANEL,
                fg=Theme.FG,
                width=15,
                anchor="w"
            ).pack(side="left")
            
            tk.Label(
                row,
                text=description,
                font=("Segoe UI", 10),
                bg=Theme.PANEL,
                fg=Theme.FG_SECONDARY,
                anchor="w"
            ).pack(side="left", padx=(10, 0))
        
        # Keyboard shortcuts
        shortcuts_frame = tk.Frame(welcome_frame, bg=Theme.BG)
        shortcuts_frame.pack(pady=30)
        
        tk.Label(
            shortcuts_frame,
            text="⌨️ Клавишни комбинации",
            font=("Segoe UI", 12, "bold"),
            bg=Theme.BG,
            fg=Theme.FG
        ).pack(anchor="w", pady=(0, 10))
        
        shortcuts = [
            ("Ctrl+N", "Нова партида"),
            ("Ctrl+E", "Експорт настройки"),
            ("F5", "Обнови"),
            ("Alt+F4", "Изход"),
        ]
        
        for key, action in shortcuts:
            row = tk.Frame(shortcuts_frame, bg=Theme.BG)
            row.pack(fill="x", pady=2)
            
            tk.Label(
                row,
                text=key,
                font=("Consolas", 10),
                bg=Theme.PANEL,
                fg=Theme.ACCENT,
                width=12,
                anchor="center"
            ).pack(side="left")
            
            tk.Label(
                row,
                text=action,
                font=("Segoe UI", 10),
                bg=Theme.BG,
                fg=Theme.FG_SECONDARY,
                anchor="w"
            ).pack(side="left", padx=(10, 0))
        
        self.notebook.add(welcome_frame, text=" 🏠 Начало ")
    
    def _init_modules(self) -> None:
        """Initialize and register all modules."""
        self.modules: Dict[str, tk.Frame] = {}
        
        # Import modules here to avoid circular imports
        try:
            from .modules import (
                TabletModule,
                PerfumeModule,
                CandleModule,
                AdminModule,
            )
            
            # Create and register modules with context
            module_classes = [
                TabletModule,
                PerfumeModule,
                CandleModule,
                AdminModule,
            ]
            
            for module_class in module_classes:
                try:
                    module = module_class(self.notebook, self.context)
                    self.modules[module_class.MODULE_NAME] = module
                    self.notebook.add(
                        module,
                        text=f" {module_class.MODULE_ICON} {module_class.MODULE_NAME} "
                    )
                except Exception as e:
                    print(f"Error initializing {module_class.MODULE_NAME}: {e}")
                    traceback.print_exc()
                    
        except ImportError as e:
            print(f"Warning: Could not load modules: {e}")
            traceback.print_exc()
            # Create placeholder modules
            self._create_placeholder_modules()
    
    def _create_placeholder_modules(self) -> None:
        """Create placeholder modules when full modules not available."""
        placeholder_frame = tk.Frame(self.notebook, bg=Theme.BG)
        tk.Label(
            placeholder_frame,
            text="Модулите не са заредени",
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_LARGE),
            bg=Theme.BG,
            fg=Theme.FG
        ).pack(pady=50)
        self.notebook.add(placeholder_frame, text=" Модули ")
    
    def _setup_events(self) -> None:
        """Setup event handlers."""
        # Window close
        self.protocol("WM_DELETE_WINDOW", self._on_exit)
        
        # Subscribe to context events
        self.context.subscribe("batch_changed", self._on_batch_changed)
        self.context.subscribe("state_changed", self._on_state_changed)
    
    # Event Handlers
    def _on_tab_changed(self, event=None) -> None:
        """Handle notebook tab change."""
        current = self.notebook.select()
        if current:
            tab_text = self.notebook.tab(current, "text").strip()
            self.status_label.config(text=f"{self.APP_NAME} | {tab_text}")
    
    def _on_batch_changed(self, **kwargs) -> None:
        """Handle batch change event."""
        batch_id = kwargs.get("batch_id")
        if batch_id:
            self.status_label.config(text=f"{self.APP_NAME} | Активна партида: {batch_id}")
    
    def _on_state_changed(self, **kwargs) -> None:
        """Handle state change event."""
        dirty = kwargs.get("dirty", False)
        current_text = self.status_label.cget("text")
        if dirty and "*" not in current_text:
            self.status_label.config(text=current_text + " *")
        elif not dirty and "*" in current_text:
            self.status_label.config(text=current_text.replace(" *", ""))
    
    # Menu Actions
    def _on_new_batch(self) -> None:
        """Create new batch."""
        # Activate first product module (Perfume or Candle)
        for i, (module_name, module) in enumerate(self.modules.items()):
            if module_name in ["Perfume", "Candles"]:
                self.notebook.select(i)
                break
    
    def _on_export_config(self) -> None:
        """Export configuration."""
        try:
            path = self.export_manager.export_configs_zip(ConfigManager.CONFIG_DIR)
            messagebox.showinfo("Експорт", f"Конфигурацията е експортирана в:\n{path}")
        except Exception as e:
            messagebox.showerror("Грешка", f"Неуспешен експорт: {e}")
    
    def _on_import_config(self) -> None:
        """Import configuration."""
        messagebox.showinfo("Импорт", "Функцията за импорт ще бъде имплементирана.")
    
    def _on_open_config_dir(self) -> None:
        """Open configuration directory."""
        import subprocess
        path = ConfigManager.CONFIG_DIR
        if sys.platform == 'linux':
            subprocess.run(['xdg-open', path])
        elif sys.platform == 'darwin':
            subprocess.run(['open', path])
        elif sys.platform == 'win32':
            os.startfile(path)
    
    def _on_refresh(self) -> None:
        """Refresh current module."""
        current_tab = self.notebook.select()
        if current_tab:
            # Get current tab index
            current_idx = self.notebook.index(current_tab)
            # Find module at this index and refresh
            for i, (name, module) in enumerate(self.modules.items()):
                if i == current_idx:
                    if hasattr(module, 'refresh'):
                        module.refresh()
                    if hasattr(module, 'on_activate'):
                        module.on_activate()
                    break
    
    def _select_module(self, module_name: str) -> None:
        """Select a module by name."""
        for i, (name, module) in enumerate(self.modules.items()):
            if name == module_name:
                self.notebook.select(i + 1)  # +1 for welcome tab
                break
    
    def _on_help(self) -> None:
        """Show help dialog."""
        help_text = """
🧪 Laboratory OS - Ръководство

📁 ПРОИЗВОДСТВО МЕНЮ:
   • Нова партида (Ctrl+N) - Започнете нова производствена партида
   • Експорт/Импорт - Архивирайте или възстановете настройки

👁️ ИЗГЛЕД МЕНЮ:
   • Бърз достъп до всички модули
   • F5 за обновяване на текущия екран

🦟 ТАБЛЕТИ:
   • Преглеждайте формули (Thasos v2.0, v2.1)
   • Изчислявайте необходимите количества
   • Създавайте партиди и следете работния процес
   • Записвайте резултати от QC

🌸 ПАРФЮМИ:
   • Създавайте формули с акорди
   • Визуализирайте олфакторна пирамида
   • Следете отлежаване
   • Оценявайте готови парфюми

🕯️ СВЕЩИ:
   • Избирайте восък, фитил и съд
   • Изчислявайте ароматно натоварване
   • Следете втвърдяване
   • Тествайте горене

⚙️ АДМИНИСТРАЦИЯ:
   • Настройки на фирмата
   • Конфигурация на продукти
   • Системни настройки
   • Архивиране и възстановяване

За повече информация, вижте документацията в папката docs/
        """
        
        help_window = tk.Toplevel(self)
        help_window.title("Ръководство - Laboratory OS")
        help_window.geometry("600x500")
        help_window.transient(self)
        
        text_widget = tk.Text(
            help_window,
            wrap=tk.WORD,
            font=("Segoe UI", 11),
            padx=20,
            pady=20,
            bg=Theme.BG,
            fg=Theme.FG,
            relief=tk.FLAT
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert("1.0", help_text)
        text_widget.config(state=tk.DISABLED)
        
        scrollbar = ttk.Scrollbar(help_window, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        ttk.Button(help_window, text="Затвори", command=help_window.destroy).pack(pady=10)
    
    def _on_about(self) -> None:
        """Show about dialog with RitualForge Labs branding."""
        about_text = f"""🧪 {Branding.APP_NAME}

Версия {Branding.APP_VERSION}

{Branding.APP_DESCRIPTION}

{Branding.COMPANY_TAGLINE}

📦 Поддържани продуктови семейства:
   • 🦟 Таблети (репелентни)
   • 🌸 Течни парфюми (EDP/EDT)
   • 🧴 Твърди парфюми (стикове)
   • 🕯️ Свещи
   • 🚗 Ароматизатори за кола
   • 🏠 Ароматизатори за дома
   • 🐭 Восък против гризачи

💻 Платформа:
   Python {sys.version.split()[0]} + Tkinter

{Branding.COPYRIGHT}

🌐 {Branding.WEBSITE}
📧 {Branding.EMAIL}
"""
        messagebox.showinfo(f"Относно {Branding.APP_NAME}", about_text)
    
    def _on_exit(self) -> None:
        """Exit application."""
        if self.context.is_dirty:
            if not messagebox.askyesno(
                "Незапазени промени",
                "Има незапазени промени. Искате ли да излезете?"
            ):
                return
        
        self.destroy()


def main():
    """Main entry point."""
    try:
        app = LabOSApp()
        app.mainloop()
    except Exception as e:
        error_msg = f"Грешка при стартиране:\n{str(e)}\n\n{traceback.format_exc()}"
        print(error_msg)
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Фатална грешка", error_msg)
            root.destroy()
        except:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
