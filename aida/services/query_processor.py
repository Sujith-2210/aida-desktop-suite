"""
Query processing and search engine for Knowledge Base Agent.

This module provides keyword extraction, fuzzy matching, and relevance
scoring for knowledge base queries.
"""

import re
import logging
from typing import List, Dict, Tuple, Set
from dataclasses import dataclass
from difflib import SequenceMatcher
from collections import Counter
import string


@dataclass
class QueryResult:
    """Represents a query search result with scoring."""
    entry_id: int
    question: str
    answer: str
    category: str
    relevance_score: float
    matched_keywords: List[str]
    fuzzy_match_score: float


@dataclass
class ProcessedQuery:
    """Represents a processed user query."""
    original_query: str
    cleaned_query: str
    keywords: List[str]
    important_keywords: List[str]
    query_type: str  # "question", "keyword", "phrase"


class QueryProcessor:
    """
    Processes user queries for knowledge base search.
    
    Handles keyword extraction, query normalization, fuzzy matching,
    and relevance scoring for improved search accuracy.
    """
    
    # Common stop words to filter out
    STOP_WORDS = {
        'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
        'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
        'to', 'was', 'will', 'with', 'what', 'when', 'where', 'who', 'why',
        'how', 'do', 'does', 'did', 'can', 'could', 'should', 'would'
    }
    
    # Question words that indicate query type
    QUESTION_WORDS = {
        'what', 'when', 'where', 'who', 'why', 'how', 'which', 'whose'
    }
    
    def __init__(self, fuzzy_threshold: float = 0.7):
        """
        Initialize query processor.
        
        Args:
            fuzzy_threshold: Minimum similarity score for fuzzy matching
        """
        self.fuzzy_threshold = fuzzy_threshold
        self.logger = logging.getLogger(__name__)
    
    def process_query(self, query: str) -> ProcessedQuery:
        """
        Process a user query into structured format.
        
        Args:
            query: Raw user query string
            
        Returns:
            ProcessedQuery object with extracted information
        """
        # Clean and normalize the query
        cleaned_query = self._clean_query(query)
        
        # Extract keywords
        keywords = self._extract_keywords(cleaned_query)
        
        # Identify important keywords (longer words, proper nouns, etc.)
        important_keywords = self._identify_important_keywords(keywords)
        
        # Determine query type
        query_type = self._determine_query_type(cleaned_query, keywords)
        
        return ProcessedQuery(
            original_query=query,
            cleaned_query=cleaned_query,
            keywords=keywords,
            important_keywords=important_keywords,
            query_type=query_type
        )
    
    def _clean_query(self, query: str) -> str:
        """
        Clean and normalize query text.
        
        Args:
            query: Raw query string
            
        Returns:
            Cleaned query string
        """
        # Convert to lowercase
        cleaned = query.lower().strip()
        
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # Remove punctuation except for important ones
        cleaned = re.sub(r'[^\w\s\?\!\-]', ' ', cleaned)
        
        return cleaned
    
    def _extract_keywords(self, query: str) -> List[str]:
        """
        Extract keywords from cleaned query.
        
        Args:
            query: Cleaned query string
            
        Returns:
            List of extracted keywords
        """
        # Split into words
        words = query.split()
        
        # Filter out stop words and short words
        keywords = []
        for word in words:
            word = word.strip(string.punctuation)
            if (len(word) > 2 and 
                word.lower() not in self.STOP_WORDS and
                word.isalpha()):
                keywords.append(word.lower())
        
        return keywords
    
    def _identify_important_keywords(self, keywords: List[str]) -> List[str]:
        """
        Identify important keywords that should have higher weight.
        
        Args:
            keywords: List of extracted keywords
            
        Returns:
            List of important keywords
        """
        important = []
        
        for keyword in keywords:
            # Longer words are generally more important
            if len(keyword) > 4:
                important.append(keyword)
            # Words with capital letters (proper nouns) are important
            elif any(c.isupper() for c in keyword):
                important.append(keyword)
        
        return important
    
    def _determine_query_type(self, query: str, keywords: List[str]) -> str:
        """
        Determine the type of query for better processing.
        
        Args:
            query: Cleaned query string
            keywords: Extracted keywords
            
        Returns:
            Query type string
        """
        # Check if it's a question
        if any(word in keywords for word in self.QUESTION_WORDS) or '?' in query:
            return "question"
        
        # Check if it's a short keyword search
        if len(keywords) <= 2:
            return "keyword"
        
        # Otherwise treat as phrase search
        return "phrase"
    
    def calculate_fuzzy_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate fuzzy similarity between two text strings.
        
        Args:
            text1: First text string
            text2: Second text string
            
        Returns:
            Similarity score between 0.0 and 1.0
        """
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def calculate_keyword_match_score(self, query_keywords: List[str], 
                                    target_text: str) -> Tuple[float, List[str]]:
        """
        Calculate keyword matching score for target text.
        
        Args:
            query_keywords: Keywords from user query
            target_text: Text to match against
            
        Returns:
            Tuple of (match_score, matched_keywords)
        """
        target_words = set(self._extract_keywords(target_text))
        matched_keywords = []
        total_score = 0.0
        
        for keyword in query_keywords:
            # Exact match
            if keyword in target_words:
                matched_keywords.append(keyword)
                total_score += 1.0
            else:
                # Fuzzy match
                best_fuzzy_score = 0.0
                best_match = None
                
                for target_word in target_words:
                    fuzzy_score = self.calculate_fuzzy_similarity(keyword, target_word)
                    if fuzzy_score > best_fuzzy_score and fuzzy_score >= self.fuzzy_threshold:
                        best_fuzzy_score = fuzzy_score
                        best_match = target_word
                
                if best_match:
                    matched_keywords.append(f"{keyword}~{best_match}")
                    total_score += best_fuzzy_score
        
        # Normalize score by number of query keywords
        if query_keywords:
            match_score = total_score / len(query_keywords)
        else:
            match_score = 0.0
        
        return match_score, matched_keywords
    
    def calculate_relevance_score(self, processed_query: ProcessedQuery,
                                question: str, answer: str, keywords: str,
                                category: str) -> float:
        """
        Calculate overall relevance score for a knowledge entry.
        
        Args:
            processed_query: Processed user query
            question: Knowledge entry question
            answer: Knowledge entry answer
            keywords: Knowledge entry keywords
            category: Knowledge entry category
            
        Returns:
            Relevance score between 0.0 and 1.0
        """
        total_score = 0.0
        weight_sum = 0.0
        
        # Question matching (highest weight)
        question_score, _ = self.calculate_keyword_match_score(
            processed_query.keywords, question
        )
        total_score += question_score * 3.0
        weight_sum += 3.0
        
        # Answer matching (medium weight)
        answer_score, _ = self.calculate_keyword_match_score(
            processed_query.keywords, answer
        )
        total_score += answer_score * 2.0
        weight_sum += 2.0
        
        # Keywords matching (high weight)
        if keywords:
            keywords_score, _ = self.calculate_keyword_match_score(
                processed_query.keywords, keywords
            )
            total_score += keywords_score * 2.5
            weight_sum += 2.5
        
        # Category matching (low weight)
        if category:
            category_score, _ = self.calculate_keyword_match_score(
                processed_query.keywords, category
            )
            total_score += category_score * 1.0
            weight_sum += 1.0
        
        # Important keywords bonus
        if processed_query.important_keywords:
            important_score, _ = self.calculate_keyword_match_score(
                processed_query.important_keywords, f"{question} {answer} {keywords}"
            )
            total_score += important_score * 1.5
            weight_sum += 1.5
        
        # Fuzzy matching bonus for questions
        if processed_query.query_type == "question":
            fuzzy_score = self.calculate_fuzzy_similarity(
                processed_query.cleaned_query, question
            )
            if fuzzy_score >= self.fuzzy_threshold:
                total_score += fuzzy_score * 1.0
                weight_sum += 1.0
        
        # Normalize final score
        if weight_sum > 0:
            relevance_score = total_score / weight_sum
        else:
            relevance_score = 0.0
        
        return min(relevance_score, 1.0)  # Cap at 1.0
    
    def rank_results(self, query_results: List[QueryResult]) -> List[QueryResult]:
        """
        Rank query results by relevance score.
        
        Args:
            query_results: List of QueryResult objects
            
        Returns:
            Sorted list of QueryResult objects
        """
        return sorted(query_results, key=lambda x: x.relevance_score, reverse=True)
    
    def filter_results_by_threshold(self, query_results: List[QueryResult],
                                  min_score: float = 0.1) -> List[QueryResult]:
        """
        Filter results by minimum relevance score.
        
        Args:
            query_results: List of QueryResult objects
            min_score: Minimum relevance score threshold
            
        Returns:
            Filtered list of QueryResult objects
        """
        return [result for result in query_results if result.relevance_score >= min_score]


class SearchEngine:
    """
    Advanced search engine for knowledge base queries.
    
    Combines database search with intelligent query processing
    and relevance scoring.
    """
    
    def __init__(self, database_manager, fuzzy_threshold: float = 0.7):
        """
        Initialize search engine.
        
        Args:
            database_manager: DatabaseManager instance
            fuzzy_threshold: Minimum similarity score for fuzzy matching
        """
        self.db_manager = database_manager
        self.query_processor = QueryProcessor(fuzzy_threshold)
        self.logger = logging.getLogger(__name__)
        
        # Simple cache for recent queries
        self._query_cache: Dict[str, List[QueryResult]] = {}
        self._cache_size_limit = 100
    
    def search(self, query: str, category: str = None, 
              max_results: int = 10, use_cache: bool = True) -> List[QueryResult]:
        """
        Search knowledge base with intelligent query processing.
        
        Args:
            query: User query string
            category: Optional category filter
            max_results: Maximum number of results to return
            use_cache: Whether to use query cache
            
        Returns:
            List of ranked QueryResult objects
        """
        # Check cache first
        cache_key = f"{query}|{category}|{max_results}"
        if use_cache and cache_key in self._query_cache:
            self.logger.debug(f"Cache hit for query: {query}")
            return self._query_cache[cache_key]
        
        # Process the query
        processed_query = self.query_processor.process_query(query)
        
        # Perform database search
        db_results = self._perform_database_search(processed_query, category, max_results * 2)
        
        # Calculate relevance scores and create QueryResult objects
        query_results = []
        for entry in db_results:
            relevance_score = self.query_processor.calculate_relevance_score(
                processed_query, entry.question, entry.answer, 
                entry.keywords, entry.category
            )
            
            # Calculate keyword matching for additional info
            keyword_score, matched_keywords = self.query_processor.calculate_keyword_match_score(
                processed_query.keywords, f"{entry.question} {entry.answer}"
            )
            
            # Calculate fuzzy similarity with question
            fuzzy_score = self.query_processor.calculate_fuzzy_similarity(
                processed_query.cleaned_query, entry.question
            )
            
            query_result = QueryResult(
                entry_id=entry.id,
                question=entry.question,
                answer=entry.answer,
                category=entry.category,
                relevance_score=relevance_score,
                matched_keywords=matched_keywords,
                fuzzy_match_score=fuzzy_score
            )
            
            query_results.append(query_result)
        
        # Filter and rank results
        filtered_results = self.query_processor.filter_results_by_threshold(query_results)
        ranked_results = self.query_processor.rank_results(filtered_results)
        
        # Limit to max_results
        final_results = ranked_results[:max_results]
        
        # Cache results
        if use_cache:
            self._add_to_cache(cache_key, final_results)
        
        self.logger.info(f"Search for '{query}' returned {len(final_results)} results")
        return final_results
    
    def _perform_database_search(self, processed_query: ProcessedQuery, 
                               category: str = None, limit: int = 20):
        """
        Perform database search based on processed query.
        
        Args:
            processed_query: ProcessedQuery object
            category: Optional category filter
            limit: Maximum number of database results
            
        Returns:
            List of KnowledgeEntry objects from database
        """
        # Build simple FTS query from keywords
        if processed_query.keywords:
            # Use simple OR query with keywords
            fts_query = " OR ".join(processed_query.keywords)
        else:
            # Fallback to original query
            fts_query = processed_query.cleaned_query
        
        try:
            return self.db_manager.search_knowledge_entries(
                fts_query, category, limit
            )
        except Exception as e:
            self.logger.error(f"Database search error: {e}")
            return []
    
    def _add_to_cache(self, cache_key: str, results: List[QueryResult]) -> None:
        """Add search results to cache with size management."""
        if len(self._query_cache) >= self._cache_size_limit:
            # Remove oldest entry (simple FIFO)
            oldest_key = next(iter(self._query_cache))
            del self._query_cache[oldest_key]
        
        self._query_cache[cache_key] = results
    
    def clear_cache(self) -> None:
        """Clear the query cache."""
        self._query_cache.clear()
        self.logger.info("Query cache cleared")
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        return {
            "cache_size": len(self._query_cache),
            "cache_limit": self._cache_size_limit
        }