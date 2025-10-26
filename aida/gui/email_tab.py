"""
Email Sorting Tab for AIDA Control Panel.

Provides email file selection, batch processing controls, classification results display,
and result export functionality.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading
import json
from datetime import datetime
from typing import Optional, Dict, Any, List

from .base_tab import BaseTab
from aida.agents.email_sorting import EmailSortingAgent
from aida.agents.base import AgentStatus


class EmailSortingTab(BaseTab):
    """
    Email Sorting tab providing email classification and batch processing.
    """
    
    def __init__(self, parent: ttk.Notebook, agent: Optional[EmailSortingAgent] = None):
        """
        Initialize the Email Sorting tab.
        
        Args:
            parent: Parent notebook widget
            agent: Email Sorting Agent instance
        """
        # Initialize control variables
        self.source_path_var = None
        self.file_format_var = None
        self.confidence_threshold_var = None
        self.samples_per_category_var = None
        
        # Progress tracking
        self._current_operation = None
        self._operation_cancelled = False
        
        super().__init__(parent, agent)
        
        # Initialize agent if not provided
        if self.agent is None:
            from aida.agents.email_sorting import EmailSortingAgent
            from aida.utils.config import EmailAgentConfig
            
            # Create agent with default config
            config = EmailAgentConfig()
            self.agent = EmailSortingAgent("email_sorting", config.__dict__)
            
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
        
        # Current results
        self.current_results = []
        self.loaded_emails = []
        
        # Set up agent progress monitoring
        self._setup_agent_monitoring()
    
    def get_tab_title(self) -> str:
        """Get the title for this tab."""
        return "Email Sorting"
    
    def create_interface(self):
        """Create the Email Sorting tab interface."""
        # Initialize control variables
        self.source_path_var = tk.StringVar()
        self.file_format_var = tk.StringVar(value="auto")
        self.confidence_threshold_var = tk.DoubleVar(value=0.6)
        self.samples_per_category_var = tk.IntVar(value=50)
        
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
        self.create_file_selection_section(scrollable_frame)
        self.create_model_management_section(scrollable_frame)
        self.create_classification_section(scrollable_frame)
        self.create_results_section(scrollable_frame)
        self.create_status_section(scrollable_frame)
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind("<MouseWheel>", _on_mousewheel)
    
    def create_file_selection_section(self, parent):
        """Create the email file selection section."""
        # File Selection Frame
        file_frame = ttk.LabelFrame(parent, text="Email File Selection", padding="10")
        file_frame.pack(fill="x", padx=10, pady=5)
        
        # Source path selection
        path_frame = ttk.Frame(file_frame)
        path_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(path_frame, text="Email Source:").pack(anchor="w")
        
        path_entry_frame = ttk.Frame(path_frame)
        path_entry_frame.pack(fill="x", pady=(5, 0))
        
        path_entry = ttk.Entry(path_entry_frame, textvariable=self.source_path_var)
        path_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        browse_file_btn = ttk.Button(
            path_entry_frame,
            text="Browse File",
            command=self.browse_email_file
        )
        browse_file_btn.pack(side="right", padx=(0, 5))
        
        browse_dir_btn = ttk.Button(
            path_entry_frame,
            text="Browse Directory",
            command=self.browse_email_directory
        )
        browse_dir_btn.pack(side="right")
        
        # File format selection
        format_frame = ttk.Frame(file_frame)
        format_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(format_frame, text="File Format:").pack(anchor="w")
        
        format_combo = ttk.Combobox(
            format_frame,
            textvariable=self.file_format_var,
            values=["auto", "json", "eml"],
            state="readonly",
            width=15
        )
        format_combo.pack(anchor="w", pady=(5, 0))
        
        # Load emails button
        load_btn = ttk.Button(
            file_frame,
            text="Load Emails",
            command=self.load_emails,
            style="Accent.TButton"
        )
        load_btn.pack(anchor="w")
        
        # Loaded emails info
        self.loaded_info_var = tk.StringVar(value="No emails loaded")
        ttk.Label(file_frame, textvariable=self.loaded_info_var).pack(anchor="w", pady=(5, 0))
    
    def create_model_management_section(self, parent):
        """Create the model management section."""
        # Model Management Frame
        model_frame = ttk.LabelFrame(parent, text="Model Management", padding="10")
        model_frame.pack(fill="x", padx=10, pady=5)
        
        # Training data generation
        training_frame = ttk.Frame(model_frame)
        training_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(training_frame, text="Generate Training Data:").pack(anchor="w")
        
        samples_frame = ttk.Frame(training_frame)
        samples_frame.pack(fill="x", pady=(5, 0))
        
        ttk.Label(samples_frame, text="Samples per category:").pack(side="left")
        samples_spinbox = ttk.Spinbox(
            samples_frame,
            from_=10,
            to=200,
            textvariable=self.samples_per_category_var,
            width=10
        )
        samples_spinbox.pack(side="left", padx=(5, 10))
        
        generate_btn = ttk.Button(
            samples_frame,
            text="Generate Training Data",
            command=self.generate_training_data
        )
        generate_btn.pack(side="left")
        
        # Model training
        train_frame = ttk.Frame(model_frame)
        train_frame.pack(fill="x", pady=(0, 10))
        
        train_btn = ttk.Button(
            train_frame,
            text="Train Model",
            command=self.train_model,
            style="Accent.TButton"
        )
        train_btn.pack(side="left", padx=(0, 10))
        
        validate_btn = ttk.Button(
            train_frame,
            text="Validate Model",
            command=self.validate_model
        )
        validate_btn.pack(side="left", padx=(0, 10))
        
        metrics_btn = ttk.Button(
            train_frame,
            text="Show Metrics",
            command=self.show_model_metrics
        )
        metrics_btn.pack(side="left")
    
    def create_classification_section(self, parent):
        """Create the email classification section."""
        # Classification Frame
        classify_frame = ttk.LabelFrame(parent, text="Email Classification", padding="10")
        classify_frame.pack(fill="x", padx=10, pady=5)
        
        # Confidence threshold
        threshold_frame = ttk.Frame(classify_frame)
        threshold_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(threshold_frame, text="Confidence Threshold:").pack(side="left")
        threshold_scale = ttk.Scale(
            threshold_frame,
            from_=0.0,
            to=1.0,
            variable=self.confidence_threshold_var,
            orient="horizontal",
            length=200
        )
        threshold_scale.pack(side="left", padx=(5, 10))
        
        self.threshold_label_var = tk.StringVar()
        threshold_label = ttk.Label(threshold_frame, textvariable=self.threshold_label_var)
        threshold_label.pack(side="left")
        
        # Update threshold label
        def update_threshold_label(*args):
            self.threshold_label_var.set(f"{self.confidence_threshold_var.get():.2f}")
        
        self.confidence_threshold_var.trace("w", update_threshold_label)
        update_threshold_label()  # Initial update
        
        # Classification buttons
        classify_buttons_frame = ttk.Frame(classify_frame)
        classify_buttons_frame.pack(fill="x")
        
        classify_loaded_btn = ttk.Button(
            classify_buttons_frame,
            text="Classify Loaded Emails",
            command=self.classify_loaded_emails,
            style="Accent.TButton"
        )
        classify_loaded_btn.pack(side="left", padx=(0, 10))
        
        classify_file_btn = ttk.Button(
            classify_buttons_frame,
            text="Classify from File",
            command=self.classify_from_file
        )
        classify_file_btn.pack(side="left")
    
    def create_results_section(self, parent):
        """Create the classification results display section."""
        # Results Frame
        results_frame = ttk.LabelFrame(parent, text="Classification Results", padding="10")
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Results summary
        summary_frame = ttk.Frame(results_frame)
        summary_frame.pack(fill="x", pady=(0, 10))
        
        self.results_summary_var = tk.StringVar(value="No classification results")
        ttk.Label(summary_frame, textvariable=self.results_summary_var).pack(anchor="w")
        
        # Results notebook
        self.results_notebook = ttk.Notebook(results_frame)
        self.results_notebook.pack(fill="both", expand=True, pady=(0, 10))
        
        # Results table tab
        table_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(table_frame, text="Results Table")
        
        # Results tree
        tree_frame = ttk.Frame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        columns = ("Email ID", "Category", "Confidence", "Subject")
        self.results_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.results_tree.heading(col, text=col)
            if col == "Subject":
                self.results_tree.column(col, width=300)
            elif col == "Email ID":
                self.results_tree.column(col, width=100)
            elif col == "Category":
                self.results_tree.column(col, width=120)
            else:  # Confidence
                self.results_tree.column(col, width=100)
        
        results_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_scrollbar.set)
        
        self.results_tree.pack(side="left", fill="both", expand=True)
        results_scrollbar.pack(side="right", fill="y")
        
        # Category breakdown tab
        breakdown_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(breakdown_frame, text="Category Breakdown")
        
        # Category tree
        category_tree_frame = ttk.Frame(breakdown_frame)
        category_tree_frame.pack(fill="both", expand=True)
        
        category_columns = ("Category", "Count", "Percentage", "Avg Confidence")
        self.category_tree = ttk.Treeview(category_tree_frame, columns=category_columns, show="headings", height=8)
        
        for col in category_columns:
            self.category_tree.heading(col, text=col)
            self.category_tree.column(col, width=120)
        
        category_scrollbar = ttk.Scrollbar(category_tree_frame, orient="vertical", command=self.category_tree.yview)
        self.category_tree.configure(yscrollcommand=category_scrollbar.set)
        
        self.category_tree.pack(side="left", fill="both", expand=True)
        category_scrollbar.pack(side="right", fill="y")
        
        # Export buttons
        export_frame = ttk.Frame(results_frame)
        export_frame.pack(fill="x")
        
        export_json_btn = ttk.Button(
            export_frame,
            text="Export to JSON",
            command=self.export_results_json
        )
        export_json_btn.pack(side="left", padx=(0, 5))
        
        export_csv_btn = ttk.Button(
            export_frame,
            text="Export to CSV",
            command=self.export_results_csv
        )
        export_csv_btn.pack(side="left", padx=(0, 5))
        
        clear_results_btn = ttk.Button(
            export_frame,
            text="Clear Results",
            command=self.clear_results
        )
        clear_results_btn.pack(side="left", padx=(0, 5))
        
        cancel_btn = ttk.Button(
            export_frame,
            text="Cancel Operation",
            command=self.cancel_current_operation
        )
        cancel_btn.pack(side="left")
    
    def create_status_section(self, parent):
        """Create the status display section."""
        status_frame = self.create_status_frame(parent)
        status_frame.pack(fill="x", padx=10, pady=5)
    
    def browse_email_file(self):
        """Browse for email file."""
        try:
            file_path = filedialog.askopenfilename(
                title="Select Email File",
                filetypes=[
                    ("JSON Files", "*.json"),
                    ("EML Files", "*.eml"),
                    ("All Files", "*.*")
                ],
                initialdir=self.source_path_var.get() or str(Path.home())
            )
            if file_path:
                self.source_path_var.set(file_path)
        except Exception as e:
            self.show_error("File Dialog Error", f"Failed to open file dialog: {str(e)}")
    
    def browse_email_directory(self):
        """Browse for email directory."""
        try:
            directory = filedialog.askdirectory(
                title="Select Email Directory",
                initialdir=self.source_path_var.get() or str(Path.home())
            )
            if directory:
                self.source_path_var.set(directory)
        except Exception as e:
            self.show_error("File Dialog Error", f"Failed to open directory dialog: {str(e)}")
    
    def load_emails(self):
        """Load emails from the selected source."""
        source_path = self.source_path_var.get()
        if not source_path:
            self.show_error("Path Error", "Please select an email file or directory")
            return
        
        if not Path(source_path).exists():
            self.show_error("Path Error", f"Path does not exist: {source_path}")
            return
        
        def execute_load():
            return self.agent.execute(
                "load_emails",
                source_path=source_path,
                file_format=self.file_format_var.get()
            )
        
        self._execute_agent_operation("Load Emails", execute_load)
    
    def generate_training_data(self):
        """Generate synthetic training data."""
        def execute_generate():
            return self.agent.execute(
                "generate_training_data",
                samples_per_category=self.samples_per_category_var.get(),
                save_data=True
            )
        
        self._execute_agent_operation("Generate Training Data", execute_generate)
    
    def train_model(self):
        """Train the classification model."""
        def execute_train():
            return self.agent.execute("train_model", save_model=True)
        
        self._execute_agent_operation("Train Model", execute_train)
    
    def validate_model(self):
        """Validate the current model."""
        def execute_validate():
            return self.agent.execute("validate_model", cv_folds=5)
        
        self._execute_agent_operation("Validate Model", execute_validate)
    
    def show_model_metrics(self):
        """Show detailed model metrics."""
        def execute_metrics():
            return self.agent.execute("get_model_metrics")
        
        self._execute_agent_operation("Get Model Metrics", execute_metrics)
    
    def classify_loaded_emails(self):
        """Classify the currently loaded emails."""
        if not self.loaded_emails:
            self.show_error("No Emails", "Please load emails first")
            return
        
        def execute_classify():
            return self.agent.execute(
                "classify_emails",
                emails=self.loaded_emails
            )
        
        self._execute_agent_operation("Classify Loaded Emails", execute_classify)
    
    def classify_from_file(self):
        """Classify emails directly from file."""
        source_path = self.source_path_var.get()
        if not source_path:
            self.show_error("Path Error", "Please select an email file or directory")
            return
        
        def execute_classify():
            return self.agent.execute(
                "classify_emails",
                source_path=source_path,
                file_format=self.file_format_var.get()
            )
        
        self._execute_agent_operation("Classify from File", execute_classify)
    
    def display_classification_results(self, data: Dict[str, Any]):
        """Display classification results in the interface."""
        # Handle both ML results and metadata-based results
        results = data.get('results', data.get('classifications', []))
        total_emails = data.get('total_emails', 0)
        
        # Handle different result formats
        if 'high_confidence_count' in data:
            # ML-based results
            high_confidence_count = data.get('high_confidence_count', 0)
            low_confidence_count = data.get('low_confidence_count', 0)
            summary_text = f"Classified {total_emails} emails: {high_confidence_count} high confidence, {low_confidence_count} low confidence"
        else:
            # Metadata-based results
            category_counts = data.get('category_counts', {})
            method = data.get('method', 'ML')
            if category_counts:
                categories_text = ", ".join([f"{cat}: {count}" for cat, count in category_counts.items()])
                summary_text = f"Classified {total_emails} emails ({method}): {categories_text}"
            else:
                summary_text = f"Classified {total_emails} emails using {method}"
        
        self.results_summary_var.set(summary_text)
        
        # Clear previous results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        # Populate results table
        for i, result in enumerate(results):
            # Get subject from loaded emails if available
            subject = "N/A"
            if self.loaded_emails:
                for email in self.loaded_emails:
                    if hasattr(email, 'email_id') and email.email_id == result.get('email_id'):
                        subject = getattr(email, 'subject', 'N/A')[:50]
                        break
            
            # Color code by confidence
            confidence = result.get('confidence_score', 0)
            tags = []
            if confidence >= 0.8:
                tags = ['high_confidence']
            elif confidence >= 0.6:
                tags = ['medium_confidence']
            else:
                tags = ['low_confidence']
            
            item = self.results_tree.insert("", "end", values=(
                result.get('email_id', 'N/A'),
                result.get('predicted_category', 'N/A'),
                f"{confidence:.3f}",
                subject
            ), tags=tags)
        
        # Configure tags for color coding
        self.results_tree.tag_configure('high_confidence', background='#d4edda')
        self.results_tree.tag_configure('medium_confidence', background='#fff3cd')
        self.results_tree.tag_configure('low_confidence', background='#f8d7da')
        
        # Calculate category breakdown
        category_stats = {}
        for result in results:
            category = result.get('predicted_category', 'Unknown')
            confidence = result.get('confidence_score', 0)
            
            if category not in category_stats:
                category_stats[category] = {'count': 0, 'total_confidence': 0}
            
            category_stats[category]['count'] += 1
            category_stats[category]['total_confidence'] += confidence
        
        # Populate category breakdown
        for category, stats in category_stats.items():
            count = stats['count']
            percentage = (count / total_emails * 100) if total_emails > 0 else 0
            avg_confidence = stats['total_confidence'] / count if count > 0 else 0
            
            self.category_tree.insert("", "end", values=(
                category,
                count,
                f"{percentage:.1f}%",
                f"{avg_confidence:.3f}"
            ))
    
    def export_results_json(self):
        """Export classification results to JSON."""
        if not self.current_results:
            self.show_error("No Results", "No classification results to export")
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                title="Export Results to JSON",
                defaultextension=".json",
                filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
            )
        except Exception as e:
            self.show_error("File Dialog Error", f"Failed to open save dialog: {str(e)}")
            return
        
        if file_path:
            try:
                export_data = {
                    "timestamp": str(datetime.now()),
                    "total_results": len(self.current_results),
                    "results": self.current_results
                }
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, default=str)
                
                self.show_info("Export Success", f"Results exported to {file_path}")
                
            except Exception as e:
                self.show_error("Export Error", f"Failed to export results: {e}")
    
    def export_results_csv(self):
        """Export classification results to CSV."""
        if not self.current_results:
            self.show_error("No Results", "No classification results to export")
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                title="Export Results to CSV",
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
            )
        except Exception as e:
            self.show_error("File Dialog Error", f"Failed to open save dialog: {str(e)}")
            return
        
        if file_path:
            try:
                import csv
                
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    
                    # Write header
                    writer.writerow(["Email ID", "Predicted Category", "Confidence Score", "Processing Timestamp"])
                    
                    # Write results
                    for result in self.current_results:
                        writer.writerow([
                            result.get('email_id', ''),
                            result.get('predicted_category', ''),
                            result.get('confidence_score', 0),
                            result.get('processing_timestamp', '')
                        ])
                
                self.show_info("Export Success", f"Results exported to {file_path}")
                
            except Exception as e:
                self.show_error("Export Error", f"Failed to export results: {e}")
    
    def clear_results(self):
        """Clear all classification results."""
        self.current_results = []
        
        # Clear results display
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        self.results_summary_var.set("No classification results")
        self.update_status("Results cleared", 0)
    
    def refresh(self):
        """Refresh the tab interface."""
        self.loaded_emails = []
        self.current_results = []
        self.loaded_info_var.set("No emails loaded")
        self.results_summary_var.set("No classification results")
        self.clear_results()
        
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
        if operation_name.lower().find('load') != -1:
            self.loaded_emails = data.get('emails', [])
            count = len(self.loaded_emails)
            self.loaded_info_var.set(f"Loaded {count} emails from {Path(data.get('source_path', '')).name}")
            
            if count == 0:
                self.show_warning("No Emails", "No emails found in the selected source")
        
        elif operation_name.lower().find('classify') != -1:
            # Handle both ML results and metadata-based results
            results = data.get('results', data.get('classifications', []))
            self.current_results = results
            self.display_classification_results(data)
        
        elif operation_name.lower().find('generate') != -1:
            count = data.get('total_samples', 0)
            self.show_info("Success", f"Generated {count} training samples")
        
        elif operation_name.lower().find('train') != -1:
            metrics = data.get('metrics', {})
            accuracy = metrics.get('accuracy', 0)
            self.show_info("Success", f"Model trained with {accuracy:.2%} accuracy")
        
        elif operation_name.lower().find('validate') != -1:
            cv_results = data.get('cv_results', {})
            mean_accuracy = cv_results.get('mean_accuracy', 0)
            self.show_info("Validation Results", f"Cross-validation accuracy: {mean_accuracy:.2%}")
        
        elif operation_name.lower().find('metrics') != -1:
            self._display_model_metrics(data)
    
    def _display_model_metrics(self, data: Dict[str, Any]):
        """Display detailed model metrics."""
        metrics = data.get('metrics', {})
        feature_importance = data.get('feature_importance', {})
        
        metrics_text = "Model Performance Metrics:\n\n"
        for key, value in metrics.items():
            if isinstance(value, float):
                metrics_text += f"{key}: {value:.4f}\n"
            else:
                metrics_text += f"{key}: {value}\n"
        
        if feature_importance:
            metrics_text += "\nTop Features:\n"
            sorted_features = sorted(feature_importance.items(), 
                                   key=lambda x: x[1], reverse=True)
            for feature, importance in sorted_features[:10]:
                metrics_text += f"  {feature}: {importance:.4f}\n"
        
        self.show_info("Model Metrics", metrics_text)
    
    def cancel_current_operation(self):
        """Cancel the currently running operation."""
        if self._current_operation:
            self._operation_cancelled = True
            self.update_status(f"Cancelling {self._current_operation}...", 0)