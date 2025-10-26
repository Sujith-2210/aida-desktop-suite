"""
Naive Bayes email classification system using scikit-learn.
"""

import pickle
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
)
import joblib

from ..models.common import (
    EmailData,
    LabeledEmail,
    ModelMetrics,
    EmailClassificationResult,
    EMAIL_CATEGORIES,
)


class EmailFeatureExtractor:
    """
    Extracts and transforms email features for machine learning.
    """

    def __init__(self):
        """Initialize the feature extractor."""
        self.text_vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,  # Allow single occurrences for small datasets
            max_df=0.95,
        )
        self.is_fitted = False

    def fit_transform(self, emails: List[EmailData]) -> np.ndarray:
        """
        Fit the feature extractor and transform emails to feature vectors.

        Args:
            emails: List of EmailData objects for training

        Returns:
            Feature matrix as numpy array
        """
        # Combine subject and content for text features
        text_data = []
        for email in emails:
            combined_text = f"{email.subject} {email.content}"
            text_data.append(combined_text)

        # Fit and transform text features
        text_features = self.text_vectorizer.fit_transform(text_data)

        # Extract additional features
        additional_features = self._extract_additional_features(emails)

        # Combine text and additional features
        if additional_features.shape[1] > 0:
            features = np.hstack([text_features.toarray(), additional_features])
        else:
            features = text_features.toarray()

        self.is_fitted = True
        return features

    def transform(self, emails: List[EmailData]) -> np.ndarray:
        """
        Transform emails to feature vectors using fitted extractor.

        Args:
            emails: List of EmailData objects to transform

        Returns:
            Feature matrix as numpy array
        """
        if not self.is_fitted:
            raise ValueError("Feature extractor must be fitted before transform")

        # Combine subject and content for text features
        text_data = []
        for email in emails:
            combined_text = f"{email.subject} {email.content}"
            text_data.append(combined_text)

        # Transform text features
        text_features = self.text_vectorizer.transform(text_data)

        # Extract additional features
        additional_features = self._extract_additional_features(emails)

        # Combine text and additional features
        if additional_features.shape[1] > 0:
            features = np.hstack([text_features.toarray(), additional_features])
        else:
            features = text_features.toarray()

        return features

    def _extract_additional_features(self, emails: List[EmailData]) -> np.ndarray:
        """
        Extract additional non-text features from emails.

        Args:
            emails: List of EmailData objects

        Returns:
            Additional features as numpy array
        """
        features = []

        for email in emails:
            email_features = []

            # Email length features
            subject_length = len(email.subject) if email.subject else 0
            content_length = len(email.content) if email.content else 0
            email_features.extend([subject_length, content_length])

            # Sender domain features
            sender_domain = self._extract_domain(email.sender)
            is_common_domain = (
                1
                if sender_domain
                in ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com"]
                else 0
            )
            email_features.append(is_common_domain)

            # Time-based features
            hour_of_day = email.timestamp.hour if email.timestamp else 12
            is_weekend = 1 if email.timestamp and email.timestamp.weekday() >= 5 else 0
            email_features.extend([hour_of_day, is_weekend])

            # Attachment features
            has_attachments = (
                1 if email.metadata and email.metadata.get("attachments") else 0
            )
            email_features.append(has_attachments)

            # Keyword-based features
            text = f"{email.subject} {email.content}".lower()

            # Financial keywords
            financial_keywords = [
                "payment",
                "invoice",
                "bill",
                "bank",
                "account",
                "money",
                "dollar",
            ]
            has_financial = (
                1 if any(keyword in text for keyword in financial_keywords) else 0
            )
            email_features.append(has_financial)

            # Promotional keywords
            promo_keywords = [
                "sale",
                "discount",
                "offer",
                "deal",
                "free",
                "limited",
                "exclusive",
            ]
            has_promotional = (
                1 if any(keyword in text for keyword in promo_keywords) else 0
            )
            email_features.append(has_promotional)

            # Urgency keywords
            urgency_keywords = ["urgent", "asap", "immediate", "important", "deadline"]
            has_urgency = (
                1 if any(keyword in text for keyword in urgency_keywords) else 0
            )
            email_features.append(has_urgency)

            # Personal keywords
            personal_keywords = [
                "family",
                "friend",
                "personal",
                "birthday",
                "vacation",
                "wedding",
            ]
            has_personal = (
                1 if any(keyword in text for keyword in personal_keywords) else 0
            )
            email_features.append(has_personal)

            features.append(email_features)

        return np.array(features, dtype=float)

    def _extract_domain(self, email_address: str) -> str:
        """Extract domain from email address."""
        if not email_address or "@" not in email_address:
            return ""

        return email_address.split("@")[-1].lower()


class NaiveBayesEmailClassifier:
    """
    Naive Bayes classifier for email categorization.
    """

    def __init__(self, categories: Optional[List[str]] = None):
        """
        Initialize the classifier.

        Args:
            categories: List of email categories. Defaults to EMAIL_CATEGORIES.
        """
        self.categories = categories or EMAIL_CATEGORIES.copy()
        self.feature_extractor = EmailFeatureExtractor()
        self.classifier = MultinomialNB(alpha=1.0)
        self.is_trained = False
        self.model_metrics: Optional[ModelMetrics] = None

    def train(self, labeled_emails: List[LabeledEmail]) -> ModelMetrics:
        """
        Train the classifier with labeled email data.

        Args:
            labeled_emails: List of LabeledEmail objects for training

        Returns:
            ModelMetrics object with training results
        """
        start_time = datetime.now()

        # Extract emails and labels
        emails = [le.email_data for le in labeled_emails]
        labels = [le.true_category for le in labeled_emails]

        # Validate categories
        unique_labels = set(labels)
        invalid_labels = unique_labels - set(self.categories)
        if invalid_labels:
            raise ValueError(f"Invalid categories found: {invalid_labels}")

        # Extract features
        X = self.feature_extractor.fit_transform(emails)
        y = np.array(labels)

        # Split data for validation only if we have enough samples
        if len(X) >= 10:  # Need at least 10 samples for meaningful split
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
        else:
            # For small datasets, use all data for training and testing
            X_train, X_test, y_train, y_test = X, X, y, y

        # Train the classifier
        self.classifier.fit(X_train, y_train)

        # Evaluate on test set
        y_pred = self.classifier.predict(X_test)

        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average="weighted", zero_division=0
        )
        conf_matrix = confusion_matrix(y_test, y_pred, labels=self.categories)

        # Calculate training time
        training_time = (datetime.now() - start_time).total_seconds()

        # Create metrics object
        self.model_metrics = ModelMetrics(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            confusion_matrix=conf_matrix.tolist(),
            training_time=training_time,
        )

        self.is_trained = True
        return self.model_metrics

    def predict(self, emails: List[EmailData]) -> List[EmailClassificationResult]:
        """
        Predict categories for a list of emails.

        Args:
            emails: List of EmailData objects to classify

        Returns:
            List of EmailClassificationResult objects
        """
        if not self.is_trained:
            raise ValueError("Classifier must be trained before prediction")

        # Extract features
        X = self.feature_extractor.transform(emails)

        # Get predictions and probabilities
        predictions = self.classifier.predict(X)
        probabilities = self.classifier.predict_proba(X)

        # Create results
        results = []
        for i, email in enumerate(emails):
            # Get confidence score (max probability)
            confidence = float(np.max(probabilities[i]))

            # Get feature weights (simplified)
            feature_weights = self._get_feature_weights(X[i])

            result = EmailClassificationResult(
                email_id=email.email_id,
                predicted_category=predictions[i],
                confidence_score=confidence,
                feature_weights=feature_weights,
            )
            results.append(result)

        return results

    def predict_single(self, email: EmailData) -> EmailClassificationResult:
        """
        Predict category for a single email.

        Args:
            email: EmailData object to classify

        Returns:
            EmailClassificationResult object
        """
        results = self.predict([email])
        return results[0]

    def cross_validate(
        self, labeled_emails: List[LabeledEmail], cv_folds: int = 5
    ) -> Dict[str, float]:
        """
        Perform cross-validation on the classifier.

        Args:
            labeled_emails: List of LabeledEmail objects
            cv_folds: Number of cross-validation folds

        Returns:
            Dictionary with cross-validation scores
        """
        # Extract emails and labels
        emails = [le.email_data for le in labeled_emails]
        labels = [le.true_category for le in labeled_emails]

        # Extract features
        X = self.feature_extractor.fit_transform(emails)
        y = np.array(labels)

        # Perform cross-validation
        cv_scores = cross_val_score(
            self.classifier, X, y, cv=cv_folds, scoring="accuracy"
        )

        return {
            "mean_accuracy": float(np.mean(cv_scores)),
            "std_accuracy": float(np.std(cv_scores)),
            "min_accuracy": float(np.min(cv_scores)),
            "max_accuracy": float(np.max(cv_scores)),
        }

    def get_feature_importance(
        self, top_n: int = 20
    ) -> Dict[str, List[Tuple[str, float]]]:
        """
        Get feature importance for each category.

        Args:
            top_n: Number of top features to return per category

        Returns:
            Dictionary mapping categories to top features
        """
        if not self.is_trained:
            raise ValueError(
                "Classifier must be trained before getting feature importance"
            )

        feature_names = self.feature_extractor.text_vectorizer.get_feature_names_out()

        # Add names for additional features
        additional_feature_names = [
            "subject_length",
            "content_length",
            "is_common_domain",
            "hour_of_day",
            "is_weekend",
            "has_attachments",
            "has_financial",
            "has_promotional",
            "has_urgency",
            "has_personal",
        ]

        all_feature_names = list(feature_names) + additional_feature_names

        importance_by_category = {}

        for i, category in enumerate(self.categories):
            if i < len(self.classifier.feature_log_prob_):
                # Get log probabilities for this category
                log_probs = self.classifier.feature_log_prob_[i]

                # Get top features
                top_indices = np.argsort(log_probs)[-top_n:][::-1]
                top_features = [
                    (all_feature_names[idx], float(log_probs[idx]))
                    for idx in top_indices
                    if idx < len(all_feature_names)
                ]

                importance_by_category[category] = top_features

        return importance_by_category

    def _get_feature_weights(self, feature_vector: np.ndarray) -> Dict[str, float]:
        """
        Get simplified feature weights for a single prediction.

        Args:
            feature_vector: Feature vector for a single email

        Returns:
            Dictionary of feature weights
        """
        # This is a simplified version - in practice, you might want more sophisticated feature attribution
        weights = {}

        # Get non-zero features and their weights
        non_zero_indices = np.nonzero(feature_vector)[0]

        if len(non_zero_indices) > 0:
            # Get top contributing features
            top_indices = non_zero_indices[:10]  # Limit to top 10

            feature_names = (
                self.feature_extractor.text_vectorizer.get_feature_names_out()
            )
            additional_names = [
                "subject_length",
                "content_length",
                "is_common_domain",
                "hour_of_day",
                "is_weekend",
                "has_attachments",
                "has_financial",
                "has_promotional",
                "has_urgency",
                "has_personal",
            ]

            all_names = list(feature_names) + additional_names

            for idx in top_indices:
                if idx < len(all_names):
                    weights[all_names[idx]] = float(feature_vector[idx])

        return weights


class ModelPersistence:
    """
    Handles saving and loading of trained models.
    """

    @staticmethod
    def save_model(classifier: NaiveBayesEmailClassifier, file_path: Path) -> bool:
        """
        Save trained classifier to file.

        Args:
            classifier: Trained NaiveBayesEmailClassifier
            file_path: Path to save the model

        Returns:
            True if successful, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)

            # Save using joblib for better sklearn compatibility
            model_data = {
                "classifier": classifier.classifier,
                "feature_extractor": classifier.feature_extractor,
                "categories": classifier.categories,
                "is_trained": classifier.is_trained,
                "model_metrics": classifier.model_metrics,
            }

            joblib.dump(model_data, file_path)
            return True

        except Exception as e:
            return False

    @staticmethod
    def load_model(file_path: Path) -> Optional[NaiveBayesEmailClassifier]:
        """
        Load trained classifier from file.

        Args:
            file_path: Path to the saved model

        Returns:
            Loaded NaiveBayesEmailClassifier or None if failed
        """
        try:
            if not file_path.exists():
                return None

            # Load using joblib
            model_data = joblib.load(file_path)

            # Reconstruct classifier
            classifier = NaiveBayesEmailClassifier(categories=model_data["categories"])
            classifier.classifier = model_data["classifier"]
            classifier.feature_extractor = model_data["feature_extractor"]
            classifier.is_trained = model_data["is_trained"]
            classifier.model_metrics = model_data["model_metrics"]

            return classifier

        except Exception as e:
            return None

    @staticmethod
    def save_training_data(labeled_emails: List[LabeledEmail], file_path: Path) -> bool:
        """
        Save training data to file.

        Args:
            labeled_emails: List of LabeledEmail objects
            file_path: Path to save the training data

        Returns:
            True if successful, False otherwise
        """
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)

            with open(file_path, "wb") as f:
                pickle.dump(labeled_emails, f)

            return True

        except Exception as e:
            return False

    @staticmethod
    def load_training_data(file_path: Path) -> Optional[List[LabeledEmail]]:
        """
        Load training data from file.

        Args:
            file_path: Path to the saved training data

        Returns:
            List of LabeledEmail objects or None if failed
        """
        try:
            if not file_path.exists():
                return None

            with open(file_path, "rb") as f:
                labeled_emails = pickle.load(f)

            return labeled_emails

        except Exception as e:
            return None


class TrainingDataGenerator:
    """
    Generates synthetic training data for testing and initial model training.
    """

    @staticmethod
    def generate_sample_data(num_samples_per_category: int = 50) -> List[LabeledEmail]:
        """
        Generate sample training data for each category.

        Args:
            num_samples_per_category: Number of samples to generate per category

        Returns:
            List of LabeledEmail objects
        """
        labeled_emails = []

        # Sample data templates for each category
        templates = {
            "Work": [
                (
                    "Meeting reminder: Project review tomorrow",
                    "Hi team, just a reminder about our project review meeting tomorrow at 2 PM. Please prepare your status updates.",
                ),
                (
                    "Q3 Budget Report",
                    "Please find attached the Q3 budget report for your review. Let me know if you have any questions.",
                ),
                (
                    "Action items from today's standup",
                    "Here are the action items from today's standup meeting. Please update your tasks accordingly.",
                ),
                (
                    "Client presentation feedback",
                    "The client loved our presentation! They want to move forward with the proposal. Great work everyone.",
                ),
                (
                    "Code review request",
                    "Could you please review my pull request for the new feature? It's ready for testing.",
                ),
            ],
            "Finance": [
                (
                    "Your monthly statement is ready",
                    "Your account statement for this month is now available. You can view it in your online banking portal.",
                ),
                (
                    "Payment confirmation",
                    "We have received your payment of $150.00. Thank you for your business.",
                ),
                (
                    "Invoice #12345",
                    "Please find attached invoice #12345 for services rendered. Payment is due within 30 days.",
                ),
                (
                    "Credit card alert",
                    "A transaction of $89.99 was made on your credit card ending in 1234 at Amazon.com.",
                ),
                (
                    "Investment portfolio update",
                    "Your investment portfolio has gained 2.5% this month. View your detailed report online.",
                ),
            ],
            "Promotions": [
                (
                    "50% off everything - Limited time!",
                    "Don't miss out on our biggest sale of the year! Get 50% off all items. Use code SAVE50 at checkout.",
                ),
                (
                    "Weekly newsletter",
                    "Check out this week's featured products and exclusive deals just for our subscribers.",
                ),
                (
                    "Flash sale ends tonight!",
                    "Hurry! Our flash sale ends at midnight. Save up to 70% on selected items.",
                ),
                (
                    "New arrivals just for you",
                    "We've got new products that we think you'll love. Browse our latest collection now.",
                ),
                (
                    "Exclusive member discount",
                    "As a valued member, enjoy an exclusive 25% discount on your next purchase.",
                ),
            ],
            "Personal": [
                (
                    "Happy Birthday!",
                    "Wishing you a very happy birthday! Hope you have a wonderful day filled with joy and celebration.",
                ),
                (
                    "Family reunion planning",
                    "Hi everyone, let's start planning for our annual family reunion. What dates work best for everyone?",
                ),
                (
                    "Wedding invitation",
                    "You're invited to celebrate our wedding! Save the date: June 15th, 2024. Formal invitation to follow.",
                ),
                (
                    "Vacation photos",
                    "Just got back from our amazing trip to Hawaii! Sharing some photos from our adventures.",
                ),
                (
                    "Dinner plans this weekend",
                    "Want to grab dinner this weekend? I found a great new restaurant we should try.",
                ),
            ],
            "Spam": [
                (
                    "You've won $1,000,000!",
                    "Congratulations! You've won our lottery! Click here to claim your prize now! Act fast!",
                ),
                (
                    "Urgent: Verify your account",
                    "Your account will be suspended unless you verify your information immediately. Click here now.",
                ),
                (
                    "Make money from home",
                    "Earn $5000 per week working from home! No experience required. Start today!",
                ),
                (
                    "Free iPhone giveaway",
                    "Get a free iPhone 15! Limited time offer. Click here to claim yours before it's too late!",
                ),
                (
                    "Enlarge your... savings account",
                    "Special offer to increase your savings with our amazing investment opportunity!",
                ),
            ],
        }

        # Generate samples for each category
        for category, category_templates in templates.items():
            for i in range(num_samples_per_category):
                # Cycle through templates
                template_idx = i % len(category_templates)
                subject, content = category_templates[template_idx]

                # Add some variation
                if i > 0:
                    subject = f"{subject} - Variation {i}"
                    content = f"{content} Additional context for variation {i}."

                # Create email data
                email_data = EmailData(
                    email_id=f"{category.lower()}_{i}",
                    subject=subject,
                    sender=f"sender{i}@example.com",
                    content=content,
                    timestamp=datetime.now(),
                    metadata={},
                )

                # Create labeled email
                labeled_email = LabeledEmail(
                    email_data=email_data, true_category=category
                )

                labeled_emails.append(labeled_email)

        return labeled_emails
