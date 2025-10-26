"""
Settings Dialog for AIDA Control Panel.

Provides configuration management interface for system preferences
and agent-specific settings with validation and persistence.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import Dict, Any, Optional

from aida.utils.config import AidaConfig, config_manager


class SettingsDialog:
    """
    Settings dialog for managing AIDA configuration.

    Provides tabbed interface for system settings and agent configurations
    with validation and persistence capabilities.
    """

    def __init__(self, parent, config: AidaConfig):
        """
        Initialize the settings dialog.

        Args:
            parent: Parent widget
            config: Current AIDA configuration
        """
        self.parent = parent
        self.config = config
        self.result = None

        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("AIDA Settings")
        self.dialog.geometry("700x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (600 // 2)
        self.dialog.geometry(f"700x600+{x}+{y}")

        # Initialize control variables
        self.init_variables()

        # Create interface
        self.create_interface()

        # Load current configuration
        self.load_current_config()

        # Wait for dialog to close
        self.dialog.wait_window()

    def init_variables(self):
        """Initialize Tkinter control variables."""
        # System settings
        self.log_level_var = tk.StringVar()
        self.auto_cleanup_var = tk.BooleanVar()
        self.cleanup_schedule_var = tk.StringVar()
        self.max_file_size_var = tk.IntVar()
        self.data_directory_var = tk.StringVar()

        # Desktop Agent settings
        self.default_org_path_var = tk.StringVar()
        self.auto_organize_downloads_var = tk.BooleanVar()

        # Knowledge Agent settings
        self.database_path_var = tk.StringVar()
        self.max_query_results_var = tk.IntVar()
        self.fuzzy_threshold_var = tk.DoubleVar()
        self.enable_caching_var = tk.BooleanVar()

        # Email Agent settings
        self.model_path_var = tk.StringVar()
        self.confidence_threshold_var = tk.DoubleVar()
        self.batch_size_var = tk.IntVar()

    def create_interface(self):
        """Create the settings dialog interface."""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Create notebook for settings categories
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True, pady=(0, 10))

        # Create settings tabs
        self.create_system_tab()
        self.create_desktop_agent_tab()
        self.create_knowledge_agent_tab()
        self.create_email_agent_tab()

        # Create button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")

        # Buttons
        ttk.Button(
            button_frame, text="Reset to Defaults", command=self.reset_to_defaults
        ).pack(side="left")
        ttk.Button(button_frame, text="Cancel", command=self.cancel).pack(
            side="right", padx=(5, 0)
        )
        ttk.Button(button_frame, text="Apply", command=self.apply).pack(
            side="right", padx=(5, 0)
        )
        ttk.Button(button_frame, text="OK", command=self.ok).pack(side="right")

    def create_system_tab(self):
        """Create the system settings tab."""
        system_frame = ttk.Frame(self.notebook)
        self.notebook.add(system_frame, text="System")

        # Create scrollable frame
        canvas = tk.Canvas(system_frame)
        scrollbar = ttk.Scrollbar(system_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Logging settings
        logging_frame = ttk.LabelFrame(scrollable_frame, text="Logging", padding="10")
        logging_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(logging_frame, text="Log Level:").pack(anchor="w")
        log_combo = ttk.Combobox(
            logging_frame,
            textvariable=self.log_level_var,
            values=["DEBUG", "INFO", "WARNING", "ERROR"],
            state="readonly",
            width=15,
        )
        log_combo.pack(anchor="w", pady=(5, 0))

        # Cleanup settings
        cleanup_frame = ttk.LabelFrame(
            scrollable_frame, text="System Cleanup", padding="10"
        )
        cleanup_frame.pack(fill="x", padx=10, pady=5)

        auto_cleanup_cb = ttk.Checkbutton(
            cleanup_frame,
            text="Enable automatic cleanup",
            variable=self.auto_cleanup_var,
        )
        auto_cleanup_cb.pack(anchor="w")

        ttk.Label(cleanup_frame, text="Cleanup Schedule:").pack(
            anchor="w", pady=(10, 0)
        )
        schedule_combo = ttk.Combobox(
            cleanup_frame,
            textvariable=self.cleanup_schedule_var,
            values=["daily", "weekly", "monthly"],
            state="readonly",
            width=15,
        )
        schedule_combo.pack(anchor="w", pady=(5, 0))

        ttk.Label(cleanup_frame, text="Max File Size (MB):").pack(
            anchor="w", pady=(10, 0)
        )
        size_spinbox = ttk.Spinbox(
            cleanup_frame,
            from_=1,
            to=10000,
            textvariable=self.max_file_size_var,
            width=15,
        )
        size_spinbox.pack(anchor="w", pady=(5, 0))

        # Directory settings
        directory_frame = ttk.LabelFrame(
            scrollable_frame, text="Directories", padding="10"
        )
        directory_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(directory_frame, text="Data Directory:").pack(anchor="w")

        data_dir_frame = ttk.Frame(directory_frame)
        data_dir_frame.pack(fill="x", pady=(5, 0))

        data_dir_entry = ttk.Entry(data_dir_frame, textvariable=self.data_directory_var)
        data_dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        ttk.Button(
            data_dir_frame,
            text="Browse...",
            command=lambda: self.browse_directory(
                self.data_directory_var, "Select Data Directory"
            ),
        ).pack(side="right")

    def create_desktop_agent_tab(self):
        """Create the Desktop Agent settings tab."""
        desktop_frame = ttk.Frame(self.notebook)
        self.notebook.add(desktop_frame, text="Desktop Agent")

        # Create scrollable frame
        canvas = tk.Canvas(desktop_frame)
        scrollbar = ttk.Scrollbar(
            desktop_frame, orient="vertical", command=canvas.yview
        )
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # File Organization settings
        org_frame = ttk.LabelFrame(
            scrollable_frame, text="File Organization", padding="10"
        )
        org_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(org_frame, text="Default Organization Path:").pack(anchor="w")

        org_path_frame = ttk.Frame(org_frame)
        org_path_frame.pack(fill="x", pady=(5, 10))

        org_path_entry = ttk.Entry(
            org_path_frame, textvariable=self.default_org_path_var
        )
        org_path_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        ttk.Button(
            org_path_frame,
            text="Browse...",
            command=lambda: self.browse_directory(
                self.default_org_path_var, "Select Organization Directory"
            ),
        ).pack(side="right")

        auto_org_cb = ttk.Checkbutton(
            org_frame,
            text="Auto-organize downloads folder",
            variable=self.auto_organize_downloads_var,
        )
        auto_org_cb.pack(anchor="w")

        # Temporary Directories settings
        temp_frame = ttk.LabelFrame(
            scrollable_frame, text="Temporary Directories", padding="10"
        )
        temp_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(temp_frame, text="Additional temporary directories to clean:").pack(
            anchor="w"
        )

        # Temp directories listbox
        temp_list_frame = ttk.Frame(temp_frame)
        temp_list_frame.pack(fill="x", pady=(5, 10))

        self.temp_dirs_listbox = tk.Listbox(temp_list_frame, height=4)
        temp_list_scroll = ttk.Scrollbar(
            temp_list_frame, orient="vertical", command=self.temp_dirs_listbox.yview
        )
        self.temp_dirs_listbox.configure(yscrollcommand=temp_list_scroll.set)

        self.temp_dirs_listbox.pack(side="left", fill="both", expand=True)
        temp_list_scroll.pack(side="right", fill="y")

        # Temp directories buttons
        temp_buttons_frame = ttk.Frame(temp_frame)
        temp_buttons_frame.pack(fill="x")

        ttk.Button(
            temp_buttons_frame, text="Add Directory", command=self.add_temp_directory
        ).pack(side="left", padx=(0, 5))
        ttk.Button(
            temp_buttons_frame,
            text="Remove Selected",
            command=self.remove_temp_directory,
        ).pack(side="left")

        # File Extensions Override
        ext_frame = ttk.LabelFrame(
            scrollable_frame, text="File Extension Overrides", padding="10"
        )
        ext_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(
            ext_frame, text="Custom file extension mappings (extension -> category):"
        ).pack(anchor="w")

        # Extensions treeview
        ext_tree_frame = ttk.Frame(ext_frame)
        ext_tree_frame.pack(fill="x", pady=(5, 10))

        ext_columns = ("Extension", "Category")
        self.ext_tree = ttk.Treeview(
            ext_tree_frame, columns=ext_columns, show="headings", height=4
        )

        for col in ext_columns:
            self.ext_tree.heading(col, text=col)
            self.ext_tree.column(col, width=150)

        ext_tree_scroll = ttk.Scrollbar(
            ext_tree_frame, orient="vertical", command=self.ext_tree.yview
        )
        self.ext_tree.configure(yscrollcommand=ext_tree_scroll.set)

        self.ext_tree.pack(side="left", fill="both", expand=True)
        ext_tree_scroll.pack(side="right", fill="y")

        # Extension buttons
        ext_buttons_frame = ttk.Frame(ext_frame)
        ext_buttons_frame.pack(fill="x")

        ttk.Button(
            ext_buttons_frame, text="Add Override", command=self.add_extension_override
        ).pack(side="left", padx=(0, 5))
        ttk.Button(
            ext_buttons_frame,
            text="Remove Selected",
            command=self.remove_extension_override,
        ).pack(side="left")

    def create_knowledge_agent_tab(self):
        """Create the Knowledge Agent settings tab."""
        knowledge_frame = ttk.Frame(self.notebook)
        self.notebook.add(knowledge_frame, text="Knowledge Agent")

        # Create scrollable frame
        canvas = tk.Canvas(knowledge_frame)
        scrollbar = ttk.Scrollbar(
            knowledge_frame, orient="vertical", command=canvas.yview
        )
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Database settings
        db_frame = ttk.LabelFrame(scrollable_frame, text="Database", padding="10")
        db_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(db_frame, text="Database Path:").pack(anchor="w")

        db_path_frame = ttk.Frame(db_frame)
        db_path_frame.pack(fill="x", pady=(5, 0))

        db_path_entry = ttk.Entry(db_path_frame, textvariable=self.database_path_var)
        db_path_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        ttk.Button(
            db_path_frame,
            text="Browse...",
            command=lambda: self.browse_file(
                self.database_path_var,
                "Select Database File",
                [("Database Files", "*.db"), ("All Files", "*.*")],
            ),
        ).pack(side="right")

        # Query settings
        query_frame = ttk.LabelFrame(
            scrollable_frame, text="Query Settings", padding="10"
        )
        query_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(query_frame, text="Max Query Results:").pack(anchor="w")
        results_spinbox = ttk.Spinbox(
            query_frame,
            from_=1,
            to=100,
            textvariable=self.max_query_results_var,
            width=15,
        )
        results_spinbox.pack(anchor="w", pady=(5, 10))

        ttk.Label(query_frame, text="Fuzzy Match Threshold:").pack(anchor="w")
        threshold_scale = ttk.Scale(
            query_frame,
            from_=0.0,
            to=1.0,
            variable=self.fuzzy_threshold_var,
            orient="horizontal",
            length=200,
        )
        threshold_scale.pack(anchor="w", pady=(5, 5))

        self.fuzzy_threshold_label_var = tk.StringVar()
        threshold_label = ttk.Label(
            query_frame, textvariable=self.fuzzy_threshold_label_var
        )
        threshold_label.pack(anchor="w")

        # Update threshold label
        def update_threshold_label(*args):
            self.fuzzy_threshold_label_var.set(
                f"Threshold: {self.fuzzy_threshold_var.get():.2f}"
            )

        self.fuzzy_threshold_var.trace("w", update_threshold_label)

        # Caching settings
        cache_frame = ttk.LabelFrame(scrollable_frame, text="Caching", padding="10")
        cache_frame.pack(fill="x", padx=10, pady=5)

        enable_cache_cb = ttk.Checkbutton(
            cache_frame,
            text="Enable query result caching",
            variable=self.enable_caching_var,
        )
        enable_cache_cb.pack(anchor="w")

    def create_email_agent_tab(self):
        """Create the Email Agent settings tab."""
        email_frame = ttk.Frame(self.notebook)
        self.notebook.add(email_frame, text="Email Agent")

        # Create scrollable frame
        canvas = tk.Canvas(email_frame)
        scrollbar = ttk.Scrollbar(email_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Model settings
        model_frame = ttk.LabelFrame(scrollable_frame, text="Model", padding="10")
        model_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(model_frame, text="Model Path:").pack(anchor="w")

        model_path_frame = ttk.Frame(model_frame)
        model_path_frame.pack(fill="x", pady=(5, 0))

        model_path_entry = ttk.Entry(model_path_frame, textvariable=self.model_path_var)
        model_path_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        ttk.Button(
            model_path_frame,
            text="Browse...",
            command=lambda: self.browse_file(
                self.model_path_var,
                "Select Model File",
                [("Model Files", "*.pkl;*.joblib"), ("All Files", "*.*")],
            ),
        ).pack(side="right")

        # Classification settings
        classify_frame = ttk.LabelFrame(
            scrollable_frame, text="Classification", padding="10"
        )
        classify_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(classify_frame, text="Confidence Threshold:").pack(anchor="w")
        confidence_scale = ttk.Scale(
            classify_frame,
            from_=0.0,
            to=1.0,
            variable=self.confidence_threshold_var,
            orient="horizontal",
            length=200,
        )
        confidence_scale.pack(anchor="w", pady=(5, 5))

        self.confidence_label_var = tk.StringVar()
        confidence_label = ttk.Label(
            classify_frame, textvariable=self.confidence_label_var
        )
        confidence_label.pack(anchor="w", pady=(0, 10))

        # Update confidence label
        def update_confidence_label(*args):
            self.confidence_label_var.set(
                f"Threshold: {self.confidence_threshold_var.get():.2f}"
            )

        self.confidence_threshold_var.trace("w", update_confidence_label)

        ttk.Label(classify_frame, text="Batch Size:").pack(anchor="w")
        batch_spinbox = ttk.Spinbox(
            classify_frame, from_=1, to=1000, textvariable=self.batch_size_var, width=15
        )
        batch_spinbox.pack(anchor="w", pady=(5, 0))

    def load_current_config(self):
        """Load current configuration into the interface."""
        # System settings
        self.log_level_var.set(self.config.system.log_level)
        self.auto_cleanup_var.set(self.config.system.auto_cleanup_enabled)
        self.cleanup_schedule_var.set(self.config.system.cleanup_schedule)
        self.max_file_size_var.set(self.config.system.max_file_size_mb)
        self.data_directory_var.set(self.config.system.data_directory)

        # Desktop Agent settings
        self.default_org_path_var.set(
            self.config.agents.desktop_agent.default_organization_path
        )
        self.auto_organize_downloads_var.set(
            self.config.agents.desktop_agent.auto_organize_downloads
        )

        # Load temp directories
        for temp_dir in self.config.agents.desktop_agent.temp_directories:
            self.temp_dirs_listbox.insert("end", temp_dir)

        # Load extension overrides
        for (
            ext,
            category,
        ) in self.config.agents.desktop_agent.file_extensions_override.items():
            self.ext_tree.insert("", "end", values=(ext, category))

        # Knowledge Agent settings
        self.database_path_var.set(self.config.agents.knowledge_agent.database_path)
        self.max_query_results_var.set(
            self.config.agents.knowledge_agent.max_query_results
        )
        self.fuzzy_threshold_var.set(
            self.config.agents.knowledge_agent.fuzzy_match_threshold
        )
        self.enable_caching_var.set(self.config.agents.knowledge_agent.enable_caching)

        # Email Agent settings
        self.model_path_var.set(self.config.agents.email_agent.model_path)
        self.confidence_threshold_var.set(
            self.config.agents.email_agent.confidence_threshold
        )
        self.batch_size_var.set(self.config.agents.email_agent.batch_size)

    def browse_directory(self, var: tk.StringVar, title: str):
        """Browse for directory and update variable."""
        directory = filedialog.askdirectory(
            title=title, initialdir=var.get() or str(Path.home())
        )
        if directory:
            var.set(directory)

    def browse_file(self, var: tk.StringVar, title: str, filetypes: list):
        """Browse for file and update variable."""
        file_path = filedialog.askopenfilename(
            title=title,
            filetypes=filetypes,
            initialdir=str(Path(var.get()).parent) if var.get() else str(Path.home()),
        )
        if file_path:
            var.set(file_path)

    def add_temp_directory(self):
        """Add a temporary directory to the list."""
        directory = filedialog.askdirectory(title="Select Temporary Directory")
        if directory:
            self.temp_dirs_listbox.insert("end", directory)

    def remove_temp_directory(self):
        """Remove selected temporary directory from the list."""
        selection = self.temp_dirs_listbox.curselection()
        if selection:
            self.temp_dirs_listbox.delete(selection[0])

    def add_extension_override(self):
        """Add a file extension override."""
        dialog = ExtensionOverrideDialog(self.dialog)
        if dialog.result:
            ext, category = dialog.result
            self.ext_tree.insert("", "end", values=(ext, category))

    def remove_extension_override(self):
        """Remove selected extension override."""
        selection = self.ext_tree.selection()
        if selection:
            self.ext_tree.delete(selection[0])

    def reset_to_defaults(self):
        """Reset all settings to default values."""
        if messagebox.askyesno(
            "Reset Settings", "Are you sure you want to reset all settings to defaults?"
        ):
            from aida.utils.config import AidaConfig

            default_config = AidaConfig()
            self.config = default_config
            self.load_current_config()

    def validate_settings(self) -> bool:
        """Validate current settings."""
        # Validate paths exist
        data_dir = self.data_directory_var.get()
        if data_dir and not Path(data_dir).exists():
            try:
                Path(data_dir).mkdir(parents=True, exist_ok=True)
            except Exception as e:
                messagebox.showerror(
                    "Validation Error", f"Cannot create data directory: {e}"
                )
                return False

        org_path = self.default_org_path_var.get()
        if org_path and not Path(org_path).exists():
            if not messagebox.askyesno(
                "Path Warning",
                f"Organization path does not exist: {org_path}\n\nContinue anyway?",
            ):
                return False

        # Validate numeric ranges
        if not (1 <= self.max_query_results_var.get() <= 100):
            messagebox.showerror(
                "Validation Error", "Max query results must be between 1 and 100"
            )
            return False

        if not (0.0 <= self.fuzzy_threshold_var.get() <= 1.0):
            messagebox.showerror(
                "Validation Error", "Fuzzy match threshold must be between 0.0 and 1.0"
            )
            return False

        if not (0.0 <= self.confidence_threshold_var.get() <= 1.0):
            messagebox.showerror(
                "Validation Error", "Confidence threshold must be between 0.0 and 1.0"
            )
            return False

        if not (1 <= self.batch_size_var.get() <= 1000):
            messagebox.showerror(
                "Validation Error", "Batch size must be between 1 and 1000"
            )
            return False

        return True

    def apply_settings(self):
        """Apply current settings to configuration."""
        if not self.validate_settings():
            return False

        # Update system settings
        self.config.system.log_level = self.log_level_var.get()
        self.config.system.auto_cleanup_enabled = self.auto_cleanup_var.get()
        self.config.system.cleanup_schedule = self.cleanup_schedule_var.get()
        self.config.system.max_file_size_mb = self.max_file_size_var.get()
        self.config.system.data_directory = self.data_directory_var.get()

        # Update Desktop Agent settings
        self.config.agents.desktop_agent.default_organization_path = (
            self.default_org_path_var.get()
        )
        self.config.agents.desktop_agent.auto_organize_downloads = (
            self.auto_organize_downloads_var.get()
        )

        # Update temp directories
        temp_dirs = []
        for i in range(self.temp_dirs_listbox.size()):
            temp_dirs.append(self.temp_dirs_listbox.get(i))
        self.config.agents.desktop_agent.temp_directories = temp_dirs

        # Update extension overrides
        ext_overrides = {}
        for item in self.ext_tree.get_children():
            values = self.ext_tree.item(item)["values"]
            ext_overrides[values[0]] = values[1]
        self.config.agents.desktop_agent.file_extensions_override = ext_overrides

        # Update Knowledge Agent settings
        self.config.agents.knowledge_agent.database_path = self.database_path_var.get()
        self.config.agents.knowledge_agent.max_query_results = (
            self.max_query_results_var.get()
        )
        self.config.agents.knowledge_agent.fuzzy_match_threshold = (
            self.fuzzy_threshold_var.get()
        )
        self.config.agents.knowledge_agent.enable_caching = (
            self.enable_caching_var.get()
        )

        # Update Email Agent settings
        self.config.agents.email_agent.model_path = self.model_path_var.get()
        self.config.agents.email_agent.confidence_threshold = (
            self.confidence_threshold_var.get()
        )
        self.config.agents.email_agent.batch_size = self.batch_size_var.get()

        return True

    def ok(self):
        """Handle OK button click."""
        if self.apply_settings():
            # Save configuration
            if config_manager.save_config():
                self.result = self.config
                self.dialog.destroy()
            else:
                messagebox.showerror("Save Error", "Failed to save configuration")

    def apply(self):
        """Handle Apply button click."""
        if self.apply_settings():
            if config_manager.save_config():
                messagebox.showinfo(
                    "Settings Applied", "Settings have been applied and saved"
                )
            else:
                messagebox.showerror("Save Error", "Failed to save configuration")

    def cancel(self):
        """Handle Cancel button click."""
        self.dialog.destroy()


class ExtensionOverrideDialog:
    """Dialog for adding file extension overrides."""

    def __init__(self, parent):
        """Initialize the extension override dialog."""
        self.result = None

        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Add Extension Override")
        self.dialog.geometry("400x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (200 // 2)
        self.dialog.geometry(f"400x200+{x}+{y}")

        # Create interface
        self.create_interface()

        # Wait for dialog
        self.dialog.wait_window()

    def create_interface(self):
        """Create the dialog interface."""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Extension field
        ttk.Label(main_frame, text="File Extension (e.g., .xyz):").pack(anchor="w")
        self.ext_var = tk.StringVar()
        ext_entry = ttk.Entry(main_frame, textvariable=self.ext_var, width=30)
        ext_entry.pack(anchor="w", pady=(5, 15))
        ext_entry.focus()

        # Category field
        ttk.Label(main_frame, text="Category:").pack(anchor="w")
        self.category_var = tk.StringVar()
        category_combo = ttk.Combobox(
            main_frame,
            textvariable=self.category_var,
            values=[
                "Images",
                "Documents",
                "Audio",
                "Videos",
                "Code",
                "Archives",
                "Other",
            ],
            width=27,
        )
        category_combo.pack(anchor="w", pady=(5, 20))

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")

        ttk.Button(button_frame, text="Cancel", command=self.cancel).pack(
            side="right", padx=(5, 0)
        )
        ttk.Button(button_frame, text="OK", command=self.ok).pack(side="right")

    def ok(self):
        """Handle OK button click."""
        ext = self.ext_var.get().strip()
        category = self.category_var.get().strip()

        if not ext or not category:
            messagebox.showerror(
                "Validation Error", "Both extension and category are required"
            )
            return

        if not ext.startswith("."):
            ext = "." + ext

        self.result = (ext, category)
        self.dialog.destroy()

    def cancel(self):
        """Handle Cancel button click."""
        self.dialog.destroy()


def show_settings_dialog(parent, config: AidaConfig) -> Optional[AidaConfig]:
    """
    Show the settings dialog and return updated configuration.

    Args:
        parent: Parent widget
        config: Current configuration

    Returns:
        Updated configuration if OK was clicked, None if cancelled
    """
    dialog = SettingsDialog(parent, config)
    return dialog.result
