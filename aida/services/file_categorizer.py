"""
Smart File Categorizer service for automated file organization.
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

from ..models.common import FileCategory, CATEGORY_MAPPINGS, OrganizationResult
from ..utils.platform import PlatformManager


class FileCategorizer:
    """
    Service for intelligent file categorization and organization.
    
    Provides file type detection using extension mapping and directory
    organization logic with category-based folder creation.
    """
    
    def __init__(self, custom_mappings: Optional[Dict[str, List[str]]] = None):
        """
        Initialize the file categorizer.
        
        Args:
            custom_mappings: Optional custom file extension mappings
        """
        self.logger = logging.getLogger(__name__)
        self.category_mappings = CATEGORY_MAPPINGS.copy()
        
        # Apply custom mappings if provided
        if custom_mappings:
            for category, extensions in custom_mappings.items():
                if category in self.category_mappings:
                    self.category_mappings[category].extend(extensions)
                else:
                    # Create new category if it doesn't exist
                    self.category_mappings[category] = extensions
    
    def detect_file_category(self, file_path: Path) -> FileCategory:
        """
        Detect file category based on extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            FileCategory enumeration value
        """
        if not file_path.is_file():
            return FileCategory.OTHER
        
        file_extension = file_path.suffix.lower()
        
        # Check each category for matching extension
        for category, extensions in self.category_mappings.items():
            if file_extension in extensions:
                return category
        
        return FileCategory.OTHER
    
    def organize_directory(self, source_path: Path, target_path: Path, 
                          create_subdirs: bool = True) -> OrganizationResult:
        """
        Organize files in a directory by category.
        
        Args:
            source_path: Source directory to organize
            target_path: Target directory for organized files
            create_subdirs: Whether to create category subdirectories
            
        Returns:
            OrganizationResult with operation details
        """
        start_time = datetime.now()
        files_moved = 0
        categories_created = []
        errors = []
        
        try:
            # Validate paths
            if not source_path.exists() or not source_path.is_dir():
                return OrganizationResult(
                    success=False,
                    message=f"Source directory does not exist: {source_path}",
                    files_moved=0,
                    categories_created=[],
                    errors=[f"Invalid source path: {source_path}"],
                    execution_time=0.0
                )
            
            # Ensure target directory exists
            if not PlatformManager.create_directory_safely(target_path):
                return OrganizationResult(
                    success=False,
                    message=f"Failed to create target directory: {target_path}",
                    files_moved=0,
                    categories_created=[],
                    errors=[f"Cannot create target directory: {target_path}"],
                    execution_time=0.0
                )
            
            # Get all files in source directory (non-recursive)
            files_to_organize = [f for f in source_path.iterdir() if f.is_file()]
            
            if not files_to_organize:
                return OrganizationResult(
                    success=True,
                    message="No files to organize",
                    files_moved=0,
                    categories_created=[],
                    errors=[],
                    execution_time=(datetime.now() - start_time).total_seconds()
                )
            
            # Organize files by category
            for file_path in files_to_organize:
                try:
                    category = self.detect_file_category(file_path)
                    
                    # Determine target directory
                    if create_subdirs:
                        category_dir = target_path / category.value
                        if not category_dir.exists():
                            PlatformManager.create_directory_safely(category_dir)
                            if category.value not in categories_created:
                                categories_created.append(category.value)
                        final_target = category_dir
                    else:
                        final_target = target_path
                    
                    # Move file with conflict resolution
                    success, error_msg = self._move_file_safely(file_path, final_target)
                    
                    if success:
                        files_moved += 1
                        self.logger.info(f"Moved {file_path.name} to {final_target}")
                    else:
                        errors.append(f"Failed to move {file_path.name}: {error_msg}")
                        self.logger.error(f"Failed to move {file_path}: {error_msg}")
                
                except Exception as e:
                    error_msg = f"Error processing {file_path.name}: {str(e)}"
                    errors.append(error_msg)
                    self.logger.error(error_msg)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            success = len(errors) == 0
            
            message = f"Organized {files_moved} files"
            if errors:
                message += f" with {len(errors)} errors"
            
            return OrganizationResult(
                success=success,
                message=message,
                files_moved=files_moved,
                categories_created=categories_created,
                errors=errors,
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Unexpected error during organization: {str(e)}"
            self.logger.error(error_msg)
            
            return OrganizationResult(
                success=False,
                message=error_msg,
                files_moved=files_moved,
                categories_created=categories_created,
                errors=[error_msg],
                execution_time=execution_time
            )
    
    def _move_file_safely(self, source_file: Path, target_dir: Path) -> Tuple[bool, Optional[str]]:
        """
        Move file with conflict resolution.
        
        Args:
            source_file: Source file path
            target_dir: Target directory path
            
        Returns:
            Tuple of (success, error_message)
        """
        try:
            target_file = target_dir / source_file.name
            
            # Handle file name conflicts
            if target_file.exists():
                target_file = self._resolve_name_conflict(target_file)
            
            # Perform the move operation
            shutil.move(str(source_file), str(target_file))
            return True, None
            
        except PermissionError as e:
            return False, f"Permission denied: {str(e)}"
        except OSError as e:
            return False, f"OS error: {str(e)}"
        except Exception as e:
            return False, f"Unexpected error: {str(e)}"
    
    def _resolve_name_conflict(self, target_file: Path) -> Path:
        """
        Resolve file name conflicts by adding a counter.
        
        Args:
            target_file: Target file path that conflicts
            
        Returns:
            New target file path without conflicts
        """
        base_name = target_file.stem
        extension = target_file.suffix
        parent_dir = target_file.parent
        counter = 1
        
        while True:
            new_name = f"{base_name}_{counter}{extension}"
            new_path = parent_dir / new_name
            
            if not new_path.exists():
                return new_path
            
            counter += 1
            
            # Prevent infinite loops
            if counter > 1000:
                # Use timestamp as fallback
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                new_name = f"{base_name}_{timestamp}{extension}"
                return parent_dir / new_name
    
    def get_category_statistics(self, directory_path: Path) -> Dict[str, int]:
        """
        Get statistics of file categories in a directory.
        
        Args:
            directory_path: Directory to analyze
            
        Returns:
            Dictionary mapping category names to file counts
        """
        stats = {category.value: 0 for category in FileCategory}
        
        try:
            if not directory_path.exists() or not directory_path.is_dir():
                return stats
            
            for file_path in directory_path.iterdir():
                if file_path.is_file():
                    category = self.detect_file_category(file_path)
                    stats[category.value] += 1
            
        except Exception as e:
            self.logger.error(f"Error getting category statistics: {e}")
        
        return stats
    
    def preview_organization(self, source_path: Path) -> Dict[str, List[str]]:
        """
        Preview how files would be organized without actually moving them.
        
        Args:
            source_path: Source directory to preview
            
        Returns:
            Dictionary mapping category names to lists of file names
        """
        preview = {category.value: [] for category in FileCategory}
        
        try:
            if not source_path.exists() or not source_path.is_dir():
                return preview
            
            for file_path in source_path.iterdir():
                if file_path.is_file():
                    category = self.detect_file_category(file_path)
                    preview[category.value].append(file_path.name)
            
        except Exception as e:
            self.logger.error(f"Error creating organization preview: {e}")
        
        return preview
    
    def add_custom_category(self, category_name: str, extensions: List[str]) -> bool:
        """
        Add a custom file category with extensions.
        
        Args:
            category_name: Name of the new category
            extensions: List of file extensions for this category
            
        Returns:
            True if category was added successfully
        """
        try:
            # Normalize extensions (ensure they start with '.')
            normalized_extensions = []
            for ext in extensions:
                if not ext.startswith('.'):
                    ext = '.' + ext
                normalized_extensions.append(ext.lower())
            
            self.category_mappings[category_name] = normalized_extensions
            self.logger.info(f"Added custom category '{category_name}' with extensions: {normalized_extensions}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error adding custom category: {e}")
            return False