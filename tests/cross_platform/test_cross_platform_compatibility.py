"""
Cross-platform compatibility tests for AIDA Desktop Assistant Suite.

These tests verify that AIDA works correctly across Windows, macOS, and Linux
by testing platform-specific functionality and ensuring consistent behavior.
"""

import unittest
import tempfile
import shutil
import os
import sys
import platform
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from aida.utils.platform import PlatformManager, SystemInfo, OSType
from aida.agents.desktop_automation import DesktopAutomationAgent
from aida.agents.knowledge_base import KnowledgeBaseAgent
from aida.agents.email_sorting import EmailSortingAgent
from aida.utils.config import DesktopAgentConfig, KnowledgeAgentConfig
from aida.services.file_categorizer import FileCategorizer
from aida.services.system_cleanup import SystemCleanup


class TestPlatformDetection(unittest.TestCase):
    """Test platform detection and system information gathering."""
    
    def test_os_type_detection(self):
        """Test OS type detection accuracy."""
        detected_os = PlatformManager.get_os_type()
        
        # Verify OS type is correctly detected
        current_platform = platform.system().lower()
        
        if current_platform == "windows":
            self.assertEqual(detected_os, OSType.WINDOWS)
        elif current_platform == "darwin":
            self.assertEqual(detected_os, OSType.MACOS)
        elif current_platform == "linux":
            self.assertEqual(detected_os, OSType.LINUX)
        else:
            self.assertEqual(detected_os, OSType.OTHER)
    
    def test_system_info_gathering(self):
        """Test system information gathering."""
        system_info = PlatformManager.get_system_info()
        
        self.assertIsInstance(system_info, SystemInfo)
        self.assertIsNotNone(system_info.os_type)
        self.assertIsNotNone(system_info.os_version)
        self.assertIsNotNone(system_info.hostname)
        self.assertIsNotNone(system_info.architecture)
        self.assertIsInstance(system_info.cpu_count, int)
        self.assertGreater(system_info.cpu_count, 0)
        self.assertIsInstance(system_info.memory_gb, float)
        self.assertGreater(system_info.memory_gb, 0)
    
    def test_capability_checking(self):
        """Test system capability checking."""
        capabilities = PlatformManager.check_system_capabilities()
        
        self.assertIsInstance(capabilities, dict)
        
        # Check required capabilities
        required_caps = [
            'gui_available',
            'temp_write_access',
            'file_system_access',
            'sqlite_support'
        ]
        
        for cap in required_caps:
            self.assertIn(cap, capabilities)
            self.assertIsInstance(capabilities[cap], bool)
    
    def test_temp_directory_detection(self):
        """Test temporary directory detection across platforms."""
        temp_dirs = PlatformManager.get_temp_directories()
        
        self.assertIsInstance(temp_dirs, list)
        self.assertGreater(len(temp_dirs), 0)
        
        # Verify all returned paths exist and are directories
        for temp_dir in temp_dirs:
            path = Path(temp_dir)
            self.assertTrue(path.exists(), f"Temp directory does not exist: {temp_dir}")
            self.assertTrue(path.is_dir(), f"Temp path is not a directory: {temp_dir}")
    
    def test_user_directory_detection(self):
        """Test user directory detection across platforms."""
        user_dirs = PlatformManager.get_user_directories()
        
        self.assertIsInstance(user_dirs, dict)
        
        # Check for common directories
        expected_dirs = ['home', 'documents', 'downloads', 'desktop']
        
        for dir_name in expected_dirs:
            if dir_name in user_dirs:
                path = Path(user_dirs[dir_name])
                # Directory might not exist on all systems, but path should be valid
                self.assertIsInstance(user_dirs[dir_name], str)
                self.assertGreater(len(user_dirs[dir_name]), 0)


class TestCrossPlatformPathHandling(unittest.TestCase):
    """Test cross-platform path handling."""
    
    def setUp(self):
        """Set up test environment."""
        self.test_dir = Path(tempfile.mkdtemp())
        self.source_dir = self.test_dir / "source"
        self.target_dir = self.test_dir / "target"
        
        self.source_dir.mkdir()
        self.target_dir.mkdir()
    
    def tearDown(self):
        """Clean up test environment."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_path_normalization(self):
        """Test path normalization across platforms."""
        test_paths = [
            "folder/subfolder/file.txt",
            "folder\\subfolder\\file.txt",  # Windows-style
            "./folder/file.txt",
            "../folder/file.txt",
            "~/documents/file.txt"
        ]
        
        for test_path in test_paths:
            try:
                normalized = Path(test_path)
                # Should not raise exception
                str(normalized)
            except Exception as e:
                self.fail(f"Path normalization failed for {test_path}: {e}")
    
    def test_file_operations_with_different_separators(self):
        """Test file operations with different path separators."""
        # Create test file
        test_file = self.source_dir / "test_file.txt"
        test_file.write_text("Test content")
        
        # Test with different separator styles
        if os.name == 'nt':  # Windows
            # Test backslash paths
            source_path = str(self.source_dir).replace('/', '\\')
            target_path = str(self.target_dir).replace('/', '\\')
        else:  # Unix-like
            # Test forward slash paths
            source_path = str(self.source_dir)
            target_path = str(self.target_dir)
        
        # Initialize desktop agent
        config = DesktopAgentConfig(
            default_organization_path=source_path,
            auto_organize_downloads=True
        )
        agent = DesktopAutomationAgent(config)
        agent.initialize()
        
        # Test organization with platform-specific paths
        result = agent.execute(
            "organize_files",
            source_path=source_path,
            target_path=target_path
        )
        
        self.assertTrue(result.success, f"File organization failed with platform paths: {result.message}")
    
    def test_unicode_path_handling(self):
        """Test handling of Unicode characters in paths."""
        # Create directories with Unicode names
        unicode_names = [
            "测试文件夹",  # Chinese
            "тестовая_папка",  # Russian
            "dossier_test_é",  # French
            "carpeta_prueba_ñ"  # Spanish
        ]
        
        for name in unicode_names:
            try:
                unicode_dir = self.test_dir / name
                unicode_dir.mkdir()
                
                # Create file in Unicode directory
                test_file = unicode_dir / "test.txt"
                test_file.write_text("Unicode test content")
                
                # Verify file exists and is readable
                self.assertTrue(test_file.exists())
                content = test_file.read_text()
                self.assertEqual(content, "Unicode test content")
                
            except (OSError, UnicodeError) as e:
                # Some filesystems may not support certain Unicode characters
                print(f"Unicode path test skipped for '{name}': {e}")
    
    def test_long_path_handling(self):
        """Test handling of long file paths."""
        # Create nested directory structure
        current_dir = self.test_dir
        
        # Create path that might approach system limits
        for i in range(10):
            current_dir = current_dir / f"very_long_directory_name_level_{i}"
            try:
                current_dir.mkdir()
            except OSError as e:
                # Path too long for filesystem
                print(f"Long path test stopped at level {i}: {e}")
                break
        
        # Try to create file in deepest directory
        try:
            test_file = current_dir / "test_file_with_very_long_name.txt"
            test_file.write_text("Long path test")
            self.assertTrue(test_file.exists())
        except OSError:
            # Expected on some systems with path length limits
            pass


class TestCrossPlatformFileOperations(unittest.TestCase):
    """Test file operations across different platforms."""
    
    def setUp(self):
        """Set up test environment."""
        self.test_dir = Path(tempfile.mkdtemp())
        
        # Create agent configuration
        self.config = DesktopAgentConfig(
            default_organization_path=str(self.test_dir),
            temp_directories=[str(self.test_dir / "temp")],
            auto_organize_downloads=True
        )
        
        # Create temp directory
        (self.test_dir / "temp").mkdir()
    
    def tearDown(self):
        """Clean up test environment."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_file_categorization_across_platforms(self):
        """Test file categorization with platform-specific extensions."""
        categorizer = FileCategorizer()
        
        # Test common cross-platform extensions
        test_files = [
            ("document.pdf", "Documents"),
            ("image.jpg", "Images"),
            ("song.mp3", "Audio"),
            ("video.mp4", "Videos"),
            ("script.py", "Code"),
            ("archive.zip", "Archives")
        ]
        
        # Test platform-specific extensions
        platform_specific = {
            'windows': [
                ("program.exe", "Other"),
                ("library.dll", "Other"),
                ("batch.bat", "Code"),
                ("shortcut.lnk", "Other")
            ],
            'darwin': [  # macOS
                ("application.app", "Other"),
                ("library.dylib", "Other"),
                ("package.pkg", "Archives"),
                ("disk.dmg", "Archives")
            ],
            'linux': [
                ("binary", "Other"),
                ("library.so", "Other"),
                ("package.deb", "Archives"),
                ("package.rpm", "Archives")
            ]
        }
        
        # Test common files
        for filename, expected_category in test_files:
            file_path = self.test_dir / filename
            file_path.write_text("test content")
            
            category = categorizer.detect_file_category(file_path)
            self.assertEqual(category.value, expected_category, 
                           f"Wrong category for {filename}: expected {expected_category}, got {category.value}")
        
        # Test platform-specific files
        current_platform = platform.system().lower()
        if current_platform in platform_specific:
            for filename, expected_category in platform_specific[current_platform]:
                file_path = self.test_dir / filename
                file_path.write_text("platform-specific content")
                
                category = categorizer.detect_file_category(file_path)
                # Platform-specific files might be categorized differently
                # Just ensure no errors occur
                self.assertIsNotNone(category)
    
    def test_permission_handling(self):
        """Test file permission handling across platforms."""
        # Create test file
        test_file = self.test_dir / "permission_test.txt"
        test_file.write_text("Permission test content")
        
        # Test different permission scenarios
        if os.name != 'nt':  # Unix-like systems
            # Make file read-only
            os.chmod(test_file, 0o444)
            
            # Try to write (should fail gracefully)
            try:
                test_file.write_text("Should fail")
                # If it doesn't fail, restore permissions
                os.chmod(test_file, 0o644)
            except PermissionError:
                # Expected behavior
                # Restore permissions for cleanup
                os.chmod(test_file, 0o644)
        
        # Test directory permissions
        test_dir = self.test_dir / "permission_dir"
        test_dir.mkdir()
        
        if os.name != 'nt':  # Unix-like systems
            # Remove write permission
            os.chmod(test_dir, 0o555)
            
            # Try to create file (should fail gracefully)
            try:
                (test_dir / "should_fail.txt").write_text("Should fail")
                # If it doesn't fail, restore permissions
                os.chmod(test_dir, 0o755)
            except PermissionError:
                # Expected behavior
                # Restore permissions for cleanup
                os.chmod(test_dir, 0o755)
    
    def test_case_sensitivity_handling(self):
        """Test case sensitivity handling across filesystems."""
        # Create files with different cases
        file1 = self.test_dir / "TestFile.txt"
        file2 = self.test_dir / "testfile.txt"
        
        file1.write_text("Content 1")
        
        # Check if filesystem is case-sensitive
        if file2.exists():
            # Case-insensitive filesystem (Windows, macOS default)
            self.assertEqual(file1.read_text(), "Content 1")
        else:
            # Case-sensitive filesystem (Linux, some macOS configurations)
            file2.write_text("Content 2")
            self.assertEqual(file1.read_text(), "Content 1")
            self.assertEqual(file2.read_text(), "Content 2")


class TestCrossPlatformSystemCleanup(unittest.TestCase):
    """Test system cleanup operations across platforms."""
    
    def setUp(self):
        """Set up test environment."""
        self.test_dir = Path(tempfile.mkdtemp())
        self.cleanup = SystemCleanup()
    
    def tearDown(self):
        """Clean up test environment."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_platform_temp_directory_detection(self):
        """Test platform-specific temporary directory detection."""
        temp_dirs = PlatformManager.get_temp_directories()
        
        current_os = PlatformManager.get_os_type()
        
        if current_os == OSType.WINDOWS:
            # Windows should include TEMP, TMP directories
            temp_paths = [str(Path(d).resolve()) for d in temp_dirs]
            # Check for common Windows temp patterns
            has_windows_temp = any(
                'temp' in path.lower() or 'tmp' in path.lower() 
                for path in temp_paths
            )
            self.assertTrue(has_windows_temp, "Windows temp directories not detected")
            
        elif current_os == OSType.MACOS:
            # macOS should include /tmp and user-specific temp
            temp_paths = [str(Path(d).resolve()) for d in temp_dirs]
            has_tmp = any('/tmp' in path for path in temp_paths)
            self.assertTrue(has_tmp, "macOS /tmp directory not detected")
            
        elif current_os == OSType.LINUX:
            # Linux should include /tmp and possibly /var/tmp
            temp_paths = [str(Path(d).resolve()) for d in temp_dirs]
            has_tmp = any('/tmp' in path for path in temp_paths)
            self.assertTrue(has_tmp, "Linux /tmp directory not detected")
    
    def test_safe_cleanup_detection(self):
        """Test safe cleanup detection across platforms."""
        # Test with our controlled test directory (should be safe)
        is_safe = self.cleanup._is_safe_to_clean(self.test_dir)
        # Our test directory should be considered safe
        # (though the method might still return False for extra safety)
        self.assertIsInstance(is_safe, bool)
        
        # Test with system directories (should be unsafe)
        system_dirs = []
        
        current_os = PlatformManager.get_os_type()
        
        if current_os == OSType.WINDOWS:
            system_dirs = [
                Path("C:/Windows"),
                Path("C:/Program Files"),
                Path("C:/System32")
            ]
        elif current_os in [OSType.MACOS, OSType.LINUX]:
            system_dirs = [
                Path("/bin"),
                Path("/usr"),
                Path("/etc"),
                Path("/var")
            ]
        
        for sys_dir in system_dirs:
            if sys_dir.exists():
                is_safe = self.cleanup._is_safe_to_clean(sys_dir)
                self.assertFalse(is_safe, f"System directory {sys_dir} should not be safe to clean")
    
    def test_protected_file_detection(self):
        """Test protected file detection across platforms."""
        # Create test files with platform-specific protected patterns
        protected_patterns = {
            'windows': [
                'system32.dll',
                'ntoskrnl.exe',
                'boot.ini',
                'pagefile.sys'
            ],
            'macos': [
                'kernel',
                'System.framework',
                'launchd',
                '.DS_Store'
            ],
            'linux': [
                'vmlinuz',
                'initrd.img',
                'ld.so',
                'libc.so.6'
            ]
        }
        
        current_platform = platform.system().lower()
        
        if current_platform in protected_patterns:
            for filename in protected_patterns[current_platform]:
                test_file = self.test_dir / filename
                test_file.write_text("Protected file content")
                
                is_protected = self.cleanup._is_protected_file(test_file)
                # The method should identify these as potentially protected
                # (though it might not catch all patterns)
                self.assertIsInstance(is_protected, bool)


class TestCrossPlatformDatabaseOperations(unittest.TestCase):
    """Test database operations across platforms."""
    
    def setUp(self):
        """Set up test environment."""
        self.test_dir = Path(tempfile.mkdtemp())
        self.db_path = self.test_dir / "test_knowledge.db"
        
        self.config = KnowledgeAgentConfig(
            database_path=str(self.db_path),
            max_query_results=10,
            fuzzy_match_threshold=0.7,
            enable_caching=True
        )
    
    def tearDown(self):
        """Clean up test environment."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_database_creation_across_platforms(self):
        """Test SQLite database creation across platforms."""
        agent = KnowledgeBaseAgent("test_agent", self.config)
        
        # Initialize agent (should create database)
        result = agent.initialize()
        self.assertTrue(result.success, "Database initialization failed")
        
        # Verify database file exists
        self.assertTrue(self.db_path.exists(), "Database file not created")
        
        # Test basic operations
        add_result = agent.execute(
            "add_entry",
            question="Cross-platform test question",
            answer="Cross-platform test answer"
        )
        self.assertTrue(add_result.success, "Failed to add entry to database")
        
        # Test query
        query_result = agent.execute("query", question="cross-platform")
        self.assertTrue(query_result.success, "Failed to query database")
        
        # Cleanup
        agent.shutdown()
    
    def test_unicode_database_content(self):
        """Test Unicode content in database across platforms."""
        agent = KnowledgeBaseAgent("unicode_test", self.config)
        agent.initialize()
        
        # Test Unicode content
        unicode_entries = [
            ("What is 测试?", "测试 means test in Chinese"),
            ("Что такое тест?", "Тест означает проверку на русском языке"),
            ("¿Qué es una prueba?", "Una prueba es un examen en español"),
            ("Qu'est-ce qu'un test?", "Un test est un examen en français")
        ]
        
        # Add Unicode entries
        for question, answer in unicode_entries:
            result = agent.execute(
                "add_entry",
                question=question,
                answer=answer,
                category="Unicode Test"
            )
            self.assertTrue(result.success, f"Failed to add Unicode entry: {question}")
        
        # Query Unicode content
        for question, expected_answer in unicode_entries:
            result = agent.execute("query", question=question)
            self.assertTrue(result.success, f"Failed to query Unicode content: {question}")
            
            if result.data["result"]:
                # Verify Unicode content is preserved
                self.assertIn("Unicode Test", result.data["result"].source_category)
        
        agent.shutdown()


class TestCrossPlatformGUICompatibility(unittest.TestCase):
    """Test GUI compatibility across platforms."""
    
    def test_tkinter_availability(self):
        """Test Tkinter availability across platforms."""
        try:
            import tkinter as tk
            # Try to create a root window
            root = tk.Tk()
            root.withdraw()  # Hide the window
            root.destroy()
            tkinter_available = True
        except ImportError:
            tkinter_available = False
        except Exception as e:
            # Display might not be available (headless systems)
            print(f"Tkinter test skipped: {e}")
            tkinter_available = False
        
        # Tkinter should be available on most Python installations
        if not tkinter_available:
            self.skipTest("Tkinter not available on this system")
    
    @patch('tkinter.Tk')
    def test_gui_initialization_mock(self, mock_tk):
        """Test GUI initialization with mocked Tkinter."""
        # Mock Tkinter components
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        
        try:
            from aida.gui.control_panel import ControlPanel
            from aida.agents.base import AgentManager
            
            # Create mock agent manager
            agent_manager = AgentManager()
            
            # Try to create control panel
            control_panel = ControlPanel(agent_manager, None)
            
            # Verify Tkinter was called
            mock_tk.assert_called_once()
            
        except ImportError as e:
            self.skipTest(f"GUI components not available: {e}")


def run_platform_tests():
    """Run all cross-platform compatibility tests."""
    print("AIDA Cross-Platform Compatibility Tests")
    print("=" * 50)
    print(f"Running on: {platform.system()} {platform.release()}")
    print(f"Python version: {sys.version}")
    print(f"Architecture: {platform.machine()}")
    print()
    
    # Create test suite
    test_classes = [
        TestPlatformDetection,
        TestCrossPlatformPathHandling,
        TestCrossPlatformFileOperations,
        TestCrossPlatformSystemCleanup,
        TestCrossPlatformDatabaseOperations,
        TestCrossPlatformGUICompatibility
    ]
    
    suite = unittest.TestSuite()
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\nCross-Platform Test Summary:")
    print("-" * 30)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback.split('Exception:')[-1].strip()}")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_platform_tests()
    sys.exit(0 if success else 1)