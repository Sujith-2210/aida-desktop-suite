"""
SQLite database management for Knowledge Base Agent.

This module provides database schema creation, connection management,
and CRUD operations for knowledge entries.
"""

import sqlite3
import logging
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any, Union
from datetime import datetime
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class KnowledgeEntry:
    """Represents a knowledge base entry."""

    id: Optional[int] = None
    question: str = ""
    answer: str = ""
    keywords: str = ""
    category: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()


class DatabaseManager:
    """
    Manages SQLite database operations for the Knowledge Base Agent.

    Handles database creation, schema management, migrations, and CRUD operations
    for knowledge entries with proper indexing for performance.
    """

    def __init__(self, db_path: str = "data/knowledge.db"):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)

        # Initialize database schema
        self._initialize_database()

    def _initialize_database(self) -> None:
        """Initialize database schema and indexes."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                # Create knowledge_entries table
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS knowledge_entries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        question TEXT NOT NULL,
                        answer TEXT NOT NULL,
                        keywords TEXT,
                        category VARCHAR(50),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """
                )

                # Create indexes for performance
                cursor.execute(
                    """
                    CREATE INDEX IF NOT EXISTS idx_keywords 
                    ON knowledge_entries(keywords)
                """
                )

                cursor.execute(
                    """
                    CREATE INDEX IF NOT EXISTS idx_category 
                    ON knowledge_entries(category)
                """
                )

                cursor.execute(
                    """
                    CREATE INDEX IF NOT EXISTS idx_question 
                    ON knowledge_entries(question)
                """
                )

                # Create full-text search virtual table for better search
                cursor.execute(
                    """
                    CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_fts USING fts5(
                        question, answer, keywords, category,
                        content='knowledge_entries',
                        content_rowid='id'
                    )
                """
                )

                conn.commit()
                self.logger.info("Database schema initialized successfully")

        except sqlite3.Error as e:
            self.logger.error(f"Error initializing database: {e}")
            raise

    @contextmanager
    def _get_connection(self):
        """Get database connection with proper error handling."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path, timeout=30.0, check_same_thread=False)
            conn.row_factory = sqlite3.Row  # Enable column access by name
            yield conn
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            self.logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def add_knowledge_entry(
        self, question: str, answer: str, keywords: str = "", category: str = ""
    ) -> int:
        """
        Add a new knowledge entry to the database.

        Args:
            question: The question text
            answer: The answer text
            keywords: Comma-separated keywords for search
            category: Category classification

        Returns:
            ID of the created entry

        Raises:
            sqlite3.Error: If database operation fails
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO knowledge_entries 
                    (question, answer, keywords, category, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """,
                    (
                        question,
                        answer,
                        keywords,
                        category,
                        datetime.now(),
                        datetime.now(),
                    ),
                )

                entry_id = cursor.lastrowid

                # Update FTS index
                cursor.execute(
                    """
                    INSERT INTO knowledge_fts 
                    (rowid, question, answer, keywords, category)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (entry_id, question, answer, keywords, category),
                )

                conn.commit()
                self.logger.info(f"Added knowledge entry with ID: {entry_id}")
                return entry_id

        except sqlite3.Error as e:
            self.logger.error(f"Error adding knowledge entry: {e}")
            raise

    def get_knowledge_entry(self, entry_id: int) -> Optional[KnowledgeEntry]:
        """
        Retrieve a knowledge entry by ID.

        Args:
            entry_id: ID of the entry to retrieve

        Returns:
            KnowledgeEntry object or None if not found
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute(
                    """
                    SELECT id, question, answer, keywords, category, 
                           created_at, updated_at
                    FROM knowledge_entries 
                    WHERE id = ?
                """,
                    (entry_id,),
                )

                row = cursor.fetchone()
                if row:
                    return KnowledgeEntry(
                        id=row["id"],
                        question=row["question"],
                        answer=row["answer"],
                        keywords=row["keywords"] or "",
                        category=row["category"] or "",
                        created_at=datetime.fromisoformat(row["created_at"]),
                        updated_at=datetime.fromisoformat(row["updated_at"]),
                    )
                return None

        except sqlite3.Error as e:
            self.logger.error(f"Error retrieving knowledge entry {entry_id}: {e}")
            raise

    def update_knowledge_entry(
        self,
        entry_id: int,
        question: Optional[str] = None,
        answer: Optional[str] = None,
        keywords: Optional[str] = None,
        category: Optional[str] = None,
    ) -> bool:
        """
        Update an existing knowledge entry.

        Args:
            entry_id: ID of the entry to update
            question: New question text (optional)
            answer: New answer text (optional)
            keywords: New keywords (optional)
            category: New category (optional)

        Returns:
            True if update successful, False if entry not found
        """
        try:
            # First check if entry exists
            existing_entry = self.get_knowledge_entry(entry_id)
            if not existing_entry:
                return False

            # Build update query dynamically
            update_fields = []
            update_values = []

            if question is not None:
                update_fields.append("question = ?")
                update_values.append(question)
            if answer is not None:
                update_fields.append("answer = ?")
                update_values.append(answer)
            if keywords is not None:
                update_fields.append("keywords = ?")
                update_values.append(keywords)
            if category is not None:
                update_fields.append("category = ?")
                update_values.append(category)

            if not update_fields:
                return True  # Nothing to update

            update_fields.append("updated_at = ?")
            update_values.append(datetime.now())
            update_values.append(entry_id)

            with self._get_connection() as conn:
                cursor = conn.cursor()

                # Update main table
                cursor.execute(
                    f"""
                    UPDATE knowledge_entries 
                    SET {', '.join(update_fields)}
                    WHERE id = ?
                """,
                    update_values,
                )

                # Update FTS index
                updated_entry = self.get_knowledge_entry(entry_id)
                if updated_entry:
                    cursor.execute(
                        """
                        UPDATE knowledge_fts 
                        SET question = ?, answer = ?, keywords = ?, category = ?
                        WHERE rowid = ?
                    """,
                        (
                            updated_entry.question,
                            updated_entry.answer,
                            updated_entry.keywords,
                            updated_entry.category,
                            entry_id,
                        ),
                    )

                conn.commit()
                self.logger.info(f"Updated knowledge entry {entry_id}")
                return True

        except sqlite3.Error as e:
            self.logger.error(f"Error updating knowledge entry {entry_id}: {e}")
            raise

    def delete_knowledge_entry(self, entry_id: int) -> bool:
        """
        Delete a knowledge entry.

        Args:
            entry_id: ID of the entry to delete

        Returns:
            True if deletion successful, False if entry not found
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                # Delete from FTS index first
                cursor.execute("DELETE FROM knowledge_fts WHERE rowid = ?", (entry_id,))

                # Delete from main table
                cursor.execute(
                    "DELETE FROM knowledge_entries WHERE id = ?", (entry_id,)
                )

                if cursor.rowcount > 0:
                    conn.commit()
                    self.logger.info(f"Deleted knowledge entry {entry_id}")
                    return True
                else:
                    return False

        except sqlite3.Error as e:
            self.logger.error(f"Error deleting knowledge entry {entry_id}: {e}")
            raise

    def search_knowledge_entries(
        self, query: str, category: Optional[str] = None, limit: int = 10
    ) -> List[KnowledgeEntry]:
        """
        Search knowledge entries using full-text search.

        Args:
            query: Search query
            category: Optional category filter
            limit: Maximum number of results

        Returns:
            List of matching KnowledgeEntry objects
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                if category:
                    cursor.execute(
                        """
                        SELECT ke.id, ke.question, ke.answer, ke.keywords, 
                               ke.category, ke.created_at, ke.updated_at,
                               bm25(knowledge_fts) as rank
                        FROM knowledge_fts 
                        JOIN knowledge_entries ke ON knowledge_fts.rowid = ke.id
                        WHERE knowledge_fts MATCH ? AND ke.category = ?
                        ORDER BY rank
                        LIMIT ?
                    """,
                        (query, category, limit),
                    )
                else:
                    cursor.execute(
                        """
                        SELECT ke.id, ke.question, ke.answer, ke.keywords, 
                               ke.category, ke.created_at, ke.updated_at,
                               bm25(knowledge_fts) as rank
                        FROM knowledge_fts 
                        JOIN knowledge_entries ke ON knowledge_fts.rowid = ke.id
                        WHERE knowledge_fts MATCH ?
                        ORDER BY rank
                        LIMIT ?
                    """,
                        (query, limit),
                    )

                results = []
                for row in cursor.fetchall():
                    results.append(
                        KnowledgeEntry(
                            id=row["id"],
                            question=row["question"],
                            answer=row["answer"],
                            keywords=row["keywords"] or "",
                            category=row["category"] or "",
                            created_at=datetime.fromisoformat(row["created_at"]),
                            updated_at=datetime.fromisoformat(row["updated_at"]),
                        )
                    )

                return results

        except sqlite3.Error as e:
            self.logger.error(f"Error searching knowledge entries: {e}")
            raise

    def get_all_categories(self) -> List[str]:
        """
        Get all unique categories from knowledge entries.

        Returns:
            List of category names
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute(
                    """
                    SELECT DISTINCT category 
                    FROM knowledge_entries 
                    WHERE category IS NOT NULL AND category != ''
                    ORDER BY category
                """
                )

                return [row["category"] for row in cursor.fetchall()]

        except sqlite3.Error as e:
            self.logger.error(f"Error retrieving categories: {e}")
            raise

    def get_entry_count(self) -> int:
        """
        Get total number of knowledge entries.

        Returns:
            Total count of entries
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) as count FROM knowledge_entries")
                return cursor.fetchone()["count"]

        except sqlite3.Error as e:
            self.logger.error(f"Error getting entry count: {e}")
            raise

    def backup_database(self, backup_path: Union[str, Path]) -> bool:
        """
        Create a backup of the database.

        Args:
            backup_path: Path for the backup file

        Returns:
            True if backup successful, False otherwise
        """
        try:
            backup_path_obj = Path(backup_path)
            backup_path_obj.parent.mkdir(parents=True, exist_ok=True)

            with self._get_connection() as source:
                with sqlite3.connect(backup_path_obj) as backup:
                    source.backup(backup)

            self.logger.info(f"Database backed up to {backup_path}")
            return True

        except sqlite3.Error as e:
            self.logger.error(f"Error backing up database: {e}")
            return False

    def close(self) -> None:
        """Close database connections and cleanup."""
        # SQLite connections are closed automatically with context manager
        self.logger.info("Database manager closed")
