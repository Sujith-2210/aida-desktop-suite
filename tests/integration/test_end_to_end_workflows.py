"""
Integration tests for end-to-end AIDA workflows.

These tests verify that all components work together correctly
and that the complete user workflows function as expected.
"""

import unittest
import tempfile
import shutil
import json
import time
from pathlib import Path
from datetime import datetime
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from aida.agents.base import AgentManager
from aida.agents.desktop_automation import DesktopAutomationAgent
from aida.agents.knowledge_base import KnowledgeBaseAgent
from aida.agents.email_sorting import EmailSortingAgent
from aida.utils.config import ConfigManager, DesktopAgentConfig, KnowledgeAgentConfig
from aida.models.common import EmailData, FileCategory


class TestEndToEndWorkflows(unittest.TestCase):
    """Test complete end-to-end workflows."""
    
    def setUp(self):
        """Set up test environment."""
        # Create temporary directory for all test data
        self.test_dir = Path(tempfile.mkdtemp())
        
        # Set up directory structure
        self.source_dir = self.test_dir / "source"
        self.target_dir = self.test_dir / "target"
        self.temp_dir = self.test_dir / "temp"
        self.db_path = self.test_dir / "knowledge.db"
        self.model_path = self.test_dir / "email_model.joblib"
        
        # Create directories
        for directory in [self.source_dir, self.target_dir, self.temp_dir]:
            directory.mkdir(parents=True)
        
        # Initialize agent manager
        self.agent_manager = AgentManager()
        
        # Create agent configurations
        self.desktop_config = DesktopAgentConfig(
            default_organization_path=str(self.source_dir),
            temp_directories=[str(self.temp_dir)],
            auto_organize_downloads=True
        )
        
        self.knowledge_config = KnowledgeAgentConfig(
            database_path=str(self.db_path),
            max_query_results=10,
            fuzzy_match_threshold=0.7,
            enable_caching=True
        )
        
        self.email_config = {
            'model_path': str(self.model_path),
            'confidence_threshold': 0.6,
            'auto_save_results': True
        }
        
        # Initialize agents
        self.desktop_agent = DesktopAutomationAgent(self.desktop_config)
        self.knowledge_agent = KnowledgeBaseAgent("kb_agent", self.knowledge_config)
        self.email_agent = EmailSortingAgent("email_agent", self.email_config)
        
        # Register agents
        self.agent_manager.register_agent(self.desktop_agent)
        self.agent_manager.register_agent(self.knowledge_agent)
        self.agent_manager.register_agent(self.email_agent)
    
    def tearDown(self):
        """Clean up test environment."""
        # Shutdown agents
        for agent in [self.desktop_agent, self.knowledge_agent, self.email_agent]:
            try:
                agent.shutdown()
            except:
                pass
        
        # Remove test directory
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def create_test_files(self):
        """Create test files for desktop automation."""
        test_files = [
            ("report.pdf", "PDF document content"),
            ("photo.jpg", "JPEG image data"),
            ("song.mp3", "MP3 audio data"),
            ("video.mp4", "MP4 video data"),
            ("script.py", "print('Hello World')"),
            ("archive.zip", "ZIP archive data"),
            ("readme.txt", "Text file content")
        ]
        
        created_files = []
        for filename, content in test_files:
            file_path = self.source_dir / filename
            file_path.write_text(content)
            created_files.append(file_path)
        
        return created_files
    
    def create_knowledge_entries(self):
        """Create test knowledge entries."""
        entries = [
            {
                "question": "How do I organize files?",
                "answer": "Use the Desktop Automation Agent to automatically categorize files by type.",
                "keywords": "organize files desktop automation",
                "category": "File Management"
            },
            {
                "question": "What is AIDA?",
                "answer": "AIDA is an AI Desktop Assistant Suite for automating desktop tasks.",
                "keywords": "aida desktop assistant automation",
                "category": "General"
            },
            {
                "question": "How to sort emails?",
                "answer": "Use the Email Sorting Agent to classify emails into categories using machine learning.",
                "keywords": "email sorting classification machine learning",
                "category": "Email Management"
            }
        ]
        
        return entries
    
    def create_test_emails(self):
        """Create test email data."""
        emails = [
            EmailData(
                email_id="work_1",
                subject="Project deadline reminder",
                sender="manager@company.com",
                content="Please remember the project deadline is next Friday.",
                timestamp=datetime.now(),
                metadata={"to": ["team@company.com"]}
            ),
            EmailData(
                email_id="finance_1",
                subject="Credit card statement available",
                sender="statements@bank.com",
                content="Your monthly credit card statement is now available online.",
                timestamp=datetime.now(),
                metadata={"to": ["customer@email.com"]}
            ),
            EmailData(
                email_id="promo_1",
                subject="Flash sale - 70% off!",
                sender="deals@retailer.com",
                content="Limited time offer! Get 70% off selected items today only.",
                timestamp=datetime.now(),
                metadata={"to": ["subscriber@email.com"]}
            )
        ]
        
        return emails
    
    def test_complete_desktop_workflow(self):
        """Test complete desktop automation workflow."""
        # Initialize desktop agent
        result = self.desktop_agent.initialize()
        self.assertTrue(result.success, "Desktop agent initialization failed")
        
        # Create test files
        test_files = self.create_test_files()
        self.assertEqual(len(test_files), 7, "Not all test files created")
        
        # Preview organization
        preview_result = self.desktop_agent.execute(
            "preview_organization",
            source_path=str(self.source_dir)
        )
        self.assertTrue(preview_result.success, "Organization preview failed")
        self.assertIn("preview", preview_result.data)
        
        # Execute file organization
        organize_result = self.desktop_agent.execute(
            "organize_files",
            source_path=str(self.source_dir),
            target_path=str(self.target_dir),
            create_subdirs=True
        )
        self.assertTrue(organize_result.success, "File organization failed")
        self.assertEqual(organize_result.data["files_moved"], len(test_files))
        
        # Verify files were organized correctly
        expected_categories = {
            "Documents": ["report.pdf", "readme.txt"],
            "Images": ["photo.jpg"],
            "Audio": ["song.mp3"],
            "Videos": ["video.mp4"],
            "Code": ["script.py"],
            "Archives": ["archive.zip"]
        }
        
        for category, filenames in expected_categories.items():
            category_dir = self.target_dir / category
            self.assertTrue(category_dir.exists(), f"Category directory {category} not created")
            
            for filename in filenames:
                file_path = category_dir / filename
                self.assertTrue(file_path.exists(), f"File {filename} not found in {category}")
        
        # Test cleanup functionality
        # Create temporary files
        temp_file = self.temp_dir / "temp_file.tmp"
        temp_file.write_text("Temporary content")
        
        cleanup_result = self.desktop_agent.execute(
            "preview_cleanup",
            custom_directories=[str(self.temp_dir)]
        )
        self.assertTrue(cleanup_result.success, "Cleanup preview failed")
    
    def test_complete_knowledge_workflow(self):
        """Test complete knowledge base workflow."""
        # Initialize knowledge agent
        result = self.knowledge_agent.initialize()
        self.assertTrue(result.success, "Knowledge agent initialization failed")
        
        # Add knowledge entries
        entries = self.create_knowledge_entries()
        entry_ids = []
        
        for entry in entries:
            add_result = self.knowledge_agent.execute(
                "add_entry",
                question=entry["question"],
                answer=entry["answer"],
                keywords=entry["keywords"],
                category=entry["category"]
            )
            self.assertTrue(add_result.success, f"Failed to add entry: {entry['question']}")
            entry_ids.append(add_result.data["entry_id"])
        
        # Test queries
        test_queries = [
            ("organize files", "Desktop Automation Agent"),
            ("what is aida", "AI Desktop Assistant"),
            ("email sorting", "Email Sorting Agent")
        ]
        
        for query, expected_content in test_queries:
            query_result = self.knowledge_agent.execute("query", question=query)
            self.assertTrue(query_result.success, f"Query failed: {query}")
            
            if query_result.data["result"]:
                answer = query_result.data["result"].answer
                self.assertIn(expected_content, answer, f"Expected content not found in answer for query: {query}")
        
        # Test category retrieval
        categories_result = self.knowledge_agent.execute("get_categories")
        self.assertTrue(categories_result.success, "Failed to get categories")
        
        categories = categories_result.data["categories"]
        expected_categories = ["File Management", "General", "Email Management"]
        for category in expected_categories:
            self.assertIn(category, categories, f"Category {category} not found")
        
        # Test entry management
        if entry_ids:
            # Update an entry
            update_result = self.knowledge_agent.execute(
                "update_entry",
                entry_id=entry_ids[0],
                answer="Updated answer for file organization"
            )
            self.assertTrue(update_result.success, "Failed to update entry")
            
            # Verify update
            get_result = self.knowledge_agent.execute("get_entry", entry_id=entry_ids[0])
            self.assertTrue(get_result.success, "Failed to get updated entry")
            self.assertIn("Updated answer", get_result.data["entry"].answer)
    
    def test_complete_email_workflow(self):
        """Test complete email sorting workflow."""
        # Initialize email agent
        result = self.email_agent.initialize()
        self.assertTrue(result.success, "Email agent initialization failed")
        
        # Generate training data
        training_result = self.email_agent.execute(
            "generate_training_data",
            samples_per_category=25,
            save_data=False
        )
        self.assertTrue(training_result.success, "Training data generation failed")
        
        # Train model
        train_result = self.email_agent.execute(
            "train_model",
            save_model=False
        )
        self.assertTrue(train_result.success, "Model training failed")
        
        # Verify model metrics
        metrics_result = self.email_agent.execute("get_model_metrics")
        self.assertTrue(metrics_result.success, "Failed to get model metrics")
        
        metrics = metrics_result.data["metrics"]
        self.assertGreater(metrics["accuracy"], 0.5, "Model accuracy too low")
        
        # Create and classify test emails
        test_emails = self.create_test_emails()
        
        classify_result = self.email_agent.execute(
            "classify_emails",
            emails=test_emails
        )
        self.assertTrue(classify_result.success, "Email classification failed")
        self.assertEqual(classify_result.data["total_emails"], len(test_emails))
        
        # Verify classification results
        results = classify_result.data["results"]
        self.assertEqual(len(results), len(test_emails))
        
        for result in results:
            self.assertIn("predicted_category", result)
            self.assertIn("confidence_score", result)
            self.assertGreaterEqual(result["confidence_score"], 0.0)
            self.assertLessEqual(result["confidence_score"], 1.0)
        
        # Test result retrieval
        get_results = self.email_agent.execute("get_results")
        self.assertTrue(get_results.success, "Failed to get results")
        self.assertEqual(get_results.data["total_count"], len(test_emails))
    
    def test_agent_manager_coordination(self):
        """Test agent manager coordination and communication."""
        # Initialize all agents through manager
        agents = self.agent_manager.get_all_agents()
        self.assertEqual(len(agents), 3, "Not all agents registered")
        
        # Initialize agents
        for agent in agents:
            result = agent.initialize()
            self.assertTrue(result.success, f"Agent {agent.agent_id} initialization failed")
        
        # Test agent status monitoring
        for agent in agents:
            status = agent.get_status()
            self.assertIn("agent_id", status)
            self.assertIn("status", status)
        
        # Test agent retrieval by ID
        desktop_agent = self.agent_manager.get_agent("desktop_automation")
        knowledge_agent = self.agent_manager.get_agent("kb_agent")
        email_agent = self.agent_manager.get_agent("email_agent")
        
        self.assertIsNotNone(desktop_agent, "Desktop agent not found")
        self.assertIsNotNone(knowledge_agent, "Knowledge agent not found")
        self.assertIsNotNone(email_agent, "Email agent not found")
        
        # Test concurrent operations
        # This simulates multiple agents working simultaneously
        operations = []
        
        # Desktop operation
        test_files = self.create_test_files()
        desktop_op = desktop_agent.execute(
            "preview_organization",
            source_path=str(self.source_dir)
        )
        operations.append(("desktop", desktop_op))
        
        # Knowledge operation
        knowledge_agent.initialize()
        knowledge_op = knowledge_agent.execute(
            "add_entry",
            question="Test concurrent question",
            answer="Test concurrent answer"
        )
        operations.append(("knowledge", knowledge_op))
        
        # Email operation
        email_agent.execute("generate_training_data", samples_per_category=10)
        email_op = email_agent.execute("train_model", save_model=False)
        operations.append(("email", email_op))
        
        # Verify all operations succeeded
        for agent_name, result in operations:
            self.assertTrue(result.success, f"{agent_name} operation failed: {result.message}")
    
    def test_cross_agent_workflow(self):
        """Test workflow that involves multiple agents."""
        # Initialize all agents
        for agent in [self.desktop_agent, self.knowledge_agent, self.email_agent]:
            result = agent.initialize()
            self.assertTrue(result.success, f"Agent initialization failed: {agent.agent_id}")
        
        # Step 1: Use desktop agent to organize files
        test_files = self.create_test_files()
        organize_result = self.desktop_agent.execute(
            "organize_files",
            source_path=str(self.source_dir),
            target_path=str(self.target_dir),
            create_subdirs=True
        )
        self.assertTrue(organize_result.success, "File organization failed")
        
        # Step 2: Add knowledge about file organization
        knowledge_result = self.knowledge_agent.execute(
            "add_entry",
            question="How many files were organized?",
            answer=f"The system organized {organize_result.data['files_moved']} files into categories.",
            keywords="files organized count statistics",
            category="File Management"
        )
        self.assertTrue(knowledge_result.success, "Knowledge entry addition failed")
        
        # Step 3: Query the knowledge base about the organization
        query_result = self.knowledge_agent.execute(
            "query",
            question="how many files organized"
        )
        self.assertTrue(query_result.success, "Knowledge query failed")
        
        if query_result.data["result"]:
            answer = query_result.data["result"].answer
            self.assertIn(str(organize_result.data['files_moved']), answer)
        
        # Step 4: Train email agent and classify emails
        self.email_agent.execute("generate_training_data", samples_per_category=20)
        train_result = self.email_agent.execute("train_model", save_model=False)
        self.assertTrue(train_result.success, "Email model training failed")
        
        test_emails = self.create_test_emails()
        classify_result = self.email_agent.execute("classify_emails", emails=test_emails)
        self.assertTrue(classify_result.success, "Email classification failed")
        
        # Step 5: Add knowledge about email classification
        email_knowledge_result = self.knowledge_agent.execute(
            "add_entry",
            question="How many emails were classified?",
            answer=f"The system classified {classify_result.data['total_emails']} emails into categories.",
            keywords="emails classified count machine learning",
            category="Email Management"
        )
        self.assertTrue(email_knowledge_result.success, "Email knowledge entry failed")
        
        # Step 6: Query combined knowledge
        combined_query = self.knowledge_agent.execute(
            "query",
            question="system statistics"
        )
        self.assertTrue(combined_query.success, "Combined query failed")
    
    def test_error_recovery_workflow(self):
        """Test error handling and recovery across agents."""
        # Initialize agents
        for agent in [self.desktop_agent, self.knowledge_agent, self.email_agent]:
            result = agent.initialize()
            self.assertTrue(result.success)
        
        # Test desktop agent error recovery
        # Try to organize non-existent directory
        error_result = self.desktop_agent.execute(
            "organize_files",
            source_path="/non/existent/path",
            target_path=str(self.target_dir)
        )
        self.assertFalse(error_result.success, "Should fail with non-existent path")
        
        # Agent should still be functional after error
        test_files = self.create_test_files()
        recovery_result = self.desktop_agent.execute(
            "preview_organization",
            source_path=str(self.source_dir)
        )
        self.assertTrue(recovery_result.success, "Agent should recover from error")
        
        # Test knowledge agent error recovery
        # Try to get non-existent entry
        error_result = self.knowledge_agent.execute("get_entry", entry_id=99999)
        self.assertFalse(error_result.success, "Should fail with non-existent entry")
        
        # Agent should still be functional
        add_result = self.knowledge_agent.execute(
            "add_entry",
            question="Recovery test",
            answer="Agent recovered successfully"
        )
        self.assertTrue(add_result.success, "Knowledge agent should recover from error")
        
        # Test email agent error recovery
        # Try to classify without training
        error_result = self.email_agent.execute("classify_emails", emails=self.create_test_emails())
        self.assertFalse(error_result.success, "Should fail without trained model")
        
        # Agent should still be functional after training
        self.email_agent.execute("generate_training_data", samples_per_category=15)
        train_result = self.email_agent.execute("train_model", save_model=False)
        self.assertTrue(train_result.success, "Email agent should recover and train")
    
    def test_performance_under_load(self):
        """Test system performance under moderate load."""
        # Initialize all agents
        for agent in [self.desktop_agent, self.knowledge_agent, self.email_agent]:
            result = agent.initialize()
            self.assertTrue(result.success)
        
        # Create larger datasets for performance testing
        
        # Desktop: Create more files
        large_file_set = []
        for i in range(50):  # Create 50 files
            file_path = self.source_dir / f"test_file_{i}.txt"
            file_path.write_text(f"Content for file {i}")
            large_file_set.append(file_path)
        
        # Measure desktop operation time
        start_time = time.time()
        organize_result = self.desktop_agent.execute(
            "organize_files",
            source_path=str(self.source_dir),
            target_path=str(self.target_dir)
        )
        desktop_time = time.time() - start_time
        
        self.assertTrue(organize_result.success, "Large file organization failed")
        self.assertLess(desktop_time, 30.0, "Desktop operation took too long")
        
        # Knowledge: Add multiple entries and query
        entries = []
        for i in range(20):  # Add 20 entries
            entry_result = self.knowledge_agent.execute(
                "add_entry",
                question=f"Test question {i}",
                answer=f"Test answer {i}",
                keywords=f"test keyword {i}",
                category="Performance Test"
            )
            self.assertTrue(entry_result.success)
            entries.append(entry_result.data["entry_id"])
        
        # Measure query performance
        start_time = time.time()
        for i in range(10):  # Perform 10 queries
            query_result = self.knowledge_agent.execute("query", question=f"test question {i}")
            self.assertTrue(query_result.success)
        query_time = time.time() - start_time
        
        self.assertLess(query_time, 10.0, "Knowledge queries took too long")
        
        # Email: Train with larger dataset and classify multiple emails
        self.email_agent.execute("generate_training_data", samples_per_category=50)
        
        start_time = time.time()
        train_result = self.email_agent.execute("train_model", save_model=False)
        train_time = time.time() - start_time
        
        self.assertTrue(train_result.success, "Large dataset training failed")
        self.assertLess(train_time, 60.0, "Email training took too long")
        
        # Create multiple emails for classification
        test_emails = []
        for i in range(20):
            email = EmailData(
                email_id=f"perf_test_{i}",
                subject=f"Performance test email {i}",
                sender=f"sender{i}@test.com",
                content=f"This is test email content {i}",
                timestamp=datetime.now(),
                metadata={}
            )
            test_emails.append(email)
        
        start_time = time.time()
        classify_result = self.email_agent.execute("classify_emails", emails=test_emails)
        classify_time = time.time() - start_time
        
        self.assertTrue(classify_result.success, "Batch email classification failed")
        self.assertLess(classify_time, 30.0, "Email classification took too long")


if __name__ == '__main__':
    unittest.main(verbosity=2)