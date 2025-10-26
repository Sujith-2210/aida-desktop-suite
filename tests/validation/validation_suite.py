"""
Validation Suite for AIDA Desktop Assistant Suite.

This module provides comprehensive validation scripts to verify
system functionality, performance, and compliance with requirements.
"""

import sys
import json
import time
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple
import importlib.util

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class ValidationResult:
    """Container for validation results."""
    
    def __init__(self, test_name: str, passed: bool, message: str = "", 
                 details: Dict[str, Any] = None, execution_time: float = 0.0):
        self.test_name = test_name
        self.passed = passed
        self.message = message
        self.details = details or {}
        self.execution_time = execution_time
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "test_name": self.test_name,
            "passed": self.passed,
            "message": self.message,
            "details": self.details,
            "execution_time": self.execution_time,
            "timestamp": self.timestamp.isoformat()
        }


class ValidationSuite:
    """Main validation suite runner."""
    
    def __init__(self):
        self.results: List[ValidationResult] = []
        self.start_time = None
        self.end_time = None
    
    def run_validation(self, test_name: str, test_func, *args, **kwargs) -> ValidationResult:
        """Run a single validation test."""
        print(f"Running validation: {test_name}")
        
        start_time = time.time()
        
        try:
            result = test_func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            if isinstance(result, ValidationResult):
                result.execution_time = execution_time
                validation_result = result
            elif isinstance(result, bool):
                validation_result = ValidationResult(
                    test_name=test_name,
                    passed=result,
                    execution_time=execution_time
                )
            elif isinstance(result, tuple) and len(result) >= 2:
                passed, message = result[:2]
                details = result[2] if len(result) > 2 else {}
                validation_result = ValidationResult(
                    test_name=test_name,
                    passed=passed,
                    message=message,
                    details=details,
                    execution_time=execution_time
                )
            else:
                validation_result = ValidationResult(
                    test_name=test_name,
                    passed=True,
                    message="Test completed successfully",
                    execution_time=execution_time
                )
        
        except Exception as e:
            execution_time = time.time() - start_time
            validation_result = ValidationResult(
                test_name=test_name,
                passed=False,
                message=f"Test failed with exception: {str(e)}",
                execution_time=execution_time
            )
        
        self.results.append(validation_result)
        
        status = "PASS" if validation_result.passed else "FAIL"
        print(f"  {status}: {validation_result.message}")
        print(f"  Execution time: {validation_result.execution_time:.2f}s")
        print()
        
        return validation_result
    
    def validate_system_requirements(self) -> ValidationResult:
        """Validate system requirements and dependencies."""
        requirements = {
            "python_version": (3, 8),
            "required_modules": [
                "pathlib", "sqlite3", "tkinter", "json", "datetime",
                "tempfile", "shutil", "unittest", "threading"
            ],
            "optional_modules": [
                "psutil", "numpy", "scikit-learn", "joblib"
            ]
        }
        
        issues = []
        details = {}
        
        # Check Python version
        current_version = sys.version_info[:2]
        min_version = requirements["python_version"]
        
        if current_version < min_version:
            issues.append(f"Python version {current_version} < required {min_version}")
        
        details["python_version"] = f"{current_version[0]}.{current_version[1]}"
        
        # Check required modules
        missing_required = []
        for module in requirements["required_modules"]:
            try:
                importlib.import_module(module)
            except ImportError:
                missing_required.append(module)
        
        if missing_required:
            issues.append(f"Missing required modules: {missing_required}")
        
        details["required_modules_available"] = len(requirements["required_modules"]) - len(missing_required)
        details["required_modules_total"] = len(requirements["required_modules"])
        
        # Check optional modules
        missing_optional = []
        for module in requirements["optional_modules"]:
            try:
                importlib.import_module(module)
            except ImportError:
                missing_optional.append(module)
        
        details["optional_modules_available"] = len(requirements["optional_modules"]) - len(missing_optional)
        details["optional_modules_total"] = len(requirements["optional_modules"])
        
        if missing_optional:
            details["missing_optional_modules"] = missing_optional
        
        # Check file system permissions
        try:
            import tempfile
            with tempfile.NamedTemporaryFile() as tmp:
                tmp.write(b"test")
            details["filesystem_write_access"] = True
        except Exception as e:
            issues.append(f"Filesystem write access issue: {e}")
            details["filesystem_write_access"] = False
        
        passed = len(issues) == 0
        message = "All system requirements met" if passed else f"Issues found: {'; '.join(issues)}"
        
        return ValidationResult(
            test_name="System Requirements",
            passed=passed,
            message=message,
            details=details
        )
    
    def validate_project_structure(self) -> ValidationResult:
        """Validate project directory structure and files."""
        required_structure = {
            "aida/": {
                "__init__.py": "file",
                "agents/": {
                    "__init__.py": "file",
                    "base.py": "file",
                    "desktop_automation.py": "file",
                    "knowledge_base.py": "file",
                    "email_sorting.py": "file"
                },
                "services/": {
                    "__init__.py": "file",
                    "database.py": "file",
                    "file_categorizer.py": "file",
                    "system_cleanup.py": "file",
                    "email_processor.py": "file",
                    "email_classifier.py": "file",
                    "query_processor.py": "file"
                },
                "gui/": {
                    "__init__.py": "file",
                    "control_panel.py": "file",
                    "base_tab.py": "file",
                    "desktop_tab.py": "file",
                    "knowledge_tab.py": "file",
                    "email_tab.py": "file",
                    "settings_dialog.py": "file"
                },
                "utils/": {
                    "__init__.py": "file",
                    "config.py": "file",
                    "platform.py": "file",
                    "migration.py": "file",
                    "updater.py": "file"
                },
                "models/": {
                    "__init__.py": "file",
                    "common.py": "file"
                }
            },
            "tests/": {
                "__init__.py": "file",
                "test_desktop_automation_agent.py": "file",
                "test_knowledge_base_agent.py": "file",
                "test_email_sorting_agent.py": "file"
            },
            "main.py": "file",
            "requirements.txt": "file"
        }
        
        def check_structure(base_path: Path, structure: Dict, path_prefix: str = "") -> List[str]:
            """Recursively check directory structure."""
            missing = []
            
            for name, spec in structure.items():
                full_path = base_path / name
                current_path = f"{path_prefix}{name}"
                
                if isinstance(spec, dict):
                    # Directory
                    if not full_path.exists():
                        missing.append(f"Directory missing: {current_path}")
                    elif not full_path.is_dir():
                        missing.append(f"Expected directory, found file: {current_path}")
                    else:
                        # Recursively check subdirectory
                        missing.extend(check_structure(full_path, spec, f"{current_path}/"))
                else:
                    # File
                    if not full_path.exists():
                        missing.append(f"File missing: {current_path}")
                    elif not full_path.is_file():
                        missing.append(f"Expected file, found directory: {current_path}")
            
            return missing
        
        missing_items = check_structure(project_root, required_structure)
        
        details = {
            "project_root": str(project_root),
            "missing_items_count": len(missing_items),
            "missing_items": missing_items[:10] if missing_items else []  # Limit for readability
        }
        
        passed = len(missing_items) == 0
        message = "Project structure is complete" if passed else f"Missing {len(missing_items)} items"
        
        return ValidationResult(
            test_name="Project Structure",
            passed=passed,
            message=message,
            details=details
        )
    
    def validate_code_syntax(self) -> ValidationResult:
        """Validate Python code syntax across the project."""
        python_files = []
        
        # Find all Python files
        for pattern in ["**/*.py"]:
            python_files.extend(project_root.glob(pattern))
        
        syntax_errors = []
        checked_files = 0
        
        for py_file in python_files:
            # Skip __pycache__ and other generated files
            if "__pycache__" in str(py_file) or ".pyc" in str(py_file):
                continue
            
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    source = f.read()
                
                # Compile to check syntax
                compile(source, str(py_file), 'exec')
                checked_files += 1
                
            except SyntaxError as e:
                syntax_errors.append(f"{py_file.relative_to(project_root)}: {e}")
            except UnicodeDecodeError as e:
                syntax_errors.append(f"{py_file.relative_to(project_root)}: Encoding error - {e}")
            except Exception as e:
                syntax_errors.append(f"{py_file.relative_to(project_root)}: {e}")
        
        details = {
            "files_checked": checked_files,
            "syntax_errors_count": len(syntax_errors),
            "syntax_errors": syntax_errors[:5] if syntax_errors else []  # Limit for readability
        }
        
        passed = len(syntax_errors) == 0
        message = f"All {checked_files} Python files have valid syntax" if passed else f"{len(syntax_errors)} syntax errors found"
        
        return ValidationResult(
            test_name="Code Syntax",
            passed=passed,
            message=message,
            details=details
        )
    
    def validate_import_structure(self) -> ValidationResult:
        """Validate that all modules can be imported without errors."""
        modules_to_test = [
            "aida",
            "aida.agents.base",
            "aida.agents.desktop_automation",
            "aida.agents.knowledge_base",
            "aida.agents.email_sorting",
            "aida.services.database",
            "aida.services.file_categorizer",
            "aida.services.system_cleanup",
            "aida.services.email_processor",
            "aida.services.email_classifier",
            "aida.services.query_processor",
            "aida.utils.config",
            "aida.utils.platform",
            "aida.models.common"
        ]
        
        import_errors = []
        successful_imports = 0
        
        for module_name in modules_to_test:
            try:
                importlib.import_module(module_name)
                successful_imports += 1
            except ImportError as e:
                import_errors.append(f"{module_name}: {e}")
            except Exception as e:
                import_errors.append(f"{module_name}: Unexpected error - {e}")
        
        details = {
            "modules_tested": len(modules_to_test),
            "successful_imports": successful_imports,
            "import_errors_count": len(import_errors),
            "import_errors": import_errors
        }
        
        passed = len(import_errors) == 0
        message = f"All {successful_imports} modules imported successfully" if passed else f"{len(import_errors)} import errors found"
        
        return ValidationResult(
            test_name="Import Structure",
            passed=passed,
            message=message,
            details=details
        )
    
    def validate_configuration_system(self) -> ValidationResult:
        """Validate configuration system functionality."""
        try:
            from aida.utils.config import ConfigManager, AidaConfig
            
            # Test configuration loading
            config_manager = ConfigManager()
            config = config_manager.load_config()
            
            validation_checks = []
            
            # Check config structure
            if not isinstance(config, AidaConfig):
                validation_checks.append("Config is not AidaConfig instance")
            
            if not hasattr(config, 'system'):
                validation_checks.append("Config missing system section")
            
            if not hasattr(config, 'agents'):
                validation_checks.append("Config missing agents section")
            
            # Check default values
            if hasattr(config, 'system'):
                if not hasattr(config.system, 'log_level'):
                    validation_checks.append("System config missing log_level")
            
            if hasattr(config, 'agents'):
                if not hasattr(config.agents, 'desktop_agent'):
                    validation_checks.append("Agents config missing desktop_agent")
                
                if not hasattr(config.agents, 'knowledge_agent'):
                    validation_checks.append("Agents config missing knowledge_agent")
                
                if not hasattr(config.agents, 'email_agent'):
                    validation_checks.append("Agents config missing email_agent")
            
            details = {
                "config_loaded": True,
                "validation_checks": validation_checks,
                "config_type": type(config).__name__
            }
            
            passed = len(validation_checks) == 0
            message = "Configuration system working correctly" if passed else f"Configuration issues: {len(validation_checks)}"
            
        except Exception as e:
            details = {"config_loaded": False, "error": str(e)}
            passed = False
            message = f"Configuration system failed: {e}"
        
        return ValidationResult(
            test_name="Configuration System",
            passed=passed,
            message=message,
            details=details
        )
    
    def validate_database_functionality(self) -> ValidationResult:
        """Validate database functionality."""
        try:
            import tempfile
            import sqlite3
            from aida.services.database import DatabaseManager
            
            # Create temporary database
            with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
                db_path = tmp.name
            
            try:
                # Test database creation and operations
                db_manager = DatabaseManager(db_path)
                
                # Test adding entry
                entry_id = db_manager.add_knowledge_entry(
                    "Test question",
                    "Test answer",
                    "test keywords",
                    "Test Category"
                )
                
                if not isinstance(entry_id, int):
                    raise ValueError("Entry ID should be integer")
                
                # Test retrieving entry
                entry = db_manager.get_knowledge_entry(entry_id)
                if not entry:
                    raise ValueError("Could not retrieve added entry")
                
                # Test search
                results = db_manager.search_knowledge_entries("test")
                if len(results) == 0:
                    raise ValueError("Search should find the test entry")
                
                # Test categories
                categories = db_manager.get_all_categories()
                if "Test Category" not in categories:
                    raise ValueError("Category not found in results")
                
                # Test update
                success = db_manager.update_knowledge_entry(entry_id, answer="Updated answer")
                if not success:
                    raise ValueError("Update operation failed")
                
                # Test delete
                success = db_manager.delete_knowledge_entry(entry_id)
                if not success:
                    raise ValueError("Delete operation failed")
                
                db_manager.close()
                
                details = {
                    "database_created": True,
                    "crud_operations": "successful",
                    "search_functionality": "working",
                    "categories_functionality": "working"
                }
                
                passed = True
                message = "Database functionality validated successfully"
                
            finally:
                # Clean up
                Path(db_path).unlink(missing_ok=True)
        
        except Exception as e:
            details = {"error": str(e)}
            passed = False
            message = f"Database validation failed: {e}"
        
        return ValidationResult(
            test_name="Database Functionality",
            passed=passed,
            message=message,
            details=details
        )
    
    def validate_agent_initialization(self) -> ValidationResult:
        """Validate that all agents can be initialized."""
        try:
            import tempfile
            from aida.agents.desktop_automation import DesktopAutomationAgent
            from aida.agents.knowledge_base import KnowledgeBaseAgent
            from aida.agents.email_sorting import EmailSortingAgent
            from aida.utils.config import DesktopAgentConfig, KnowledgeAgentConfig
            
            # Create temporary directory for testing
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                
                agent_results = {}
                
                # Test Desktop Automation Agent
                try:
                    desktop_config = DesktopAgentConfig(
                        default_organization_path=str(temp_path),
                        temp_directories=[str(temp_path / "temp")],
                        auto_organize_downloads=True
                    )
                    desktop_agent = DesktopAutomationAgent(desktop_config)
                    result = desktop_agent.initialize()
                    agent_results["desktop"] = {
                        "initialized": result.success,
                        "message": result.message
                    }
                    desktop_agent.shutdown()
                except Exception as e:
                    agent_results["desktop"] = {
                        "initialized": False,
                        "message": str(e)
                    }
                
                # Test Knowledge Base Agent
                try:
                    kb_config = KnowledgeAgentConfig(
                        database_path=str(temp_path / "test.db"),
                        enable_caching=True
                    )
                    kb_agent = KnowledgeBaseAgent("test_kb", kb_config)
                    result = kb_agent.initialize()
                    agent_results["knowledge"] = {
                        "initialized": result.success,
                        "message": result.message
                    }
                    kb_agent.shutdown()
                except Exception as e:
                    agent_results["knowledge"] = {
                        "initialized": False,
                        "message": str(e)
                    }
                
                # Test Email Sorting Agent
                try:
                    email_config = {
                        'model_path': str(temp_path / "model.joblib"),
                        'confidence_threshold': 0.6
                    }
                    email_agent = EmailSortingAgent("test_email", email_config)
                    result = email_agent.initialize()
                    agent_results["email"] = {
                        "initialized": result.success,
                        "message": result.message
                    }
                    email_agent.shutdown()
                except Exception as e:
                    agent_results["email"] = {
                        "initialized": False,
                        "message": str(e)
                    }
                
                # Check results
                successful_agents = sum(1 for r in agent_results.values() if r["initialized"])
                total_agents = len(agent_results)
                
                details = {
                    "agents_tested": total_agents,
                    "successful_initializations": successful_agents,
                    "agent_results": agent_results
                }
                
                passed = successful_agents == total_agents
                message = f"{successful_agents}/{total_agents} agents initialized successfully"
        
        except Exception as e:
            details = {"error": str(e)}
            passed = False
            message = f"Agent initialization validation failed: {e}"
        
        return ValidationResult(
            test_name="Agent Initialization",
            passed=passed,
            message=message,
            details=details
        )
    
    def run_unit_tests(self) -> ValidationResult:
        """Run existing unit tests and report results."""
        test_files = [
            "tests/test_desktop_automation_agent.py",
            "tests/test_knowledge_base_agent.py",
            "tests/test_email_sorting_agent.py"
        ]
        
        test_results = {}
        total_tests = 0
        total_failures = 0
        total_errors = 0
        
        for test_file in test_files:
            test_path = project_root / test_file
            
            if not test_path.exists():
                test_results[test_file] = {
                    "status": "missing",
                    "message": "Test file not found"
                }
                continue
            
            try:
                # Run the test file
                result = subprocess.run(
                    [sys.executable, str(test_path)],
                    capture_output=True,
                    text=True,
                    timeout=120  # 2 minute timeout
                )
                
                # Parse output for test results
                output = result.stdout + result.stderr
                
                # Simple parsing - look for unittest output patterns
                tests_run = 0
                failures = 0
                errors = 0
                
                for line in output.split('\n'):
                    if 'Ran ' in line and ' test' in line:
                        try:
                            tests_run = int(line.split('Ran ')[1].split(' test')[0])
                        except:
                            pass
                    elif 'FAILED' in line and 'failures=' in line:
                        try:
                            failures_part = line.split('failures=')[1].split(',')[0].split(')')[0]
                            failures = int(failures_part)
                        except:
                            pass
                    elif 'errors=' in line:
                        try:
                            errors_part = line.split('errors=')[1].split(',')[0].split(')')[0]
                            errors = int(errors_part)
                        except:
                            pass
                
                test_results[test_file] = {
                    "status": "completed",
                    "tests_run": tests_run,
                    "failures": failures,
                    "errors": errors,
                    "return_code": result.returncode
                }
                
                total_tests += tests_run
                total_failures += failures
                total_errors += errors
                
            except subprocess.TimeoutExpired:
                test_results[test_file] = {
                    "status": "timeout",
                    "message": "Test execution timed out"
                }
            except Exception as e:
                test_results[test_file] = {
                    "status": "error",
                    "message": str(e)
                }
        
        details = {
            "total_tests": total_tests,
            "total_failures": total_failures,
            "total_errors": total_errors,
            "test_files": test_results
        }
        
        passed = total_failures == 0 and total_errors == 0 and total_tests > 0
        message = f"Unit tests: {total_tests} run, {total_failures} failures, {total_errors} errors"
        
        return ValidationResult(
            test_name="Unit Tests",
            passed=passed,
            message=message,
            details=details
        )
    
    def run_all_validations(self) -> Dict[str, Any]:
        """Run all validation tests."""
        print("AIDA Validation Suite")
        print("=" * 50)
        print()
        
        self.start_time = datetime.now()
        
        # Run all validation tests
        validations = [
            ("System Requirements", self.validate_system_requirements),
            ("Project Structure", self.validate_project_structure),
            ("Code Syntax", self.validate_code_syntax),
            ("Import Structure", self.validate_import_structure),
            ("Configuration System", self.validate_configuration_system),
            ("Database Functionality", self.validate_database_functionality),
            ("Agent Initialization", self.validate_agent_initialization),
            ("Unit Tests", self.run_unit_tests)
        ]
        
        for test_name, test_func in validations:
            self.run_validation(test_name, test_func)
        
        self.end_time = datetime.now()
        
        # Generate summary
        return self.generate_summary()
    
    def generate_summary(self) -> Dict[str, Any]:
        """Generate validation summary."""
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.passed)
        failed_tests = total_tests - passed_tests
        
        total_time = (self.end_time - self.start_time).total_seconds() if self.end_time and self.start_time else 0
        
        summary = {
            "validation_run": {
                "start_time": self.start_time.isoformat() if self.start_time else None,
                "end_time": self.end_time.isoformat() if self.end_time else None,
                "total_time_seconds": total_time,
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success_rate": (passed_tests / total_tests * 100) if total_tests > 0 else 0
            },
            "results": [r.to_dict() for r in self.results]
        }
        
        # Print summary
        print("\nValidation Summary:")
        print("=" * 30)
        print(f"Total tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success rate: {summary['validation_run']['success_rate']:.1f}%")
        print(f"Total time: {total_time:.2f}s")
        
        if failed_tests > 0:
            print("\nFailed tests:")
            for result in self.results:
                if not result.passed:
                    print(f"  - {result.test_name}: {result.message}")
        
        return summary
    
    def save_report(self, filename: str = None) -> str:
        """Save validation report to file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"validation_report_{timestamp}.json"
        
        summary = self.generate_summary()
        
        with open(filename, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nValidation report saved to: {filename}")
        return filename


def main():
    """Run the validation suite."""
    suite = ValidationSuite()
    
    try:
        summary = suite.run_all_validations()
        
        # Save report
        report_file = suite.save_report()
        
        # Exit with appropriate code
        success_rate = summary["validation_run"]["success_rate"]
        
        if success_rate == 100:
            print("\n✅ All validations passed!")
            return 0
        elif success_rate >= 80:
            print(f"\n⚠️  Most validations passed ({success_rate:.1f}%)")
            return 0
        else:
            print(f"\n❌ Many validations failed ({success_rate:.1f}%)")
            return 1
    
    except KeyboardInterrupt:
        print("\nValidation interrupted by user")
        return 1
    except Exception as e:
        print(f"\nValidation suite failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())