"""
AIDA GUI Module

This module contains the graphical user interface components for the AIDA Desktop Assistant Suite.
"""

from .control_panel import ControlPanel, start_control_panel
from .base_tab import BaseTab
from .desktop_tab import DesktopAutomationTab
from .knowledge_tab import KnowledgeBaseTab
from .email_tab import EmailSortingTab
from .settings_dialog import show_settings_dialog

__all__ = [
    'ControlPanel', 
    'start_control_panel',
    'BaseTab',
    'DesktopAutomationTab',
    'KnowledgeBaseTab', 
    'EmailSortingTab',
    'show_settings_dialog'
]