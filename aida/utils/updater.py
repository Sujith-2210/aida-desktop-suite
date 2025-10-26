"""
Application update utilities for AIDA.
"""

import os
import json
import requests
import hashlib
import zipfile
import tempfile
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ApplicationUpdater:
    """
    Handles application updates and version management.
    
    This class can check for updates, download new versions,
    and manage the update process safely.
    """
    
    def __init__(self, current_version: str, app_data_dir: Path):
        """
        Initialize application updater.
        
        Args:
            current_version: Current application version
            app_data_dir: Application data directory
        """
        self.current_version = current_version
        self.app_data_dir = app_data_dir
        self.update_dir = app_data_dir / "updates"
        self.update_log = app_data_dir / "logs" / "updates.log"
        
        # Ensure update directory exists
        self.update_dir.mkdir(parents=True, exist_ok=True)
    
    def check_for_updates(self, update_url: Optional[str] = None) -> Dict[str, any]:
        """
        Check for available updates.
        
        Args:
            update_url: URL to check for updates (optional)
            
        Returns:
            Dictionary with update information
        """
        update_info = {
            "update_available": False,
            "latest_version": self.current_version,
            "download_url": None,
            "release_notes": None,
            "file_size": 0,
            "checksum": None,
            "error": None
        }
        
        try:
            # For now, return no updates available since we don't have a server
            # In a real implementation, this would check a remote server
            logger.info("Update check completed - no remote server configured")
            
            # Check for local update files
            local_updates = self._check_local_updates()
            if local_updates:
                update_info.update(local_updates)
            
        except Exception as e:
            logger.error(f"Error checking for updates: {e}")
            update_info["error"] = str(e)
        
        return update_info
    
    def _check_local_updates(self) -> Optional[Dict[str, any]]:
        """
        Check for local update files.
        
        Returns:
            Update information if local update found, None otherwise
        """
        try:
            update_manifest = self.update_dir / "update_manifest.json"
            
            if not update_manifest.exists():
                return None
            
            with open(update_manifest, 'r', encoding='utf-8') as f:
                manifest = json.load(f)
            
            latest_version = manifest.get("version", "0.0.0")
            
            if self._is_newer_version(latest_version, self.current_version):
                return {
                    "update_available": True,
                    "latest_version": latest_version,
                    "download_url": "local",
                    "release_notes": manifest.get("release_notes", ""),
                    "file_size": manifest.get("file_size", 0),
                    "checksum": manifest.get("checksum", ""),
                }
            
        except Exception as e:
            logger.error(f"Error checking local updates: {e}")
        
        return None
    
    def download_update(self, download_url: str, target_path: Optional[Path] = None) -> Optional[Path]:
        """
        Download update file.
        
        Args:
            download_url: URL to download from
            target_path: Target file path (optional)
            
        Returns:
            Path to downloaded file or None if failed
        """
        try:
            if download_url == "local":
                # Return local update file path
                local_update = self.update_dir / "aida_update.zip"
                return local_update if local_update.exists() else None
            
            if not target_path:
                target_path = self.update_dir / "aida_update.zip"
            
            logger.info(f"Downloading update from: {download_url}")
            
            # Download with progress tracking
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(target_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        # Log progress every 10%
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            if progress % 10 < 1:
                                logger.info(f"Download progress: {progress:.1f}%")
            
            logger.info(f"Update downloaded to: {target_path}")
            return target_path
            
        except Exception as e:
            logger.error(f"Error downloading update: {e}")
            return None
    
    def verify_update(self, update_file: Path, expected_checksum: str) -> bool:
        """
        Verify update file integrity.
        
        Args:
            update_file: Path to update file
            expected_checksum: Expected SHA256 checksum
            
        Returns:
            True if verification successful, False otherwise
        """
        try:
            if not update_file.exists():
                logger.error(f"Update file not found: {update_file}")
                return False
            
            # Calculate SHA256 checksum
            sha256_hash = hashlib.sha256()
            with open(update_file, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            
            calculated_checksum = sha256_hash.hexdigest()
            
            if calculated_checksum.lower() == expected_checksum.lower():
                logger.info("Update file verification successful")
                return True
            else:
                logger.error(f"Checksum mismatch: expected {expected_checksum}, got {calculated_checksum}")
                return False
                
        except Exception as e:
            logger.error(f"Error verifying update: {e}")
            return False
    
    def prepare_update(self, update_file: Path) -> Optional[Path]:
        """
        Prepare update for installation.
        
        Args:
            update_file: Path to update file
            
        Returns:
            Path to extracted update directory or None if failed
        """
        try:
            extract_dir = self.update_dir / "extracted"
            
            # Clean previous extraction
            if extract_dir.exists():
                import shutil
                shutil.rmtree(extract_dir)
            
            extract_dir.mkdir(parents=True, exist_ok=True)
            
            # Extract update file
            logger.info(f"Extracting update file: {update_file}")
            
            with zipfile.ZipFile(update_file, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            logger.info(f"Update extracted to: {extract_dir}")
            return extract_dir
            
        except Exception as e:
            logger.error(f"Error preparing update: {e}")
            return None
    
    def create_update_script(self, extract_dir: Path, target_dir: Path) -> Optional[Path]:
        """
        Create update script for safe installation.
        
        Args:
            extract_dir: Directory with extracted update files
            target_dir: Target installation directory
            
        Returns:
            Path to update script or None if failed
        """
        try:
            from .platform import PlatformManager
            
            os_type = PlatformManager.get_os_type()
            
            if os_type.value == "windows":
                script_path = self.update_dir / "update.bat"
                script_content = self._create_windows_update_script(extract_dir, target_dir)
            else:
                script_path = self.update_dir / "update.sh"
                script_content = self._create_unix_update_script(extract_dir, target_dir)
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            # Make script executable on Unix-like systems
            if os_type.value != "windows":
                os.chmod(script_path, 0o755)
            
            logger.info(f"Update script created: {script_path}")
            return script_path
            
        except Exception as e:
            logger.error(f"Error creating update script: {e}")
            return None
    
    def _create_windows_update_script(self, extract_dir: Path, target_dir: Path) -> str:
        """Create Windows batch update script."""
        return f"""@echo off
echo AIDA Update Script
echo Waiting for application to close...
timeout /t 5 /nobreak > nul

echo Creating backup...
if exist "{target_dir}_backup" rmdir /s /q "{target_dir}_backup"
move "{target_dir}" "{target_dir}_backup"

echo Installing update...
move "{extract_dir}" "{target_dir}"

echo Update completed successfully!
echo Starting application...
start "" "{target_dir}\\aida.exe"

echo Cleaning up...
timeout /t 2 /nobreak > nul
del "%~f0"
"""
    
    def _create_unix_update_script(self, extract_dir: Path, target_dir: Path) -> str:
        """Create Unix shell update script."""
        return f"""#!/bin/bash
echo "AIDA Update Script"
echo "Waiting for application to close..."
sleep 5

echo "Creating backup..."
if [ -d "{target_dir}_backup" ]; then
    rm -rf "{target_dir}_backup"
fi
mv "{target_dir}" "{target_dir}_backup"

echo "Installing update..."
mv "{extract_dir}" "{target_dir}"

echo "Update completed successfully!"
echo "Starting application..."
nohup "{target_dir}/aida" > /dev/null 2>&1 &

echo "Cleaning up..."
sleep 2
rm "$0"
"""
    
    def _is_newer_version(self, version1: str, version2: str) -> bool:
        """
        Compare version strings.
        
        Args:
            version1: First version string
            version2: Second version string
            
        Returns:
            True if version1 is newer than version2
        """
        try:
            # Simple version comparison (assumes semantic versioning)
            v1_parts = [int(x) for x in version1.split('.')]
            v2_parts = [int(x) for x in version2.split('.')]
            
            # Pad shorter version with zeros
            max_len = max(len(v1_parts), len(v2_parts))
            v1_parts.extend([0] * (max_len - len(v1_parts)))
            v2_parts.extend([0] * (max_len - len(v2_parts)))
            
            return v1_parts > v2_parts
            
        except Exception:
            # Fallback to string comparison
            return version1 > version2
    
    def log_update(self, update_info: Dict[str, any], success: bool) -> None:
        """
        Log update attempt.
        
        Args:
            update_info: Update information
            success: Whether update was successful
        """
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "from_version": self.current_version,
                "to_version": update_info.get("latest_version", "unknown"),
                "success": success,
                "error": update_info.get("error")
            }
            
            # Ensure log directory exists
            self.update_log.parent.mkdir(parents=True, exist_ok=True)
            
            # Append to update log
            with open(self.update_log, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
                
        except Exception as e:
            logger.error(f"Failed to log update: {e}")
    
    def get_update_history(self) -> list:
        """
        Get update history.
        
        Returns:
            List of update log entries
        """
        history = []
        
        try:
            if self.update_log.exists():
                with open(self.update_log, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            history.append(json.loads(line.strip()))
        except Exception as e:
            logger.error(f"Error reading update history: {e}")
        
        return history
    
    def cleanup_update_files(self) -> None:
        """Clean up temporary update files."""
        try:
            # Remove extracted files
            extract_dir = self.update_dir / "extracted"
            if extract_dir.exists():
                import shutil
                shutil.rmtree(extract_dir)
            
            # Remove downloaded update file
            update_file = self.update_dir / "aida_update.zip"
            if update_file.exists():
                update_file.unlink()
            
            logger.info("Update files cleaned up")
            
        except Exception as e:
            logger.error(f"Error cleaning up update files: {e}")