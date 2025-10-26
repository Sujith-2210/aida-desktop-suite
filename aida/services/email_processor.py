"""
Email data processing pipeline for parsing, feature extraction, and normalization.
"""

import json
import email
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from email.message import EmailMessage
from email.parser import Parser
from email.policy import default

from ..models.common import EmailData


class EmailProcessor:
    """
    Handles email parsing from various formats and feature extraction.
    """

    def __init__(self):
        """Initialize the email processor."""
        self.parser = Parser(policy=default)
        self.feature_extractors = {
            "subject_keywords": self._extract_subject_keywords,
            "sender_domain": self._extract_sender_domain,
            "content_keywords": self._extract_content_keywords,
            "email_length": self._extract_email_length,
            "has_attachments": self._extract_attachment_info,
            "urgency_indicators": self._extract_urgency_indicators,
            "financial_keywords": self._extract_financial_keywords,
            "promotional_keywords": self._extract_promotional_keywords,
        }

    def parse_json_email(self, json_data: Union[str, Dict]) -> EmailData:
        """
        Parse email from JSON format.

        Args:
            json_data: JSON string or dictionary containing email data

        Returns:
            EmailData object with parsed information
        """
        if isinstance(json_data, str):
            data = json.loads(json_data)
        else:
            data = json_data

        # Extract required fields with defaults
        email_id = data.get("id", str(hash(str(data))))
        subject = data.get("subject", "")
        sender = data.get("from", data.get("sender", ""))
        recipient = data.get("to", data.get("recipient", ""))
        content = data.get("body", data.get("content", ""))

        # Parse timestamp
        timestamp_str = data.get("date", data.get("timestamp"))
        if timestamp_str:
            try:
                if isinstance(timestamp_str, str):
                    # Try common timestamp formats
                    for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"]:
                        try:
                            timestamp = datetime.strptime(timestamp_str, fmt)
                            break
                        except ValueError:
                            continue
                    else:
                        timestamp = datetime.now()
                else:
                    timestamp = datetime.fromtimestamp(timestamp_str)
            except (ValueError, TypeError):
                timestamp = datetime.now()
        else:
            timestamp = datetime.now()

        # Extract metadata
        metadata = {
            "to": data.get("to", []),
            "cc": data.get("cc", []),
            "bcc": data.get("bcc", []),
            "reply_to": data.get("reply_to"),
            "message_id": data.get("message_id"),
            "in_reply_to": data.get("in_reply_to"),
            "references": data.get("references"),
            "attachments": data.get("attachments", []),
        }

        # Preserve original metadata if it exists (for demo purposes)
        if "metadata" in data:
            original_metadata = data["metadata"]
            metadata.update(original_metadata)

        return EmailData(
            email_id=email_id,
            subject=subject,
            sender=sender,
            content=content,
            timestamp=timestamp,
            metadata=metadata,
        )

    def parse_eml_file(self, file_path: Path) -> EmailData:
        """
        Parse email from EML file format.

        Args:
            file_path: Path to the EML file

        Returns:
            EmailData object with parsed information
        """
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            msg = self.parser.parse(f)

        # Extract basic fields
        email_id = msg.get("Message-ID", str(hash(str(file_path))))
        subject = msg.get("Subject", "")
        sender = msg.get("From", "")

        # Extract content
        content = self._extract_email_content(msg)

        # Parse timestamp
        date_str = msg.get("Date")
        if date_str:
            try:
                timestamp = email.utils.parsedate_to_datetime(date_str)
            except (ValueError, TypeError):
                timestamp = datetime.now()
        else:
            timestamp = datetime.now()

        # Extract metadata
        metadata = {
            "to": self._parse_address_list(msg.get("To", "")),
            "cc": self._parse_address_list(msg.get("Cc", "")),
            "bcc": self._parse_address_list(msg.get("Bcc", "")),
            "reply_to": msg.get("Reply-To"),
            "message_id": msg.get("Message-ID"),
            "in_reply_to": msg.get("In-Reply-To"),
            "references": msg.get("References"),
            "attachments": self._extract_attachments(msg),
        }

        return EmailData(
            email_id=email_id,
            subject=subject,
            sender=sender,
            content=content,
            timestamp=timestamp,
            metadata=metadata,
        )

    def extract_features(self, email_data: EmailData) -> Dict[str, Any]:
        """
        Extract features from email data for machine learning.

        Args:
            email_data: EmailData object to extract features from

        Returns:
            Dictionary of extracted features
        """
        features = {}

        for feature_name, extractor in self.feature_extractors.items():
            try:
                features[feature_name] = extractor(email_data)
            except Exception as e:
                # Log error but continue with other features
                features[feature_name] = None

        return features

    def normalize_email_data(self, email_data: EmailData) -> EmailData:
        """
        Normalize email data for consistent processing.

        Args:
            email_data: EmailData object to normalize

        Returns:
            Normalized EmailData object
        """
        # Normalize subject
        normalized_subject = self._normalize_text(email_data.subject)

        # Normalize sender
        normalized_sender = self._normalize_email_address(email_data.sender)

        # Normalize content
        normalized_content = self._normalize_text(email_data.content)

        return EmailData(
            email_id=email_data.email_id,
            subject=normalized_subject,
            sender=normalized_sender,
            content=normalized_content,
            timestamp=email_data.timestamp,
            metadata=email_data.metadata,
        )

    def _extract_email_content(self, msg: EmailMessage) -> str:
        """Extract text content from email message."""
        content = ""

        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    payload = part.get_payload(decode=True)
                    if payload and isinstance(payload, bytes):
                        content += payload.decode("utf-8", errors="ignore")
                elif part.get_content_type() == "text/html" and not content:
                    # Use HTML as fallback if no plain text
                    payload = part.get_payload(decode=True)
                    if payload and isinstance(payload, bytes):
                        html_content = payload.decode("utf-8", errors="ignore")
                        # Simple HTML tag removal
                        content = re.sub(r"<[^>]+>", "", html_content)
        else:
            payload = msg.get_payload(decode=True)
            if payload and isinstance(payload, bytes):
                content = payload.decode("utf-8", errors="ignore")

        return content.strip()

    def _parse_address_list(self, address_str: str) -> List[str]:
        """Parse comma-separated email addresses."""
        if not address_str:
            return []

        addresses = []
        for addr in address_str.split(","):
            addr = addr.strip()
            if addr:
                addresses.append(addr)

        return addresses

    def _extract_attachments(self, msg: EmailMessage) -> List[Dict[str, str]]:
        """Extract attachment information from email message."""
        attachments = []

        for part in msg.walk():
            if part.get_content_disposition() == "attachment":
                filename = part.get_filename()
                if filename:
                    attachments.append(
                        {
                            "filename": filename,
                            "content_type": part.get_content_type(),
                            "size": len(part.get_payload(decode=True) or b""),
                        }
                    )

        return attachments

    def _normalize_text(self, text: str) -> str:
        """Normalize text content."""
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text)

        # Remove special characters but keep basic punctuation including colons
        text = re.sub(r"[^\w\s\.\!\?\,\-\:]", "", text)

        return text.strip()

    def _normalize_email_address(self, email_addr: str) -> str:
        """Normalize email address."""
        if not email_addr:
            return ""

        # Extract email from "Name <email@domain.com>" format
        match = re.search(r"<([^>]+)>", email_addr)
        if match:
            email_addr = match.group(1)

        return email_addr.lower().strip()

    # Feature extraction methods
    def _extract_subject_keywords(self, email_data: EmailData) -> List[str]:
        """Extract keywords from email subject."""
        if not email_data.subject:
            return []

        # Remove common words and extract meaningful keywords
        stop_words = {
            "re:",
            "fwd:",
            "fw:",
            "the",
            "a",
            "an",
            "and",
            "or",
            "but",
            "in",
            "on",
            "at",
            "to",
            "for",
            "of",
            "with",
            "by",
        }

        words = re.findall(r"\b\w+\b", email_data.subject.lower())
        keywords = [word for word in words if word not in stop_words and len(word) > 2]

        return keywords[:10]  # Limit to top 10 keywords

    def _extract_sender_domain(self, email_data: EmailData) -> str:
        """Extract domain from sender email address."""
        if not email_data.sender:
            return ""

        match = re.search(r"@([^>\s]+)", email_data.sender)
        return match.group(1).lower() if match else ""

    def _extract_content_keywords(self, email_data: EmailData) -> List[str]:
        """Extract keywords from email content."""
        if not email_data.content:
            return []

        # Simple keyword extraction
        words = re.findall(r"\b\w+\b", email_data.content.lower())

        # Filter out common words and short words
        stop_words = {
            "the",
            "a",
            "an",
            "and",
            "or",
            "but",
            "in",
            "on",
            "at",
            "to",
            "for",
            "of",
            "with",
            "by",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "have",
            "has",
            "had",
            "do",
            "does",
            "did",
            "will",
            "would",
            "could",
            "should",
            "may",
            "might",
            "can",
            "this",
            "that",
            "these",
            "those",
        }

        keywords = [word for word in words if word not in stop_words and len(word) > 3]

        # Get word frequency and return top keywords
        word_freq: dict[str, int] = {}
        for word in keywords:
            word_freq[word] = word_freq.get(word, 0) + 1

        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:20]]  # Top 20 keywords

    def _extract_email_length(self, email_data: EmailData) -> int:
        """Extract email content length."""
        return len(email_data.content) if email_data.content else 0

    def _extract_attachment_info(self, email_data: EmailData) -> bool:
        """Check if email has attachments."""
        attachments = email_data.metadata.get("attachments", [])
        return len(attachments) > 0

    def _extract_urgency_indicators(self, email_data: EmailData) -> List[str]:
        """Extract urgency indicators from email."""
        urgency_keywords = [
            "urgent",
            "asap",
            "immediate",
            "emergency",
            "critical",
            "important",
            "priority",
            "deadline",
            "rush",
        ]

        text = f"{email_data.subject} {email_data.content}".lower()
        found_indicators = []

        for keyword in urgency_keywords:
            if keyword in text:
                found_indicators.append(keyword)

        return found_indicators

    def _extract_financial_keywords(self, email_data: EmailData) -> List[str]:
        """Extract financial-related keywords."""
        financial_keywords = [
            "payment",
            "invoice",
            "bill",
            "bank",
            "account",
            "transaction",
            "money",
            "dollar",
            "credit",
            "debit",
            "balance",
            "statement",
            "finance",
            "loan",
            "mortgage",
            "insurance",
        ]

        text = f"{email_data.subject} {email_data.content}".lower()
        found_keywords = []

        for keyword in financial_keywords:
            if keyword in text:
                found_keywords.append(keyword)

        return found_keywords

    def _extract_promotional_keywords(self, email_data: EmailData) -> List[str]:
        """Extract promotional/marketing keywords."""
        promo_keywords = [
            "sale",
            "discount",
            "offer",
            "deal",
            "promotion",
            "coupon",
            "free",
            "limited",
            "exclusive",
            "newsletter",
            "unsubscribe",
            "marketing",
            "advertisement",
        ]

        text = f"{email_data.subject} {email_data.content}".lower()
        found_keywords = []

        for keyword in promo_keywords:
            if keyword in text:
                found_keywords.append(keyword)

        return found_keywords


class EmailBatchProcessor:
    """
    Handles batch processing of multiple emails from various sources.
    """

    def __init__(self):
        """Initialize the batch processor."""
        self.processor = EmailProcessor()

    def process_json_file(self, file_path: Path) -> List[EmailData]:
        """
        Process emails from a JSON file.

        Args:
            file_path: Path to JSON file containing email data

        Returns:
            List of EmailData objects
        """
        emails = []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Handle different JSON structures
            if isinstance(data, list):
                # Array of emails
                for email_json in data:
                    try:
                        email_data = self.processor.parse_json_email(email_json)
                        emails.append(email_data)
                    except Exception as e:
                        # Log error but continue processing
                        continue
            elif isinstance(data, dict):
                # Single email or emails under a key
                if "emails" in data:
                    for email_json in data["emails"]:
                        try:
                            email_data = self.processor.parse_json_email(email_json)
                            emails.append(email_data)
                        except Exception as e:
                            continue
                else:
                    # Single email
                    try:
                        email_data = self.processor.parse_json_email(data)
                        emails.append(email_data)
                    except Exception as e:
                        pass

        except Exception as e:
            # Return empty list if file processing fails
            pass

        return emails

    def process_eml_directory(self, directory_path: Path) -> List[EmailData]:
        """
        Process all EML files in a directory.

        Args:
            directory_path: Path to directory containing EML files

        Returns:
            List of EmailData objects
        """
        emails: list[EmailData] = []

        if not directory_path.exists() or not directory_path.is_dir():
            return emails

        for eml_file in directory_path.glob("*.eml"):
            try:
                email_data = self.processor.parse_eml_file(eml_file)
                emails.append(email_data)
            except Exception as e:
                # Log error but continue processing
                continue

        return emails

    def extract_batch_features(self, emails: List[EmailData]) -> List[Dict[str, Any]]:
        """
        Extract features from a batch of emails.

        Args:
            emails: List of EmailData objects

        Returns:
            List of feature dictionaries
        """
        features_list = []

        for email_data in emails:
            try:
                features = self.processor.extract_features(email_data)
                features["email_id"] = email_data.email_id
                features_list.append(features)
            except Exception as e:
                # Skip emails that fail feature extraction
                continue

        return features_list

    def normalize_batch(self, emails: List[EmailData]) -> List[EmailData]:
        """
        Normalize a batch of emails.

        Args:
            emails: List of EmailData objects to normalize

        Returns:
            List of normalized EmailData objects
        """
        normalized_emails = []

        for email_data in emails:
            try:
                normalized = self.processor.normalize_email_data(email_data)
                normalized_emails.append(normalized)
            except Exception as e:
                # Skip emails that fail normalization
                continue

        return normalized_emails
