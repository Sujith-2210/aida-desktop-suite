"""
Common data models and structures for AIDA system.
"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum


class NotificationType(Enum):
    """Types of notifications in the system."""

    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"


class FileCategory(Enum):
    """File categories for organization."""

    IMAGES = "Images"
    DOCUMENTS = "Documents"
    AUDIO = "Audio"
    VIDEOS = "Videos"
    CODE = "Code"
    ARCHIVES = "Archives"
    OTHER = "Other"


@dataclass
class UserAction:
    """Represents a user action in the system."""

    action_type: str
    parameters: Dict[str, Any]
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class FileOrganizationResult:
    """Result of file organization operation."""

    source_path: Path
    organized_files: Dict[str, List[Path]]
    failed_operations: List[Tuple[Path, str]]
    total_files_processed: int
    execution_time: float
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class CleanupResult:
    """Result of system cleanup operation."""

    directories_cleaned: List[Path]
    files_removed: int
    space_freed_mb: float
    failed_operations: List[Tuple[Path, str]]
    execution_time: float
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class KnowledgeResult:
    """Result of knowledge base query."""

    question: str
    answer: str
    confidence_score: float
    source_category: str
    related_entries: List[str]
    execution_time: float
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class EmailData:
    """Email data structure."""

    email_id: str
    subject: str
    sender: str
    content: str
    timestamp: datetime
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class EmailClassificationResult:
    """Result of email classification."""

    email_id: str
    predicted_category: str
    confidence_score: float
    feature_weights: Dict[str, float]
    processing_timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.processing_timestamp is None:
            self.processing_timestamp = datetime.now()


@dataclass
class LabeledEmail:
    """Labeled email for training purposes."""

    email_data: EmailData
    true_category: str


@dataclass
class ModelMetrics:
    """Machine learning model performance metrics."""

    accuracy: float
    precision: float
    recall: float
    f1_score: float
    confusion_matrix: List[List[int]]
    training_time: float
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class CleanupSchedule:
    """Schedule configuration for cleanup operations."""

    frequency: str  # "daily", "weekly", "monthly"
    time_of_day: str  # "HH:MM" format
    enabled: bool = True
    max_file_age_days: int = 30
    min_file_size_mb: float = 0.0


@dataclass
class OrganizationResult:
    """Detailed result of file organization operation."""

    success: bool
    message: str
    files_moved: int
    categories_created: List[str]
    errors: List[str]
    execution_time: float
    timestamp: Optional[datetime] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


# File type mappings for categorization
CATEGORY_MAPPINGS = {
    FileCategory.IMAGES: [
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".svg",
        ".bmp",
        ".webp",
        ".tiff",
        ".ico",
    ],
    FileCategory.DOCUMENTS: [
        ".pdf",
        ".doc",
        ".docx",
        ".txt",
        ".rtf",
        ".odt",
        ".ppt",
        ".pptx",
        ".xls",
        ".xlsx",
        ".csv",
    ],
    FileCategory.AUDIO: [".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg", ".wma"],
    FileCategory.VIDEOS: [
        ".mp4",
        ".avi",
        ".mkv",
        ".mov",
        ".wmv",
        ".flv",
        ".webm",
        ".m4v",
    ],
    FileCategory.CODE: [
        ".py",
        ".cpp",
        ".c",
        ".h",
        ".java",
        ".html",
        ".css",
        ".js",
        ".ts",
        ".php",
        ".rb",
        ".go",
        ".rs",
    ],
    FileCategory.ARCHIVES: [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
}

# Email classification categories
EMAIL_CATEGORIES = ["Work", "Finance", "Promotions", "Personal", "Spam"]
