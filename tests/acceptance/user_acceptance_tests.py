"""
User Acceptance Tests for AIDA Desktop Assistant Suite.

These tests simulate real user scenarios and workflows to validate
that the system meets user requirements and expectations.
"""

import unittest
import tempfile
import shutil
import json
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from aida.agents.base import AgentManager
from aida.agents.desktop_automation import DesktopAutomationAgent
from aida.agents.knowledge_base import KnowledgeBaseAgent
from aida.agents.email_sorting import EmailSortingAgent
from aida.utils.config import DesktopAgentConfig, KnowledgeAgentConfig
from aida.models.common import EmailData


class UserScenarioTestCase(unittest.TestCase):
    """Base class for user scenario tests."""
    
    def setUp(self):
        """Set up test environment for user scenarios."""
        # Create temporary directory for user data
        self.user_workspace = Path(tempfile.mkdtemp())
        
        # Create realistic directory structure
        self.downloads_dir = self.user_workspace / "Downloads"
        self.documents_dir = self.user_workspace / "Documents"
        self.desktop_dir = self.user_workspace / "Desktop"
        self.temp_dir = self.user_workspace / "Temp"
        
        for directory in [self.downloads_dir, self.documents_dir, self.desktop_dir, self.temp_dir]:
            directory.mkdir(parents=True)
        
        # Set up AIDA data directories
        self.aida_data_dir = self.user_workspace / ".aida"
        self.aida_data_dir.mkdir()
        
        self.db_path = self.aida_data_dir / "knowledge.db"
        self.model_path = self.aida_data_dir / "email_model.joblib"
        self.results_path = self.aida_data_dir / "email_results.json"
        
        # Initialize agent manager
        self.agent_manager = AgentManager()
        
        # Create and register agents
        self._setup_agents()
    
    def tearDown(self):
        """Clean up test environment."""
        # Shutdown agents
        for agent in [self.desktop_agent, self.knowledge_agent, self.email_agent]:
            try:
                agent.shutdown()
            except:
                pass
        
        # Remove test workspace
        if self.user_workspace.exists():
            shutil.rmtree(self.user_workspace)
    
    def _setup_agents(self):
        """Set up AIDA agents with user-like configuration."""
        # Desktop automation agent
        desktop_config = DesktopAgentConfig(
            default_organization_path=str(self.downloads_dir),
            temp_directories=[str(self.temp_dir)],
            auto_organize_downloads=True
        )
        self.desktop_agent = DesktopAutomationAgent(desktop_config)
        
        # Knowledge base agent
        knowledge_config = KnowledgeAgentConfig(
            database_path=str(self.db_path),
            max_query_results=10,
            fuzzy_match_threshold=0.7,
            enable_caching=True
        )
        self.knowledge_agent = KnowledgeBaseAgent("user_kb", knowledge_config)
        
        # Email sorting agent
        email_config = {
            'model_path': str(self.model_path),
            'results_path': str(self.results_path),
            'confidence_threshold': 0.6,
            'auto_save_results': True
        }
        self.email_agent = EmailSortingAgent("user_email", email_config)
        
        # Register agents
        self.agent_manager.register_agent(self.desktop_agent)
        self.agent_manager.register_agent(self.knowledge_agent)
        self.agent_manager.register_agent(self.email_agent)
        
        # Initialize agents
        for agent in [self.desktop_agent, self.knowledge_agent, self.email_agent]:
            result = agent.initialize()
            self.assertTrue(result.success, f"Failed to initialize {agent.agent_id}")
    
    def create_realistic_file_mess(self) -> List[Path]:
        """Create a realistic messy downloads folder."""
        files_to_create = [
            # Documents
            ("Project_Report_Final_v2.pdf", "PDF report content"),
            ("Meeting_Notes_2024.docx", "Word document content"),
            ("Budget_Spreadsheet.xlsx", "Excel spreadsheet content"),
            ("Presentation_Draft.pptx", "PowerPoint content"),
            ("README.txt", "Text file content"),
            
            # Images
            ("vacation_photo_1.jpg", "JPEG image data"),
            ("screenshot_2024_01_15.png", "PNG image data"),
            ("family_portrait.jpeg", "JPEG image data"),
            ("diagram.svg", "SVG vector data"),
            
            # Audio/Video
            ("podcast_episode_42.mp3", "MP3 audio data"),
            ("conference_recording.wav", "WAV audio data"),
            ("tutorial_video.mp4", "MP4 video data"),
            ("webinar_recording.mkv", "MKV video data"),
            
            # Code/Development
            ("backup_script.py", "#!/usr/bin/env python3\nprint('Backup script')"),
            ("website_code.html", "<html><body>Website</body></html>"),
            ("styles.css", "body { margin: 0; }"),
            ("app.js", "console.log('JavaScript app');"),
            
            # Archives
            ("project_backup.zip", "ZIP archive data"),
            ("old_files.tar.gz", "TAR.GZ archive data"),
            ("software_installer.exe", "Windows executable"),
            
            # Mixed/Other
            ("data_export.json", '{"data": "exported"}'),
            ("config.ini", "[settings]\nkey=value"),
            ("unknown_file.xyz", "Unknown file type content")
        ]
        
        created_files = []
        for filename, content in files_to_create:
            file_path = self.downloads_dir / filename
            file_path.write_text(content)
            created_files.append(file_path)
        
        return created_files
    
    def create_realistic_temp_files(self) -> List[Path]:
        """Create realistic temporary files."""
        import time
        
        temp_files = [
            ("browser_cache_123.tmp", "Browser cache data"),
            ("temp_download.part", "Partial download"),
            ("system_log.log", "System log entries"),
            ("backup_temp.bak", "Temporary backup"),
            ("installer_temp.msi", "Installer temporary file")
        ]
        
        created_files = []
        for filename, content in temp_files:
            file_path = self.temp_dir / filename
            file_path.write_text(content)
            
            # Make some files "old" by setting modification time
            if "cache" in filename or "log" in filename:
                old_time = time.time() - (10 * 24 * 60 * 60)  # 10 days ago
                import os
                os.utime(file_path, (old_time, old_time))
            
            created_files.append(file_path)
        
        return created_files
    
    def create_user_knowledge_base(self):
        """Create a realistic knowledge base for a user."""
        knowledge_entries = [
            {
                "question": "How do I organize my downloads folder?",
                "answer": "Use AIDA's Desktop Automation Agent to automatically sort files by type into organized folders.",
                "keywords": "organize downloads files folders desktop automation",
                "category": "File Management"
            },
            {
                "question": "What keyboard shortcut opens the file manager?",
                "answer": "On Windows: Windows+E, on macOS: Cmd+Space then type 'Finder', on Linux: Ctrl+Alt+F",
                "keywords": "keyboard shortcut file manager explorer finder",
                "category": "Shortcuts"
            },
            {
                "question": "How to backup important files?",
                "answer": "Create regular backups using cloud storage, external drives, or automated backup software. Keep multiple copies in different locations.",
                "keywords": "backup files important data safety storage",
                "category": "Data Safety"
            },
            {
                "question": "Best practices for email organization?",
                "answer": "Use folders/labels, set up filters, delete unnecessary emails, and use AIDA's Email Sorting Agent for automatic categorization.",
                "keywords": "email organization folders labels filters sorting",
                "category": "Email Management"
            },
            {
                "question": "How to speed up computer performance?",
                "answer": "Clean temporary files, uninstall unused programs, run disk cleanup, update software, and restart regularly.",
                "keywords": "computer performance speed optimization cleanup",
                "category": "System Optimization"
            },
            {
                "question": "What is machine learning?",
                "answer": "Machine learning is a type of AI that enables computers to learn and make decisions from data without being explicitly programmed for every task.",
                "keywords": "machine learning AI artificial intelligence data algorithms",
                "category": "Technology"
            }
        ]
        
        entry_ids = []
        for entry in knowledge_entries:
            result = self.knowledge_agent.execute(
                "add_entry",
                question=entry["question"],
                answer=entry["answer"],
                keywords=entry["keywords"],
                category=entry["category"]
            )
            self.assertTrue(result.success, f"Failed to add knowledge entry: {entry['question']}")
            entry_ids.append(result.data["entry_id"])
        
        return entry_ids
    
    def create_realistic_email_dataset(self) -> List[EmailData]:
        """Create realistic email data for testing."""
        emails = []
        
        # Work emails
        work_emails = [
            {
                "subject": "Weekly team meeting - Monday 2PM",
                "sender": "manager@company.com",
                "content": "Hi team, our weekly sync meeting is scheduled for Monday at 2 PM in conference room B. Please prepare your status updates.",
                "category": "Work"
            },
            {
                "subject": "Project deadline reminder",
                "sender": "project.lead@company.com", 
                "content": "Just a friendly reminder that the Q1 project deliverables are due next Friday. Please submit your completed work by EOD Thursday.",
                "category": "Work"
            },
            {
                "subject": "New company policy update",
                "sender": "hr@company.com",
                "content": "We've updated our remote work policy. Please review the attached document and acknowledge receipt by replying to this email.",
                "category": "Work"
            }
        ]
        
        # Finance emails
        finance_emails = [
            {
                "subject": "Your monthly credit card statement is ready",
                "sender": "statements@creditcard.com",
                "content": "Your January statement is now available. You can view it online or download the PDF from your account dashboard.",
                "category": "Finance"
            },
            {
                "subject": "Payment confirmation - Invoice #12345",
                "sender": "billing@service.com",
                "content": "Thank you for your payment of $99.99. Your invoice #12345 has been marked as paid. Service will continue uninterrupted.",
                "category": "Finance"
            },
            {
                "subject": "Investment portfolio update",
                "sender": "advisor@investment.com",
                "content": "Your portfolio performance for Q4 2023 is attached. Overall returns were 8.5%. Let's schedule a review meeting.",
                "category": "Finance"
            }
        ]
        
        # Promotional emails
        promo_emails = [
            {
                "subject": "Flash Sale - 50% off everything!",
                "sender": "deals@retailstore.com",
                "content": "Don't miss our biggest sale of the year! Get 50% off all items with code FLASH50. Sale ends midnight tonight!",
                "category": "Promotions"
            },
            {
                "subject": "Your exclusive member discount awaits",
                "sender": "vip@onlinestore.com",
                "content": "As a valued member, enjoy 30% off your next purchase. Plus free shipping on orders over $75. Shop now!",
                "category": "Promotions"
            },
            {
                "subject": "New arrivals you'll love",
                "sender": "newsletter@fashion.com",
                "content": "Check out our latest collection of spring fashion. Trendy styles at unbeatable prices. Free returns within 30 days.",
                "category": "Promotions"
            }
        ]
        
        # Personal emails
        personal_emails = [
            {
                "subject": "Happy Birthday!",
                "sender": "sarah.friend@email.com",
                "content": "Wishing you the happiest of birthdays! Hope your special day is filled with joy, laughter, and cake. Can't wait to celebrate with you!",
                "category": "Personal"
            },
            {
                "subject": "Family reunion planning",
                "sender": "mom@family.com",
                "content": "Hi honey, we're planning the annual family reunion for July. Can you let me know if the 15th works for you? Love, Mom",
                "category": "Personal"
            },
            {
                "subject": "Weekend hiking trip",
                "sender": "adventure.buddy@email.com",
                "content": "Hey! Want to join us for a hiking trip this weekend? We're planning to hit the mountain trail early Saturday morning.",
                "category": "Personal"
            }
        ]
        
        # Create EmailData objects
        all_email_templates = work_emails + finance_emails + promo_emails + personal_emails
        
        for i, template in enumerate(all_email_templates):
            email = EmailData(
                email_id=f"user_email_{i}",
                subject=template["subject"],
                sender=template["sender"],
                content=template["content"],
                timestamp=datetime.now() - timedelta(days=i),  # Spread over recent days
                metadata={
                    "to": ["user@email.com"],
                    "true_category": template["category"]  # For validation
                }
            )
            emails.append(email)
        
        return emails


class TestNewUserOnboarding(UserScenarioTestCase):
    """Test scenarios for new users getting started with AIDA."""
    
    def test_first_time_setup_and_file_organization(self):
        """Test: New user sets up AIDA and organizes messy downloads folder."""
        print("\n=== New User Onboarding: File Organization ===")
        
        # Step 1: User has a messy downloads folder
        messy_files = self.create_realistic_file_mess()
        print(f"Created {len(messy_files)} files in downloads folder")
        
        # Step 2: User previews what organization would do
        preview_result = self.desktop_agent.execute(
            "preview_organization",
            source_path=str(self.downloads_dir)
        )
        
        self.assertTrue(preview_result.success, "Preview should work for new user")
        self.assertIn("preview", preview_result.data)
        self.assertIn("statistics", preview_result.data)
        
        preview = preview_result.data["preview"]
        stats = preview_result.data["statistics"]
        
        print(f"Preview shows {stats} files to be organized")
        print(f"Categories found: {list(preview.keys())}")
        
        # Verify preview makes sense
        self.assertGreater(len(preview), 0, "Should find categories to organize")
        
        # Step 3: User decides to organize files
        organize_result = self.desktop_agent.execute(
            "organize_files",
            source_path=str(self.downloads_dir),
            target_path=str(self.documents_dir),
            create_subdirs=True
        )
        
        self.assertTrue(organize_result.success, "File organization should succeed")
        self.assertEqual(organize_result.data["files_moved"], len(messy_files))
        
        # Step 4: Verify files are properly organized
        expected_categories = ["Documents", "Images", "Audio", "Videos", "Code", "Archives", "Other"]
        
        for category in expected_categories:
            category_dir = self.documents_dir / category
            if category_dir.exists():
                files_in_category = list(category_dir.glob("*"))
                print(f"{category}: {len(files_in_category)} files")
        
        # Step 5: User checks statistics
        stats_result = self.desktop_agent.execute(
            "get_category_stats",
            directory_path=str(self.documents_dir)
        )
        
        self.assertTrue(stats_result.success, "Should be able to get statistics")
        print(f"Final organization statistics: {stats_result.data['statistics']}")
    
    def test_first_time_knowledge_base_setup(self):
        """Test: New user sets up and uses knowledge base."""
        print("\n=== New User Onboarding: Knowledge Base ===")
        
        # Step 1: User adds their first knowledge entry
        first_entry_result = self.knowledge_agent.execute(
            "add_entry",
            question="How do I use AIDA?",
            answer="AIDA is an AI Desktop Assistant that helps organize files, manage knowledge, and sort emails automatically.",
            keywords="aida usage help getting started",
            category="Getting Started"
        )
        
        self.assertTrue(first_entry_result.success, "First entry should be added successfully")
        first_entry_id = first_entry_result.data["entry_id"]
        
        # Step 2: User adds more entries to build their knowledge base
        self.create_user_knowledge_base()
        
        # Step 3: User tries their first query
        first_query_result = self.knowledge_agent.execute(
            "query",
            question="how to use aida"
        )
        
        self.assertTrue(first_query_result.success, "First query should work")
        
        if first_query_result.data["result"]:
            answer = first_query_result.data["result"].answer
            self.assertIn("AIDA", answer, "Should find relevant answer about AIDA")
            print(f"First query result: {answer[:100]}...")
        
        # Step 4: User explores categories
        categories_result = self.knowledge_agent.execute("get_categories")
        self.assertTrue(categories_result.success, "Should be able to get categories")
        
        categories = categories_result.data["categories"]
        print(f"Knowledge base categories: {categories}")
        self.assertIn("Getting Started", categories)
        
        # Step 5: User tries various queries to test the system
        test_queries = [
            "organize files",
            "keyboard shortcuts",
            "backup data",
            "email management",
            "computer performance"
        ]
        
        successful_queries = 0
        for query in test_queries:
            result = self.knowledge_agent.execute("query", question=query)
            if result.success and result.data["result"]:
                successful_queries += 1
                print(f"Query '{query}': Found answer")
        
        # Should find answers for most queries
        self.assertGreater(successful_queries, len(test_queries) * 0.6, 
                          "Should find answers for most queries")
    
    def test_first_time_email_sorting_setup(self):
        """Test: New user sets up email sorting."""
        print("\n=== New User Onboarding: Email Sorting ===")
        
        # Step 1: User generates initial training data
        training_result = self.email_agent.execute(
            "generate_training_data",
            samples_per_category=30,
            save_data=True
        )
        
        self.assertTrue(training_result.success, "Training data generation should succeed")
        self.assertEqual(training_result.data["total_samples"], 150)  # 30 * 5 categories
        print(f"Generated {training_result.data['total_samples']} training samples")
        
        # Step 2: User trains their first model
        train_result = self.email_agent.execute(
            "train_model",
            save_model=True
        )
        
        self.assertTrue(train_result.success, "Model training should succeed")
        
        metrics = train_result.data["metrics"]
        print(f"Model accuracy: {metrics['accuracy']:.2%}")
        self.assertGreater(metrics["accuracy"], 0.6, "Model should have reasonable accuracy")
        
        # Step 3: User tests with their own emails
        user_emails = self.create_realistic_email_dataset()
        print(f"Created {len(user_emails)} realistic test emails")
        
        classify_result = self.email_agent.execute(
            "classify_emails",
            emails=user_emails
        )
        
        self.assertTrue(classify_result.success, "Email classification should succeed")
        self.assertEqual(classify_result.data["total_emails"], len(user_emails))
        
        # Step 4: User reviews classification results
        results_result = self.email_agent.execute("get_results")
        self.assertTrue(results_result.success, "Should be able to get results")
        
        results = results_result.data["results"]
        category_counts = results_result.data["category_counts"]
        
        print(f"Classification results by category: {category_counts}")
        
        # Verify reasonable distribution
        self.assertEqual(len(results), len(user_emails))
        self.assertGreater(len(category_counts), 0, "Should classify into multiple categories")
        
        # Step 5: User checks model performance metrics
        metrics_result = self.email_agent.execute("get_model_metrics")
        self.assertTrue(metrics_result.success, "Should be able to get model metrics")
        
        model_metrics = metrics_result.data["metrics"]
        print(f"Model performance - Precision: {model_metrics['precision']:.2%}, "
              f"Recall: {model_metrics['recall']:.2%}, F1: {model_metrics['f1_score']:.2%}")


class TestDailyUserWorkflows(UserScenarioTestCase):
    """Test typical daily workflows for regular AIDA users."""
    
    def test_daily_file_management_routine(self):
        """Test: User's daily file management routine."""
        print("\n=== Daily Workflow: File Management ===")
        
        # Setup: User has been using AIDA and has some organized structure
        self.create_realistic_file_mess()
        
        # Daily routine: Check what needs organizing
        preview_result = self.desktop_agent.execute(
            "preview_organization",
            source_path=str(self.downloads_dir)
        )
        
        self.assertTrue(preview_result.success)
        files_to_organize = sum(preview_result.data["statistics"].values())
        
        if files_to_organize > 0:
            print(f"Found {files_to_organize} files to organize")
            
            # Organize new files
            organize_result = self.desktop_agent.execute(
                "organize_files",
                source_path=str(self.downloads_dir),
                target_path=str(self.documents_dir),
                create_subdirs=True
            )
            
            self.assertTrue(organize_result.success)
            print(f"Organized {organize_result.data['files_moved']} files")
        
        # Daily routine: Clean up temporary files
        self.create_realistic_temp_files()
        
        cleanup_preview = self.desktop_agent.execute(
            "preview_cleanup",
            custom_directories=[str(self.temp_dir)]
        )
        
        self.assertTrue(cleanup_preview.success)
        
        if cleanup_preview.data["estimated_files"] > 0:
            print(f"Found {cleanup_preview.data['estimated_files']} temporary files to clean")
            
            # Note: We don't actually run cleanup in tests for safety
            # In real usage, user would run: cleanup_temp_files
        
        # Daily routine: Check organization statistics
        stats_result = self.desktop_agent.execute(
            "get_category_stats",
            directory_path=str(self.documents_dir)
        )
        
        self.assertTrue(stats_result.success)
        print(f"Current file organization: {stats_result.data['statistics']}")
    
    def test_daily_knowledge_base_usage(self):
        """Test: User's daily knowledge base interactions."""
        print("\n=== Daily Workflow: Knowledge Base Usage ===")
        
        # Setup: User has existing knowledge base
        self.create_user_knowledge_base()
        
        # Daily usage: Quick information lookup
        daily_queries = [
            "keyboard shortcut file manager",
            "backup files",
            "email organization",
            "computer performance",
            "machine learning"
        ]
        
        successful_lookups = 0
        for query in daily_queries:
            result = self.knowledge_agent.execute("query", question=query)
            
            if result.success and result.data["result"]:
                successful_lookups += 1
                answer = result.data["result"].answer
                print(f"Query: '{query}' -> Found: {answer[:50]}...")
            else:
                print(f"Query: '{query}' -> No result found")
        
        # Should find most answers
        self.assertGreater(successful_lookups, len(daily_queries) * 0.7)
        
        # Daily usage: Add new knowledge from experience
        new_entry_result = self.knowledge_agent.execute(
            "add_entry",
            question="How to fix slow internet connection?",
            answer="Try restarting router, check for interference, run speed test, contact ISP if issues persist.",
            keywords="internet slow connection troubleshooting router",
            category="Troubleshooting"
        )
        
        self.assertTrue(new_entry_result.success)
        print("Added new knowledge entry from daily experience")
        
        # Verify new entry can be found
        new_query_result = self.knowledge_agent.execute(
            "query",
            question="slow internet"
        )
        
        self.assertTrue(new_query_result.success)
        if new_query_result.data["result"]:
            self.assertIn("router", new_query_result.data["result"].answer.lower())
    
    def test_daily_email_processing_workflow(self):
        """Test: User's daily email processing routine."""
        print("\n=== Daily Workflow: Email Processing ===")
        
        # Setup: User has trained model
        self.email_agent.execute("generate_training_data", samples_per_category=25)
        train_result = self.email_agent.execute("train_model", save_model=True)
        self.assertTrue(train_result.success)
        
        # Daily routine: Process new emails
        daily_emails = self.create_realistic_email_dataset()
        print(f"Processing {len(daily_emails)} new emails")
        
        classify_result = self.email_agent.execute(
            "classify_emails",
            emails=daily_emails
        )
        
        self.assertTrue(classify_result.success)
        
        # Daily routine: Review classification results
        results = self.email_agent.execute("get_results")
        self.assertTrue(results.success)
        
        category_breakdown = results.data["category_counts"]
        print(f"Email classification breakdown: {category_breakdown}")
        
        # Daily routine: Check high-confidence vs low-confidence classifications
        high_confidence = results.data.get("high_confidence_count", 0)
        low_confidence = results.data.get("low_confidence_count", 0)
        
        print(f"High confidence: {high_confidence}, Low confidence: {low_confidence}")
        
        # Most classifications should be high confidence for a trained model
        total_classified = high_confidence + low_confidence
        if total_classified > 0:
            confidence_rate = high_confidence / total_classified
            self.assertGreater(confidence_rate, 0.6, "Most classifications should be high confidence")
        
        # Daily routine: Export results for review
        save_result = self.email_agent.execute("save_results")
        self.assertTrue(save_result.success)
        
        # Verify results file was created
        self.assertTrue(self.results_path.exists(), "Results should be saved to file")


class TestPowerUserScenarios(UserScenarioTestCase):
    """Test advanced scenarios for power users."""
    
    def test_bulk_file_processing(self):
        """Test: Power user processes large number of files."""
        print("\n=== Power User: Bulk File Processing ===")
        
        # Create large number of files
        large_file_set = []
        
        # Create 100 files of various types
        file_types = [".pdf", ".jpg", ".mp3", ".mp4", ".py", ".zip", ".txt"]
        
        for i in range(100):
            file_type = file_types[i % len(file_types)]
            file_path = self.downloads_dir / f"bulk_file_{i}{file_type}"
            file_path.write_text(f"Content for bulk file {i}")
            large_file_set.append(file_path)
        
        print(f"Created {len(large_file_set)} files for bulk processing")
        
        # Measure processing time
        start_time = time.time()
        
        organize_result = self.desktop_agent.execute(
            "organize_files",
            source_path=str(self.downloads_dir),
            target_path=str(self.documents_dir),
            create_subdirs=True
        )
        
        processing_time = time.time() - start_time
        
        self.assertTrue(organize_result.success, "Bulk processing should succeed")
        self.assertEqual(organize_result.data["files_moved"], len(large_file_set))
        
        print(f"Processed {len(large_file_set)} files in {processing_time:.2f} seconds")
        print(f"Processing rate: {len(large_file_set)/processing_time:.1f} files/second")
        
        # Performance should be reasonable
        self.assertLess(processing_time, 30.0, "Bulk processing should complete within 30 seconds")
    
    def test_advanced_knowledge_management(self):
        """Test: Power user manages large knowledge base."""
        print("\n=== Power User: Advanced Knowledge Management ===")
        
        # Create large knowledge base
        categories = ["Technology", "Business", "Science", "Health", "Education"]
        entries_per_category = 20
        
        total_entries = 0
        for category in categories:
            for i in range(entries_per_category):
                result = self.knowledge_agent.execute(
                    "add_entry",
                    question=f"{category} question {i}",
                    answer=f"Detailed answer for {category} topic {i} with comprehensive information.",
                    keywords=f"{category.lower()} topic {i} information knowledge",
                    category=category
                )
                
                if result.success:
                    total_entries += 1
        
        print(f"Created knowledge base with {total_entries} entries across {len(categories)} categories")
        
        # Test advanced querying
        complex_queries = [
            "technology information",
            "business knowledge",
            "science topic",
            "health comprehensive",
            "education detailed"
        ]
        
        query_performance = []
        for query in complex_queries:
            start_time = time.time()
            
            result = self.knowledge_agent.execute("query", question=query)
            
            query_time = time.time() - start_time
            query_performance.append(query_time)
            
            self.assertTrue(result.success, f"Query should succeed: {query}")
            
            if result.data["result"]:
                print(f"Query '{query}': Found result in {query_time:.3f}s")
        
        # Query performance should be good even with large dataset
        avg_query_time = sum(query_performance) / len(query_performance)
        print(f"Average query time: {avg_query_time:.3f}s")
        self.assertLess(avg_query_time, 2.0, "Queries should be fast even with large dataset")
        
        # Test category-based filtering
        for category in categories:
            category_result = self.knowledge_agent.execute(
                "query",
                question="information",
                category=category
            )
            
            self.assertTrue(category_result.success)
            
            if category_result.data["result"]:
                self.assertEqual(category_result.data["result"].source_category, category)
    
    def test_email_model_customization(self):
        """Test: Power user customizes email classification model."""
        print("\n=== Power User: Email Model Customization ===")
        
        # Generate large training dataset
        large_training_result = self.email_agent.execute(
            "generate_training_data",
            samples_per_category=100,  # Large dataset
            save_data=True
        )
        
        self.assertTrue(large_training_result.success)
        print(f"Generated {large_training_result.data['total_samples']} training samples")
        
        # Train high-performance model
        train_result = self.email_agent.execute(
            "train_model",
            save_model=True
        )
        
        self.assertTrue(train_result.success)
        
        initial_accuracy = train_result.data["metrics"]["accuracy"]
        print(f"Initial model accuracy: {initial_accuracy:.2%}")
        
        # Validate model with cross-validation
        validation_result = self.email_agent.execute(
            "validate_model",
            cv_folds=5
        )
        
        self.assertTrue(validation_result.success)
        
        cv_results = validation_result.data["cv_results"]
        print(f"Cross-validation accuracy: {cv_results['mean_accuracy']:.2%} ± {cv_results['std_accuracy']:.2%}")
        
        # Model should be robust
        self.assertGreater(cv_results["mean_accuracy"], 0.7, "Model should have good cross-validation performance")
        self.assertLess(cv_results["std_accuracy"], 0.2, "Model should be stable across folds")
        
        # Test with large email batch
        large_email_batch = []
        for i in range(50):  # Large batch
            email = EmailData(
                email_id=f"batch_email_{i}",
                subject=f"Test email subject {i}",
                sender=f"sender{i}@test.com",
                content=f"Test email content for classification {i}",
                timestamp=datetime.now(),
                metadata={}
            )
            large_email_batch.append(email)
        
        # Measure classification performance
        start_time = time.time()
        
        batch_result = self.email_agent.execute(
            "classify_emails",
            emails=large_email_batch
        )
        
        classification_time = time.time() - start_time
        
        self.assertTrue(batch_result.success)
        self.assertEqual(batch_result.data["total_emails"], len(large_email_batch))
        
        print(f"Classified {len(large_email_batch)} emails in {classification_time:.2f} seconds")
        print(f"Classification rate: {len(large_email_batch)/classification_time:.1f} emails/second")
        
        # Performance should be good
        self.assertLess(classification_time, 15.0, "Batch classification should be fast")


class TestErrorRecoveryScenarios(UserScenarioTestCase):
    """Test error handling and recovery scenarios."""
    
    def test_corrupted_file_handling(self):
        """Test: System handles corrupted or inaccessible files gracefully."""
        print("\n=== Error Recovery: Corrupted File Handling ===")
        
        # Create mix of normal and problematic files
        normal_files = self.create_realistic_file_mess()
        
        # Create files that might cause issues
        problematic_files = []
        
        # Empty file
        empty_file = self.downloads_dir / "empty_file.pdf"
        empty_file.touch()
        problematic_files.append(empty_file)
        
        # File with unusual name
        weird_name_file = self.downloads_dir / "file with spaces & symbols!@#.txt"
        weird_name_file.write_text("Content with weird filename")
        problematic_files.append(weird_name_file)
        
        print(f"Created {len(normal_files)} normal files and {len(problematic_files)} problematic files")
        
        # Try to organize all files
        organize_result = self.desktop_agent.execute(
            "organize_files",
            source_path=str(self.downloads_dir),
            target_path=str(self.documents_dir),
            create_subdirs=True
        )
        
        # Should handle errors gracefully
        self.assertTrue(organize_result.success, "Should handle problematic files gracefully")
        
        # Should process most files successfully
        files_moved = organize_result.data["files_moved"]
        total_files = len(normal_files) + len(problematic_files)
        
        print(f"Successfully processed {files_moved} out of {total_files} files")
        
        # Should process at least the normal files
        self.assertGreaterEqual(files_moved, len(normal_files) * 0.8, 
                               "Should process most normal files even with problematic ones")
    
    def test_database_recovery(self):
        """Test: Knowledge base recovers from database issues."""
        print("\n=== Error Recovery: Database Recovery ===")
        
        # Create initial knowledge base
        self.create_user_knowledge_base()
        
        # Verify it works
        initial_query = self.knowledge_agent.execute("query", question="organize files")
        self.assertTrue(initial_query.success)
        
        # Simulate database issue by trying invalid operations
        invalid_operations = [
            ("get_entry", {"entry_id": 99999}),  # Non-existent entry
            ("update_entry", {"entry_id": 99999, "answer": "new"}),  # Non-existent entry
            ("delete_entry", {"entry_id": 99999})  # Non-existent entry
        ]
        
        for operation, kwargs in invalid_operations:
            result = self.knowledge_agent.execute(operation, **kwargs)
            # Should fail gracefully without crashing
            self.assertFalse(result.success, f"Invalid operation {operation} should fail gracefully")
            print(f"Invalid operation {operation}: {result.message}")
        
        # System should still work after invalid operations
        recovery_query = self.knowledge_agent.execute("query", question="organize files")
        self.assertTrue(recovery_query.success, "System should recover from invalid operations")
        
        # Should still be able to add new entries
        recovery_add = self.knowledge_agent.execute(
            "add_entry",
            question="Recovery test question",
            answer="System recovered successfully"
        )
        self.assertTrue(recovery_add.success, "Should be able to add entries after errors")
    
    def test_model_loading_failure_recovery(self):
        """Test: Email agent recovers from model loading failures."""
        print("\n=== Error Recovery: Model Loading Failure ===")
        
        # Try to use email agent without trained model
        test_emails = self.create_realistic_email_dataset()[:3]  # Small batch
        
        # Should fail gracefully
        classify_without_model = self.email_agent.execute(
            "classify_emails",
            emails=test_emails
        )
        
        self.assertFalse(classify_without_model.success, "Should fail without trained model")
        print(f"Expected failure without model: {classify_without_model.message}")
        
        # Train model to recover
        self.email_agent.execute("generate_training_data", samples_per_category=20)
        train_result = self.email_agent.execute("train_model", save_model=True)
        self.assertTrue(train_result.success, "Should be able to train model for recovery")
        
        # Should work after training
        classify_with_model = self.email_agent.execute(
            "classify_emails",
            emails=test_emails
        )
        
        self.assertTrue(classify_with_model.success, "Should work after training model")
        print("Successfully recovered by training new model")


def run_user_acceptance_tests():
    """Run all user acceptance tests."""
    print("AIDA User Acceptance Test Suite")
    print("=" * 50)
    print()
    
    # Create test suite
    test_classes = [
        TestNewUserOnboarding,
        TestDailyUserWorkflows,
        TestPowerUserScenarios,
        TestErrorRecoveryScenarios
    ]
    
    suite = unittest.TestSuite()
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout, buffer=False)
    result = runner.run(suite)
    
    # Print summary
    print("\nUser Acceptance Test Summary:")
    print("=" * 40)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_user_acceptance_tests()
    sys.exit(0 if success else 1)