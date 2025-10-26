# AIDA Desktop Assistant Suite - API Reference

## Table of Contents
1. [Base Agent Interface](#base-agent-interface)
2. [Desktop Automation Agent API](#desktop-automation-agent-api)
3. [Knowledge Base Agent API](#knowledge-base-agent-api)
4. [Email Sorting Agent API](#email-sorting-agent-api)
5. [Service Layer APIs](#service-layer-apis)
6. [Data Models](#data-models)
7. [Configuration Schemas](#configuration-schemas)
8. [Error Handling](#error-handling)

## Base Agent Interface

All agents in AIDA inherit from the `BaseAgent` class, providing a consistent interface for agent management and execution.

### BaseAgent

```python
class BaseAgent(ABC):
    """Abstract base class for all AIDA agents"""
    
    def __init__(self, agent_id: str, config: AgentConfig):
        """
        Initialize the agent with configuration
        
        Args:
            agent_id: Unique identifier for the agent
            config: Agent configuration object
        """
```

#### Methods

##### `execute_task(task_type: str, parameters: Dict[str, Any]) -> Any`

Execute a specific task with given parameters.

**Parameters:**
- `task_type` (str): Type of task to execute
- `parameters` (Dict[str, Any]): Task-specific parameters

**Returns:**
- Task execution result (type varies by task)

**Raises:**
- `ValueError`: If task_type is not supported
- `AgentExecutionError`: If task execution fails

**Example:**
```python
result = agent.execute_task("organize_files", {
    "source_path": "/home/user/Downloads",
    "target_path": "/home/user/Organized"
})
```

##### `get_status() -> AgentStatus`

Get current agent status and operation information.

**Returns:**
- `AgentStatus`: Current status object

**Example:**
```python
status = agent.get_status()
print(f"Agent {status.agent_id} is {status.status}")
```

##### `validate_config() -> bool`

Validate agent configuration parameters.

**Returns:**
- `bool`: True if configuration is valid

##### `cleanup() -> None`

Clean up agent resources and connections.

## Desktop Automation Agent API

The Desktop Automation Agent provides file organization and system cleanup functionality.

### DesktopAutomationAgent

```python
class DesktopAutomationAgent(BaseAgent):
    """Agent for desktop file management and system cleanup"""
```

#### Task Types

##### `organize_files`

Organize files in a directory by type into categorized subdirectories.

**Parameters:**
```python
{
    "source_path": str,           # Source directory path
    "target_path": str,           # Target organization path
    "create_subdirs": bool,       # Create category subdirectories
    "move_files": bool,           # Move vs copy files
    "file_filters": List[str]     # Optional file extension filters
}
```

**Returns:**
```python
FileOrganizationResult(
    source_path=Path,
    organized_files=Dict[str, List[Path]],
    failed_operations=List[Tuple[Path, str]],
    total_files_processed=int,
    execution_time=float
)
```

**Example:**
```python
result = agent.execute_task("organize_files", {
    "source_path": "/home/user/Downloads",
    "target_path": "/home/user/Organized",
    "create_subdirs": True,
    "move_files": True
})

print(f"Organized {result.total_files_processed} files")
for category, files in result.organized_files.items():
    print(f"{category}: {len(files)} files")
```

##### `cleanup_system`

Clean temporary files and system caches.

**Parameters:**
```python
{
    "temp_directories": List[str],    # Directories to clean
    "max_age_days": int,             # Maximum file age in days
    "min_size_mb": float,            # Minimum file size to consider
    "dry_run": bool,                 # Preview mode without deletion
    "exclude_patterns": List[str]     # File patterns to exclude
}
```

**Returns:**
```python
CleanupResult(
    directories_processed=List[Path],
    files_deleted=List[Path],
    space_freed_mb=float,
    errors=List[Tuple[Path, str]],
    execution_time=float
)
```

**Example:**
```python
result = agent.execute_task("cleanup_system", {
    "temp_directories": ["/tmp", "/var/tmp"],
    "max_age_days": 7,
    "min_size_mb": 0.1,
    "dry_run": False
})

print(f"Freed {result.space_freed_mb:.2f} MB")
```

##### `get_file_category`

Determine the category of a specific file.

**Parameters:**
```python
{
    "file_path": str,                # Path to file
    "custom_mappings": Dict[str, str] # Optional custom category mappings
}
```

**Returns:**
```python
FileCategoryResult(
    file_path=Path,
    category=str,
    confidence=float,
    detected_type=str
)
```

#### Configuration

```python
@dataclass
class DesktopAgentConfig:
    default_organization_path: Path
    temp_directories: List[Path]
    file_extensions_override: Dict[str, str]
    auto_organize_downloads: bool = True
    cleanup_schedule: str = "manual"
    max_file_size_mb: int = 1000
```

## Knowledge Base Agent API

The Knowledge Base Agent provides local knowledge storage and retrieval functionality.

### KnowledgeBaseAgent

```python
class KnowledgeBaseAgent(BaseAgent):
    """Agent for local knowledge management and querying"""
```

#### Task Types

##### `query_knowledge`

Search the knowledge base for relevant information.

**Parameters:**
```python
{
    "question": str,              # User question
    "max_results": int,           # Maximum results to return
    "min_confidence": float,      # Minimum confidence threshold
    "category_filter": str,       # Optional category filter
    "fuzzy_matching": bool        # Enable fuzzy text matching
}
```

**Returns:**
```python
KnowledgeQueryResult(
    question=str,
    results=List[KnowledgeEntry],
    total_matches=int,
    execution_time=float
)
```

**Example:**
```python
result = agent.execute_task("query_knowledge", {
    "question": "How do I reset my password?",
    "max_results": 5,
    "min_confidence": 0.6,
    "fuzzy_matching": True
})

for entry in result.results:
    print(f"Q: {entry.question}")
    print(f"A: {entry.answer}")
    print(f"Confidence: {entry.confidence:.2f}")
```

##### `add_knowledge_entry`

Add a new question-answer pair to the knowledge base.

**Parameters:**
```python
{
    "question": str,              # Question text
    "answer": str,                # Answer text
    "category": str,              # Entry category
    "keywords": List[str],        # Optional keywords
    "metadata": Dict[str, Any]    # Additional metadata
}
```

**Returns:**
```python
KnowledgeEntryResult(
    entry_id=int,
    success=bool,
    message=str
)
```

##### `update_knowledge_entry`

Update an existing knowledge entry.

**Parameters:**
```python
{
    "entry_id": int,              # Entry ID to update
    "question": str,              # Updated question
    "answer": str,                # Updated answer
    "category": str,              # Updated category
    "keywords": List[str]         # Updated keywords
}
```

##### `delete_knowledge_entry`

Remove a knowledge entry from the database.

**Parameters:**
```python
{
    "entry_id": int               # Entry ID to delete
}
```

##### `get_knowledge_categories`

Retrieve all available knowledge categories.

**Returns:**
```python
List[str]  # List of category names
```

#### Configuration

```python
@dataclass
class KnowledgeAgentConfig:
    database_path: Path
    search_sensitivity: float = 0.7
    max_results_per_query: int = 10
    enable_auto_backup: bool = True
    backup_interval_hours: int = 24
```

## Email Sorting Agent API

The Email Sorting Agent provides machine learning-based email classification.

### EmailSortingAgent

```python
class EmailSortingAgent(BaseAgent):
    """Agent for email classification and sorting"""
```

#### Task Types

##### `classify_emails`

Classify a batch of emails into categories.

**Parameters:**
```python
{
    "email_data": List[EmailData],    # Email objects to classify
    "confidence_threshold": float,    # Minimum confidence for classification
    "batch_size": int,               # Processing batch size
    "save_results": bool             # Save results to file
}
```

**Returns:**
```python
EmailClassificationResult(
    total_emails=int,
    classifications=List[EmailClassification],
    category_counts=Dict[str, int],
    average_confidence=float,
    execution_time=float
)
```

**Example:**
```python
emails = load_emails_from_file("emails.json")
result = agent.execute_task("classify_emails", {
    "email_data": emails,
    "confidence_threshold": 0.8,
    "batch_size": 50,
    "save_results": True
})

print(f"Classified {result.total_emails} emails")
for category, count in result.category_counts.items():
    print(f"{category}: {count} emails")
```

##### `train_model`

Train the classification model with labeled data.

**Parameters:**
```python
{
    "training_data": List[LabeledEmail],  # Labeled training examples
    "validation_split": float,           # Validation data percentage
    "model_params": Dict[str, Any],      # Model hyperparameters
    "save_model": bool                   # Save trained model
}
```

**Returns:**
```python
ModelTrainingResult(
    accuracy=float,
    precision=Dict[str, float],
    recall=Dict[str, float],
    f1_score=Dict[str, float],
    confusion_matrix=List[List[int]],
    training_time=float
)
```

##### `load_emails_from_file`

Load emails from various file formats.

**Parameters:**
```python
{
    "file_path": str,             # Path to email file
    "file_format": str,           # Format: "json", "eml", "mbox"
    "encoding": str,              # File encoding
    "max_emails": int             # Maximum emails to load
}
```

**Returns:**
```python
EmailLoadResult(
    emails=List[EmailData],
    total_loaded=int,
    errors=List[str],
    file_format_detected=str
)
```

##### `export_classification_results`

Export classification results to file.

**Parameters:**
```python
{
    "results": List[EmailClassification],  # Classification results
    "output_path": str,                   # Output file path
    "format": str,                        # Export format: "csv", "json", "xlsx"
    "include_metadata": bool              # Include email metadata
}
```

#### Configuration

```python
@dataclass
class EmailAgentConfig:
    model_path: Path
    confidence_threshold: float = 0.8
    supported_categories: List[str] = field(default_factory=lambda: [
        "Work", "Personal", "Finance", "Promotions", "Spam"
    ])
    max_email_size_mb: int = 10
    enable_preprocessing: bool = True
```

## Service Layer APIs

### FileCategorizerService

```python
class FileCategorizerService:
    """Service for intelligent file categorization"""
    
    def categorize_file(self, file_path: Path) -> FileCategory:
        """Determine file category based on extension and content"""
    
    def get_category_mappings(self) -> Dict[str, List[str]]:
        """Get current file extension to category mappings"""
    
    def add_custom_mapping(self, category: str, extensions: List[str]) -> None:
        """Add custom file extension mappings"""
```

### DatabaseService

```python
class DatabaseService:
    """Service for SQLite database operations"""
    
    def execute_query(self, query: str, params: Tuple = ()) -> List[Dict]:
        """Execute SQL query and return results"""
    
    def insert_record(self, table: str, data: Dict[str, Any]) -> int:
        """Insert record and return ID"""
    
    def update_record(self, table: str, record_id: int, data: Dict[str, Any]) -> bool:
        """Update existing record"""
    
    def delete_record(self, table: str, record_id: int) -> bool:
        """Delete record by ID"""
```

### QueryProcessorService

```python
class QueryProcessorService:
    """Service for natural language query processing"""
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity score"""
    
    def preprocess_query(self, query: str) -> str:
        """Clean and normalize query text"""
```

## Data Models

### Core Models

```python
@dataclass
class AgentStatus:
    agent_id: str
    status: Literal['idle', 'processing', 'error', 'completed']
    current_operation: Optional[str]
    progress_percentage: float
    last_update: datetime

@dataclass
class FileOrganizationResult:
    source_path: Path
    organized_files: Dict[str, List[Path]]
    failed_operations: List[Tuple[Path, str]]
    total_files_processed: int
    execution_time: float

@dataclass
class KnowledgeEntry:
    id: int
    question: str
    answer: str
    category: str
    keywords: List[str]
    confidence: float
    created_at: datetime
    updated_at: datetime

@dataclass
class EmailData:
    id: str
    subject: str
    sender: str
    recipient: str
    content: str
    timestamp: datetime
    metadata: Dict[str, Any]

@dataclass
class EmailClassification:
    email_id: str
    predicted_category: str
    confidence_score: float
    feature_weights: Dict[str, float]
    processing_timestamp: datetime
```

### Result Models

```python
@dataclass
class CleanupResult:
    directories_processed: List[Path]
    files_deleted: List[Path]
    space_freed_mb: float
    errors: List[Tuple[Path, str]]
    execution_time: float

@dataclass
class KnowledgeQueryResult:
    question: str
    results: List[KnowledgeEntry]
    total_matches: int
    execution_time: float

@dataclass
class ModelTrainingResult:
    accuracy: float
    precision: Dict[str, float]
    recall: Dict[str, float]
    f1_score: Dict[str, float]
    confusion_matrix: List[List[int]]
    training_time: float
```

## Configuration Schemas

### System Configuration

```python
@dataclass
class SystemConfig:
    log_level: str = "INFO"
    data_directory: Path = Path.home() / ".aida"
    auto_cleanup_enabled: bool = False
    cleanup_schedule: str = "daily"
    max_file_size_mb: int = 1000
    enable_logging: bool = True
    
    def validate(self) -> bool:
        """Validate configuration parameters"""
        return (
            self.log_level in ["DEBUG", "INFO", "WARNING", "ERROR"] and
            self.data_directory.exists() and
            self.max_file_size_mb > 0
        )

@dataclass
class AgentConfig:
    desktop_agent: DesktopAgentConfig
    knowledge_agent: KnowledgeAgentConfig
    email_agent: EmailAgentConfig
    
    @classmethod
    def load_from_file(cls, config_path: Path) -> 'AgentConfig':
        """Load configuration from YAML file"""
        
    def save_to_file(self, config_path: Path) -> None:
        """Save configuration to YAML file"""
```

## Error Handling

### Exception Hierarchy

```python
class AidaException(Exception):
    """Base exception for AIDA-related errors"""
    pass

class AgentExecutionError(AidaException):
    """Raised when agent task execution fails"""
    def __init__(self, agent_id: str, task_type: str, message: str):
        self.agent_id = agent_id
        self.task_type = task_type
        super().__init__(f"Agent {agent_id} failed to execute {task_type}: {message}")

class ConfigurationError(AidaException):
    """Raised when configuration is invalid"""
    pass

class DatabaseError(AidaException):
    """Raised when database operations fail"""
    pass

class FileOperationError(AidaException):
    """Raised when file operations fail"""
    def __init__(self, operation: str, file_path: Path, message: str):
        self.operation = operation
        self.file_path = file_path
        super().__init__(f"File {operation} failed for {file_path}: {message}")

class ModelError(AidaException):
    """Raised when ML model operations fail"""
    pass
```

### Error Handling Patterns

```python
# Agent error handling
try:
    result = agent.execute_task("organize_files", parameters)
except AgentExecutionError as e:
    logger.error(f"Task execution failed: {e}")
    # Handle gracefully, show user notification
except ConfigurationError as e:
    logger.error(f"Configuration error: {e}")
    # Prompt user to fix configuration
except Exception as e:
    logger.exception("Unexpected error occurred")
    # Show generic error message to user

# Service error handling with retry
from functools import wraps
import time

def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except (DatabaseError, FileOperationError) as e:
                    if attempt == max_retries - 1:
                        raise
                    logger.warning(f"Attempt {attempt + 1} failed: {e}")
                    time.sleep(delay * (2 ** attempt))  # Exponential backoff
            return None
        return wrapper
    return decorator
```

### Status Codes

```python
class StatusCode(Enum):
    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    FAILURE = "failure"
    CONFIGURATION_ERROR = "config_error"
    PERMISSION_DENIED = "permission_denied"
    FILE_NOT_FOUND = "file_not_found"
    INSUFFICIENT_SPACE = "insufficient_space"
    TIMEOUT = "timeout"
```

This API reference provides comprehensive documentation for all public interfaces in the AIDA system. For implementation examples and usage patterns, refer to the Developer Guide and User Manual.