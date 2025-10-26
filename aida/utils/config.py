"""
Configuration management system with JSON/YAML support.
"""

import json
import yaml
import os
from pathlib import Path
from typing import Any, Dict, Optional, Union, List
from dataclasses import dataclass, asdict
from enum import Enum


class ConfigFormat(Enum):
    """Supported configuration file formats."""

    JSON = "json"
    YAML = "yaml"


@dataclass
class DesktopAgentConfig:
    """Configuration for Desktop Automation Agent."""

    default_organization_path: str = ""
    temp_directories: Optional[List[str]] = None
    file_extensions_override: Optional[Dict[str, str]] = None
    auto_organize_downloads: bool = True

    def __post_init__(self):
        if self.temp_directories is None:
            self.temp_directories = []
        if self.file_extensions_override is None:
            self.file_extensions_override = {}


@dataclass
class KnowledgeAgentConfig:
    """Configuration for Knowledge Base Agent."""

    database_path: str = "data/knowledge.db"
    max_query_results: int = 10
    fuzzy_match_threshold: float = 0.7
    enable_caching: bool = True


@dataclass
class EmailAgentConfig:
    """Configuration for Email Sorting Agent."""

    model_path: str = "data/email_classifier.pkl"
    confidence_threshold: float = 0.8
    batch_size: int = 100
    supported_formats: Optional[List[str]] = None

    def __post_init__(self):
        if self.supported_formats is None:
            self.supported_formats = ["json", "eml"]


@dataclass
class SystemConfig:
    """System-wide configuration."""

    log_level: str = "INFO"
    auto_cleanup_enabled: bool = False
    cleanup_schedule: str = "daily"
    max_file_size_mb: int = 1000
    data_directory: str = "data"
    config_directory: str = "config"


@dataclass
class AgentConfig:
    """Combined agent configuration."""

    desktop_agent: Optional[DesktopAgentConfig] = None
    knowledge_agent: Optional[KnowledgeAgentConfig] = None
    email_agent: Optional[EmailAgentConfig] = None

    def __post_init__(self):
        if self.desktop_agent is None:
            self.desktop_agent = DesktopAgentConfig()
        if self.knowledge_agent is None:
            self.knowledge_agent = KnowledgeAgentConfig()
        if self.email_agent is None:
            self.email_agent = EmailAgentConfig()


@dataclass
class AidaConfig:
    """Main AIDA system configuration."""

    system: Optional[SystemConfig] = None
    agents: Optional[AgentConfig] = None

    def __post_init__(self):
        if self.system is None:
            self.system = SystemConfig()
        if self.agents is None:
            self.agents = AgentConfig()


class ConfigManager:
    """
    Manages configuration loading, saving, and validation for AIDA system.

    Supports both JSON and YAML formats with automatic format detection
    based on file extension. Handles user data directory creation and
    application updates/migrations.
    """

    CONFIG_VERSION = "1.0.0"

    def __init__(self, config_dir: Optional[Union[str, Path]] = None):
        """
        Initialize configuration manager.

        Args:
            config_dir: Directory to store configuration files
        """
        self.config_dir = Path(config_dir) if config_dir else Path("config")
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self._config: Optional[AidaConfig] = None
        self._user_data_dir: Optional[Path] = None
        self._app_data_dir: Optional[Path] = None

    def load_config(self, config_path: Optional[Union[str, Path]] = None) -> AidaConfig:
        """
        Load configuration from file or create default configuration.

        Args:
            config_path: Path to configuration file. If None, uses default path.

        Returns:
            Loaded or default AidaConfig instance
        """
        if config_path is None:
            config_path = self.config_dir / "aida_config.yaml"
        else:
            config_path = Path(config_path)

        if config_path.exists():
            try:
                config_data = self._load_file(config_path)
                self._config = self._dict_to_config(config_data)
            except Exception as e:
                print(f"Error loading config from {config_path}: {e}")
                print("Using default configuration")
                self._config = AidaConfig()
        else:
            print(
                f"Config file not found at {config_path}, creating default configuration"
            )
            self._config = AidaConfig()
            self.save_config(config_path)

        return self._config

    def save_config(self, config_path: Optional[Union[str, Path]] = None) -> bool:
        """
        Save current configuration to file.

        Args:
            config_path: Path to save configuration file. If None, uses default path.

        Returns:
            True if save successful, False otherwise
        """
        if self._config is None:
            return False

        if config_path is None:
            config_path = self.config_dir / "aida_config.yaml"
        else:
            config_path = Path(config_path)

        try:
            config_dict = asdict(self._config)
            self._save_file(config_dict, config_path)
            return True
        except Exception as e:
            print(f"Error saving config to {config_path}: {e}")
            return False

    def get_config(self) -> Optional[AidaConfig]:
        """
        Get current configuration.

        Returns:
            Current AidaConfig instance or None if not loaded
        """
        return self._config

    def update_config(self, **kwargs) -> bool:
        """
        Update configuration with new values.

        Args:
            **kwargs: Configuration values to update

        Returns:
            True if update successful, False otherwise
        """
        if self._config is None:
            return False

        try:
            # Update configuration fields
            for key, value in kwargs.items():
                if hasattr(self._config, key):
                    setattr(self._config, key, value)
            return True
        except Exception as e:
            print(f"Error updating config: {e}")
            return False

    def _load_file(self, file_path: Path) -> Dict[str, Any]:
        """Load configuration data from file."""
        format_type = self._detect_format(file_path)

        with open(file_path, "r", encoding="utf-8") as f:
            if format_type == ConfigFormat.JSON:
                return json.load(f)
            elif format_type == ConfigFormat.YAML:
                return yaml.safe_load(f) or {}

        raise ValueError(f"Unsupported configuration format: {file_path.suffix}")

    def _save_file(self, data: Dict[str, Any], file_path: Path) -> None:
        """Save configuration data to file."""
        format_type = self._detect_format(file_path)

        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            if format_type == ConfigFormat.JSON:
                json.dump(data, f, indent=2, default=str)
            elif format_type == ConfigFormat.YAML:
                yaml.dump(data, f, default_flow_style=False, indent=2)
            else:
                raise ValueError(
                    f"Unsupported configuration format: {file_path.suffix}"
                )

    def _detect_format(self, file_path: Path) -> ConfigFormat:
        """Detect configuration format from file extension."""
        suffix = file_path.suffix.lower()
        if suffix == ".json":
            return ConfigFormat.JSON
        elif suffix in [".yaml", ".yml"]:
            return ConfigFormat.YAML
        else:
            # Default to YAML for unknown extensions
            return ConfigFormat.YAML

    def _dict_to_config(self, config_dict: Dict[str, Any]) -> AidaConfig:
        """Convert dictionary to AidaConfig object."""
        # Handle nested configuration structure
        system_config = SystemConfig(**config_dict.get("system", {}))

        agents_data = config_dict.get("agents", {})
        desktop_config = DesktopAgentConfig(**agents_data.get("desktop_agent", {}))
        knowledge_config = KnowledgeAgentConfig(
            **agents_data.get("knowledge_agent", {})
        )
        email_config = EmailAgentConfig(**agents_data.get("email_agent", {}))

        agent_config = AgentConfig(
            desktop_agent=desktop_config,
            knowledge_agent=knowledge_config,
            email_agent=email_config,
        )

        return AidaConfig(system=system_config, agents=agent_config)

    def setup_user_directories(self) -> bool:
        """
        Set up user data directories and ensure they exist.

        Returns:
            True if setup successful, False otherwise
        """
        try:
            from .platform import PlatformManager

            # Get platform-appropriate directories
            self._app_data_dir = PlatformManager.get_application_data_dir("AIDA")
            self._user_data_dir = self._app_data_dir / "user_data"

            # Create directory structure
            directories_to_create = [
                self._app_data_dir,
                self._user_data_dir,
                self._app_data_dir / "config",
                self._app_data_dir / "data",
                self._app_data_dir / "logs",
                self._app_data_dir / "cache",
                self._app_data_dir / "backups",
                self._user_data_dir / "models",
                self._user_data_dir / "exports",
                self._user_data_dir / "imports",
            ]

            for directory in directories_to_create:
                if not PlatformManager.create_directory_safely(directory):
                    print(f"Warning: Failed to create directory {directory}")
                    return False

            print(f"User directories set up at: {self._app_data_dir}")
            return True

        except Exception as e:
            print(f"Error setting up user directories: {e}")
            return False

    def get_user_data_dir(self) -> Optional[Path]:
        """
        Get the user data directory path.

        Returns:
            Path to user data directory or None if not set up
        """
        return self._user_data_dir

    def get_app_data_dir(self) -> Optional[Path]:
        """
        Get the application data directory path.

        Returns:
            Path to application data directory or None if not set up
        """
        return self._app_data_dir

    def create_default_config_files(self) -> bool:
        """
        Create default configuration files and sample data.

        Returns:
            True if creation successful, False otherwise
        """
        try:
            if not self._app_data_dir:
                self.setup_user_directories()

            # Create default main configuration
            if self._app_data_dir is not None:
                default_config_path = self._app_data_dir / "config" / "aida_config.yaml"
                if not default_config_path.exists():
                    default_config = AidaConfig()
                    config_dict = asdict(default_config)
                    config_dict["_version"] = self.CONFIG_VERSION
                    self._save_file(config_dict, default_config_path)
                    print(f"Created default configuration at: {default_config_path}")

            # Create sample knowledge base entries
            self._create_sample_knowledge_data()

            # Create sample email data
            self._create_sample_email_data()

            # Create logging configuration
            self._create_logging_config()

            return True

        except Exception as e:
            print(f"Error creating default config files: {e}")
            return False

    def _create_sample_knowledge_data(self) -> None:
        """Create sample knowledge base data."""
        sample_data_path = self._user_data_dir / "sample_knowledge.json"

        if not sample_data_path.exists():
            sample_knowledge = [
                {
                    "question": "How do I organize my files?",
                    "answer": "Use the Desktop Automation Agent to automatically categorize files by type into organized folders.",
                    "category": "file_management",
                },
                {
                    "question": "How do I search the knowledge base?",
                    "answer": "Type your question in the Knowledge tab and the system will find the most relevant answers using fuzzy matching.",
                    "category": "knowledge_base",
                },
                {
                    "question": "How do I sort my emails?",
                    "answer": "Use the Email Sorting Agent to automatically classify emails into categories like Work, Personal, Finance, and Promotions.",
                    "category": "email_management",
                },
                {
                    "question": "What file types are supported for organization?",
                    "answer": "AIDA supports organizing images, documents, audio, video, code files, and archives into appropriate categories.",
                    "category": "file_management",
                },
                {
                    "question": "How do I clean up temporary files?",
                    "answer": "The Desktop Automation Agent can safely remove temporary files from system temp directories to free up disk space.",
                    "category": "system_maintenance",
                },
            ]

            with open(sample_data_path, "w", encoding="utf-8") as f:
                json.dump(sample_knowledge, f, indent=2)

    def _create_sample_email_data(self) -> None:
        """Create sample email data for testing."""
        sample_data_path = self._user_data_dir / "sample_emails.json"

        if not sample_data_path.exists():
            sample_emails = [
                {
                    "subject": "Meeting reminder: Project review tomorrow",
                    "sender": "manager@company.com",
                    "content": "Don't forget about our project review meeting tomorrow at 2 PM.",
                    "category": "Work",
                },
                {
                    "subject": "Your bank statement is ready",
                    "sender": "noreply@bank.com",
                    "content": "Your monthly bank statement is now available for download.",
                    "category": "Finance",
                },
                {
                    "subject": "50% off sale - Limited time offer!",
                    "sender": "deals@store.com",
                    "content": "Get 50% off all items this weekend only. Shop now!",
                    "category": "Promotions",
                },
                {
                    "subject": "Happy birthday!",
                    "sender": "friend@email.com",
                    "content": "Hope you have a wonderful birthday celebration!",
                    "category": "Personal",
                },
            ]

            with open(sample_data_path, "w", encoding="utf-8") as f:
                json.dump(sample_emails, f, indent=2)

    def _create_logging_config(self) -> None:
        """Create logging configuration file."""
        if self._app_data_dir is not None:
            logging_config_path = self._app_data_dir / "config" / "logging.yaml"

            if not logging_config_path.exists():
                logging_config = {
                    "version": 1,
                    "disable_existing_loggers": False,
                    "formatters": {
                        "standard": {
                            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
                        },
                        "detailed": {
                            "format": "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s"
                        },
                    },
                    "handlers": {
                        "console": {
                            "class": "logging.StreamHandler",
                            "level": "INFO",
                            "formatter": "standard",
                            "stream": "ext://sys.stdout",
                        },
                        "file": {
                            "class": "logging.FileHandler",
                            "level": "DEBUG",
                            "formatter": "detailed",
                            "filename": (
                                str(self._app_data_dir / "logs" / "aida.log")
                                if self._app_data_dir
                                else "aida.log"
                            ),
                            "mode": "a",
                        },
                    },
                    "loggers": {
                        "aida": {
                            "level": "DEBUG",
                            "handlers": ["console", "file"],
                            "propagate": False,
                        }
                    },
                    "root": {"level": "INFO", "handlers": ["console"]},
                }

                self._save_file(logging_config, logging_config_path)

    def check_for_updates(self) -> Dict[str, Any]:
        """
        Check if configuration needs updates or migration.

        Returns:
            Dictionary with update information
        """
        update_info = {
            "needs_update": False,
            "current_version": None,
            "target_version": self.CONFIG_VERSION,
            "backup_created": False,
            "migration_required": False,
        }

        try:
            if self._app_data_dir is not None:
                config_path = self._app_data_dir / "config" / "aida_config.yaml"

                if config_path.exists():
                    config_data = self._load_file(config_path)
                    current_version = config_data.get("_version", "0.0.0")
                    update_info["current_version"] = current_version

                    if current_version != self.CONFIG_VERSION:
                        update_info["needs_update"] = True
                        update_info["migration_required"] = True
            else:
                update_info["needs_update"] = True
                update_info["current_version"] = "0.0.0"

        except Exception as e:
            print(f"Error checking for updates: {e}")
            update_info["needs_update"] = True

        return update_info

    def migrate_configuration(self, backup: bool = True) -> bool:
        """
        Migrate configuration to current version.

        Args:
            backup: Whether to create a backup before migration

        Returns:
            True if migration successful, False otherwise
        """
        try:
            from .migration import DataMigrator

            if self._app_data_dir is None:
                return False

            config_path = self._app_data_dir / "config" / "aida_config.yaml"

            # Get current version
            current_version = "0.0.0"
            if config_path.exists():
                config_data = self._load_file(config_path)
                current_version = config_data.get("_version", "0.0.0")

            # Use data migrator for comprehensive migration
            if backup and current_version != self.CONFIG_VERSION:
                migrator = DataMigrator(self._app_data_dir, self._user_data_dir)

                if not migrator.migrate_data(current_version, self.CONFIG_VERSION):
                    print(
                        f"Data migration failed from {current_version} to {self.CONFIG_VERSION}"
                    )
                    return False

            # Load existing configuration or create default
            if config_path.exists():
                config_data = self._load_file(config_path)
            else:
                config_data = asdict(AidaConfig())

            # Update version
            config_data["_version"] = self.CONFIG_VERSION

            # Perform any version-specific migrations here
            config_data = self._perform_version_migrations(config_data)

            # Save updated configuration
            self._save_file(config_data, config_path)

            print(f"Configuration migrated to version {self.CONFIG_VERSION}")
            return True

        except Exception as e:
            print(f"Error migrating configuration: {e}")
            return False

    def _perform_version_migrations(
        self, config_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform version-specific configuration migrations.

        Args:
            config_data: Configuration data to migrate

        Returns:
            Migrated configuration data
        """
        current_version = config_data.get("_version", "0.0.0")

        # Example migration from 0.0.0 to 1.0.0
        if current_version == "0.0.0":
            # Add any new configuration fields with defaults
            if "system" not in config_data:
                config_data["system"] = asdict(SystemConfig())

            # Ensure all agent configurations exist
            if "agents" not in config_data:
                config_data["agents"] = asdict(AgentConfig())

            # Update paths to use user data directory
            if self._user_data_dir:
                agents = config_data.get("agents", {})

                # Update knowledge agent database path
                if "knowledge_agent" in agents:
                    agents["knowledge_agent"]["database_path"] = str(
                        self._user_data_dir / "knowledge.db"
                    )

                # Update email agent model path
                if "email_agent" in agents:
                    agents["email_agent"]["model_path"] = str(
                        self._user_data_dir / "models" / "email_classifier.pkl"
                    )

        return config_data

    def initialize_application(self) -> bool:
        """
        Initialize the application with proper configuration and data setup.

        Returns:
            True if initialization successful, False otherwise
        """
        try:
            # Set up user directories
            if not self.setup_user_directories():
                return False

            # Check for updates and migrate if needed
            update_info = self.check_for_updates()
            if update_info["needs_update"]:
                if not self.migrate_configuration():
                    return False

            # Create default configuration files
            if not self.create_default_config_files():
                return False

            # Load the configuration
            if self._app_data_dir is None:
                return False
            config_path = self._app_data_dir / "config" / "aida_config.yaml"
            self.load_config(config_path)

            print("Application initialization completed successfully")
            return True

        except Exception as e:
            print(f"Error initializing application: {e}")
            return False


# Global configuration manager instance
config_manager = ConfigManager()
