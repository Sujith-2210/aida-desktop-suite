"""
Desktop Automation Tab for AIDA Control Panel.

Provides file organization controls, cleanup controls, and real-time operation status display.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading
from typing import Optional, Dict, Any

from .base_tab import BaseTab
from aida.agents.desktop_automation import DesktopAutomationAgent
from aida.agents.base import AgentStatus


class DesktopAutomationTab(BaseTab):
    """
    Desktop Automation tab providing file organization and system cleanup controls.
    """
    
    def __init__(self, parent: ttk.Notebook, agent: Optional[DesktopAutomationAgent] = None):
        """
        Initialize the Desktop Automation tab.
        
        Args:
            parent: Parent notebook widget
            agent: Desktop Automation Agent instance
        """
        # Initialize control variables
        self.source_path_var = None
        self.target_path_var = None
        self.create_subdirs_var = None
        self.auto_organize_var = None
        self.cleanup_age_var = None
        self.cleanup_size_var = None
        
        # Progress tracking
        self._current_operation = None
        self._operation_cancelled = False
        
        super().__init__(parent, agent)
        
        # Initialize agent if not provided
        if self.agent is None:
            from aida.agents.desktop_automation import DesktopAutomationAgent
            from aida.utils.config import DesktopAgentConfig
            
            # Create agent with default config
            config = DesktopAgentConfig()
            self.agent = DesktopAutomationAgent(config)
            
            try:
                init_result = self.agent.initialize()
                if not init_result.success:
                    self.show_error("Agent Initialization Error", init_result.message)
            except Exception as e:
                self.show_error("Agent Initialization Error", str(e))
        else:
            # Ensure the provided agent is initialized
            if hasattr(self.agent, '_is_initialized') and not self.agent._is_initialized():
                try:
                    init_result = self.agent.initialize()
                    if not init_result.success:
                        self.show_error("Agent Initialization Error", init_result.message)
                except Exception as e:
                    self.show_error("Agent Initialization Error", str(e))
        
        # Set up agent progress monitoring
        self._setup_agent_monitoring()
    
    def get_tab_title(self) -> str:
        """Get the title for this tab."""
        return "Desktop Automation"
    
    def create_interface(self):
        """Create the Desktop Automation tab interface."""
        # Initialize control variables
        self.source_path_var = tk.StringVar()
        self.target_path_var = tk.StringVar()
        self.create_subdirs_var = tk.BooleanVar(value=True)
        self.auto_organize_var = tk.BooleanVar(value=False)
        self.cleanup_age_var = tk.IntVar(value=7)
        self.cleanup_size_var = tk.IntVar(value=0)
        
        # Set default paths if agent is available
        if self.agent:
            config = self.agent.get_configuration()
            self.source_path_var.set(config.get('default_organization_path', ''))
            self.auto_organize_var.set(config.get('auto_organize_downloads', False))
        
        # Create main container with scrollable frame
        main_canvas = tk.Canvas(self.frame)
        scrollbar = ttk.Scrollbar(self.frame, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Create interface sections
        self.create_file_organization_section(scrollable_frame)
        self.create_system_cleanup_section(scrollable_frame)
        self.create_status_section(scrollable_frame)
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind("<MouseWheel>", _on_mousewheel)
    
    def create_file_organization_section(self, parent):
        """Create the file organization controls section."""
        # File Organization Frame
        org_frame = ttk.LabelFrame(parent, text="File Organization", padding="10")
        org_frame.pack(fill="x", padx=10, pady=5)
        
        # Source directory selection
        source_frame = ttk.Frame(org_frame)
        source_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(source_frame, text="Source Directory:").pack(anchor="w")
        
        source_entry_frame = ttk.Frame(source_frame)
        source_entry_frame.pack(fill="x", pady=(5, 0))
        
        source_entry = ttk.Entry(source_entry_frame, textvariable=self.source_path_var)
        source_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        source_browse_btn = ttk.Button(
            source_entry_frame, 
            text="Browse...", 
            command=self.browse_source_directory
        )
        source_browse_btn.pack(side="right")
        
        # Target directory selection
        target_frame = ttk.Frame(org_frame)
        target_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(target_frame, text="Target Directory (optional):").pack(anchor="w")
        
        target_entry_frame = ttk.Frame(target_frame)
        target_entry_frame.pack(fill="x", pady=(5, 0))
        
        target_entry = ttk.Entry(target_entry_frame, textvariable=self.target_path_var)
        target_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        target_browse_btn = ttk.Button(
            target_entry_frame, 
            text="Browse...", 
            command=self.browse_target_directory
        )
        target_browse_btn.pack(side="right")
        
        # Organization options
        options_frame = ttk.Frame(org_frame)
        options_frame.pack(fill="x", pady=(0, 10))
        
        create_subdirs_cb = ttk.Checkbutton(
            options_frame,
            text="Create category subdirectories",
            variable=self.create_subdirs_var
        )
        create_subdirs_cb.pack(anchor="w")
        
        auto_organize_cb = ttk.Checkbutton(
            options_frame,
            text="Auto-organize downloads folder",
            variable=self.auto_organize_var
        )
        auto_organize_cb.pack(anchor="w")
        
        # Organization buttons
        org_buttons_frame = ttk.Frame(org_frame)
        org_buttons_frame.pack(fill="x")
        
        preview_btn = ttk.Button(
            org_buttons_frame,
            text="Preview Organization",
            command=self.preview_organization
        )
        preview_btn.pack(side="left", padx=(0, 5))
        
        organize_btn = ttk.Button(
            org_buttons_frame,
            text="Organize Files",
            command=self.organize_files,
            style="Accent.TButton"
        )
        organize_btn.pack(side="left", padx=(0, 5))
        
        stats_btn = ttk.Button(
            org_buttons_frame,
            text="Get Statistics",
            command=self.get_category_stats
        )
        stats_btn.pack(side="left")
    
    def create_system_cleanup_section(self, parent):
        """Create the system cleanup controls section."""
        # System Cleanup Frame
        cleanup_frame = ttk.LabelFrame(parent, text="System Cleanup", padding="10")
        cleanup_frame.pack(fill="x", padx=10, pady=5)
        
        # Cleanup criteria
        criteria_frame = ttk.Frame(cleanup_frame)
        criteria_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(criteria_frame, text="Cleanup Criteria:").pack(anchor="w")
        
        criteria_controls = ttk.Frame(criteria_frame)
        criteria_controls.pack(fill="x", pady=(5, 0))
        
        # Age criteria
        age_frame = ttk.Frame(criteria_controls)
        age_frame.pack(side="left", padx=(0, 20))
        
        ttk.Label(age_frame, text="Max age (days):").pack(anchor="w")
        age_spinbox = ttk.Spinbox(
            age_frame,
            from_=1,
            to=365,
            textvariable=self.cleanup_age_var,
            width=10
        )
        age_spinbox.pack(anchor="w")
        
        # Size criteria
        size_frame = ttk.Frame(criteria_controls)
        size_frame.pack(side="left")
        
        ttk.Label(size_frame, text="Min size (bytes):").pack(anchor="w")
        size_spinbox = ttk.Spinbox(
            size_frame,
            from_=0,
            to=1000000000,
            textvariable=self.cleanup_size_var,
            width=15
        )
        size_spinbox.pack(anchor="w")
        
        # Cleanup buttons
        cleanup_buttons_frame = ttk.Frame(cleanup_frame)
        cleanup_buttons_frame.pack(fill="x")
        
        preview_cleanup_btn = ttk.Button(
            cleanup_buttons_frame,
            text="Preview Cleanup",
            command=self.preview_cleanup
        )
        preview_cleanup_btn.pack(side="left", padx=(0, 5))
        
        cleanup_btn = ttk.Button(
            cleanup_buttons_frame,
            text="Clean Temp Files",
            command=self.cleanup_temp_files,
            style="Accent.TButton"
        )
        cleanup_btn.pack(side="left", padx=(0, 5))
        
        set_criteria_btn = ttk.Button(
            cleanup_buttons_frame,
            text="Set Criteria",
            command=self.set_cleanup_criteria
        )
        set_criteria_btn.pack(side="left")
    
    def create_status_section(self, parent):
        """Create the status display section."""
        # Status Frame
        status_frame = self.create_status_frame(parent)
        status_frame.pack(fill="x", padx=10, pady=5)
        
        # Results display
        results_frame = ttk.LabelFrame(parent, text="Operation Results", padding="10")
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Create text widget with scrollbar for results
        text_frame = ttk.Frame(results_frame)
        text_frame.pack(fill="both", expand=True)
        
        self.results_text = tk.Text(
            text_frame,
            height=10,
            wrap="word",
            state="disabled"
        )
        
        results_scrollbar = ttk.Scrollbar(
            text_frame,
            orient="vertical",
            command=self.results_text.yview
        )
        
        self.results_text.configure(yscrollcommand=results_scrollbar.set)
        
        self.results_text.pack(side="left", fill="both", expand=True)
        results_scrollbar.pack(side="right", fill="y")
        
        # Control buttons frame
        control_buttons_frame = ttk.Frame(results_frame)
        control_buttons_frame.pack(pady=(5, 0))
        
        clear_btn = ttk.Button(
            control_buttons_frame,
            text="Clear Results",
            command=self.clear_results
        )
        clear_btn.pack(side="left", padx=(0, 5))
        
        cancel_btn = ttk.Button(
            control_buttons_frame,
            text="Cancel Operation",
            command=self.cancel_current_operation
        )
        cancel_btn.pack(side="left")
    
    def browse_source_directory(self):
        """Open directory browser for source directory."""
        directory = filedialog.askdirectory(
            title="Select Source Directory",
            initialdir=self.source_path_var.get() or str(Path.home())
        )
        if directory:
            self.source_path_var.set(directory)
    
    def browse_target_directory(self):
        """Open directory browser for target directory."""
        directory = filedialog.askdirectory(
            title="Select Target Directory",
            initialdir=self.target_path_var.get() or self.source_path_var.get() or str(Path.home())
        )
        if directory:
            self.target_path_var.set(directory)
    
    def preview_organization(self):
        """Preview file organization without moving files."""
        if not self.validate_source_path():
            return
        
        def execute_preview():
            return self.agent.execute(
                "preview_organization",
                source_path=self.source_path_var.get()
            )
        
        self._execute_agent_operation("Organization Preview", execute_preview)
    
    def organize_files(self):
        """Organize files in the selected directory."""
        if not self.validate_source_path():
            return
        
        if not self.ask_yes_no("Confirm Organization", 
                              "This will move files to organized folders. Continue?"):
            return
        
        def execute_organization():
            kwargs = {
                "source_path": self.source_path_var.get(),
                "create_subdirs": self.create_subdirs_var.get()
            }
            
            if self.target_path_var.get():
                kwargs["target_path"] = self.target_path_var.get()
            
            return self.agent.execute("organize_files", **kwargs)
        
        self._execute_agent_operation("File Organization", execute_organization)
    
    def get_category_stats(self):
        """Get file category statistics for the selected directory."""
        if not self.validate_source_path():
            return
        
        def execute_stats():
            return self.agent.execute(
                "get_category_stats",
                directory_path=self.source_path_var.get()
            )
        
        self._execute_agent_operation("Category Analysis", execute_stats)
    
    def preview_cleanup(self):
        """Preview system cleanup without deleting files."""
        def execute_preview():
            return self.agent.execute("preview_cleanup")
        
        self._execute_agent_operation("Cleanup Preview", execute_preview)
    
    def cleanup_temp_files(self):
        """Clean temporary files and directories."""
        if not self.ask_yes_no("Confirm Cleanup", 
                              "This will permanently delete temporary files. Continue?"):
            return
        
        def execute_cleanup():
            return self.agent.execute("cleanup_temp_files")
        
        self._execute_agent_operation("Temporary File Cleanup", execute_cleanup)
    
    def set_cleanup_criteria(self):
        """Set cleanup criteria for temporary file removal."""
        def execute_criteria():
            return self.agent.execute(
                "set_cleanup_criteria",
                max_age_days=self.cleanup_age_var.get(),
                min_size_bytes=self.cleanup_size_var.get()
            )
        
        self._execute_agent_operation("Set Cleanup Criteria", execute_criteria)
    
    def validate_source_path(self) -> bool:
        """Validate that source path is selected and exists."""
        source_path = self.source_path_var.get()
        if not source_path:
            self.show_error("Path Error", "Please select a source directory")
            return False
        
        if not Path(source_path).exists():
            self.show_error("Path Error", f"Directory does not exist: {source_path}")
            return False
        
        return True
    
    def display_preview_results(self, data: Dict[str, Any]):
        """Display organization preview results."""
        preview = data.get('preview', {})
        stats = data.get('statistics', {})
        
        result_text = "=== Organization Preview ===\n\n"
        
        if stats:
            result_text += "File Category Statistics:\n"
            for category, count in stats.items():
                result_text += f"  {category}: {count} files\n"
            result_text += f"\nTotal files: {sum(stats.values())}\n\n"
        
        if preview:
            result_text += "Files to be organized:\n"
            for category, files in preview.items():
                result_text += f"\n{category} ({len(files)} files):\n"
                for file_path in files[:10]:  # Show first 10 files
                    result_text += f"  • {Path(file_path).name}\n"
                if len(files) > 10:
                    result_text += f"  ... and {len(files) - 10} more files\n"
        
        self.append_result(result_text)
    
    def display_organization_results(self, data: Dict[str, Any]):
        """Display file organization results."""
        files_moved = data.get('files_moved', {})
        categories_created = data.get('categories_created', [])
        errors = data.get('errors', [])
        
        result_text = "=== File Organization Results ===\n\n"
        
        if files_moved:
            result_text += "Files organized by category:\n"
            total_moved = 0
            for category, count in files_moved.items():
                result_text += f"  {category}: {count} files\n"
                total_moved += count
            result_text += f"\nTotal files moved: {total_moved}\n"
        
        if categories_created:
            result_text += f"\nCategories created: {', '.join(categories_created)}\n"
        
        if errors:
            result_text += f"\nErrors encountered: {len(errors)}\n"
            for error in errors[:5]:  # Show first 5 errors
                result_text += f"  • {error}\n"
            if len(errors) > 5:
                result_text += f"  ... and {len(errors) - 5} more errors\n"
        
        self.append_result(result_text)
    
    def display_stats_results(self, data: Dict[str, Any]):
        """Display category statistics results."""
        stats = data.get('statistics', {})
        total_files = data.get('total_files', 0)
        
        result_text = "=== File Category Statistics ===\n\n"
        result_text += f"Directory: {data.get('directory_path', 'Unknown')}\n"
        result_text += f"Total files analyzed: {total_files}\n\n"
        
        if stats:
            result_text += "Files by category:\n"
            for category, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total_files * 100) if total_files > 0 else 0
                result_text += f"  {category}: {count} files ({percentage:.1f}%)\n"
        
        self.append_result(result_text)
    
    def display_cleanup_preview(self, data: Dict[str, Any]):
        """Display cleanup preview results."""
        result_text = "=== Cleanup Preview ===\n\n"
        
        # Add preview data display logic based on system_cleanup service
        result_text += f"Preview data: {data}\n"
        
        self.append_result(result_text)
    
    def display_cleanup_results(self, data: Dict[str, Any]):
        """Display cleanup operation results."""
        files_removed = data.get('files_removed', 0)
        space_freed = data.get('space_freed_mb', 0)
        directories_cleaned = data.get('directories_cleaned', [])
        failed_operations = data.get('failed_operations', [])
        
        result_text = "=== Cleanup Results ===\n\n"
        result_text += f"Files removed: {files_removed}\n"
        result_text += f"Space freed: {space_freed:.2f} MB\n"
        
        if directories_cleaned:
            result_text += f"\nDirectories cleaned: {len(directories_cleaned)}\n"
            for directory in directories_cleaned[:5]:  # Show first 5
                result_text += f"  • {directory}\n"
            if len(directories_cleaned) > 5:
                result_text += f"  ... and {len(directories_cleaned) - 5} more directories\n"
        
        if failed_operations:
            result_text += f"\nFailed operations: {len(failed_operations)}\n"
            for path, error in failed_operations[:3]:  # Show first 3 errors
                result_text += f"  • {path}: {error}\n"
            if len(failed_operations) > 3:
                result_text += f"  ... and {len(failed_operations) - 3} more errors\n"
        
        self.append_result(result_text)
    
    def append_result(self, text: str):
        """Append text to the results display."""
        self.results_text.config(state="normal")
        self.results_text.insert("end", f"{text}\n{'='*50}\n\n")
        self.results_text.see("end")
        self.results_text.config(state="disabled")
    
    def clear_results(self):
        """Clear the results display."""
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", "end")
        self.results_text.config(state="disabled")
        self.update_status("Results cleared", 0)
    
    def refresh(self):
        """Refresh the tab interface."""
        if self.agent:
            try:
                config = self.agent.get_configuration()
                self.source_path_var.set(config.get('default_organization_path', ''))
                self.auto_organize_var.set(config.get('auto_organize_downloads', False))
                
                # Update status based on agent status
                agent_status = self.agent.get_status()
                status_text = f"Agent Status: {agent_status['status']}"
                if agent_status.get('current_operation'):
                    status_text += f" - {agent_status['current_operation']}"
                
                self.update_status(status_text, agent_status.get('progress_percentage', 0))
                
            except Exception as e:
                self.update_status("Error refreshing tab", 0)
                self.show_error("Refresh Error", str(e))
        else:
            self.update_status("No agent connected", 0)
    
    def _setup_agent_monitoring(self):
        """Set up monitoring for agent status changes."""
        if not self.agent:
            return
        
        # Store original agent methods to add progress callbacks
        self._original_update_progress = self.agent.update_progress
        
        # Override agent's update_progress method to update GUI
        def update_progress_with_gui(progress: float, operation: str = None):
            # Call original method
            self._original_update_progress(progress, operation)
            
            # Update GUI on main thread
            if operation:
                self.update_status(f"In Progress: {operation}", progress)
            else:
                self.update_status("In Progress", progress)
        
        # Replace agent's update_progress method
        self.agent.update_progress = update_progress_with_gui
    
    def _execute_agent_operation(self, operation_name: str, operation_func, *args, **kwargs):
        """
        Execute an agent operation with proper error handling and progress tracking.
        
        Args:
            operation_name: Name of the operation for display
            operation_func: Function to execute
            *args, **kwargs: Arguments for the operation function
        """
        def run_operation():
            try:
                self._current_operation = operation_name
                self._operation_cancelled = False
                
                self.update_status(f"Starting {operation_name}...", 0)
                
                # Execute the operation
                result = operation_func(*args, **kwargs)
                
                if self._operation_cancelled:
                    self.update_status(f"{operation_name} cancelled", 0)
                    return
                
                if result and hasattr(result, 'success'):
                    if result.success:
                        self.update_status(f"{operation_name} completed successfully", 100)
                        
                        # Display results if available
                        if hasattr(result, 'data') and result.data:
                            self._display_operation_result(operation_name, result.data)
                    else:
                        self.update_status(f"{operation_name} failed", 0)
                        self.show_error(f"{operation_name} Error", result.message)
                else:
                    self.update_status(f"{operation_name} completed", 100)
                    
            except Exception as e:
                if not self._operation_cancelled:
                    self.update_status(f"{operation_name} error", 0)
                    self.show_error(f"{operation_name} Error", str(e))
            finally:
                self._current_operation = None
        
        # Run in separate thread
        threading.Thread(target=run_operation, daemon=True).start()
    
    def _display_operation_result(self, operation_name: str, data: Dict[str, Any]):
        """Display operation results based on operation type."""
        if operation_name.lower().find('preview') != -1:
            if 'preview' in data or 'statistics' in data:
                self.display_preview_results(data)
        elif operation_name.lower().find('organization') != -1 or operation_name.lower().find('organize') != -1:
            self.display_organization_results(data)
        elif operation_name.lower().find('stats') != -1 or operation_name.lower().find('statistics') != -1:
            self.display_stats_results(data)
        elif operation_name.lower().find('cleanup') != -1:
            if 'files_removed' in data:
                self.display_cleanup_results(data)
            else:
                self.display_cleanup_preview(data)
        else:
            # Generic result display
            result_text = f"=== {operation_name} Results ===\n\n"
            for key, value in data.items():
                result_text += f"{key}: {value}\n"
            self.append_result(result_text)
    
    def cancel_current_operation(self):
        """Cancel the currently running operation."""
        if self._current_operation:
            self._operation_cancelled = True
            self.update_status(f"Cancelling {self._current_operation}...", 0)