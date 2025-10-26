"""
Knowledge Base Tab for AIDA Control Panel.

Provides question input, search functionality, answer display with formatting,
and knowledge management interface for adding/editing entries.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
from typing import Optional, Dict, Any, List

from .base_tab import BaseTab
from aida.agents.knowledge_base import KnowledgeBaseAgent
from aida.agents.base import AgentStatus


class KnowledgeBaseTab(BaseTab):
    """
    Knowledge Base tab providing question answering and knowledge management.
    """
    
    def __init__(self, parent: ttk.Notebook, agent: Optional[KnowledgeBaseAgent] = None):
        """
        Initialize the Knowledge Base tab.
        
        Args:
            parent: Parent notebook widget
            agent: Knowledge Base Agent instance
        """
        # Initialize variables
        self.search_suggestions = []
        self.current_search_results = []
        self._current_operation = None
        self._operation_cancelled = False
        
        super().__init__(parent, agent)
        
        # Initialize agent if not provided
        if self.agent is None:
            from aida.agents.knowledge_base import KnowledgeBaseAgent
            from aida.utils.config import KnowledgeAgentConfig
            
            # Create agent with default config
            config = KnowledgeAgentConfig()
            self.agent = KnowledgeBaseAgent("knowledge_base", config.__dict__)
            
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
        return "Knowledge Base"
    
    def create_interface(self):
        """Create the Knowledge Base tab interface."""
        # Create main container
        main_frame = ttk.Frame(self.frame)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Question input section
        question_frame = ttk.LabelFrame(main_frame, text="Ask a Question", padding="10")
        question_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(question_frame, text="Question:").pack(anchor="w")
        
        # Question input with auto-complete
        question_input_frame = ttk.Frame(question_frame)
        question_input_frame.pack(fill="x", pady=(5, 10))
        
        self.question_entry = tk.Text(
            question_input_frame, 
            height=3, 
            wrap="word",
            bg="white",
            fg="#212529",
            font=("Arial", 10),
            padx=5,
            pady=5
        )
        self.question_entry.pack(fill="x", pady=(0, 5))
        
        # Bind events for auto-complete
        self.question_entry.bind('<KeyRelease>', self.on_question_changed)
        self.question_entry.bind('<Return>', self.on_enter_pressed)
        
        # Suggestions listbox (initially hidden)
        self.suggestions_frame = ttk.Frame(question_input_frame)
        self.suggestions_listbox = tk.Listbox(
            self.suggestions_frame, 
            height=3,
            selectmode=tk.SINGLE
        )
        self.suggestions_listbox.bind('<Double-Button-1>', self.on_suggestion_selected)
        self.suggestions_listbox.bind('<Return>', self.on_suggestion_selected)
        
        # Search controls
        search_controls_frame = ttk.Frame(question_frame)
        search_controls_frame.pack(fill="x")
        
        search_btn = ttk.Button(
            search_controls_frame,
            text="Search",
            command=self.search_knowledge,
            style="Accent.TButton"
        )
        search_btn.pack(side="left", padx=(0, 5))
        
        # Category filter
        ttk.Label(search_controls_frame, text="Category:").pack(side="left", padx=(10, 5))
        self.category_var = tk.StringVar(value="All")
        self.category_combo = ttk.Combobox(
            search_controls_frame,
            textvariable=self.category_var,
            width=15,
            state="readonly"
        )
        self.category_combo.pack(side="left", padx=(0, 5))
        
        # Max results
        ttk.Label(search_controls_frame, text="Max Results:").pack(side="left", padx=(10, 5))
        self.max_results_var = tk.IntVar(value=5)
        max_results_spinbox = ttk.Spinbox(
            search_controls_frame,
            from_=1,
            to=20,
            textvariable=self.max_results_var,
            width=5
        )
        max_results_spinbox.pack(side="left")
        
        # Load categories
        self._load_categories()
        
        # Results section
        results_frame = ttk.LabelFrame(main_frame, text="Search Results", padding="10")
        results_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Create notebook for results
        results_notebook = ttk.Notebook(results_frame)
        results_notebook.pack(fill="both", expand=True)
        
        # Answer tab
        answer_frame = ttk.Frame(results_notebook)
        results_notebook.add(answer_frame, text="Best Answer")
        
        self.answer_text = tk.Text(
            answer_frame,
            wrap="word",
            state="disabled",
            bg="#f8f9fa",
            fg="#212529",
            font=("Arial", 10),
            padx=10,
            pady=10
        )
        
        answer_scrollbar = ttk.Scrollbar(answer_frame, orient="vertical", command=self.answer_text.yview)
        self.answer_text.configure(yscrollcommand=answer_scrollbar.set)
        
        self.answer_text.pack(side="left", fill="both", expand=True)
        answer_scrollbar.pack(side="right", fill="y")
        
        # All results tab
        all_results_frame = ttk.Frame(results_notebook)
        results_notebook.add(all_results_frame, text="All Results")
        
        # Results treeview
        columns = ("Question", "Category", "Confidence")
        self.results_tree = ttk.Treeview(all_results_frame, columns=columns, show="headings", height=8)
        
        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=150)
        
        results_tree_scrollbar = ttk.Scrollbar(all_results_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_tree_scrollbar.set)
        
        self.results_tree.pack(side="left", fill="both", expand=True)
        results_tree_scrollbar.pack(side="right", fill="y")
        
        # Bind double-click to show full answer
        self.results_tree.bind('<Double-Button-1>', self.on_result_selected)
        
        # Related entries tab
        related_frame = ttk.Frame(results_notebook)
        results_notebook.add(related_frame, text="Related")
        
        self.related_listbox = tk.Listbox(
            related_frame,
            bg="white",
            fg="#212529",
            font=("Arial", 10)
        )
        related_scrollbar = ttk.Scrollbar(related_frame, orient="vertical", command=self.related_listbox.yview)
        self.related_listbox.configure(yscrollcommand=related_scrollbar.set)
        
        self.related_listbox.pack(side="left", fill="both", expand=True)
        related_scrollbar.pack(side="right", fill="y")
        
        self.related_listbox.bind('<Double-Button-1>', self.on_related_selected)
        
        # Management section
        mgmt_frame = ttk.LabelFrame(main_frame, text="Knowledge Management", padding="10")
        mgmt_frame.pack(fill="x")
        
        # Management buttons
        buttons_frame = ttk.Frame(mgmt_frame)
        buttons_frame.pack(fill="x")
        
        ttk.Button(buttons_frame, text="Add Entry", command=self.add_knowledge_entry).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Show Stats", command=self.show_database_stats).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Clear Cache", command=self.clear_cache).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Cancel Operation", command=self.cancel_current_operation).pack(side="left")
        
        # Status section
        status_frame = self.create_status_frame(main_frame)
        status_frame.pack(fill="x", pady=(10, 0))
    
    def search_knowledge(self):
        """Search the knowledge base with the current question."""
        question = self.question_entry.get("1.0", "end-1c").strip()
        if not question:
            self.show_warning("Input Error", "Please enter a question to search.")
            return
        
        # Hide suggestions
        self._hide_suggestions()
        
        def execute_search():
            kwargs = {"question": question}
            
            # Add category filter if not "All"
            if self.category_var.get() != "All":
                kwargs["category"] = self.category_var.get()
            
            # Add max results
            kwargs["max_results"] = self.max_results_var.get()
            
            return self.agent.execute("query", **kwargs)
        
        self._execute_agent_operation("Knowledge Search", execute_search)
    
    def display_search_results(self, data: Dict[str, Any]):
        """Display search results in the interface."""
        result = data.get('result')
        all_results = data.get('all_results', [])
        
        # Store current results for reference
        self.current_search_results = all_results
        
        # Clear previous results
        self.answer_text.config(state="normal")
        self.answer_text.delete("1.0", "end")
        
        # Clear results tree
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Clear related entries
        self.related_listbox.delete(0, tk.END)
        
        if result:
            # Display best answer
            answer_text = f"Question: {result.question}\n\n"
            answer_text += f"Answer: {result.answer}\n\n"
            answer_text += f"Confidence: {result.confidence_score:.2%}\n"
            if result.source_category:
                answer_text += f"Category: {result.source_category}\n"
            
            self.answer_text.insert("1.0", answer_text)
            
            # Populate all results tree
            for search_result in all_results:
                self.results_tree.insert("", "end", values=(
                    search_result.question[:50] + "..." if len(search_result.question) > 50 else search_result.question,
                    search_result.category or "N/A",
                    f"{search_result.relevance_score:.2%}"
                ))
            
            # Populate related entries
            if hasattr(result, 'related_entries') and result.related_entries:
                for related in result.related_entries:
                    self.related_listbox.insert(tk.END, related)
        else:
            self.answer_text.insert("1.0", "No matching knowledge entries found.\n\nTry:\n• Using different keywords\n• Checking spelling\n• Using broader terms\n• Adding a new knowledge entry")
        
        self.answer_text.config(state="disabled")
    
    def add_knowledge_entry(self):
        """Add a new knowledge entry."""
        dialog = KnowledgeEntryDialog(self.frame, "Add Knowledge Entry")
        if dialog.result:
            entry_data = dialog.result
            
            def execute_add():
                return self.agent.execute(
                    "add_entry",
                    question=entry_data['question'],
                    answer=entry_data['answer'],
                    keywords=entry_data['keywords'],
                    category=entry_data['category']
                )
            
            self._execute_agent_operation("Add Knowledge Entry", execute_add)
    
    def show_database_stats(self):
        """Show database statistics."""
        def run_stats():
            try:
                if hasattr(self.agent, 'get_database_stats'):
                    stats = self.agent.get_database_stats()
                    
                    stats_text = "Database Statistics:\n\n"
                    for key, value in stats.items():
                        if isinstance(value, list):
                            stats_text += f"{key}: {', '.join(map(str, value))}\n"
                        else:
                            stats_text += f"{key}: {value}\n"
                    
                    self.show_info("Database Statistics", stats_text)
                else:
                    self.show_info("Statistics", "Database statistics not available")
                    
            except Exception as e:
                self.show_error("Statistics Error", str(e))
        
        threading.Thread(target=run_stats, daemon=True).start()
    
    def clear_cache(self):
        """Clear the knowledge base cache."""
        def execute_clear():
            return self.agent.execute("clear_cache")
        
        self._execute_agent_operation("Clear Cache", execute_clear)
    
    def refresh(self):
        """Refresh the tab interface."""
        # Clear all displays
        self.answer_text.config(state="normal")
        self.answer_text.delete("1.0", "end")
        self.answer_text.config(state="disabled")
        
        # Clear results tree
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Clear related entries
        self.related_listbox.delete(0, tk.END)
        
        # Hide suggestions
        self._hide_suggestions()
        
        # Reload categories
        self._load_categories()
        
        # Update status based on agent status
        if self.agent:
            try:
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
    
    def _load_categories(self):
        """Load available categories from the knowledge base."""
        if not self.agent:
            return
        
        def load_categories():
            try:
                result = self.agent.execute("get_categories")
                if result.success:
                    categories = ["All"] + result.data.get("categories", [])
                    self.category_combo['values'] = categories
                    if self.category_var.get() not in categories:
                        self.category_var.set("All")
            except Exception as e:
                # Silently fail - categories are optional
                pass
        
        threading.Thread(target=load_categories, daemon=True).start()
    
    def on_question_changed(self, event):
        """Handle question text changes for auto-complete."""
        # Get current question text
        question = self.question_entry.get("1.0", "end-1c").strip()
        
        if len(question) >= 3:  # Start suggesting after 3 characters
            self._get_search_suggestions(question)
        else:
            self._hide_suggestions()
    
    def on_enter_pressed(self, event):
        """Handle Enter key press in question field."""
        if event.state & 0x4:  # Ctrl+Enter
            self.search_knowledge()
            return "break"  # Prevent default behavior
        return None
    
    def on_suggestion_selected(self, event):
        """Handle suggestion selection."""
        selection = self.suggestions_listbox.curselection()
        if selection:
            suggestion = self.suggestions_listbox.get(selection[0])
            self.question_entry.delete("1.0", "end")
            self.question_entry.insert("1.0", suggestion)
            self._hide_suggestions()
            self.search_knowledge()
    
    def on_result_selected(self, event):
        """Handle result selection from tree."""
        selection = self.results_tree.selection()
        if selection:
            item = self.results_tree.item(selection[0])
            question = item['values'][0]
            
            # Find the full result data
            for result in self.current_search_results:
                if hasattr(result, 'question') and result.question == question:
                    self._display_answer(result.answer)
                    break
    
    def on_related_selected(self, event):
        """Handle related entry selection."""
        selection = self.related_listbox.curselection()
        if selection:
            related_question = self.related_listbox.get(selection[0])
            self.question_entry.delete("1.0", "end")
            self.question_entry.insert("1.0", related_question)
            self.search_knowledge()
    
    def _get_search_suggestions(self, partial_question):
        """Get search suggestions for partial question."""
        def get_suggestions():
            try:
                # Simple suggestion based on existing questions
                # This could be enhanced with more sophisticated matching
                result = self.agent.execute("query", question=partial_question, max_results=3)
                if result.success and result.data.get('all_results'):
                    suggestions = [r.question for r in result.data['all_results'][:3]]
                    self._show_suggestions(suggestions)
            except Exception:
                # Silently fail for suggestions
                pass
        
        threading.Thread(target=get_suggestions, daemon=True).start()
    
    def _show_suggestions(self, suggestions):
        """Show search suggestions."""
        if not suggestions:
            self._hide_suggestions()
            return
        
        self.suggestions_listbox.delete(0, tk.END)
        for suggestion in suggestions:
            self.suggestions_listbox.insert(tk.END, suggestion)
        
        if not self.suggestions_frame.winfo_viewable():
            self.suggestions_frame.pack(fill="x", pady=(0, 5))
            self.suggestions_listbox.pack(fill="x")
    
    def _hide_suggestions(self):
        """Hide search suggestions."""
        if self.suggestions_frame.winfo_viewable():
            self.suggestions_frame.pack_forget()
    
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
        if operation_name.lower().find('search') != -1 or operation_name.lower().find('query') != -1:
            self.display_search_results(data)
        elif operation_name.lower().find('add') != -1:
            self.show_info("Success", "Knowledge entry added successfully")
        elif operation_name.lower().find('clear') != -1:
            self.show_info("Success", "Cache cleared successfully")
    
    def _display_answer(self, answer_text: str):
        """Display an answer in the answer text widget."""
        self.answer_text.config(state="normal")
        self.answer_text.delete("1.0", "end")
        self.answer_text.insert("1.0", answer_text)
        self.answer_text.config(state="disabled")
    
    def cancel_current_operation(self):
        """Cancel the currently running operation."""
        if self._current_operation:
            self._operation_cancelled = True
            self.update_status(f"Cancelling {self._current_operation}...", 0)


class KnowledgeEntryDialog:
    """Dialog for adding knowledge entries."""
    
    def __init__(self, parent, title):
        """Initialize the knowledge entry dialog."""
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Create interface
        self.create_interface()
        
        # Wait for dialog to close
        self.dialog.wait_window()
    
    def create_interface(self):
        """Create the dialog interface."""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Question field
        ttk.Label(main_frame, text="Question:").pack(anchor="w")
        self.question_text = tk.Text(
            main_frame, 
            height=3, 
            wrap="word",
            bg="white",
            fg="#212529",
            font=("Arial", 10),
            padx=5,
            pady=5
        )
        self.question_text.pack(fill="x", pady=(5, 10))
        
        # Answer field
        ttk.Label(main_frame, text="Answer:").pack(anchor="w")
        self.answer_text = tk.Text(
            main_frame, 
            height=8, 
            wrap="word",
            bg="white",
            fg="#212529",
            font=("Arial", 10),
            padx=5,
            pady=5
        )
        self.answer_text.pack(fill="both", expand=True, pady=(5, 10))
        
        # Keywords field
        ttk.Label(main_frame, text="Keywords (optional):").pack(anchor="w")
        self.keywords_entry = ttk.Entry(main_frame)
        self.keywords_entry.pack(fill="x", pady=(5, 10))
        
        # Category field
        ttk.Label(main_frame, text="Category (optional):").pack(anchor="w")
        self.category_entry = ttk.Entry(main_frame)
        self.category_entry.pack(fill="x", pady=(5, 10))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")
        
        ttk.Button(button_frame, text="Cancel", command=self.cancel).pack(side="right", padx=(5, 0))
        ttk.Button(button_frame, text="OK", command=self.ok).pack(side="right")
        
        # Focus on question field
        self.question_text.focus()
    
    def ok(self):
        """Handle OK button click."""
        question = self.question_text.get("1.0", "end-1c").strip()
        answer = self.answer_text.get("1.0", "end-1c").strip()
        
        if not question or not answer:
            messagebox.showerror("Validation Error", "Question and answer are required")
            return
        
        self.result = {
            'question': question,
            'answer': answer,
            'keywords': self.keywords_entry.get().strip(),
            'category': self.category_entry.get().strip()
        }
        
        self.dialog.destroy()
    
    def cancel(self):
        """Handle Cancel button click."""
        self.dialog.destroy()