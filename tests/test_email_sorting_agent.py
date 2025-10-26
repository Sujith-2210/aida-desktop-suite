"""
Unit tests for Email Sorting Agent.
"""

import unittest
import tempfile
import shutil
import json
import email
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
import pickle

# Add project root to path
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from aida.agents.email_sorting import EmailSortingAgent
from aida.services.email_processor import EmailProcessor, EmailBatchProcessor
from aida.services.email_classifier import NaiveBayesEmailClassifier, ModelPersistence, TrainingDataGenerator
from aida.models.common import EmailData, LabeledEmail, EmailClassificationResult, EMAIL_CATEGORIES
from aida.agents.base import AgentStatus


class TestEmailSortingAgent(unittest.TestCase):
    """Test cases for Email Sorting Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.test_dir = Path(tempfile.mkdtemp())
        self.model_path = self.test_dir / "models" / "email_classifier.joblib"
        self.results_path = self.test_dir / "results" / "email_classifications.json"
        self.training_data_path = self.test_dir / "training" / "email_training_data.pkl"
        
        # Create test configuration
        self.config = {
            'model_path': str(self.model_path),
            'results_path': str(self.results_path),
            'training_data_path': str(self.training_data_path),
            'confidence_threshold': 0.6,
            'auto_save_results': True
        }
        
        # Initialize agent
        self.agent = EmailSortingAgent("test_email_agent", self.config)
        
        # Create sample email data
        self.sample_emails = self._create_sample_emails()
        self.sample_labeled_emails = self._create_sample_labeled_emails()
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Shutdown agent
        if hasattr(self.agent, 'classifier') and self.agent.classifier:
            self.agent.shutdown()
        
        # Remove temporary directory
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def _create_sample_emails(self):
        """Create sample email data for testing."""
        emails = []
        
        # Work email
        emails.append(EmailData(
            email_id="work_1",
            subject="Project meeting tomorrow",
            sender="manager@company.com",
            content="Hi team, we have a project review meeting tomorrow at 2 PM. Please prepare your status updates.",
            timestamp=datetime.now(),
            metadata={"to": ["team@company.com"], "attachments": []}
        ))
        
        # Finance email
        emails.append(EmailData(
            email_id="finance_1",
            subject="Monthly bank statement",
            sender="noreply@bank.com",
            content="Your monthly account statement is now available. You can view it in your online banking portal.",
            timestamp=datetime.now(),
            metadata={"to": ["user@email.com"], "attachments": [{"filename": "statement.pdf"}]}
        ))
        
        # Promotional email
        emails.append(EmailData(
            email_id="promo_1",
            subject="50% off everything - Limited time!",
            sender="sales@store.com",
            content="Don't miss out on our biggest sale of the year! Get 50% off all items. Use code SAVE50 at checkout.",
            timestamp=datetime.now(),
            metadata={"to": ["customer@email.com"], "attachments": []}
        ))
        
        # Personal email
        emails.append(EmailData(
            email_id="personal_1",
            subject="Happy Birthday!",
            sender="friend@email.com",
            content="Wishing you a very happy birthday! Hope you have a wonderful day filled with joy and celebration.",
            timestamp=datetime.now(),
            metadata={"to": ["user@email.com"], "attachments": []}
        ))
        
        return emails
    
    def _create_sample_labeled_emails(self):
        """Create sample labeled email data for training."""
        labeled_emails = []
        
        for email in self.sample_emails:
            if "work" in email.email_id:
                category = "Work"
            elif "finance" in email.email_id:
                category = "Finance"
            elif "promo" in email.email_id:
                category = "Promotions"
            elif "personal" in email.email_id:
                category = "Personal"
            else:
                category = "Spam"
            
            labeled_emails.append(LabeledEmail(
                email_data=email,
                true_category=category
            ))
        
        return labeled_emails
    
    def _create_test_json_file(self, emails, file_path):
        """Create a test JSON file with email data."""
        email_data = []
        for email in emails:
            email_dict = {
                "id": email.email_id,
                "subject": email.subject,
                "from": email.sender,
                "body": email.content,
                "date": email.timestamp.isoformat(),
                "to": email.metadata.get("to", []),
                "attachments": email.metadata.get("attachments", [])
            }
            email_data.append(email_dict)
        
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(email_data, f, indent=2)
    
    def _create_test_eml_file(self, email_data, file_path):
        """Create a test EML file."""
        msg = email.message.EmailMessage()
        msg['Subject'] = email_data.subject
        msg['From'] = email_data.sender
        msg['To'] = ', '.join(email_data.metadata.get('to', []))
        msg['Date'] = email_data.timestamp.strftime('%a, %d %b %Y %H:%M:%S %z')
        msg.set_content(email_data.content)
        
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(str(msg))
    
    def test_agent_initialization(self):
        """Test agent initialization."""
        result = self.agent.initialize()
        
        self.assertTrue(result.success)
        self.assertEqual(self.agent.status, AgentStatus.IDLE)
        self.assertIsNotNone(self.agent.classifier)
        self.assertIsNotNone(self.agent.email_processor)
        self.assertIsNotNone(self.agent.batch_processor)
    
    def test_supported_operations(self):
        """Test getting supported operations."""
        operations = self.agent.get_supported_operations()
        
        expected_operations = [
            "classify_emails",
            "train_model",
            "load_emails",
            "get_results",
            "save_results",
            "get_model_metrics",
            "generate_training_data",
            "validate_model"
        ]
        
        for op in expected_operations:
            self.assertIn(op, operations)
    
    def test_generate_training_data(self):
        """Test synthetic training data generation."""
        self.agent.initialize()
        
        result = self.agent.execute(
            "generate_training_data",
            samples_per_category=10,
            save_data=True
        )
        
        self.assertTrue(result.success)
        self.assertIn("training_data", result.data)
        self.assertIn("total_samples", result.data)
        
        # Should generate data for all categories
        expected_total = 10 * len(EMAIL_CATEGORIES)
        self.assertEqual(result.data["total_samples"], expected_total)
        
        # Verify training data file was created
        self.assertTrue(self.training_data_path.exists())
    
    def test_model_training(self):
        """Test model training functionality."""
        self.agent.initialize()
        
        # First generate training data
        self.agent.execute("generate_training_data", samples_per_category=20)
        
        # Train the model
        result = self.agent.execute(
            "train_model",
            training_data_path=str(self.training_data_path),
            save_model=True
        )
        
        self.assertTrue(result.success)
        self.assertIn("metrics", result.data)
        self.assertIn("training_samples", result.data)
        
        # Verify model was trained
        self.assertTrue(self.agent.classifier.is_trained)
        
        # Verify model file was saved
        self.assertTrue(self.model_path.exists())
        
        # Check accuracy is reasonable
        accuracy = result.data["metrics"]["accuracy"]
        self.assertGreater(accuracy, 0.5)  # Should be better than random
    
    def test_model_training_with_custom_data(self):
        """Test model training with custom labeled data."""
        self.agent.initialize()
        
        # Use sample labeled emails for training
        result = self.agent.execute(
            "train_model",
            training_data=self.sample_labeled_emails,
            save_model=False
        )
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["training_samples"], len(self.sample_labeled_emails))
        self.assertTrue(self.agent.classifier.is_trained)
    
    def test_load_emails_from_json(self):
        """Test loading emails from JSON file."""
        self.agent.initialize()
        
        # Create test JSON file
        json_file = self.test_dir / "test_emails.json"
        self._create_test_json_file(self.sample_emails, json_file)
        
        # Load emails
        result = self.agent.execute(
            "load_emails",
            source_path=str(json_file),
            file_format="json"
        )
        
        self.assertTrue(result.success)
        self.assertIn("emails", result.data)
        self.assertEqual(result.data["count"], len(self.sample_emails))
        
        # Verify email content
        loaded_emails = result.data["emails"]
        self.assertEqual(len(loaded_emails), len(self.sample_emails))
        
        # Check first email
        first_email = loaded_emails[0]
        self.assertEqual(first_email.subject, self.sample_emails[0].subject)
        self.assertEqual(first_email.sender, self.sample_emails[0].sender)
    
    def test_load_emails_from_eml_directory(self):
        """Test loading emails from EML files in directory."""
        self.agent.initialize()
        
        # Create test EML files
        eml_dir = self.test_dir / "eml_files"
        eml_dir.mkdir(parents=True)
        
        for i, email_data in enumerate(self.sample_emails[:2]):  # Use first 2 emails
            eml_file = eml_dir / f"email_{i}.eml"
            self._create_test_eml_file(email_data, eml_file)
        
        # Load emails
        result = self.agent.execute(
            "load_emails",
            source_path=str(eml_dir),
            file_format="eml"
        )
        
        self.assertTrue(result.success)
        self.assertIn("emails", result.data)
        self.assertEqual(result.data["count"], 2)
    
    def test_email_classification(self):
        """Test email classification functionality."""
        self.agent.initialize()
        
        # Train model first
        self.agent.execute("generate_training_data", samples_per_category=30)
        train_result = self.agent.execute("train_model", save_model=False)
        self.assertTrue(train_result.success)
        
        # Classify emails
        result = self.agent.execute(
            "classify_emails",
            emails=self.sample_emails
        )
        
        self.assertTrue(result.success)
        self.assertIn("results", result.data)
        self.assertIn("total_emails", result.data)
        self.assertEqual(result.data["total_emails"], len(self.sample_emails))
        
        # Verify classification results
        results = result.data["results"]
        self.assertEqual(len(results), len(self.sample_emails))
        
        for classification_result in results:
            self.assertIn("email_id", classification_result)
            self.assertIn("predicted_category", classification_result)
            self.assertIn("confidence_score", classification_result)
            self.assertIn(classification_result["predicted_category"], EMAIL_CATEGORIES)
            self.assertGreaterEqual(classification_result["confidence_score"], 0.0)
            self.assertLessEqual(classification_result["confidence_score"], 1.0)
    
    def test_classification_with_file_loading(self):
        """Test classification by loading emails from file."""
        self.agent.initialize()
        
        # Train model
        self.agent.execute("generate_training_data", samples_per_category=25)
        self.agent.execute("train_model", save_model=False)
        
        # Create test JSON file
        json_file = self.test_dir / "emails_to_classify.json"
        self._create_test_json_file(self.sample_emails, json_file)
        
        # Classify emails from file
        result = self.agent.execute(
            "classify_emails",
            source_path=str(json_file),
            file_format="json"
        )
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["total_emails"], len(self.sample_emails))
    
    def test_classification_without_trained_model(self):
        """Test classification fails without trained model."""
        self.agent.initialize()
        
        # Try to classify without training
        result = self.agent.execute(
            "classify_emails",
            emails=self.sample_emails
        )
        
        self.assertFalse(result.success)
        self.assertIn("No trained model", result.message)
    
    def test_get_classification_results(self):
        """Test retrieving classification results."""
        self.agent.initialize()
        
        # Train and classify
        self.agent.execute("generate_training_data", samples_per_category=20)
        self.agent.execute("train_model", save_model=False)
        self.agent.execute("classify_emails", emails=self.sample_emails)
        
        # Get results
        result = self.agent.execute("get_results")
        
        self.assertTrue(result.success)
        self.assertIn("results", result.data)
        self.assertIn("total_count", result.data)
        self.assertIn("category_counts", result.data)
        
        self.assertEqual(result.data["total_count"], len(self.sample_emails))
    
    def test_get_results_with_filtering(self):
        """Test retrieving filtered classification results."""
        self.agent.initialize()
        
        # Train and classify
        self.agent.execute("generate_training_data", samples_per_category=20)
        self.agent.execute("train_model", save_model=False)
        self.agent.execute("classify_emails", emails=self.sample_emails)
        
        # Get results filtered by confidence
        result = self.agent.execute(
            "get_results",
            min_confidence=0.8
        )
        
        self.assertTrue(result.success)
        # Results count may be less than total due to confidence filtering
        self.assertLessEqual(result.data["total_count"], len(self.sample_emails))
    
    def test_save_and_load_results(self):
        """Test saving and loading classification results."""
        self.agent.initialize()
        
        # Train and classify
        self.agent.execute("generate_training_data", samples_per_category=15)
        self.agent.execute("train_model", save_model=False)
        self.agent.execute("classify_emails", emails=self.sample_emails)
        
        # Save results
        result = self.agent.execute("save_results")
        self.assertTrue(result.success)
        self.assertTrue(self.results_path.exists())
        
        # Clear results and reload
        self.agent.classification_results = []
        success = self.agent._load_classification_results()
        self.assertTrue(success)
        self.assertEqual(len(self.agent.classification_results), len(self.sample_emails))
    
    def test_get_model_metrics(self):
        """Test retrieving model performance metrics."""
        self.agent.initialize()
        
        # Train model
        self.agent.execute("generate_training_data", samples_per_category=25)
        train_result = self.agent.execute("train_model", save_model=False)
        
        # Get metrics
        result = self.agent.execute("get_model_metrics")
        
        self.assertTrue(result.success)
        self.assertIn("metrics", result.data)
        self.assertIn("is_trained", result.data)
        self.assertIn("categories", result.data)
        
        metrics = result.data["metrics"]
        self.assertIn("accuracy", metrics)
        self.assertIn("precision", metrics)
        self.assertIn("recall", metrics)
        self.assertIn("f1_score", metrics)
        
        self.assertTrue(result.data["is_trained"])
        self.assertEqual(result.data["categories"], EMAIL_CATEGORIES)
    
    def test_model_validation(self):
        """Test model validation with cross-validation."""
        self.agent.initialize()
        
        # Generate larger training dataset for validation
        self.agent.execute("generate_training_data", samples_per_category=30)
        
        # Validate model
        result = self.agent.execute(
            "validate_model",
            cv_folds=3
        )
        
        self.assertTrue(result.success)
        self.assertIn("cv_results", result.data)
        self.assertIn("validation_samples", result.data)
        
        cv_results = result.data["cv_results"]
        self.assertIn("mean_accuracy", cv_results)
        self.assertIn("std_accuracy", cv_results)
        
        # Accuracy should be reasonable
        self.assertGreater(cv_results["mean_accuracy"], 0.4)
    
    def test_model_persistence(self):
        """Test model saving and loading."""
        self.agent.initialize()
        
        # Train and save model
        self.agent.execute("generate_training_data", samples_per_category=20)
        train_result = self.agent.execute("train_model", save_model=True)
        self.assertTrue(train_result.success)
        self.assertTrue(self.model_path.exists())
        
        # Create new agent and load model
        new_agent = EmailSortingAgent("new_agent", self.config)
        init_result = new_agent.initialize()
        self.assertTrue(init_result.success)
        
        # New agent should have loaded the trained model
        self.assertTrue(new_agent.classifier.is_trained)
        
        # Should be able to classify without training
        classify_result = new_agent.execute("classify_emails", emails=self.sample_emails[:1])
        self.assertTrue(classify_result.success)
    
    def test_confidence_threshold_filtering(self):
        """Test confidence threshold filtering."""
        # Create agent with high confidence threshold
        high_threshold_config = self.config.copy()
        high_threshold_config['confidence_threshold'] = 0.9
        
        agent = EmailSortingAgent("high_threshold_agent", high_threshold_config)
        agent.initialize()
        
        # Train model
        agent.execute("generate_training_data", samples_per_category=20)
        agent.execute("train_model", save_model=False)
        
        # Classify emails
        result = agent.execute("classify_emails", emails=self.sample_emails)
        
        self.assertTrue(result.success)
        # With high threshold, low confidence count might be higher
        self.assertIn("high_confidence_count", result.data)
        self.assertIn("low_confidence_count", result.data)
    
    def test_invalid_operations(self):
        """Test handling of invalid operations."""
        self.agent.initialize()
        
        # Test invalid operation
        result = self.agent.execute("invalid_operation")
        self.assertFalse(result.success)
        self.assertIn("Unsupported operation", result.message)
    
    def test_uninitialized_agent_operations(self):
        """Test operations on uninitialized agent."""
        # Don't initialize agent
        
        operations_to_test = [
            ("classify_emails", {"emails": self.sample_emails}),
            ("train_model", {"training_data": self.sample_labeled_emails}),
            ("get_results", {})
        ]
        
        for operation, kwargs in operations_to_test:
            result = self.agent.execute(operation, **kwargs)
            # Some operations might work without initialization, others might not
            # Just verify the agent handles it gracefully
            self.assertIsInstance(result.success, bool)
    
    def test_error_handling_invalid_paths(self):
        """Test error handling for invalid file paths."""
        self.agent.initialize()
        
        # Try to load from non-existent file
        result = self.agent.execute(
            "load_emails",
            source_path="/non/existent/path.json"
        )
        
        self.assertFalse(result.success)
        self.assertIn("does not exist", result.message)
    
    def test_auto_save_functionality(self):
        """Test automatic saving of results."""
        # Agent is configured with auto_save_results=True
        self.agent.initialize()
        
        # Train and classify
        self.agent.execute("generate_training_data", samples_per_category=15)
        self.agent.execute("train_model", save_model=False)
        self.agent.execute("classify_emails", emails=self.sample_emails)
        
        # Results should be auto-saved
        self.assertTrue(self.results_path.exists())
        
        # Verify saved content
        with open(self.results_path, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        
        self.assertIn("results", saved_data)
        self.assertEqual(saved_data["total_results"], len(self.sample_emails))


class TestEmailProcessor(unittest.TestCase):
    """Test cases for Email Processor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.processor = EmailProcessor()
        self.test_dir = Path(tempfile.mkdtemp())
    
    def tearDown(self):
        """Clean up test fixtures."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_json_email_parsing(self):
        """Test parsing emails from JSON format."""
        json_data = {
            "id": "test_1",
            "subject": "Test Subject",
            "from": "sender@example.com",
            "body": "Test email content",
            "date": "2024-01-01 12:00:00",
            "to": ["recipient@example.com"],
            "attachments": []
        }
        
        email_data = self.processor.parse_json_email(json_data)
        
        self.assertEqual(email_data.email_id, "test_1")
        self.assertEqual(email_data.subject, "Test Subject")
        self.assertEqual(email_data.sender, "sender@example.com")
        self.assertEqual(email_data.content, "Test email content")
        self.assertIsInstance(email_data.timestamp, datetime)
    
    def test_feature_extraction(self):
        """Test feature extraction from email data."""
        email_data = EmailData(
            email_id="test_1",
            subject="Urgent: Payment required for invoice #12345",
            sender="billing@company.com",
            content="Please pay the outstanding invoice amount of $500 by tomorrow. This is urgent.",
            timestamp=datetime.now(),
            metadata={"attachments": [{"filename": "invoice.pdf"}]}
        )
        
        features = self.processor.extract_features(email_data)
        
        # Check basic features
        self.assertIn("subject_keywords", features)
        self.assertIn("sender_domain", features)
        self.assertIn("content_keywords", features)
        self.assertIn("email_length", features)
        self.assertIn("has_attachments", features)
        
        # Check specific feature values
        self.assertEqual(features["sender_domain"], "company.com")
        self.assertTrue(features["has_attachments"])
        self.assertGreater(features["email_length"], 0)
        
        # Check keyword extraction
        self.assertIn("urgent", features["urgency_indicators"])
        self.assertIn("payment", features["financial_keywords"])
    
    def test_email_normalization(self):
        """Test email data normalization."""
        email_data = EmailData(
            email_id="test_1",
            subject="  URGENT: Action Required!!!  ",
            sender="User Name <user@example.com>",
            content="This is a TEST message with MIXED case and   extra   spaces.",
            timestamp=datetime.now(),
            metadata={}
        )
        
        normalized = self.processor.normalize_email_data(email_data)
        
        # Check normalization
        self.assertEqual(normalized.subject, "urgent: action required!!!")
        self.assertEqual(normalized.sender, "user@example.com")
        self.assertIn("test message", normalized.content)
        self.assertNotIn("   ", normalized.content)  # Extra spaces removed
    
    def test_batch_processing(self):
        """Test batch email processing."""
        batch_processor = EmailBatchProcessor()
        
        # Create test emails
        emails = [
            EmailData(
                email_id=f"test_{i}",
                subject=f"Test Subject {i}",
                sender=f"sender{i}@example.com",
                content=f"Test content {i}",
                timestamp=datetime.now(),
                metadata={}
            )
            for i in range(3)
        ]
        
        # Test batch feature extraction
        features_list = batch_processor.extract_batch_features(emails)
        
        self.assertEqual(len(features_list), 3)
        for features in features_list:
            self.assertIn("email_id", features)
            self.assertIn("subject_keywords", features)
            self.assertIn("sender_domain", features)
        
        # Test batch normalization
        normalized_emails = batch_processor.normalize_batch(emails)
        
        self.assertEqual(len(normalized_emails), 3)
        for normalized in normalized_emails:
            self.assertIsInstance(normalized, EmailData)


class TestNaiveBayesClassifier(unittest.TestCase):
    """Test cases for Naive Bayes Email Classifier."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.classifier = NaiveBayesEmailClassifier()
        self.test_dir = Path(tempfile.mkdtemp())
        
        # Generate training data
        self.training_data = TrainingDataGenerator.generate_sample_data(20)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_classifier_training(self):
        """Test classifier training."""
        metrics = self.classifier.train(self.training_data)
        
        self.assertTrue(self.classifier.is_trained)
        self.assertIsInstance(metrics.accuracy, float)
        self.assertGreater(metrics.accuracy, 0.0)
        self.assertLessEqual(metrics.accuracy, 1.0)
        
        # Check other metrics
        self.assertIsInstance(metrics.precision, float)
        self.assertIsInstance(metrics.recall, float)
        self.assertIsInstance(metrics.f1_score, float)
        self.assertIsInstance(metrics.confusion_matrix, list)
    
    def test_email_prediction(self):
        """Test email classification prediction."""
        # Train classifier
        self.classifier.train(self.training_data)
        
        # Create test email
        test_email = EmailData(
            email_id="test_1",
            subject="Meeting reminder for project review",
            sender="manager@company.com",
            content="Hi team, don't forget about our project review meeting tomorrow at 2 PM.",
            timestamp=datetime.now(),
            metadata={}
        )
        
        # Predict
        result = self.classifier.predict_single(test_email)
        
        self.assertIsInstance(result, EmailClassificationResult)
        self.assertEqual(result.email_id, "test_1")
        self.assertIn(result.predicted_category, EMAIL_CATEGORIES)
        self.assertGreaterEqual(result.confidence_score, 0.0)
        self.assertLessEqual(result.confidence_score, 1.0)
        self.assertIsInstance(result.feature_weights, dict)
    
    def test_batch_prediction(self):
        """Test batch email prediction."""
        # Train classifier
        self.classifier.train(self.training_data)
        
        # Create test emails
        test_emails = [
            EmailData(
                email_id=f"test_{i}",
                subject=f"Test subject {i}",
                sender=f"sender{i}@example.com",
                content=f"Test content {i}",
                timestamp=datetime.now(),
                metadata={}
            )
            for i in range(3)
        ]
        
        # Predict
        results = self.classifier.predict(test_emails)
        
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertIsInstance(result, EmailClassificationResult)
            self.assertIn(result.predicted_category, EMAIL_CATEGORIES)
    
    def test_cross_validation(self):
        """Test cross-validation functionality."""
        cv_results = self.classifier.cross_validate(self.training_data, cv_folds=3)
        
        self.assertIn("mean_accuracy", cv_results)
        self.assertIn("std_accuracy", cv_results)
        self.assertIn("min_accuracy", cv_results)
        self.assertIn("max_accuracy", cv_results)
        
        # Check reasonable values
        self.assertGreater(cv_results["mean_accuracy"], 0.0)
        self.assertLessEqual(cv_results["mean_accuracy"], 1.0)
    
    def test_feature_importance(self):
        """Test feature importance extraction."""
        # Train classifier
        self.classifier.train(self.training_data)
        
        # Get feature importance
        importance = self.classifier.get_feature_importance(top_n=10)
        
        self.assertIsInstance(importance, dict)
        
        # Should have importance for each category
        for category in EMAIL_CATEGORIES:
            if category in importance:
                self.assertIsInstance(importance[category], list)
                # Each feature should be a tuple of (name, score)
                for feature_name, score in importance[category]:
                    self.assertIsInstance(feature_name, str)
                    self.assertIsInstance(score, float)
    
    def test_model_persistence(self):
        """Test model saving and loading."""
        # Train classifier
        metrics = self.classifier.train(self.training_data)
        
        # Save model
        model_path = self.test_dir / "test_model.joblib"
        success = ModelPersistence.save_model(self.classifier, model_path)
        self.assertTrue(success)
        self.assertTrue(model_path.exists())
        
        # Load model
        loaded_classifier = ModelPersistence.load_model(model_path)
        self.assertIsNotNone(loaded_classifier)
        self.assertTrue(loaded_classifier.is_trained)
        self.assertEqual(loaded_classifier.categories, self.classifier.categories)
        
        # Test prediction with loaded model
        test_email = self.training_data[0].email_data
        original_result = self.classifier.predict_single(test_email)
        loaded_result = loaded_classifier.predict_single(test_email)
        
        # Results should be identical
        self.assertEqual(original_result.predicted_category, loaded_result.predicted_category)
    
    def test_training_data_persistence(self):
        """Test training data saving and loading."""
        # Save training data
        data_path = self.test_dir / "training_data.pkl"
        success = ModelPersistence.save_training_data(self.training_data, data_path)
        self.assertTrue(success)
        self.assertTrue(data_path.exists())
        
        # Load training data
        loaded_data = ModelPersistence.load_training_data(data_path)
        self.assertIsNotNone(loaded_data)
        self.assertEqual(len(loaded_data), len(self.training_data))
        
        # Verify data integrity
        for original, loaded in zip(self.training_data, loaded_data):
            self.assertEqual(original.email_data.email_id, loaded.email_data.email_id)
            self.assertEqual(original.true_category, loaded.true_category)


class TestTrainingDataGenerator(unittest.TestCase):
    """Test cases for Training Data Generator."""
    
    def test_sample_data_generation(self):
        """Test synthetic training data generation."""
        samples_per_category = 10
        training_data = TrainingDataGenerator.generate_sample_data(samples_per_category)
        
        # Should generate data for all categories
        expected_total = samples_per_category * len(EMAIL_CATEGORIES)
        self.assertEqual(len(training_data), expected_total)
        
        # Check category distribution
        category_counts = {}
        for labeled_email in training_data:
            category = labeled_email.true_category
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Each category should have the expected count
        for category in EMAIL_CATEGORIES:
            self.assertEqual(category_counts[category], samples_per_category)
        
        # Verify data structure
        for labeled_email in training_data:
            self.assertIsInstance(labeled_email, LabeledEmail)
            self.assertIsInstance(labeled_email.email_data, EmailData)
            self.assertIn(labeled_email.true_category, EMAIL_CATEGORIES)
            
            # Email data should be valid
            email_data = labeled_email.email_data
            self.assertIsInstance(email_data.email_id, str)
            self.assertIsInstance(email_data.subject, str)
            self.assertIsInstance(email_data.sender, str)
            self.assertIsInstance(email_data.content, str)
            self.assertIsInstance(email_data.timestamp, datetime)


if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)