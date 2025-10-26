"""
Platform abstraction layer for OS-independent operations.
"""

import os
import platform
import tempfile
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class OSType(Enum):
    """Supported operating system types."""
    WINDOWS = "windows"
    MACOS = "macos"
    LINUX = "linux"
    UNKNOWN = "unknown"


@dataclass
class SystemInfo:
    """System information structure."""
    os_type: OSType
    os_version: str
    architecture: str
    python_version: str
    hostname: str
    username: str


class PlatformManager:
    """
    Provides OS-independent operations and system information.
    
    This class abstracts platform-specific operations to ensure
    consistent behavior across Windows, macOS, and Linux.
    """
    
    @staticmethod
    def get_os_type() -> OSType:
        """
        Detect the current operating system.
        
        Returns:
            OSType enumeration value
        """
        system = platform.system().lower()
        if system == "windows":
            return OSType.WINDOWS
        elif system == "darwin":
            return OSType.MACOS
        elif system == "linux":
            return OSType.LINUX
        else:
            return OSType.UNKNOWN
    
    @staticmethod
    def get_system_info() -> SystemInfo:
        """
        Get comprehensive system information.
        
        Returns:
            SystemInfo object with system details
        """
        return SystemInfo(
            os_type=PlatformManager.get_os_type(),
            os_version=platform.platform(),
            architecture=platform.machine(),
            python_version=platform.python_version(),
            hostname=platform.node(),
            username=os.getenv('USER') or os.getenv('USERNAME') or 'unknown'
        )
    
    @staticmethod
    def get_temp_directories() -> List[Path]:
        """
        Get OS-specific temporary directories.
        
        Returns:
            List of Path objects for temporary directories
        """
        os_type = PlatformManager.get_os_type()
        temp_dirs = []
        
        # Add system temporary directory
        temp_dirs.append(Path(tempfile.gettempdir()))
        
        if os_type == OSType.WINDOWS:
            # Windows-specific temp directories
            if os.getenv('TEMP'):
                temp_dirs.append(Path(os.getenv('TEMP')))
            if os.getenv('TMP'):
                temp_dirs.append(Path(os.getenv('TMP')))
            
            # Windows cache directories
            localappdata = os.getenv('LOCALAPPDATA')
            if localappdata:
                temp_dirs.extend([
                    Path(localappdata) / 'Temp',
                    Path(localappdata) / 'Microsoft' / 'Windows' / 'INetCache',
                ])
        
        elif os_type == OSType.MACOS:
            # macOS-specific temp directories
            user = os.getenv('USER', 'unknown')
            temp_dirs.extend([
                Path(f'/var/folders'),  # System temp (will need recursive search)
                Path.home() / 'Library' / 'Caches',
                Path(f'/tmp'),
                Path(f'/private/tmp'),
            ])
        
        elif os_type == OSType.LINUX:
            # Linux-specific temp directories
            temp_dirs.extend([
                Path('/tmp'),
                Path('/var/tmp'),
                Path.home() / '.cache',
            ])
            
            # Check for XDG cache directory
            xdg_cache = os.getenv('XDG_CACHE_HOME')
            if xdg_cache:
                temp_dirs.append(Path(xdg_cache))
        
        # Remove duplicates and filter existing directories
        unique_dirs = []
        seen = set()
        for temp_dir in temp_dirs:
            if temp_dir not in seen and temp_dir.exists():
                unique_dirs.append(temp_dir)
                seen.add(temp_dir)
        
        return unique_dirs
    
    @staticmethod
    def get_user_directories() -> Dict[str, Path]:
        """
        Get standard user directories (Downloads, Documents, etc.).
        
        Returns:
            Dictionary mapping directory names to Path objects
        """
        os_type = PlatformManager.get_os_type()
        home = Path.home()
        user_dirs = {
            'home': home,
            'desktop': home / 'Desktop',
            'documents': home / 'Documents',
            'downloads': home / 'Downloads',
        }
        
        if os_type == OSType.WINDOWS:
            # Windows-specific directories
            user_dirs.update({
                'pictures': home / 'Pictures',
                'music': home / 'Music',
                'videos': home / 'Videos',
                'appdata': Path(os.getenv('APPDATA', str(home / 'AppData' / 'Roaming'))),
                'localappdata': Path(os.getenv('LOCALAPPDATA', str(home / 'AppData' / 'Local'))),
            })
        
        elif os_type == OSType.MACOS:
            # macOS-specific directories
            user_dirs.update({
                'pictures': home / 'Pictures',
                'music': home / 'Music',
                'movies': home / 'Movies',
                'library': home / 'Library',
                'applications': home / 'Applications',
            })
        
        elif os_type == OSType.LINUX:
            # Linux-specific directories (XDG standard)
            user_dirs.update({
                'pictures': home / 'Pictures',
                'music': home / 'Music',
                'videos': home / 'Videos',
                'config': Path(os.getenv('XDG_CONFIG_HOME', str(home / '.config'))),
                'data': Path(os.getenv('XDG_DATA_HOME', str(home / '.local' / 'share'))),
                'cache': Path(os.getenv('XDG_CACHE_HOME', str(home / '.cache'))),
            })
        
        # Filter to only existing directories
        existing_dirs = {name: path for name, path in user_dirs.items() if path.exists()}
        return existing_dirs
    
    @staticmethod
    def get_application_data_dir(app_name: str = "AIDA") -> Path:
        """
        Get OS-appropriate application data directory.
        
        Args:
            app_name: Name of the application
            
        Returns:
            Path to application data directory
        """
        os_type = PlatformManager.get_os_type()
        
        if os_type == OSType.WINDOWS:
            appdata = os.getenv('LOCALAPPDATA')
            if appdata:
                return Path(appdata) / app_name
            else:
                return Path.home() / 'AppData' / 'Local' / app_name
        
        elif os_type == OSType.MACOS:
            return Path.home() / 'Library' / 'Application Support' / app_name
        
        elif os_type == OSType.LINUX:
            xdg_data = os.getenv('XDG_DATA_HOME')
            if xdg_data:
                return Path(xdg_data) / app_name.lower()
            else:
                return Path.home() / '.local' / 'share' / app_name.lower()
        
        else:
            # Fallback for unknown OS
            return Path.home() / f'.{app_name.lower()}'
    
    @staticmethod
    def get_config_dir(app_name: str = "AIDA") -> Path:
        """
        Get OS-appropriate configuration directory.
        
        Args:
            app_name: Name of the application
            
        Returns:
            Path to configuration directory
        """
        os_type = PlatformManager.get_os_type()
        
        if os_type == OSType.WINDOWS:
            appdata = os.getenv('APPDATA')
            if appdata:
                return Path(appdata) / app_name
            else:
                return Path.home() / 'AppData' / 'Roaming' / app_name
        
        elif os_type == OSType.MACOS:
            return Path.home() / 'Library' / 'Preferences' / app_name
        
        elif os_type == OSType.LINUX:
            xdg_config = os.getenv('XDG_CONFIG_HOME')
            if xdg_config:
                return Path(xdg_config) / app_name.lower()
            else:
                return Path.home() / '.config' / app_name.lower()
        
        else:
            # Fallback for unknown OS
            return Path.home() / f'.{app_name.lower()}'
    
    @staticmethod
    def is_path_safe(path: Path) -> bool:
        """
        Check if a path is safe for file operations.
        
        Args:
            path: Path to check
            
        Returns:
            True if path is safe, False otherwise
        """
        try:
            # Convert to absolute path
            abs_path = path.resolve()
            
            # Check if path exists and is accessible
            if not abs_path.exists():
                return False
            
            # Check if we have read permissions
            if not os.access(abs_path, os.R_OK):
                return False
            
            # Avoid system critical directories
            critical_paths = [
                Path('/'),
                Path('/bin'),
                Path('/sbin'),
                Path('/usr/bin'),
                Path('/usr/sbin'),
                Path('/System'),  # macOS
                Path('C:\\Windows'),  # Windows
                Path('C:\\Program Files'),  # Windows
                Path('C:\\Program Files (x86)'),  # Windows
            ]
            
            for critical in critical_paths:
                try:
                    if abs_path.is_relative_to(critical):
                        return False
                except (ValueError, AttributeError):
                    # is_relative_to not available in older Python versions
                    if str(abs_path).startswith(str(critical)):
                        return False
            
            return True
            
        except (OSError, PermissionError):
            return False
    
    @staticmethod
    def create_directory_safely(path: Path) -> bool:
        """
        Create directory with proper error handling.
        
        Args:
            path: Directory path to create
            
        Returns:
            True if creation successful, False otherwise
        """
        try:
            path.mkdir(parents=True, exist_ok=True)
            return True
        except (OSError, PermissionError) as e:
            print(f"Failed to create directory {path}: {e}")
            return False
    
    @staticmethod
    def get_file_permissions(path: Path) -> Optional[str]:
        """
        Get file permissions in a cross-platform way.
        
        Args:
            path: File path to check
            
        Returns:
            Permission string or None if unable to determine
        """
        try:
            if not path.exists():
                return None
            
            stat_info = path.stat()
            
            # Convert to octal representation
            permissions = oct(stat_info.st_mode)[-3:]
            return permissions
            
        except (OSError, PermissionError):
            return None
    
    @staticmethod
    def set_file_permissions(path: Path, permissions: int) -> bool:
        """
        Set file permissions in a cross-platform way.
        
        Args:
            path: File path to modify
            permissions: Octal permissions (e.g., 0o755)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not path.exists():
                return False
            
            os.chmod(path, permissions)
            return True
            
        except (OSError, PermissionError) as e:
            print(f"Failed to set permissions for {path}: {e}")
            return False
    
    @staticmethod
    def make_file_writable(path: Path) -> bool:
        """
        Make a file writable by removing read-only attributes.
        
        Args:
            path: File path to modify
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not path.exists():
                return False
            
            os_type = PlatformManager.get_os_type()
            
            if os_type == OSType.WINDOWS:
                # Remove read-only attribute on Windows
                import stat
                current_mode = path.stat().st_mode
                new_mode = current_mode | stat.S_IWRITE
                os.chmod(path, new_mode)
            else:
                # Unix-like systems
                os.chmod(path, 0o755)
            
            return True
            
        except (OSError, PermissionError) as e:
            print(f"Failed to make file writable {path}: {e}")
            return False
    
    @staticmethod
    def check_system_capabilities() -> Dict[str, bool]:
        """
        Check system capabilities and available features.
        
        Returns:
            Dictionary of capability names and their availability
        """
        capabilities = {}
        
        # Check if we can write to temp directories
        temp_dirs = PlatformManager.get_temp_directories()
        capabilities['temp_write_access'] = any(
            os.access(temp_dir, os.W_OK) for temp_dir in temp_dirs
        )
        
        # Check if we can create directories in user space
        try:
            test_dir = Path.home() / '.aida_test'
            test_dir.mkdir(exist_ok=True)
            capabilities['user_dir_creation'] = True
            test_dir.rmdir()
        except (OSError, PermissionError):
            capabilities['user_dir_creation'] = False
        
        # Check if we have admin/root privileges
        capabilities['admin_privileges'] = os.getuid() == 0 if hasattr(os, 'getuid') else False
        
        # Check available disk space in home directory
        try:
            import shutil
            _, _, free_bytes = shutil.disk_usage(Path.home())
            capabilities['sufficient_disk_space'] = free_bytes > 100 * 1024 * 1024  # 100MB
        except (OSError, AttributeError):
            capabilities['sufficient_disk_space'] = True  # Assume sufficient if can't check
        
        # Check if GUI is available
        capabilities['gui_available'] = PlatformManager._check_gui_availability()
        
        return capabilities
    
    @staticmethod
    def _check_gui_availability() -> bool:
        """
        Check if GUI environment is available.
        
        Returns:
            True if GUI is available, False otherwise
        """
        os_type = PlatformManager.get_os_type()
        
        if os_type == OSType.WINDOWS:
            # Windows always has GUI in normal circumstances
            return True
        
        elif os_type == OSType.MACOS:
            # macOS always has GUI in normal circumstances
            return True
        
        elif os_type == OSType.LINUX:
            # Check for X11 or Wayland display
            return (
                os.getenv('DISPLAY') is not None or 
                os.getenv('WAYLAND_DISPLAY') is not None
            )
        
        return False
    
    @staticmethod
    def get_executable_extension() -> str:
        """
        Get the appropriate executable extension for the current platform.
        
        Returns:
            File extension for executables (including the dot)
        """
        os_type = PlatformManager.get_os_type()
        
        if os_type == OSType.WINDOWS:
            return '.exe'
        else:
            return ''
    
    @staticmethod
    def get_library_extension() -> str:
        """
        Get the appropriate shared library extension for the current platform.
        
        Returns:
            File extension for shared libraries (including the dot)
        """
        os_type = PlatformManager.get_os_type()
        
        if os_type == OSType.WINDOWS:
            return '.dll'
        elif os_type == OSType.MACOS:
            return '.dylib'
        else:  # Linux and others
            return '.so'


# Global platform manager instance
platform_manager = PlatformManager()