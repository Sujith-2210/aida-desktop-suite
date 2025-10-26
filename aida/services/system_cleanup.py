"""
System cleanup service for temporary file and cache management.
"""

import os
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging

from ..models.common import CleanupResult
from ..utils.platform import PlatformManager


class SystemCleanup:
    """
    Service for system cleanup operations including temporary file removal.
    
    Provides safe file deletion with size and age filtering across
    Windows, macOS, and Linux platforms.
    """
    
    def __init__(self, max_file_age_days: int = 7, min_file_size_bytes: int = 0):
        """
        Initialize the system cleanup service.
        
        Args:
            max_file_age_days: Maximum age of files to keep (older files are deleted)
            min_file_size_bytes: Minimum file size to consider for deletion
        """
        self.logger = logging.getLogger(__name__)
        self.max_file_age_days = max_file_age_days
        self.min_file_size_bytes = min_file_size_bytes
        
        # Files and directories to never delete (safety list)
        self.protected_patterns = [
            '.git',
            '.gitignore',
            'desktop.ini',
            'thumbs.db',
            '.ds_store',
            'system32',
            'program files',
            'windows',
            'applications',
            'library/preferences',
            'library/application support',
            '/bin',
            '/sbin',
            '/usr',
            '/etc',
            '/var/log'
        ]
    
    def cleanup_temp_directories(self, custom_dirs: Optional[List[Path]] = None) -> CleanupResult:
        """
        Clean temporary directories across all platforms.
        
        Args:
            custom_dirs: Optional list of additional directories to clean
            
        Returns:
            CleanupResult with cleanup operation details
        """
        start_time = datetime.now()
        directories_cleaned = []
        files_removed = 0
        space_freed_mb = 0.0
        failed_operations = []
        
        try:
            # Get platform-specific temp directories
            temp_dirs = PlatformManager.get_temp_directories()
            
            # Add custom directories if provided
            if custom_dirs:
                temp_dirs.extend(custom_dirs)
            
            self.logger.info(f"Starting cleanup of {len(temp_dirs)} directories")
            
            for temp_dir in temp_dirs:
                try:
                    if not temp_dir.exists() or not temp_dir.is_dir():
                        continue
                    
                    # Check if directory is safe to clean
                    if not self._is_safe_to_clean(temp_dir):
                        self.logger.warning(f"Skipping protected directory: {temp_dir}")
                        continue
                    
                    # Clean the directory
                    dir_result = self._clean_directory(temp_dir)
                    
                    if dir_result[0] > 0:  # Files were removed
                        directories_cleaned.append(temp_dir)
                        files_removed += dir_result[0]
                        space_freed_mb += dir_result[1]
                    
                    # Add any failed operations
                    failed_operations.extend(dir_result[2])
                    
                except Exception as e:
                    error_msg = f"Error cleaning {temp_dir}: {str(e)}"
                    failed_operations.append((temp_dir, error_msg))
                    self.logger.error(error_msg)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.logger.info(f"Cleanup completed: {files_removed} files removed, "
                           f"{space_freed_mb:.2f} MB freed")
            
            return CleanupResult(
                directories_cleaned=directories_cleaned,
                files_removed=files_removed,
                space_freed_mb=space_freed_mb,
                failed_operations=failed_operations,
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Unexpected error during cleanup: {str(e)}"
            self.logger.error(error_msg)
            
            return CleanupResult(
                directories_cleaned=directories_cleaned,
                files_removed=files_removed,
                space_freed_mb=space_freed_mb,
                failed_operations=[(Path("unknown"), error_msg)],
                execution_time=execution_time
            )
    
    def _clean_directory(self, directory: Path) -> Tuple[int, float, List[Tuple[Path, str]]]:
        """
        Clean a single directory.
        
        Args:
            directory: Directory to clean
            
        Returns:
            Tuple of (files_removed, space_freed_mb, failed_operations)
        """
        files_removed = 0
        space_freed_bytes = 0
        failed_operations = []
        
        try:
            # Get cutoff date for file age
            cutoff_date = datetime.now() - timedelta(days=self.max_file_age_days)
            
            # Recursively process directory contents
            for item in directory.rglob('*'):
                try:
                    if item.is_file():
                        # Check if file should be deleted
                        if self._should_delete_file(item, cutoff_date):
                            file_size = item.stat().st_size
                            
                            # Attempt to delete the file
                            if self._delete_file_safely(item):
                                files_removed += 1
                                space_freed_bytes += file_size
                                self.logger.debug(f"Deleted: {item}")
                            else:
                                failed_operations.append((item, "Failed to delete file"))
                    
                    elif item.is_dir() and self._is_empty_directory(item):
                        # Remove empty directories
                        try:
                            item.rmdir()
                            self.logger.debug(f"Removed empty directory: {item}")
                        except OSError:
                            # Directory not empty or permission denied
                            pass
                
                except Exception as e:
                    failed_operations.append((item, str(e)))
        
        except Exception as e:
            failed_operations.append((directory, f"Error processing directory: {str(e)}"))
        
        space_freed_mb = space_freed_bytes / (1024 * 1024)
        return files_removed, space_freed_mb, failed_operations
    
    def _should_delete_file(self, file_path: Path, cutoff_date: datetime) -> bool:
        """
        Determine if a file should be deleted based on criteria.
        
        Args:
            file_path: Path to the file
            cutoff_date: Files older than this date will be deleted
            
        Returns:
            True if file should be deleted
        """
        try:
            # Check if file is protected
            if self._is_protected_file(file_path):
                return False
            
            # Get file stats
            stat_info = file_path.stat()
            
            # Check file size
            if stat_info.st_size < self.min_file_size_bytes:
                return False
            
            # Check file age (use modification time)
            file_mtime = datetime.fromtimestamp(stat_info.st_mtime)
            if file_mtime > cutoff_date:
                return False
            
            # Additional safety checks
            if not os.access(file_path, os.W_OK):
                return False  # No write permission
            
            return True
            
        except (OSError, PermissionError):
            return False
    
    def _is_protected_file(self, file_path: Path) -> bool:
        """
        Check if a file is protected and should not be deleted.
        
        Args:
            file_path: Path to check
            
        Returns:
            True if file is protected
        """
        file_name_lower = file_path.name.lower()
        file_path_lower = str(file_path).lower()
        
        # Check against protected patterns
        for pattern in self.protected_patterns:
            if pattern in file_name_lower or pattern in file_path_lower:
                return True
        
        # Protect system files and executables
        if file_path.suffix.lower() in ['.exe', '.dll', '.sys', '.ini']:
            return True
        
        # Protect files currently in use (basic check)
        try:
            # Try to open file exclusively - if it fails, file might be in use
            with open(file_path, 'r+b') as f:
                pass
        except (PermissionError, OSError):
            return True  # Assume file is in use or protected
        
        return False
    
    def _delete_file_safely(self, file_path: Path) -> bool:
        """
        Safely delete a file with error handling.
        
        Args:
            file_path: Path to the file to delete
            
        Returns:
            True if deletion successful
        """
        try:
            # Final safety check
            if not PlatformManager.is_path_safe(file_path):
                return False
            
            # Remove read-only attribute if present (Windows)
            if os.name == 'nt':  # Windows
                try:
                    os.chmod(file_path, 0o777)
                except OSError:
                    pass
            
            # Delete the file
            file_path.unlink()
            return True
            
        except (OSError, PermissionError) as e:
            self.logger.debug(f"Failed to delete {file_path}: {e}")
            return False
    
    def _is_safe_to_clean(self, directory: Path) -> bool:
        """
        Check if a directory is safe to clean.
        
        Args:
            directory: Directory to check
            
        Returns:
            True if directory is safe to clean
        """
        try:
            dir_path_lower = str(directory).lower()
            
            # Check against protected patterns
            for pattern in self.protected_patterns:
                if pattern in dir_path_lower:
                    return False
            
            # Use platform manager safety check
            if not PlatformManager.is_path_safe(directory):
                return False
            
            # Check if we have write permissions
            if not os.access(directory, os.W_OK):
                return False
            
            return True
            
        except (OSError, PermissionError):
            return False
    
    def _is_empty_directory(self, directory: Path) -> bool:
        """
        Check if a directory is empty.
        
        Args:
            directory: Directory to check
            
        Returns:
            True if directory is empty
        """
        try:
            return not any(directory.iterdir())
        except (OSError, PermissionError):
            return False
    
    def get_cleanup_preview(self, custom_dirs: Optional[List[Path]] = None) -> Dict[str, any]:
        """
        Preview what would be cleaned without actually deleting files.
        
        Args:
            custom_dirs: Optional list of additional directories to preview
            
        Returns:
            Dictionary with preview information
        """
        preview = {
            'directories_to_clean': [],
            'estimated_files': 0,
            'estimated_space_mb': 0.0,
            'warnings': []
        }
        
        try:
            # Get temp directories
            temp_dirs = PlatformManager.get_temp_directories()
            if custom_dirs:
                temp_dirs.extend(custom_dirs)
            
            cutoff_date = datetime.now() - timedelta(days=self.max_file_age_days)
            
            for temp_dir in temp_dirs:
                if not temp_dir.exists() or not temp_dir.is_dir():
                    continue
                
                if not self._is_safe_to_clean(temp_dir):
                    preview['warnings'].append(f"Skipping protected directory: {temp_dir}")
                    continue
                
                preview['directories_to_clean'].append(str(temp_dir))
                
                # Count files that would be deleted
                try:
                    for item in temp_dir.rglob('*'):
                        if item.is_file() and self._should_delete_file(item, cutoff_date):
                            preview['estimated_files'] += 1
                            preview['estimated_space_mb'] += item.stat().st_size / (1024 * 1024)
                except Exception as e:
                    preview['warnings'].append(f"Error analyzing {temp_dir}: {str(e)}")
        
        except Exception as e:
            preview['warnings'].append(f"Error creating preview: {str(e)}")
        
        return preview
    
    def set_cleanup_criteria(self, max_age_days: int, min_size_bytes: int) -> bool:
        """
        Update cleanup criteria.
        
        Args:
            max_age_days: Maximum age of files to keep
            min_size_bytes: Minimum file size to consider for deletion
            
        Returns:
            True if criteria updated successfully
        """
        try:
            if max_age_days < 0 or min_size_bytes < 0:
                return False
            
            self.max_file_age_days = max_age_days
            self.min_file_size_bytes = min_size_bytes
            
            self.logger.info(f"Updated cleanup criteria: max_age={max_age_days} days, "
                           f"min_size={min_size_bytes} bytes")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating cleanup criteria: {e}")
            return False