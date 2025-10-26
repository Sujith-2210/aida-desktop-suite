"""
Knowledge Base Agent for local question-answering and knowledge management.

This agent provides intelligent query processing, knowledge entry management,
and response formatting with caching capabilities.
"""

import logging
import time
from typing import Dict, Any, List, Optional
from pathlib import Path

from ..agents.base import BaseAgent, AgentResult, AgentStatus
from ..services.database import DatabaseManager, KnowledgeEntry
from ..services.query_processor import SearchEngine, QueryResult
from ..models.common import KnowledgeResult
from ..utils.config import KnowledgeAgentConfig


class KnowledgeBaseAgent(BaseAgent):
    """
    Knowledge Base Agent for local question-answering.
    
    Provides intelligent search capabilities, knowledge management,
    and response formatting with caching for improved performance.
    """
    
    def __init__(self, agent_id: str = "knowledge_base_agent", 
                 config: Optional[KnowledgeAgentConfig] = None):
        """
        Initialize Knowledge Base Agent.
        
        Args:
            agent_id: Unique identifier for the agent
            config: Knowledge agent configuration
        """
        super().__init__(agent_id, config)
        
        # Use config or defaults
        if isinstance(config, KnowledgeAgentConfig):
            self.agent_config = config
        else:
            self.agent_config = KnowledgeAgentConfig()
        
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.db_manager: Optional[DatabaseManager] = None
        self.search_engine: Optional[SearchEngine] = None
        
        # Response cache
        self._response_cache: Dict[str, KnowledgeResult] = {}
        self._cache_enabled = self.agent_config.enable_caching
        self._cache_size_limit = 50
    
    def initialize(self) -> AgentResult:
        """
        Initialize the Knowledge Base Agent.
        
        Returns:
            AgentResult indicating success or failure of initialization
        """
        try:
            self.set_status(AgentStatus.PROCESSING)
            self.update_progress(10.0, "Initializing database manager")
            
            # Initialize database manager
            self.db_manager = DatabaseManager(self.agent_config.database_path)
            
            self.update_progress(50.0, "Initializing search engine")
            
            # Initialize search engine
            self.search_engine = SearchEngine(
                self.db_manager, 
                self.agent_config.fuzzy_match_threshold
            )
            
            self.update_progress(90.0, "Verifying database connection")
            
            # Test database connection
            entry_count = self.db_manager.get_entry_count()
            
            self.update_progress(100.0, "Initialization complete")
            self.set_status(AgentStatus.COMPLETED)
            
            self.logger.info(f"Knowledge Base Agent initialized with {entry_count} entries")
            
            return AgentResult(
                success=True,
                message=f"Knowledge Base Agent initialized successfully with {entry_count} entries",
                data={"entry_count": entry_count}
            )
            
        except Exception as e:
            self.set_status(AgentStatus.ERROR)
            error_msg = f"Failed to initialize Knowledge Base Agent: {str(e)}"
            self.logger.error(error_msg)
            
            return AgentResult(
                success=False,
                message=error_msg,
                data={"error": str(e)}
            )
    
    def execute(self, operation: str, **kwargs) -> AgentResult:
        """
        Execute a Knowledge Base Agent operation.
        
        Args:
            operation: The operation to execute
            **kwargs: Operation-specific parameters
            
        Returns:
            AgentResult containing operation results
        """
        if not self.db_manager or not self.search_engine:
            return AgentResult(
                success=False,
                message="Agent not initialized. Call initialize() first."
            )
        
        start_time = time.time()
        
        try:
            self.set_status(AgentStatus.PROCESSING)
            
            if operation == "query":
                result = self._execute_query(**kwargs)
            elif operation == "add_entry":
                result = self._execute_add_entry(**kwargs)
            elif operation == "update_entry":
                result = self._execute_update_entry(**kwargs)
            elif operation == "delete_entry":
                result = self._execute_delete_entry(**kwargs)
            elif operation == "get_categories":
                result = self._execute_get_categories(**kwargs)
            elif operation == "get_entry":
                result = self._execute_get_entry(**kwargs)
            elif operation == "clear_cache":
                result = self._execute_clear_cache(**kwargs)
            else:
                result = AgentResult(
                    success=False,
                    message=f"Unsupported operation: {operation}"
                )
            
            # Add execution time
            result.execution_time = time.time() - start_time
            
            if result.success:
                self.set_status(AgentStatus.COMPLETED)
            else:
                self.set_status(AgentStatus.ERROR)
            
            return result
            
        except Exception as e:
            self.set_status(AgentStatus.ERROR)
            error_msg = f"Error executing operation '{operation}': {str(e)}"
            self.logger.error(error_msg)
            
            return AgentResult(
                success=False,
                message=error_msg,
                data={"error": str(e)},
                execution_time=time.time() - start_time
            )
    
    def _execute_query(self, question: str, category: str = None, 
                      max_results: int = None) -> AgentResult:
        """Execute knowledge base query operation."""
        if not question or not question.strip():
            return AgentResult(
                success=False,
                message="Question cannot be empty"
            )
        
        # Use config default if max_results not specified
        if max_results is None:
            max_results = self.agent_config.max_query_results
        
        # Check cache first
        cache_key = f"{question.strip()}|{category}|{max_results}"
        if self._cache_enabled and cache_key in self._response_cache:
            cached_result = self._response_cache[cache_key]
            self.logger.debug(f"Cache hit for query: {question}")
            
            return AgentResult(
                success=True,
                message="Query executed successfully (cached)",
                data={
                    "result": cached_result,
                    "cached": True
                }
            )
        
        # Perform search
        self.update_progress(30.0, "Processing query")
        search_results = self.search_engine.search(
            question, category, max_results, use_cache=True
        )
        
        self.update_progress(80.0, "Formatting results")
        
        if search_results:
            # Get the best result
            best_result = search_results[0]
            
            # Get related entries (other high-scoring results)
            related_entries = [
                result.question for result in search_results[1:4]
                if result.relevance_score > 0.3
            ]
            
            knowledge_result = KnowledgeResult(
                question=question,
                answer=best_result.answer,
                confidence_score=best_result.relevance_score,
                source_category=best_result.category,
                related_entries=related_entries,
                execution_time=0.0  # Will be set by caller
            )
            
            # Cache the result
            if self._cache_enabled:
                self._add_to_cache(cache_key, knowledge_result)
            
            self.update_progress(100.0, "Query completed")
            
            return AgentResult(
                success=True,
                message="Query executed successfully",
                data={
                    "result": knowledge_result,
                    "all_results": search_results,
                    "cached": False
                }
            )
        else:
            self.update_progress(100.0, "No results found")
            
            return AgentResult(
                success=True,
                message="No matching knowledge entries found",
                data={
                    "result": None,
                    "all_results": [],
                    "cached": False
                }
            )
    
    def _execute_add_entry(self, question: str, answer: str, 
                          keywords: str = "", category: str = "") -> AgentResult:
        """Execute add knowledge entry operation."""
        if not question or not answer:
            return AgentResult(
                success=False,
                message="Question and answer are required"
            )
        
        try:
            self.update_progress(50.0, "Adding knowledge entry")
            
            entry_id = self.db_manager.add_knowledge_entry(
                question.strip(), answer.strip(), 
                keywords.strip(), category.strip()
            )
            
            # Clear cache since we added new data
            if self._cache_enabled:
                self._response_cache.clear()
                self.search_engine.clear_cache()
            
            self.update_progress(100.0, "Entry added successfully")
            
            return AgentResult(
                success=True,
                message="Knowledge entry added successfully",
                data={"entry_id": entry_id}
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                message=f"Failed to add knowledge entry: {str(e)}"
            )
    
    def _execute_update_entry(self, entry_id: int, question: str = None,
                            answer: str = None, keywords: str = None,
                            category: str = None) -> AgentResult:
        """Execute update knowledge entry operation."""
        try:
            self.update_progress(50.0, "Updating knowledge entry")
            
            success = self.db_manager.update_knowledge_entry(
                entry_id, question, answer, keywords, category
            )
            
            if success:
                # Clear cache since we modified data
                if self._cache_enabled:
                    self._response_cache.clear()
                    self.search_engine.clear_cache()
                
                self.update_progress(100.0, "Entry updated successfully")
                
                return AgentResult(
                    success=True,
                    message="Knowledge entry updated successfully",
                    data={"entry_id": entry_id}
                )
            else:
                return AgentResult(
                    success=False,
                    message=f"Knowledge entry with ID {entry_id} not found"
                )
                
        except Exception as e:
            return AgentResult(
                success=False,
                message=f"Failed to update knowledge entry: {str(e)}"
            )
    
    def _execute_delete_entry(self, entry_id: int) -> AgentResult:
        """Execute delete knowledge entry operation."""
        try:
            self.update_progress(50.0, "Deleting knowledge entry")
            
            success = self.db_manager.delete_knowledge_entry(entry_id)
            
            if success:
                # Clear cache since we deleted data
                if self._cache_enabled:
                    self._response_cache.clear()
                    self.search_engine.clear_cache()
                
                self.update_progress(100.0, "Entry deleted successfully")
                
                return AgentResult(
                    success=True,
                    message="Knowledge entry deleted successfully",
                    data={"entry_id": entry_id}
                )
            else:
                return AgentResult(
                    success=False,
                    message=f"Knowledge entry with ID {entry_id} not found"
                )
                
        except Exception as e:
            return AgentResult(
                success=False,
                message=f"Failed to delete knowledge entry: {str(e)}"
            )
    
    def _execute_get_entry(self, entry_id: int) -> AgentResult:
        """Execute get knowledge entry operation."""
        try:
            self.update_progress(50.0, "Retrieving knowledge entry")
            
            entry = self.db_manager.get_knowledge_entry(entry_id)
            
            self.update_progress(100.0, "Entry retrieved successfully")
            
            if entry:
                return AgentResult(
                    success=True,
                    message="Knowledge entry retrieved successfully",
                    data={"entry": entry}
                )
            else:
                return AgentResult(
                    success=False,
                    message=f"Knowledge entry with ID {entry_id} not found"
                )
                
        except Exception as e:
            return AgentResult(
                success=False,
                message=f"Failed to retrieve knowledge entry: {str(e)}"
            )
    
    def _execute_get_categories(self) -> AgentResult:
        """Execute get categories operation."""
        try:
            self.update_progress(50.0, "Retrieving categories")
            
            categories = self.db_manager.get_all_categories()
            
            self.update_progress(100.0, "Categories retrieved successfully")
            
            return AgentResult(
                success=True,
                message="Categories retrieved successfully",
                data={"categories": categories}
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                message=f"Failed to retrieve categories: {str(e)}"
            )
    
    def _execute_clear_cache(self) -> AgentResult:
        """Execute clear cache operation."""
        try:
            self.update_progress(50.0, "Clearing caches")
            
            self._response_cache.clear()
            if self.search_engine:
                self.search_engine.clear_cache()
            
            self.update_progress(100.0, "Caches cleared successfully")
            
            return AgentResult(
                success=True,
                message="Caches cleared successfully"
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                message=f"Failed to clear caches: {str(e)}"
            )
    
    def get_supported_operations(self) -> List[str]:
        """
        Get list of operations supported by this agent.
        
        Returns:
            List of supported operation names
        """
        return [
            "query",
            "add_entry", 
            "update_entry",
            "delete_entry",
            "get_entry",
            "get_categories",
            "clear_cache"
        ]
    
    def _add_to_cache(self, cache_key: str, result: KnowledgeResult) -> None:
        """Add result to response cache with size management."""
        if len(self._response_cache) >= self._cache_size_limit:
            # Remove oldest entry (simple FIFO)
            oldest_key = next(iter(self._response_cache))
            del self._response_cache[oldest_key]
        
        self._response_cache[cache_key] = result
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        stats = {
            "response_cache_size": len(self._response_cache),
            "response_cache_limit": self._cache_size_limit,
            "cache_enabled": self._cache_enabled
        }
        
        if self.search_engine:
            search_stats = self.search_engine.get_cache_stats()
            stats.update(search_stats)
        
        return stats
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        if not self.db_manager:
            return {"error": "Database manager not initialized"}
        
        try:
            entry_count = self.db_manager.get_entry_count()
            categories = self.db_manager.get_all_categories()
            
            return {
                "total_entries": entry_count,
                "categories": categories,
                "category_count": len(categories),
                "database_path": str(self.db_manager.db_path)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def shutdown(self) -> AgentResult:
        """
        Shutdown the Knowledge Base Agent and cleanup resources.
        
        Returns:
            AgentResult indicating success or failure of shutdown
        """
        try:
            # Clear caches
            self._response_cache.clear()
            if self.search_engine:
                self.search_engine.clear_cache()
            
            # Close database connections
            if self.db_manager:
                self.db_manager.close()
            
            # Call parent shutdown
            result = super().shutdown()
            
            self.logger.info("Knowledge Base Agent shutdown completed")
            return result
            
        except Exception as e:
            error_msg = f"Error during Knowledge Base Agent shutdown: {str(e)}"
            self.logger.error(error_msg)
            
            return AgentResult(
                success=False,
                message=error_msg
            )