"""
AIDA Control Panel - Main GUI Application Window

This module implements the unified Control Panel interface that provides
access to all AIDA agents through a tabbed interface.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
from typing import Dict, Optional, Any
from datetime import datetime
import threading
import logging

from aida.agents.base import AgentManager, BaseAgent, AgentStatus
from aida.utils.config import config_manager


class ControlPanel:
    """
    Main Control Panel window for AIDA Desktop Assistant Suite.
    
    Provides a unified interface for managing and interacting with all AIDA agents
    through a tabbed interface with navigation, status monitoring, and configuration.
    """
    
    def __init__(self, agent_manager: AgentManager, config: Any):
        """
        Initialize the Control Panel.
        
        Args:
            agent_manager: Agent manager instance
            config: System configuration
        """
        self.agent_manager = agent_manager
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # GUI state
        self.root = None
        self.notebook = None
        self.status_bar = None
        self.menu_bar = None
        self.tabs: Dict[str, Any] = {}
        
        # Status variables (will be initialized after root window)
        self.status_text = None
        self.agent_count_text = None
        self.time_text = None
        
        # Initialize GUI
        self.create_main_window()
        self.initialize_variables()
        self.create_menu_bar()
        self.create_notebook()
        self.create_status_bar()
        self.create_tabs()
        
        # Start status update thread
        self.start_status_monitor()
    
    def initialize_variables(self):
        """Initialize Tkinter variables after root window is created."""
        self.status_text = tk.StringVar(value="AIDA Desktop Assistant Suite - Ready")
        self.agent_count_text = tk.StringVar(value="Agents: 0")
        self.time_text = tk.StringVar(value=datetime.now().strftime("%H:%M:%S"))
    
    def create_main_window(self):
        """Create and configure the main application window."""
        self.root = tk.Tk()
        self.root.title("AIDA Desktop Assistant Suite")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Set window icon (if available)
        try:
            # You can add an icon file later
            # self.root.iconbitmap("aida_icon.ico")
            pass
        except Exception:
            pass
        
        # Configure grid weights for responsive layout
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_menu_bar(self):
        """Create the application menu bar."""
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)
        
        # File menu
        file_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Settings...", command=self.show_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Agents menu
        agents_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Agents", menu=agents_menu)
        agents_menu.add_command(label="Initialize All", command=self.initialize_all_agents)
        agents_menu.add_command(label="Shutdown All", command=self.shutdown_all_agents)
        agents_menu.add_separator()
        agents_menu.add_command(label="Agent Status", command=self.show_agent_status)
        
        # View menu
        view_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Refresh", command=self.refresh_all_tabs)
        view_menu.add_separator()
        view_menu.add_command(label="Show Logs", command=self.show_logs)
        
        # Help menu
        help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About AIDA", command=self.show_about)
        help_menu.add_command(label="User Guide", command=self.show_user_guide)
    
    def create_notebook(self):
        """Create the main tabbed notebook interface."""
        # Create notebook frame
        notebook_frame = ttk.Frame(self.root)
        notebook_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        notebook_frame.grid_rowconfigure(0, weight=1)
        notebook_frame.grid_columnconfigure(0, weight=1)
        
        # Create notebook widget
        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.grid(row=0, column=0, sticky="nsew")
        
        # Bind tab change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
    
    def create_status_bar(self):
        """Create the application status bar."""
        status_frame = ttk.Frame(self.root)
        status_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=(0, 5))
        status_frame.grid_columnconfigure(0, weight=1)
        
        # Status text
        status_label = ttk.Label(status_frame, textvariable=self.status_text, relief="sunken")
        status_label.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        # Agent count
        agent_label = ttk.Label(status_frame, textvariable=self.agent_count_text, relief="sunken")
        agent_label.grid(row=0, column=1, padx=(0, 5))
        
        # Current time
        time_label = ttk.Label(status_frame, textvariable=self.time_text, relief="sunken")
        time_label.grid(row=0, column=2)
    
    def create_tabs(self):
        """Create all agent tabs."""
        try:
            from aida.gui.desktop_tab import DesktopAutomationTab
            from aida.gui.knowledge_tab import KnowledgeBaseTab
            from aida.gui.email_tab import EmailSortingTab
            
            # Get agents from manager
            agents = self.agent_manager.get_all_agents()
            
            # Create Desktop Automation tab
            desktop_agent = agents.get('desktop_automation')
            if desktop_agent:
                desktop_tab = DesktopAutomationTab(self.notebook, desktop_agent)
                self.tabs['desktop'] = desktop_tab
                self.logger.info("Desktop Automation tab created with agent connection")
            else:
                self.logger.warning("Desktop Automation agent not found, creating tab without agent")
                desktop_tab = DesktopAutomationTab(self.notebook, None)
                self.tabs['desktop'] = desktop_tab
            
            # Create Knowledge Base tab
            knowledge_agent = agents.get('knowledge_base')
            if knowledge_agent:
                knowledge_tab = KnowledgeBaseTab(self.notebook, knowledge_agent)
                self.tabs['knowledge'] = knowledge_tab
                self.logger.info("Knowledge Base tab created with agent connection")
            else:
                self.logger.warning("Knowledge Base agent not found, creating tab without agent")
                knowledge_tab = KnowledgeBaseTab(self.notebook, None)
                self.tabs['knowledge'] = knowledge_tab
            
            # Create Email Sorting tab
            email_agent = agents.get('email_sorting')
            if email_agent:
                email_tab = EmailSortingTab(self.notebook, email_agent)
                self.tabs['email'] = email_tab
                self.logger.info("Email Sorting tab created with agent connection")
            else:
                self.logger.warning("Email Sorting agent not found, creating tab without agent")
                email_tab = EmailSortingTab(self.notebook, None)
                self.tabs['email'] = email_tab
            
            # Set up agent status monitoring for connected tabs
            self._setup_tab_agent_monitoring()
            
            self.logger.info("All agent tabs created successfully")
            
        except ImportError as e:
            self.logger.warning(f"Could not import tab classes: {e}")
            # Create placeholder tabs for now
            self.create_placeholder_tabs()
        except Exception as e:
            self.logger.error(f"Error creating tabs: {e}")
            # Create placeholder tabs as fallback
            self.create_placeholder_tabs()
    
    def create_placeholder_tabs(self):
        """Create placeholder tabs when agent tabs are not yet implemented."""
        # Desktop Automation placeholder
        desktop_frame = ttk.Frame(self.notebook)
        self.notebook.add(desktop_frame, text="Desktop Automation")
        placeholder_label = ttk.Label(
            desktop_frame, 
            text="Desktop Automation Agent\n\nThis tab will provide file organization and system cleanup controls.\n\n(Implementation pending - Task 5.2)",
            justify="center"
        )
        placeholder_label.pack(expand=True)
        
        # Knowledge Base placeholder
        knowledge_frame = ttk.Frame(self.notebook)
        self.notebook.add(knowledge_frame, text="Knowledge Base")
        placeholder_label = ttk.Label(
            knowledge_frame,
            text="Knowledge Base Agent\n\nThis tab will provide question answering and knowledge management.\n\n(Implementation pending - Task 5.3)",
            justify="center"
        )
        placeholder_label.pack(expand=True)
        
        # Email Sorting placeholder
        email_frame = ttk.Frame(self.notebook)
        self.notebook.add(email_frame, text="Email Sorting")
        placeholder_label = ttk.Label(
            email_frame,
            text="Email Sorting Agent\n\nThis tab will provide email classification and batch processing.\n\n(Implementation pending - Task 5.4)",
            justify="center"
        )
        placeholder_label.pack(expand=True)
    
    def start_status_monitor(self):
        """Start the background status monitoring thread."""
        def update_status():
            while True:
                try:
                    # Update time
                    current_time = datetime.now().strftime("%H:%M:%S")
                    self.root.after(0, lambda: self.time_text.set(current_time))
                    
                    # Update agent count
                    agent_count = len(self.agent_manager.get_all_agents())
                    self.root.after(0, lambda: self.agent_count_text.set(f"Agents: {agent_count}"))
                    
                    # Sleep for 1 second
                    threading.Event().wait(1.0)
                    
                except Exception as e:
                    self.logger.error(f"Status monitor error: {e}")
                    break
        
        status_thread = threading.Thread(target=update_status, daemon=True)
        status_thread.start()
    
    def on_tab_changed(self, event):
        """Handle tab change events."""
        selected_tab = self.notebook.select()
        tab_text = self.notebook.tab(selected_tab, "text")
        self.update_status(f"Switched to {tab_text} tab")
    
    def update_status(self, message: str):
        """
        Update the status bar message.
        
        Args:
            message: Status message to display
        """
        self.status_text.set(f"AIDA Desktop Assistant Suite - {message}")
        self.logger.info(f"Status: {message}")
    
    def initialize_all_agents(self):
        """Initialize all registered agents."""
        try:
            self.update_status("Initializing all agents...")
            results = self.agent_manager.initialize_all_agents()
            
            success_count = sum(1 for result in results.values() if result.success)
            total_count = len(results)
            
            if success_count == total_count:
                self.update_status(f"All {total_count} agents initialized successfully")
                messagebox.showinfo("Success", f"All {total_count} agents initialized successfully")
            else:
                failed_count = total_count - success_count
                self.update_status(f"Agent initialization completed with {failed_count} failures")
                messagebox.showwarning("Partial Success", 
                                     f"{success_count}/{total_count} agents initialized successfully")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize agents: {e}")
            self.update_status("Agent initialization failed")
            messagebox.showerror("Error", f"Failed to initialize agents: {e}")
    
    def shutdown_all_agents(self):
        """Shutdown all registered agents."""
        if messagebox.askyesno("Confirm", "Are you sure you want to shutdown all agents?"):
            try:
                self.update_status("Shutting down all agents...")
                results = self.agent_manager.shutdown_all_agents()
                
                success_count = sum(1 for result in results.values() if result.success)
                total_count = len(results)
                
                self.update_status(f"Shutdown completed: {success_count}/{total_count} agents")
                
            except Exception as e:
                self.logger.error(f"Failed to shutdown agents: {e}")
                self.update_status("Agent shutdown failed")
                messagebox.showerror("Error", f"Failed to shutdown agents: {e}")
    
    def show_agent_status(self):
        """Show detailed agent status information."""
        status_window = tk.Toplevel(self.root)
        status_window.title("Agent Status")
        status_window.geometry("600x400")
        status_window.transient(self.root)
        
        # Create treeview for agent status
        tree_frame = ttk.Frame(status_window)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        columns = ("Agent ID", "Status", "Operation", "Progress")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Populate with agent data
        agents = self.agent_manager.get_all_agents()
        for agent_id, agent in agents.items():
            status_info = agent.get_status()
            tree.insert("", "end", values=(
                agent_id,
                status_info["status"],
                status_info.get("current_operation", "None"),
                f"{status_info.get('progress_percentage', 0):.1f}%"
            ))
        
        tree.pack(fill="both", expand=True)
        
        # Close button
        close_btn = ttk.Button(status_window, text="Close", command=status_window.destroy)
        close_btn.pack(pady=5)
    
    def refresh_all_tabs(self):
        """Refresh all tab interfaces."""
        self.update_status("Refreshing all tabs...")
        for tab_name, tab in self.tabs.items():
            if hasattr(tab, 'refresh'):
                tab.refresh()
        self.update_status("All tabs refreshed")
    
    def _setup_tab_agent_monitoring(self):
        """Set up monitoring and callbacks between tabs and agents."""
        # Set up agent status callbacks for each tab
        for tab_name, tab in self.tabs.items():
            if hasattr(tab, 'agent') and tab.agent:
                # Add status callback to update control panel status
                def create_status_callback(tab_name, tab):
                    def on_agent_status_change(agent_id, status_data):
                        if hasattr(tab, 'update_status'):
                            status = status_data.get('status', 'unknown')
                            progress = status_data.get('progress_percentage', 0)
                            operation = status_data.get('current_operation', '')
                            
                            # Update tab status
                            if operation:
                                tab.update_status(f"{status.title()}: {operation}", progress)
                            else:
                                tab.update_status(status.title(), progress)
                            
                            # Update control panel status
                            self.update_status(f"{tab_name.title()} Agent: {status}")
                    
                    return on_agent_status_change
                
                # Add the callback to agent manager
                callback = create_status_callback(tab_name, tab)
                self.agent_manager.add_status_callback(callback)
        
        # Set up error handling callbacks
        def on_agent_error(event):
            agent_id = event.agent_id
            error_data = event.data
            
            # Find the corresponding tab and show error
            for tab_name, tab in self.tabs.items():
                if hasattr(tab, 'agent') and tab.agent and tab.agent.agent_id == agent_id:
                    if hasattr(tab, 'show_error'):
                        tab.show_error("Agent Error", error_data.get('message', 'Unknown error'))
                    break
            
            # Update control panel status
            self.update_status(f"Agent Error: {agent_id}")
        
        self.agent_manager.add_event_handler(
            self.agent_manager.EVENT_AGENT_ERROR, 
            on_agent_error
        )
    
    def show_error(self, title: str, message: str):
        """
        Show an error dialog.
        
        Args:
            title: Error dialog title
            message: Error message
        """
        messagebox.showerror(title, message)
    
    def show_settings(self):
        """Show the settings dialog."""
        try:
            from aida.gui.settings_dialog import show_settings_dialog
            
            updated_config = show_settings_dialog(self.root, self.config)
            if updated_config:
                self.config = updated_config
                self.update_status("Settings updated successfully")
                messagebox.showinfo("Settings", "Settings have been updated and saved")
            
        except Exception as e:
            self.logger.error(f"Error showing settings dialog: {e}")
            self.show_error("Settings Error", f"Failed to open settings dialog: {e}")
    
    def show_logs(self):
        """Show application logs."""
        log_window = tk.Toplevel(self.root)
        log_window.title("AIDA Logs")
        log_window.geometry("800x600")
        log_window.transient(self.root)
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(log_window)
        text_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap="word")
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Load log file content
        try:
            with open("aida.log", "r") as log_file:
                log_content = log_file.read()
                text_widget.insert("1.0", log_content)
                text_widget.see("end")  # Scroll to bottom
        except FileNotFoundError:
            text_widget.insert("1.0", "No log file found.")
        except Exception as e:
            text_widget.insert("1.0", f"Error reading log file: {e}")
        
        text_widget.config(state="disabled")  # Make read-only
        
        # Close button
        close_btn = ttk.Button(log_window, text="Close", command=log_window.destroy)
        close_btn.pack(pady=5)
    
    def show_about(self):
        """Show about dialog."""
        about_text = """AIDA Desktop Assistant Suite
Version 1.0.0

An offline, cross-platform AI automation system for desktop management,
knowledge retrieval, and email organization.

Features:
• Desktop Automation Agent - File organization and system cleanup
• Knowledge Base Agent - Local question answering
• Email Sorting Agent - Machine learning email classification

© 2024 AIDA Project"""
        
        messagebox.showinfo("About AIDA", about_text)
    
    def show_user_guide(self):
        """Show user guide (placeholder)."""
        messagebox.showinfo("User Guide", "User guide will be available in the final release.")
    
    def on_closing(self):
        """Handle application closing."""
        if messagebox.askokcancel("Quit", "Do you want to quit AIDA?"):
            try:
                # Shutdown all agents
                self.agent_manager.shutdown_all_agents()
                self.logger.info("AIDA Control Panel shutting down")
            except Exception as e:
                self.logger.error(f"Error during shutdown: {e}")
            finally:
                self.root.destroy()
    
    def run(self):
        """Start the GUI main loop."""
        self.logger.info("Starting AIDA Control Panel")
        self.update_status("Control Panel started")
        self.root.mainloop()


def start_control_panel(agent_manager: AgentManager, config: Any) -> ControlPanel:
    """
    Start the AIDA Control Panel GUI.
    
    Args:
        agent_manager: Agent manager instance
        config: System configuration
        
    Returns:
        ControlPanel instance
    """
    control_panel = ControlPanel(agent_manager, config)
    return control_panel