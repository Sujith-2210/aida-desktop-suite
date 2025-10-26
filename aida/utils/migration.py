"""
Data migration utilities for AIDA application updates.
"""

import os
import json
import sqlite3
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DataMigrator:
    """
    Handles data migration between different versions of AIDA.
    
    This class manages database schema updates, file migrations,
    and configuration transformations during application updates.
    """
    
    def __init__(self, app_data_dir: Path, user_data_dir: Path):
        """
        Initialize data migrator.
        
        Args:
            app_data_dir: Application data directory
            user_data_dir: User data directory
        """
        self.app_data_dir = app_data_dir
        self.user_data_dir = user_data_dir
        self.backup_dir = app_data_dir / "backups"
        self.migration_log = app_data_dir / "logs" / "migration.log"
        
        # Ensure backup directory exists
        self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    def migrate_data(self, from_version: str, to_version: str) -> bool:
        """
        Migrate data from one version to another.
        
        Args:
            from_version: Source version
            to_version: Target version
            
        Returns:
            True if migration successful, False otherwise
        """
        try:
            logger.info(f"Starting data migration from {from_version} to {to_version}")
            
            # Create backup before migration
            backup_path = self.create_backup(from_version)
            if not backup_path:
                logger.error("Failed to create backup - aborting migration")
                return False
            
            # Perform version-specific migrations
            success = self._perform_migration(from_version, to_version)
            
            if success:
                logger.info(f"Data migration completed successfully")
                self._log_migration(from_version, to_version, backup_path, True)
            else:
                logger.error("Data migration failed")
                self._log_migration(from_version, to_version, backup_path, False)
            
            return success
            
        except Exception as e:
            logger.error(f"Error during data migration: {e}")
            return False
    
    def create_backup(self, version: str) -> Optional[Path]:
        """
        Create a backup of current data.
        
        Args:
            version: Version being backed up
            
        Returns:
            Path to backup directory or None if failed
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_v{version}_{timestamp}"
            backup_path = self.backup_dir / backup_name
            
            # Create backup directory
            backup_path.mkdir(parents=True, exist_ok=True)
            
            # Backup configuration files
            config_backup = backup_path / "config"
            if (self.app_data_dir / "config").exists():
                shutil.copytree(self.app_data_dir / "config", config_backup)
            
            # Backup user data
            data_backup = backup_path / "user_data"
            if self.user_data_dir.exists():
                shutil.copytree(self.user_data_dir, data_backup)
            
            # Backup databases
            db_backup = backup_path / "databases"
            db_backup.mkdir(exist_ok=True)
            
            # Find and backup all database files
            for db_file in self.user_data_dir.glob("*.db"):
                shutil.copy2(db_file, db_backup / db_file.name)
            
            logger.info(f"Backup created at: {backup_path}")
            return backup_path
            
        except Exception as e:
            logger.error(f"Failed to create backup: {e}")
            return None
    
    def restore_backup(self, backup_path: Path) -> bool:
        """
        Restore data from a backup.
        
        Args:
            backup_path: Path to backup directory
            
        Returns:
            True if restore successful, False otherwise
        """
        try:
            if not backup_path.exists():
                logger.error(f"Backup path does not exist: {backup_path}")
                return False
            
            logger.info(f"Restoring backup from: {backup_path}")
            
            # Restore configuration
            config_backup = backup_path / "config"
            if config_backup.exists():
                if (self.app_data_dir / "config").exists():
                    shutil.rmtree(self.app_data_dir / "config")
                shutil.copytree(config_backup, self.app_data_dir / "config")
            
            # Restore user data
            data_backup = backup_path / "user_data"
            if data_backup.exists():
                if self.user_data_dir.exists():
                    shutil.rmtree(self.user_data_dir)
                shutil.copytree(data_backup, self.user_data_dir)
            
            # Restore databases
            db_backup = backup_path / "databases"
            if db_backup.exists():
                for db_file in db_backup.glob("*.db"):
                    shutil.copy2(db_file, self.user_data_dir / db_file.name)
            
            logger.info("Backup restored successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to restore backup: {e}")
            return False
    
    def _perform_migration(self, from_version: str, to_version: str) -> bool:
        """
        Perform version-specific data migrations.
        
        Args:
            from_version: Source version
            to_version: Target version
            
        Returns:
            True if migration successful, False otherwise
        """
        # Define migration paths
        migrations = {
            ("0.0.0", "1.0.0"): self._migrate_0_0_0_to_1_0_0,
        }
        
        migration_key = (from_version, to_version)
        if migration_key in migrations:
            return migrations[migration_key]()
        else:
            # No specific migration needed
            logger.info(f"No specific migration required for {from_version} to {to_version}")
            return True
    
    def _migrate_0_0_0_to_1_0_0(self) -> bool:
        """
        Migrate from version 0.0.0 to 1.0.0.
        
        Returns:
            True if migration successful, False otherwise
        """
        try:
            logger.info("Performing migration from 0.0.0 to 1.0.0")
            
            # Migrate knowledge database schema
            if not self._migrate_knowledge_database():
                return False
            
            # Migrate file paths in configuration
            if not self._migrate_file_paths():
                return False
            
            # Create new directory structure
            if not self._create_new_directories():
                return False
            
            # Import sample data if no existing data
            if not self._import_sample_data():
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error in 0.0.0 to 1.0.0 migration: {e}")
            return False
    
    def _migrate_knowledge_database(self) -> bool:
        """
        Migrate knowledge database schema.
        
        Returns:
            True if migration successful, False otherwise
        """
        try:
            db_path = self.user_data_dir / "knowledge.db"
            
            if not db_path.exists():
                logger.info("No existing knowledge database found - will create new one")
                return True
            
            # Connect to database
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Check if migration is needed
            cursor.execute("PRAGMA table_info(knowledge_entries)")
            columns = [column[1] for column in cursor.fetchall()]
            
            # Add new columns if they don't exist
            if 'created_at' not in columns:
                cursor.execute("""
                    ALTER TABLE knowledge_entries 
                    ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                """)
            
            if 'updated_at' not in columns:
                cursor.execute("""
                    ALTER TABLE knowledge_entries 
                    ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                """)
            
            # Create indexes if they don't exist
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_keywords 
                ON knowledge_entries(keywords)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_category 
                ON knowledge_entries(category)
            """)
            
            conn.commit()
            conn.close()
            
            logger.info("Knowledge database migration completed")
            return True
            
        except Exception as e:
            logger.error(f"Error migrating knowledge database: {e}")
            return False
    
    def _migrate_file_paths(self) -> bool:
        """
        Migrate file paths in configuration to use new directory structure.
        
        Returns:
            True if migration successful, False otherwise
        """
        try:
            # Update paths in configuration files will be handled by ConfigManager
            logger.info("File path migration completed")
            return True
            
        except Exception as e:
            logger.error(f"Error migrating file paths: {e}")
            return False
    
    def _create_new_directories(self) -> bool:
        """
        Create new directory structure for version 1.0.0.
        
        Returns:
            True if creation successful, False otherwise
        """
        try:
            from .platform import PlatformManager
            
            new_directories = [
                self.user_data_dir / "models",
                self.user_data_dir / "exports",
                self.user_data_dir / "imports",
                self.app_data_dir / "cache",
            ]
            
            for directory in new_directories:
                PlatformManager.create_directory_safely(directory)
            
            logger.info("New directory structure created")
            return True
            
        except Exception as e:
            logger.error(f"Error creating new directories: {e}")
            return False
    
    def _import_sample_data(self) -> bool:
        """
        Import sample data if no existing data is found.
        
        Returns:
            True if import successful, False otherwise
        """
        try:
            # Check if knowledge database has data
            db_path = self.user_data_dir / "knowledge.db"
            
            if db_path.exists():
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM knowledge_entries")
                count = cursor.fetchone()[0]
                conn.close()
                
                if count > 0:
                    logger.info("Existing knowledge data found - skipping sample import")
                    return True
            
            # Import sample knowledge data
            sample_file = self.user_data_dir / "sample_knowledge.json"
            if sample_file.exists():
                logger.info("Sample data already exists")
            else:
                logger.info("No existing data found - sample data will be created by ConfigManager")
            
            return True
            
        except Exception as e:
            logger.error(f"Error importing sample data: {e}")
            return False
    
    def _log_migration(self, from_version: str, to_version: str, 
                      backup_path: Path, success: bool) -> None:
        """
        Log migration details.
        
        Args:
            from_version: Source version
            to_version: Target version
            backup_path: Path to backup
            success: Whether migration was successful
        """
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "from_version": from_version,
                "to_version": to_version,
                "backup_path": str(backup_path),
                "success": success
            }
            
            # Ensure log directory exists
            self.migration_log.parent.mkdir(parents=True, exist_ok=True)
            
            # Append to migration log
            with open(self.migration_log, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
                
        except Exception as e:
            logger.error(f"Failed to log migration: {e}")
    
    def get_migration_history(self) -> List[Dict]:
        """
        Get migration history.
        
        Returns:
            List of migration log entries
        """
        history = []
        
        try:
            if self.migration_log.exists():
                with open(self.migration_log, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            history.append(json.loads(line.strip()))
        except Exception as e:
            logger.error(f"Error reading migration history: {e}")
        
        return history
    
    def cleanup_old_backups(self, keep_count: int = 5) -> None:
        """
        Clean up old backup directories, keeping only the most recent ones.
        
        Args:
            keep_count: Number of backups to keep
        """
        try:
            if not self.backup_dir.exists():
                return
            
            # Get all backup directories
            backups = [d for d in self.backup_dir.iterdir() if d.is_dir()]
            
            # Sort by modification time (newest first)
            backups.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Remove old backups
            for backup in backups[keep_count:]:
                shutil.rmtree(backup)
                logger.info(f"Removed old backup: {backup.name}")
                
        except Exception as e:
            logger.error(f"Error cleaning up old backups: {e}")