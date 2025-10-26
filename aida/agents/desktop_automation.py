"""
Desktop Automation Agent for file management and system cleanup.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

from .base import BaseAgent, AgentResult, AgentStatus
from ..services.file_categorizer import FileCategorizer
from ..services.system_cleanup import SystemCleanup
from ..models.common import OrganizationResult, CleanupResult
from ..utils.config import DesktopAgentConfig
from ..utils.platform import PlatformManager


class DesktopAutomationAgent(BaseAgent):
    """
    Desktop Automation Agent for intelligent file management and system cleanup.
    
    Provides automated file organization, system cleanup, and desktop maintenance
    functionality with cross-platform support.
    """
    
    SUPPORTED_OPERATIONS = [
        "organize_files",
        "cleanup_temp_files", 
        "preview_organization",
        "get_category_stats",
        "set_cleanup_criteria",
        "preview_cleanup"
    ]
    
    def __init__(self, config: Optional[DesktopAgentConfig] = None):
        """
        Initialize the Desktop Automation Agent.
        
        Args:
            config: Desktop agent configuration
        """
        super().__init__("desktop_automation", config)
        self.logger = logging.getLogger(__name__)
        
        # Initialize configuration with defaults
        self.agent_config = config or DesktopAgentConfig()
        
        # Initialize services
        self.file_categorizer = None
        self.system_cleanup = None
        
        # Error recovery state
        self._last_error = None
        self._retry_count = 0
        self._max_retries = 3
    
    def initialize(self) -> AgentResult:
        """
        Initialize the agent and prepare services.
        
        Returns:
            AgentResult indicating initialization success or failure
        """
        try:
            self.set_status(AgentStatus.PROCESSING)
            self.update_progress(10.0, "Initializing file categorizer")
            
            # Initialize file categorizer with custom mappings
            custom_mappings = {}
            if self.agent_config.file_extensions_override:
                custom_mappings = self.agent_config.file_extensions_override
            
            self.file_categorizer = FileCategorizer(custom_mappings)
            
            self.update_progress(50.0, "Initializing system cleanup")
            
            # Initialize system cleanup service
            self.system_cleanup = SystemCleanup()
            
            self.update_progress(80.0, "Validating configuration")
            
            # Validate and set default organization path
            if not self.agent_config.default_organization_path:
                user_dirs = PlatformManager.get_user_directories()
                self.agent_config.default_organization_path = str(user_dirs.get('downloads', Path.home() / 'Downloads'))
            
            # Validate temp directories
            if not self.agent_config.temp_directories:
                temp_dirs = PlatformManager.get_temp_directories()
                self.agent_config.temp_directories = [str(d) for d in temp_dirs]
            
            self.update_progress(100.0, "Initialization complete")
            self.set_status(AgentStatus.IDLE)
            
            self.logger.info("Desktop Automation Agent initialized successfully")
            
            return AgentResult(
                success=True,
                message="Desktop Automation Agent initialized successfully",
                data={
                    "default_organization_path": self.agent_config.default_organization_path,
                    "temp_directories_count": len(self.agent_config.temp_directories),
                    "auto_organize_downloads": self.agent_config.auto_organize_downloads
                }
            )
            
        except Exception as e:
            self.set_status(AgentStatus.ERROR)
            error_msg = f"Failed to initialize Desktop Automation Agent: {str(e)}"
            self.logger.error(error_msg)
            self._last_error = error_msg
            
            return AgentResult(
                success=False,
                message=error_msg,
                data={"error_type": type(e).__name__}
            )
    
    def execute(self, operation: str, **kwargs) -> AgentResult:
        """
        Execute a desktop automation operation.
        
        Args:
            operation: Operation to execute
            **kwargs: Operation-specific parameters
            
        Returns:
            AgentResult containing operation results
        """
        if operation not in self.SUPPORTED_OPERATIONS:
            return AgentResult(
                success=False,
                message=f"Unsupported operation: {operation}",
                data={"supported_operations": self.SUPPORTED_OPERATIONS}
            )
        
        if not self._is_initialized():
            return AgentResult(
                success=False,
                message="Agent not initialized. Call initialize() first.",
                data={"current_status": self.status.value}
            )
        
        try:
            self.set_status(AgentStatus.PROCESSING)
            self._last_operation = operation
            
            # Route to appropriate operation handler
            if operation == "organize_files":
                return self._organize_files(**kwargs)
            elif operation == "cleanup_temp_files":
                return self._cleanup_temp_files(**kwargs)
            elif operation == "preview_organization":
                return self._preview_organization(**kwargs)
            elif operation == "get_category_stats":
                return self._get_category_stats(**kwargs)
            elif operation == "set_cleanup_criteria":
                return self._set_cleanup_criteria(**kwargs)
            elif operation == "preview_cleanup":
                return self._preview_cleanup(**kwargs)
            
        except Exception as e:
            return self._handle_operation_error(operation, e)
        finally:
            if self.status != AgentStatus.ERROR:
                self.set_status(AgentStatus.IDLE)
    
    def get_supported_operations(self) -> List[str]:
        """
        Get list of operations supported by this agent.
        
        Returns:
            List of supported operation names
        """
        return self.SUPPORTED_OPERATIONS.copy()
    
    def _organize_files(self, source_path: str = None, target_path: str = None, 
                       create_subdirs: bool = True) -> AgentResult:
        """
        Organize files in a directory by category.
        
        Args:
            source_path: Source directory path (defaults to configured path)
            target_path: Target directory path (defaults to source_path/Organized)
            create_subdirs: Whether to create category subdirectories
            
        Returns:
            AgentResult with organization results
        """
        start_time = datetime.now()
        
        try:
            # Use default paths if not provided
            if source_path is None:
                source_path = self.agent_config.default_organization_path
            
            source = Path(source_path)
            
            if target_path is None:
                target = source / "Organized"
            else:
                target = Path(target_path)
            
            self.update_progress(20.0, f"Organizing files from {source}")
            
            # Perform file organization
            result = self.file_categorizer.organize_directory(source, target, create_subdirs)
            
            self.update_progress(100.0, "File organization complete")
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return AgentResult(
                success=result.success,
                message=result.message,
                data={
                    "files_moved": result.files_moved,
                    "categories_created": result.categories_created,
                    "errors": result.errors,
                    "source_path": str(source),
                    "target_path": str(target)
                },
                execution_time=execution_time
            )
            
        except Exception as e:
            return self._handle_operation_error("organize_files", e)
    
    def _cleanup_temp_files(self, custom_directories: List[str] = None) -> AgentResult:
        """
        Clean temporary files and directories.
        
        Args:
            custom_directories: Optional list of additional directories to clean
            
        Returns:
            AgentResult with cleanup results
        """
        start_time = datetime.now()
        
        try:
            custom_dirs = None
            if custom_directories:
                custom_dirs = [Path(d) for d in custom_directories]
            
            self.update_progress(20.0, "Starting system cleanup")
            
            # Perform cleanup
            result = self.system_cleanup.cleanup_temp_directories(custom_dirs)
            
            self.update_progress(100.0, "System cleanup complete")
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return AgentResult(
                success=len(result.failed_operations) == 0,
                message=f"Cleaned {result.files_removed} files, freed {result.space_freed_mb:.2f} MB",
                data={
                    "files_removed": result.files_removed,
                    "space_freed_mb": result.space_freed_mb,
                    "directories_cleaned": [str(d) for d in result.directories_cleaned],
                    "failed_operations": [(str(path), error) for path, error in result.failed_operations]
                },
                execution_time=execution_time
            )
            
        except Exception as e:
            return self._handle_operation_error("cleanup_temp_files", e)
    
    def _preview_organization(self, source_path: str = None) -> AgentResult:
        """
        Preview file organization without moving files.
        
        Args:
            source_path: Source directory path
            
        Returns:
            AgentResult with preview data
        """
        try:
            if source_path is None:
                source_path = self.agent_config.default_organization_path
            
            source = Path(source_path)
            
            self.update_progress(50.0, "Generating organization preview")
            
            preview = self.file_categorizer.preview_organization(source)
            stats = self.file_categorizer.get_category_statistics(source)
            
            self.update_progress(100.0, "Preview complete")
            
            return AgentResult(
                success=True,
                message="Organization preview generated",
                data={
                    "preview": preview,
                    "statistics": stats,
                    "source_path": str(source)
                }
            )
            
        except Exception as e:
            return self._handle_operation_error("preview_organization", e)
    
    def _get_category_stats(self, directory_path: str = None) -> AgentResult:
        """
        Get file category statistics for a directory.
        
        Args:
            directory_path: Directory to analyze
            
        Returns:
            AgentResult with category statistics
        """
        try:
            if directory_path is None:
                directory_path = self.agent_config.default_organization_path
            
            directory = Path(directory_path)
            
            self.update_progress(50.0, "Analyzing file categories")
            
            stats = self.file_categorizer.get_category_statistics(directory)
            
            self.update_progress(100.0, "Analysis complete")
            
            return AgentResult(
                success=True,
                message="Category statistics generated",
                data={
                    "statistics": stats,
                    "directory_path": str(directory),
                    "total_files": sum(stats.values())
                }
            )
            
        except Exception as e:
            return self._handle_operation_error("get_category_stats", e)
    
    def _set_cleanup_criteria(self, max_age_days: int = 7, min_size_bytes: int = 0) -> AgentResult:
        """
        Set cleanup criteria for temporary file removal.
        
        Args:
            max_age_days: Maximum age of files to keep
            min_size_bytes: Minimum file size to consider for deletion
            
        Returns:
            AgentResult indicating success or failure
        """
        try:
            success = self.system_cleanup.set_cleanup_criteria(max_age_days, min_size_bytes)
            
            if success:
                return AgentResult(
                    success=True,
                    message="Cleanup criteria updated successfully",
                    data={
                        "max_age_days": max_age_days,
                        "min_size_bytes": min_size_bytes
                    }
                )
            else:
                return AgentResult(
                    success=False,
                    message="Failed to update cleanup criteria",
                    data={"error": "Invalid criteria values"}
                )
                
        except Exception as e:
            return self._handle_operation_error("set_cleanup_criteria", e)
    
    def _preview_cleanup(self, custom_directories: List[str] = None) -> AgentResult:
        """
        Preview cleanup operation without deleting files.
        
        Args:
            custom_directories: Optional list of additional directories to preview
            
        Returns:
            AgentResult with cleanup preview data
        """
        try:
            custom_dirs = None
            if custom_directories:
                custom_dirs = [Path(d) for d in custom_directories]
            
            self.update_progress(50.0, "Generating cleanup preview")
            
            preview = self.system_cleanup.get_cleanup_preview(custom_dirs)
            
            self.update_progress(100.0, "Preview complete")
            
            return AgentResult(
                success=True,
                message="Cleanup preview generated",
                data=preview
            )
            
        except Exception as e:
            return self._handle_operation_error("preview_cleanup", e)
    
    def _is_initialized(self) -> bool:
        """Check if agent is properly initialized."""
        return (self.file_categorizer is not None and 
                self.system_cleanup is not None and
                self.status != AgentStatus.ERROR)
    
    def _handle_operation_error(self, operation: str, error: Exception) -> AgentResult:
        """
        Handle operation errors with recovery mechanisms.
        
        Args:
            operation: Operation that failed
            error: Exception that occurred
            
        Returns:
            AgentResult with error information
        """
        self.set_status(AgentStatus.ERROR)
        error_msg = f"Error in {operation}: {str(error)}"
        self.logger.error(error_msg)
        self._last_error = error_msg
        
        # Attempt recovery for certain error types
        if self._retry_count < self._max_retries:
            if isinstance(error, (PermissionError, OSError)):
                self._retry_count += 1
                self.logger.info(f"Attempting recovery (retry {self._retry_count}/{self._max_retries})")
                
                # Reset status for retry
                self.set_status(AgentStatus.IDLE)
                return AgentResult(
                    success=False,
                    message=f"Operation failed, retry {self._retry_count} available",
                    data={
                        "error_type": type(error).__name__,
                        "retry_count": self._retry_count,
                        "max_retries": self._max_retries
                    }
                )
        
        # Reset retry count on different error or max retries reached
        self._retry_count = 0
        
        return AgentResult(
            success=False,
            message=error_msg,
            data={
                "error_type": type(error).__name__,
                "operation": operation
            }
        )
    
    def get_configuration(self) -> Dict[str, Any]:
        """
        Get current agent configuration.
        
        Returns:
            Dictionary with current configuration
        """
        return {
            "default_organization_path": self.agent_config.default_organization_path,
            "temp_directories": self.agent_config.temp_directories,
            "file_extensions_override": self.agent_config.file_extensions_override,
            "auto_organize_downloads": self.agent_config.auto_organize_downloads
        }
    
    def update_configuration(self, **config_updates) -> AgentResult:
        """
        Update agent configuration.
        
        Args:
            **config_updates: Configuration fields to update
            
        Returns:
            AgentResult indicating success or failure
        """
        try:
            for key, value in config_updates.items():
                if hasattr(self.agent_config, key):
                    setattr(self.agent_config, key, value)
                    self.logger.info(f"Updated configuration: {key} = {value}")
            
            # Reinitialize services if needed
            if 'file_extensions_override' in config_updates:
                self.file_categorizer = FileCategorizer(self.agent_config.file_extensions_override)
            
            return AgentResult(
                success=True,
                message="Configuration updated successfully",
                data=self.get_configuration()
            )
            
        except Exception as e:
            error_msg = f"Failed to update configuration: {str(e)}"
            self.logger.error(error_msg)
            return AgentResult(
                success=False,
                message=error_msg,
                data={"error_type": type(e).__name__}
            )