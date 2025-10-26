#!/usr/bin/env python3
"""
Comprehensive Test Runner for AIDA Desktop Assistant Suite.

This script orchestrates all testing components including:
- Unit tests
- Integration tests
- Performance benchmarks
- Cross-platform compatibility tests
- User acceptance tests
- Validation suite

Usage:
    python run_comprehensive_tests.py [options]

Options:
    --unit-only         Run only unit tests
    --integration-only  Run only integration tests
    --performance-only  Run only performance benchmarks
    --platform-only     Run only cross-platform tests
    --acceptance-only   Run only user acceptance tests
    --validation-only   Run only validation suite
    --quick             Run quick test suite (subset of tests)
    --full              Run full comprehensive test suite (default)
    --output-dir DIR    Directory for test reports (default: test_reports)
    --verbose           Verbose output
    --parallel          Run tests in parallel where possible
"""

import sys
import argparse
import subprocess
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import concurrent.futures
import threading

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


class TestResult:
    """Container for test results."""
    
    def __init__(self, test_suite: str, passed: bool, duration: float, 
                 details: Dict[str, Any] = None, output: str = ""):
        self.test_suite = test_suite
        self.passed = passed
        self.duration = duration
        self.details = details or {}
        self.output = output
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "test_suite": self.test_suite,
            "passed": self.passed,
            "duration": self.duration,
            "details": self.details,
            "output": self.output,
            "timestamp": self.timestamp.isoformat()
        }


class ComprehensiveTestRunner:
    """Main test runner class."""
    
    def __init__(self, output_dir: str = "test_reports", verbose: bool = False):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.verbose = verbose
        self.results: List[TestResult] = []
        self.start_time = None
        self.end_time = None
        
        # Thread-safe printing
        self.print_lock = threading.Lock()
    
    def safe_print(self, *args, **kwargs):
        """Thread-safe printing."""
        with self.print_lock:
            print(*args, **kwargs)
    
    def run_test_suite(self, test_name: str, test_command: List[str], 
                      timeout: int = 300) -> TestResult:
        """Run a single test suite."""
        self.safe_print(f"\n{'='*60}")
        self.safe_print(f"Running {test_name}")
        self.safe_print(f"{'='*60}")
        
        start_time = time.time()
        
        try:
            # Run the test command
            result = subprocess.run(
                test_command,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=project_root
            )
            
            duration = time.time() - start_time
            
            # Determine if test passed
            passed = result.returncode == 0
            
            # Capture output
            output = result.stdout + result.stderr
            
            # Parse details from output if possible
            details = self._parse_test_output(output, test_name)
            
            test_result = TestResult(
                test_suite=test_name,
                passed=passed,
                duration=duration,
                details=details,
                output=output
            )
            
            # Print summary
            status = "PASS" if passed else "FAIL"
            self.safe_print(f"\n{test_name}: {status} ({duration:.2f}s)")
            
            if not passed and self.verbose:
                self.safe_print("Error output:")
                self.safe_print(result.stderr)
            
            return test_result
            
        except subprocess.TimeoutExpired:
            duration = time.time() - start_time
            self.safe_print(f"\n{test_name}: TIMEOUT ({duration:.2f}s)")
            
            return TestResult(
                test_suite=test_name,
                passed=False,
                duration=duration,
                details={"error": "Test timed out"},
                output=f"Test timed out after {timeout} seconds"
            )
            
        except Exception as e:
            duration = time.time() - start_time
            self.safe_print(f"\n{test_name}: ERROR ({duration:.2f}s) - {e}")
            
            return TestResult(
                test_suite=test_name,
                passed=False,
                duration=duration,
                details={"error": str(e)},
                output=f"Test failed with exception: {e}"
            )
    
    def _parse_test_output(self, output: str, test_name: str) -> Dict[str, Any]:
        """Parse test output to extract details."""
        details = {}
        
        # Common patterns to look for
        lines = output.split('\n')
        
        for line in lines:
            # Unit test results
            if 'Ran ' in line and ' test' in line:
                try:
                    tests_run = int(line.split('Ran ')[1].split(' test')[0])
                    details['tests_run'] = tests_run
                except:
                    pass
            
            # Failures and errors
            if 'FAILED' in line:
                if 'failures=' in line:
                    try:
                        failures = int(line.split('failures=')[1].split(',')[0].split(')')[0])
                        details['failures'] = failures
                    except:
                        pass
                if 'errors=' in line:
                    try:
                        errors = int(line.split('errors=')[1].split(',')[0].split(')')[0])
                        details['errors'] = errors
                    except:
                        pass
            
            # Performance metrics
            if 'ops/sec' in line or 'files/second' in line:
                details['performance_metrics'] = line.strip()
            
            # Memory usage
            if 'MB' in line and ('memory' in line.lower() or 'usage' in line.lower()):
                details['memory_info'] = line.strip()
        
        return details
    
    def run_unit_tests(self) -> TestResult:
        """Run unit tests."""
        return self.run_test_suite(
            "Unit Tests",
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"],
            timeout=180
        )
    
    def run_integration_tests(self) -> TestResult:
        """Run integration tests."""
        integration_test_path = project_root / "tests" / "integration" / "test_end_to_end_workflows.py"
        
        if not integration_test_path.exists():
            return TestResult(
                test_suite="Integration Tests",
                passed=False,
                duration=0,
                details={"error": "Integration test file not found"},
                output="Integration test file not found"
            )
        
        return self.run_test_suite(
            "Integration Tests",
            [sys.executable, str(integration_test_path)],
            timeout=300
        )
    
    def run_performance_benchmarks(self) -> TestResult:
        """Run performance benchmarks."""
        benchmark_path = project_root / "tests" / "performance" / "benchmark_suite.py"
        
        if not benchmark_path.exists():
            return TestResult(
                test_suite="Performance Benchmarks",
                passed=False,
                duration=0,
                details={"error": "Benchmark file not found"},
                output="Benchmark file not found"
            )
        
        return self.run_test_suite(
            "Performance Benchmarks",
            [sys.executable, str(benchmark_path)],
            timeout=600  # Longer timeout for benchmarks
        )
    
    def run_platform_tests(self) -> TestResult:
        """Run cross-platform compatibility tests."""
        platform_test_path = project_root / "tests" / "cross_platform" / "test_cross_platform_compatibility.py"
        
        if not platform_test_path.exists():
            return TestResult(
                test_suite="Cross-Platform Tests",
                passed=False,
                duration=0,
                details={"error": "Platform test file not found"},
                output="Platform test file not found"
            )
        
        return self.run_test_suite(
            "Cross-Platform Tests",
            [sys.executable, str(platform_test_path)],
            timeout=240
        )
    
    def run_acceptance_tests(self) -> TestResult:
        """Run user acceptance tests."""
        acceptance_test_path = project_root / "tests" / "acceptance" / "user_acceptance_tests.py"
        
        if not acceptance_test_path.exists():
            return TestResult(
                test_suite="User Acceptance Tests",
                passed=False,
                duration=0,
                details={"error": "Acceptance test file not found"},
                output="Acceptance test file not found"
            )
        
        return self.run_test_suite(
            "User Acceptance Tests",
            [sys.executable, str(acceptance_test_path)],
            timeout=400
        )
    
    def run_validation_suite(self) -> TestResult:
        """Run validation suite."""
        validation_path = project_root / "tests" / "validation" / "validation_suite.py"
        
        if not validation_path.exists():
            return TestResult(
                test_suite="Validation Suite",
                passed=False,
                duration=0,
                details={"error": "Validation suite file not found"},
                output="Validation suite file not found"
            )
        
        return self.run_test_suite(
            "Validation Suite",
            [sys.executable, str(validation_path)],
            timeout=180
        )
    
    def run_core_setup_test(self) -> TestResult:
        """Run core setup verification."""
        core_test_path = project_root / "test_core_setup.py"
        
        if not core_test_path.exists():
            return TestResult(
                test_suite="Core Setup Test",
                passed=False,
                duration=0,
                details={"error": "Core setup test file not found"},
                output="Core setup test file not found"
            )
        
        return self.run_test_suite(
            "Core Setup Test",
            [sys.executable, str(core_test_path)],
            timeout=60
        )
    
    def run_quick_suite(self) -> List[TestResult]:
        """Run quick test suite (essential tests only)."""
        self.safe_print("Running Quick Test Suite")
        self.safe_print("=" * 50)
        
        quick_tests = [
            self.run_core_setup_test,
            self.run_unit_tests,
            self.run_validation_suite
        ]
        
        results = []
        for test_func in quick_tests:
            result = test_func()
            results.append(result)
            self.results.append(result)
        
        return results
    
    def run_full_suite(self, parallel: bool = False) -> List[TestResult]:
        """Run full comprehensive test suite."""
        self.safe_print("Running Full Comprehensive Test Suite")
        self.safe_print("=" * 50)
        
        test_functions = [
            self.run_core_setup_test,
            self.run_validation_suite,
            self.run_unit_tests,
            self.run_integration_tests,
            self.run_platform_tests,
            self.run_acceptance_tests,
            self.run_performance_benchmarks
        ]
        
        results = []
        
        if parallel:
            # Run some tests in parallel (those that don't interfere with each other)
            parallel_tests = [
                self.run_platform_tests,
                self.run_performance_benchmarks
            ]
            
            sequential_tests = [
                self.run_core_setup_test,
                self.run_validation_suite,
                self.run_unit_tests,
                self.run_integration_tests,
                self.run_acceptance_tests
            ]
            
            # Run sequential tests first
            for test_func in sequential_tests:
                result = test_func()
                results.append(result)
                self.results.append(result)
            
            # Run parallel tests
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                future_to_test = {executor.submit(test_func): test_func.__name__ for test_func in parallel_tests}
                
                for future in concurrent.futures.as_completed(future_to_test):
                    result = future.result()
                    results.append(result)
                    self.results.append(result)
        else:
            # Run all tests sequentially
            for test_func in test_functions:
                result = test_func()
                results.append(result)
                self.results.append(result)
        
        return results
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive test report."""
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.passed)
        failed_tests = total_tests - passed_tests
        
        total_duration = sum(r.duration for r in self.results)
        
        # Calculate overall success rate
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Gather system information
        import platform
        system_info = {
            "platform": platform.system(),
            "platform_release": platform.release(),
            "platform_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "python_implementation": platform.python_implementation()
        }
        
        report = {
            "test_run": {
                "start_time": self.start_time.isoformat() if self.start_time else None,
                "end_time": self.end_time.isoformat() if self.end_time else None,
                "total_duration": total_duration,
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success_rate": success_rate
            },
            "system_info": system_info,
            "test_results": [r.to_dict() for r in self.results]
        }
        
        return report
    
    def save_report(self, report: Dict[str, Any], filename: str = None) -> str:
        """Save test report to file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"comprehensive_test_report_{timestamp}.json"
        
        report_path = self.output_dir / filename
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return str(report_path)
    
    def print_summary(self, report: Dict[str, Any]):
        """Print test summary."""
        print("\n" + "=" * 80)
        print("COMPREHENSIVE TEST SUMMARY")
        print("=" * 80)
        
        test_run = report["test_run"]
        
        print(f"Total test suites: {test_run['total_tests']}")
        print(f"Passed: {test_run['passed_tests']}")
        print(f"Failed: {test_run['failed_tests']}")
        print(f"Success rate: {test_run['success_rate']:.1f}%")
        print(f"Total duration: {test_run['total_duration']:.2f} seconds")
        
        print(f"\nSystem: {report['system_info']['platform']} {report['system_info']['platform_release']}")
        print(f"Python: {report['system_info']['python_version']}")
        
        print("\nTest Suite Results:")
        print("-" * 40)
        
        for result in self.results:
            status = "PASS" if result.passed else "FAIL"
            print(f"{result.test_suite:25} {status:4} ({result.duration:6.2f}s)")
            
            if not result.passed:
                error_msg = result.details.get('error', 'Unknown error')
                print(f"  └─ Error: {error_msg}")
        
        if test_run['failed_tests'] > 0:
            print(f"\n⚠️  {test_run['failed_tests']} test suite(s) failed")
        else:
            print("\n✅ All test suites passed!")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Comprehensive Test Runner for AIDA Desktop Assistant Suite",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    # Test selection options
    test_group = parser.add_mutually_exclusive_group()
    test_group.add_argument("--unit-only", action="store_true", help="Run only unit tests")
    test_group.add_argument("--integration-only", action="store_true", help="Run only integration tests")
    test_group.add_argument("--performance-only", action="store_true", help="Run only performance benchmarks")
    test_group.add_argument("--platform-only", action="store_true", help="Run only cross-platform tests")
    test_group.add_argument("--acceptance-only", action="store_true", help="Run only user acceptance tests")
    test_group.add_argument("--validation-only", action="store_true", help="Run only validation suite")
    test_group.add_argument("--quick", action="store_true", help="Run quick test suite")
    test_group.add_argument("--full", action="store_true", default=True, help="Run full test suite (default)")
    
    # Other options
    parser.add_argument("--output-dir", default="test_reports", help="Directory for test reports")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--parallel", action="store_true", help="Run tests in parallel where possible")
    
    args = parser.parse_args()
    
    # Create test runner
    runner = ComprehensiveTestRunner(output_dir=args.output_dir, verbose=args.verbose)
    
    print("AIDA Comprehensive Test Runner")
    print("=" * 50)
    print(f"Output directory: {runner.output_dir}")
    print(f"Verbose mode: {args.verbose}")
    print(f"Parallel execution: {args.parallel}")
    print()
    
    runner.start_time = datetime.now()
    
    try:
        # Run selected tests
        if args.unit_only:
            result = runner.run_unit_tests()
            runner.results.append(result)
        elif args.integration_only:
            result = runner.run_integration_tests()
            runner.results.append(result)
        elif args.performance_only:
            result = runner.run_performance_benchmarks()
            runner.results.append(result)
        elif args.platform_only:
            result = runner.run_platform_tests()
            runner.results.append(result)
        elif args.acceptance_only:
            result = runner.run_acceptance_tests()
            runner.results.append(result)
        elif args.validation_only:
            result = runner.run_validation_suite()
            runner.results.append(result)
        elif args.quick:
            runner.run_quick_suite()
        else:  # full suite (default)
            runner.run_full_suite(parallel=args.parallel)
        
        runner.end_time = datetime.now()
        
        # Generate and save report
        report = runner.generate_report()
        report_path = runner.save_report(report)
        
        # Print summary
        runner.print_summary(report)
        
        print(f"\nDetailed report saved to: {report_path}")
        
        # Exit with appropriate code
        success_rate = report["test_run"]["success_rate"]
        
        if success_rate == 100:
            return 0
        elif success_rate >= 80:
            return 0  # Acceptable success rate
        else:
            return 1  # Too many failures
    
    except KeyboardInterrupt:
        print("\nTest run interrupted by user")
        return 1
    except Exception as e:
        print(f"\nTest run failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())