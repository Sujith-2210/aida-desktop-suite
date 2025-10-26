"""
Base tab interface for AIDA Control Panel.
"""

import tkinter as tk
from tkinter import ttk
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from aida.agents.base import BaseAgent, AgentStatus


class BaseTab(ABC):
    """
    Abstract base class for Control Panel tabs.
    
    Provides common functionality and interface for all agent-specific tabs.
    """
    
    def __init__(self, parent: ttk.Notebook, agent: Optional[BaseAgent] = None):
        """
        Initialize the base tab.
        
        Args:
            parent: Parent notebook widget
            agent: Associated agent instance (optional)
        """
        self.parent = parent
        self.agent = agent
        self.frame = ttk.Frame(parent)
        self.status_var = tk.StringVar(value="Ready")
        self.progress_var = tk.DoubleVar(value=0.0)
        
        # Create the tab interface
        self.create_interface()
        
        # Add to parent notebook
        self.add_to_notebook()
    
    @abstractmethod
    def create_interface(self):
        """Create the tab's user interface elements."""
        pass
    
    @abstractmethod
    def get_tab_title(self) -> str:
        """Get the title for this tab."""
        pass
    
    def add_to_notebook(self):
        """Add this tab to the parent notebook."""
        self.parent.add(self.frame, text=self.get_tab_title())
    
    def update_status(self, status: str, progress: float = None):
        """
        Update the tab's status display.
        
        Args:
            status: Status message to display
            progress: Optional progress percentage (0-100)
        """
        self.status_var.set(status)
        if progress is not None:
            self.progress_var.set(progress)
    
    def create_status_frame(self, parent: tk.Widget) -> ttk.Frame:
        """
        Create a standard status frame with progress bar.
        
        Args:
            parent: Parent widget
            
        Returns:
            Status frame widget
        """
        status_frame = ttk.LabelFrame(parent, text="Status", padding="5")
        
        # Status label
        status_label = ttk.Label(status_frame, textvariable=self.status_var)
        status_label.pack(anchor="w", pady=(0, 5))
        
        # Progress bar
        progress_bar = ttk.Progressbar(
            status_frame, 
            variable=self.progress_var,
            maximum=100,
            mode='determinate'
        )
        progress_bar.pack(fill="x", pady=(0, 5))
        
        return status_frame
    
    def create_button_frame(self, parent: tk.Widget) -> ttk.Frame:
        """
        Create a frame for action buttons.
        
        Args:
            parent: Parent widget
            
        Returns:
            Button frame widget
        """
        button_frame = ttk.Frame(parent)
        return button_frame
    
    def show_error(self, title: str, message: str):
        """
        Show an error dialog.
        
        Args:
            title: Error dialog title
            message: Error message
        """
        from tkinter import messagebox
        messagebox.showerror(title, message)
    
    def show_info(self, title: str, message: str):
        """
        Show an information dialog.
        
        Args:
            title: Info dialog title
            message: Info message
        """
        from tkinter import messagebox
        messagebox.showinfo(title, message)
    
    def show_warning(self, title: str, message: str):
        """
        Show a warning dialog.
        
        Args:
            title: Warning dialog title
            message: Warning message
        """
        from tkinter import messagebox
        messagebox.showwarning(title, message)
    
    def ask_yes_no(self, title: str, message: str) -> bool:
        """
        Show a yes/no confirmation dialog.
        
        Args:
            title: Dialog title
            message: Confirmation message
            
        Returns:
            True if user clicked Yes, False otherwise
        """
        from tkinter import messagebox
        return messagebox.askyesno(title, message)