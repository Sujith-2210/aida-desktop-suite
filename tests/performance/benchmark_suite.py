"""
Performance benchmarking suite for AIDA Desktop Assistant Suite.

This module provides comprehensive performance testing and benchmarking
for all AIDA components to ensure they meet performance requirements.
"""

import time
import statistics
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Callable
import sys
import psutil
import threading
from dataclasses import dataclass

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from aida.agents.desktop_automation import DesktopAutomationAgent
from aida.agents.knowledge_base import KnowledgeBaseAgent
from aida.agents.email_sorting import EmailSortingAgent
from aida.utils.config import DesktopAgentConfig, KnowledgeAgentConfig
from aida.models.common import EmailData


@dataclass
class BenchmarkResult:
    """Container for benchmark results."""
    test_name: str
    execution_time: float
    memory_usage_mb: float
    cpu_usage_percent: float
    throughput: float  # operations per second
    success_rate: float
    error_count: int
    additional_metrics: Dict[str, Any]


class PerformanceMonitor:
    """Monitor system performance during benchmarks."""
    
    def __init__(self):
        self.process = psutil.Process()
        self.monitoring = False
        self.measurements = []
        self.monitor_thread = None
    
    def start_monitoring(self):
        """Start performance monitoring."""
        self.monitoring = True
        self.measurements = []
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop performance monitoring and return results."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        
        if not self.measurements:
            return {"memory_mb": 0, "cpu_percent": 0}
        
        memory_values = [m["memory_mb"] for m in self.measurements]
        cpu_values = [m["cpu_percent"] for m in self.measurements]
        
        return {
            "memory_mb": statistics.mean(memory_values),
            "max_memory_mb": max(memory_values),
            "cpu_percent": statistics.mean(cpu_values),
            "max_cpu_percent": max(cpu_values)
        }
    
    def _monitor_loop(self):
        """Internal monitoring loop."""
        while self.monitoring:
            try:
                memory_info = self.process.memory_info()
                cpu_percent = self.process.cpu_percent()
                
                self.measurements.append({
                    "timestamp": time.time(),
                    "memory_mb": memory_info.rss / 1024 / 1024,
                    "cpu_percent": cpu_percent
                })
                
                time.sleep(0.1)  # Sample every 100ms
            except:
                break


class BenchmarkRunner:
    """Main benchmark runner class."""
    
    def __init__(self):
        self.results = []
        self.test_dir = None
        self.monitor = PerformanceMonitor()
    
    def setup_test_environment(self):
        """Set up test environment."""
        self.test_dir = Path(tempfile.mkdtemp())
        
        # Create directory structure
        self.source_dir = self.test_dir / "source"
        self.target_dir = self.test_dir / "target"
        self.temp_dir = self.test_dir / "temp"
        self.db_path = self.test_dir / "benchmark.db"
        self.model_path = self.test_dir / "benchmark_model.joblib"
        
        for directory in [self.source_dir, self.target_dir, self.temp_dir]:
            directory.mkdir(parents=True)
    
    def cleanup_test_environment(self):
        """Clean up test environment."""
        if self.test_dir and self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def run_benchmark(self, test_name: str, test_func: Callable, *args, **kwargs) -> BenchmarkResult:
        """Run a single benchmark test."""
        print(f"Running benchmark: {test_name}")
        
        # Start monitoring
        self.monitor.start_monitoring()
        
        # Record start time
        start_time = time.time()
        
        # Run the test
        try:
            result = test_func(*args, **kwargs)
            success_rate = 1.0 if result.get("success", True) else 0.0
            error_count = 0 if result.get("success", True) else 1
            throughput = result.get("throughput", 0.0)
            additional_metrics = result.get("metrics", {})
        except Exception as e:
            print(f"Benchmark failed: {e}")
            success_rate = 0.0
            error_count = 1
            throughput = 0.0
            additional_metrics = {"error": str(e)}
        
        # Record end time
        execution_time = time.time() - start_time
        
        # Stop monitoring and get performance data
        perf_data = self.monitor.stop_monitoring()
        
        # Create benchmark result
        benchmark_result = BenchmarkResult(
            test_name=test_name,
            execution_time=execution_time,
            memory_usage_mb=perf_data["memory_mb"],
            cpu_usage_percent=perf_data["cpu_percent"],
            throughput=throughput,
            success_rate=success_rate,
            error_count=error_count,
            additional_metrics=additional_metrics
        )
        
        self.results.append(benchmark_result)
        
        print(f"  Execution time: {execution_time:.2f}s")
        print(f"  Memory usage: {perf_data['memory_mb']:.1f}MB")
        print(f"  CPU usage: {perf_data['cpu_percent']:.1f}%")
        print(f"  Throughput: {throughput:.1f} ops/sec")
        print()
        
        return benchmark_result
    
    def create_test_files(self, count: int) -> List[Path]:
        """Create test files for benchmarking."""
        files = []
        file_types = [
            (".pdf", "PDF document content"),
            (".jpg", "JPEG image data"),
            (".mp3", "MP3 audio data"),
            (".mp4", "MP4 video data"),
            (".py", "print('Hello World')"),
            (".zip", "ZIP archive data"),
            (".txt", "Text file content")
        ]
        
        for i in range(count):
            ext, content = file_types[i % len(file_types)]
            file_path = self.source_dir / f"test_file_{i}{ext}"
            file_path.write_text(content)
            files.append(file_path)
        
        return files
    
    def create_test_emails(self, count: int) -> List[EmailData]:
        """Create test emails for benchmarking."""
        emails = []
        templates = [
            {
                "subject": "Project meeting scheduled for {i}",
                "sender": "manager@company.com",
                "content": "We have scheduled a project meeting for next week. Please confirm your attendance.",
                "category": "Work"
            },
            {
                "subject": "Your monthly statement is ready {i}",
                "sender": "statements@bank.com",
                "content": "Your monthly account statement is now available for download.",
                "category": "Finance"
            },
            {
                "subject": "Special offer just for you! {i}",
                "sender": "deals@store.com",
                "content": "Don't miss out on our exclusive deals. Limited time offer!",
                "category": "Promotions"
            },
            {
                "subject": "Happy birthday wishes {i}",
                "sender": "friend@email.com",
                "content": "Wishing you a very happy birthday and a wonderful year ahead!",
                "category": "Personal"
            }
        ]
        
        for i in range(count):
            template = templates[i % len(templates)]
            email = EmailData(
                email_id=f"benchmark_email_{i}",
                subject=template["subject"].format(i=i),
                sender=template["sender"],
                content=template["content"],
                timestamp=datetime.now(),
                metadata={"category": template["category"]}
            )
            emails.append(email)
        
        return emails
    
    def benchmark_desktop_file_organization(self, file_count: int) -> Dict[str, Any]:
        """Benchmark desktop file organization."""
        # Create agent
        config = DesktopAgentConfig(
            default_organization_path=str(self.source_dir),
            temp_directories=[str(self.temp_dir)],
            auto_organize_downloads=True
        )
        agent = DesktopAutomationAgent(config)
        
        # Initialize agent
        init_result = agent.initialize()
        if not init_result.success:
            return {"success": False, "error": "Agent initialization failed"}
        
        # Create test files
        test_files = self.create_test_files(file_count)
        
        # Measure organization time
        start_time = time.time()
        
        result = agent.execute(
            "organize_files",
            source_path=str(self.source_dir),
            target_path=str(self.target_dir),
            create_subdirs=True
        )
        
        end_time = time.time()
        
        if not result.success:
            return {"success": False, "error": result.message}
        
        throughput = file_count / (end_time - start_time)
        
        return {
            "success": True,
            "throughput": throughput,
            "files_processed": result.data["files_moved"],
            "metrics": {
                "files_per_second": throughput,
                "total_files": file_count,
                "processing_time": end_time - start_time
            }
        }
    
    def benchmark_desktop_cleanup(self, temp_file_count: int) -> Dict[str, Any]:
        """Benchmark desktop cleanup operations."""
        # Create agent
        config = DesktopAgentConfig(
            default_organization_path=str(self.source_dir),
            temp_directories=[str(self.temp_dir)],
            auto_organize_downloads=True
        )
        agent = DesktopAutomationAgent(config)
        
        # Initialize agent
        init_result = agent.initialize()
        if not init_result.success:
            return {"success": False, "error": "Agent initialization failed"}
        
        # Create temporary files
        temp_files = []
        for i in range(temp_file_count):
            temp_file = self.temp_dir / f"temp_file_{i}.tmp"
            temp_file.write_text(f"Temporary content {i}")
            temp_files.append(temp_file)
        
        # Measure cleanup preview time
        start_time = time.time()
        
        result = agent.execute(
            "preview_cleanup",
            custom_directories=[str(self.temp_dir)]
        )
        
        end_time = time.time()
        
        if not result.success:
            return {"success": False, "error": result.message}
        
        throughput = temp_file_count / (end_time - start_time)
        
        return {
            "success": True,
            "throughput": throughput,
            "metrics": {
                "files_per_second": throughput,
                "total_temp_files": temp_file_count,
                "scan_time": end_time - start_time,
                "estimated_files": result.data.get("estimated_files", 0)
            }
        }
    
    def benchmark_knowledge_base_operations(self, entry_count: int, query_count: int) -> Dict[str, Any]:
        """Benchmark knowledge base operations."""
        # Create agent
        config = KnowledgeAgentConfig(
            database_path=str(self.db_path),
            max_query_results=10,
            fuzzy_match_threshold=0.7,
            enable_caching=True
        )
        agent = KnowledgeBaseAgent("benchmark_kb", config)
        
        # Initialize agent
        init_result = agent.initialize()
        if not init_result.success:
            return {"success": False, "error": "Agent initialization failed"}
        
        # Add entries
        add_start_time = time.time()
        
        entry_ids = []
        for i in range(entry_count):
            result = agent.execute(
                "add_entry",
                question=f"Benchmark question {i}",
                answer=f"This is benchmark answer {i} with detailed content for testing performance.",
                keywords=f"benchmark test performance question {i}",
                category=f"Category_{i % 5}"
            )
            
            if result.success:
                entry_ids.append(result.data["entry_id"])
        
        add_time = time.time() - add_start_time
        
        # Perform queries
        query_start_time = time.time()
        
        successful_queries = 0
        for i in range(query_count):
            query = f"benchmark question {i % entry_count}"
            result = agent.execute("query", question=query)
            
            if result.success:
                successful_queries += 1
        
        query_time = time.time() - query_start_time
        
        # Calculate throughput
        add_throughput = entry_count / add_time if add_time > 0 else 0
        query_throughput = query_count / query_time if query_time > 0 else 0
        
        return {
            "success": True,
            "throughput": query_throughput,  # Primary metric is query throughput
            "metrics": {
                "add_throughput": add_throughput,
                "query_throughput": query_throughput,
                "entries_added": len(entry_ids),
                "successful_queries": successful_queries,
                "add_time": add_time,
                "query_time": query_time,
                "total_entries": entry_count,
                "total_queries": query_count
            }
        }
    
    def benchmark_email_classification(self, training_samples: int, test_emails: int) -> Dict[str, Any]:
        """Benchmark email classification operations."""
        # Create agent
        config = {
            'model_path': str(self.model_path),
            'confidence_threshold': 0.6,
            'auto_save_results': False
        }
        agent = EmailSortingAgent("benchmark_email", config)
        
        # Initialize agent
        init_result = agent.initialize()
        if not init_result.success:
            return {"success": False, "error": "Agent initialization failed"}
        
        # Generate training data
        training_start_time = time.time()
        
        training_result = agent.execute(
            "generate_training_data",
            samples_per_category=training_samples // 5,  # 5 categories
            save_data=False
        )
        
        if not training_result.success:
            return {"success": False, "error": "Training data generation failed"}
        
        # Train model
        train_result = agent.execute("train_model", save_model=False)
        
        if not train_result.success:
            return {"success": False, "error": "Model training failed"}
        
        training_time = time.time() - training_start_time
        
        # Create test emails
        test_email_data = self.create_test_emails(test_emails)
        
        # Classify emails
        classification_start_time = time.time()
        
        classify_result = agent.execute("classify_emails", emails=test_email_data)
        
        classification_time = time.time() - classification_start_time
        
        if not classify_result.success:
            return {"success": False, "error": "Email classification failed"}
        
        # Calculate throughput
        classification_throughput = test_emails / classification_time if classification_time > 0 else 0
        
        return {
            "success": True,
            "throughput": classification_throughput,
            "metrics": {
                "training_time": training_time,
                "classification_time": classification_time,
                "classification_throughput": classification_throughput,
                "training_samples": training_samples,
                "test_emails": test_emails,
                "classified_emails": classify_result.data["total_emails"],
                "model_accuracy": train_result.data["metrics"]["accuracy"]
            }
        }
    
    def benchmark_concurrent_operations(self) -> Dict[str, Any]:
        """Benchmark concurrent operations across multiple agents."""
        import threading
        import queue
        
        # Create agents
        desktop_config = DesktopAgentConfig(
            default_organization_path=str(self.source_dir),
            temp_directories=[str(self.temp_dir)]
        )
        desktop_agent = DesktopAutomationAgent(desktop_config)
        
        kb_config = KnowledgeAgentConfig(
            database_path=str(self.db_path),
            enable_caching=True
        )
        kb_agent = KnowledgeBaseAgent("concurrent_kb", kb_config)
        
        email_config = {'model_path': str(self.model_path)}
        email_agent = EmailSortingAgent("concurrent_email", email_config)
        
        # Initialize agents
        for agent in [desktop_agent, kb_agent, email_agent]:
            result = agent.initialize()
            if not result.success:
                return {"success": False, "error": f"Agent initialization failed: {agent.agent_id}"}
        
        # Prepare data
        test_files = self.create_test_files(20)
        test_emails = self.create_test_emails(10)
        
        # Train email model
        email_agent.execute("generate_training_data", samples_per_category=20)
        email_agent.execute("train_model", save_model=False)
        
        # Define concurrent operations
        results_queue = queue.Queue()
        
        def desktop_operation():
            start_time = time.time()
            result = desktop_agent.execute(
                "organize_files",
                source_path=str(self.source_dir),
                target_path=str(self.target_dir)
            )
            end_time = time.time()
            results_queue.put(("desktop", result.success, end_time - start_time))
        
        def knowledge_operation():
            start_time = time.time()
            # Add entries
            for i in range(10):
                kb_agent.execute(
                    "add_entry",
                    question=f"Concurrent question {i}",
                    answer=f"Concurrent answer {i}"
                )
            end_time = time.time()
            results_queue.put(("knowledge", True, end_time - start_time))
        
        def email_operation():
            start_time = time.time()
            result = email_agent.execute("classify_emails", emails=test_emails)
            end_time = time.time()
            results_queue.put(("email", result.success, end_time - start_time))
        
        # Run concurrent operations
        start_time = time.time()
        
        threads = [
            threading.Thread(target=desktop_operation),
            threading.Thread(target=knowledge_operation),
            threading.Thread(target=email_operation)
        ]
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        total_time = time.time() - start_time
        
        # Collect results
        operation_results = {}
        while not results_queue.empty():
            operation, success, duration = results_queue.get()
            operation_results[operation] = {"success": success, "duration": duration}
        
        # Calculate metrics
        successful_operations = sum(1 for r in operation_results.values() if r["success"])
        total_operations = len(operation_results)
        
        return {
            "success": successful_operations == total_operations,
            "throughput": total_operations / total_time,
            "metrics": {
                "total_time": total_time,
                "successful_operations": successful_operations,
                "total_operations": total_operations,
                "operation_results": operation_results,
                "concurrency_efficiency": total_time / max(r["duration"] for r in operation_results.values())
            }
        }
    
    def run_all_benchmarks(self):
        """Run all benchmark tests."""
        print("AIDA Performance Benchmark Suite")
        print("=" * 50)
        print()
        
        # Set up test environment
        self.setup_test_environment()
        
        try:
            # Desktop automation benchmarks
            print("Desktop Automation Benchmarks:")
            print("-" * 30)
            
            self.run_benchmark(
                "Desktop File Organization (100 files)",
                self.benchmark_desktop_file_organization,
                100
            )
            
            self.run_benchmark(
                "Desktop File Organization (500 files)",
                self.benchmark_desktop_file_organization,
                500
            )
            
            self.run_benchmark(
                "Desktop Cleanup Operations (200 files)",
                self.benchmark_desktop_cleanup,
                200
            )
            
            # Knowledge base benchmarks
            print("Knowledge Base Benchmarks:")
            print("-" * 25)
            
            self.run_benchmark(
                "Knowledge Base Operations (100 entries, 50 queries)",
                self.benchmark_knowledge_base_operations,
                100, 50
            )
            
            self.run_benchmark(
                "Knowledge Base Operations (500 entries, 200 queries)",
                self.benchmark_knowledge_base_operations,
                500, 200
            )
            
            # Email classification benchmarks
            print("Email Classification Benchmarks:")
            print("-" * 32)
            
            self.run_benchmark(
                "Email Classification (100 training, 50 test)",
                self.benchmark_email_classification,
                100, 50
            )
            
            self.run_benchmark(
                "Email Classification (500 training, 200 test)",
                self.benchmark_email_classification,
                500, 200
            )
            
            # Concurrent operations benchmark
            print("Concurrent Operations Benchmark:")
            print("-" * 33)
            
            self.run_benchmark(
                "Concurrent Multi-Agent Operations",
                self.benchmark_concurrent_operations
            )
            
        finally:
            # Clean up test environment
            self.cleanup_test_environment()
    
    def generate_report(self, output_file: str = None):
        """Generate benchmark report."""
        report = {
            "benchmark_run": {
                "timestamp": datetime.now().isoformat(),
                "total_tests": len(self.results),
                "system_info": {
                    "cpu_count": psutil.cpu_count(),
                    "memory_gb": psutil.virtual_memory().total / 1024 / 1024 / 1024,
                    "platform": sys.platform
                }
            },
            "results": []
        }
        
        # Add individual results
        for result in self.results:
            report["results"].append({
                "test_name": result.test_name,
                "execution_time": result.execution_time,
                "memory_usage_mb": result.memory_usage_mb,
                "cpu_usage_percent": result.cpu_usage_percent,
                "throughput": result.throughput,
                "success_rate": result.success_rate,
                "error_count": result.error_count,
                "additional_metrics": result.additional_metrics
            })
        
        # Calculate summary statistics
        execution_times = [r.execution_time for r in self.results]
        memory_usage = [r.memory_usage_mb for r in self.results]
        throughputs = [r.throughput for r in self.results if r.throughput > 0]
        
        report["summary"] = {
            "average_execution_time": statistics.mean(execution_times),
            "max_execution_time": max(execution_times),
            "average_memory_usage_mb": statistics.mean(memory_usage),
            "max_memory_usage_mb": max(memory_usage),
            "average_throughput": statistics.mean(throughputs) if throughputs else 0,
            "max_throughput": max(throughputs) if throughputs else 0,
            "overall_success_rate": statistics.mean([r.success_rate for r in self.results]),
            "total_errors": sum(r.error_count for r in self.results)
        }
        
        # Print summary
        print("\nBenchmark Summary:")
        print("=" * 50)
        print(f"Total tests run: {report['benchmark_run']['total_tests']}")
        print(f"Overall success rate: {report['summary']['overall_success_rate']:.1%}")
        print(f"Average execution time: {report['summary']['average_execution_time']:.2f}s")
        print(f"Average memory usage: {report['summary']['average_memory_usage_mb']:.1f}MB")
        print(f"Average throughput: {report['summary']['average_throughput']:.1f} ops/sec")
        print(f"Total errors: {report['summary']['total_errors']}")
        
        # Save report to file
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"\nDetailed report saved to: {output_file}")
        
        return report


def main():
    """Run the benchmark suite."""
    runner = BenchmarkRunner()
    
    try:
        runner.run_all_benchmarks()
        
        # Generate report
        report_file = f"benchmark_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        runner.generate_report(report_file)
        
    except KeyboardInterrupt:
        print("\nBenchmark interrupted by user")
    except Exception as e:
        print(f"\nBenchmark failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()