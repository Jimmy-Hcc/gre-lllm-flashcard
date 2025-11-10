"""
Database manager for GRE Flashcard application
Handles all database operations for both main and review databases
"""
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from config.settings import MAIN_DB_PATH, REVIEW_DB_PATH


class DatabaseManager:
    """Manages database operations for GRE flashcard system"""

    def __init__(self, db_path: Path):
        """Initialize database connection"""
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None

    def connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row  # Enable column access by name

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

    def initialize_schema(self, schema_path: Path):
        """Initialize database schema from SQL file"""
        with open(schema_path, 'r') as f:
            schema_sql = f.read()

        if self.conn:
            self.conn.executescript(schema_sql)
            self.conn.commit()


class MainDatabaseManager(DatabaseManager):
    """Manager for main GRE words database"""

    def __init__(self):
        super().__init__(MAIN_DB_PATH)

    def add_word(self, word: str, difficulty_level: str = "medium") -> int:
        """Add a new word to the database"""
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO words (word, difficulty_level) VALUES (?, ?)",
                (word.lower(), difficulty_level)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # Word already exists
            return -1

    def get_word_by_id(self, word_id: int) -> Optional[Dict[str, Any]]:
        """Get a word by its ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM words WHERE id = ?", (word_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_word_by_text(self, word: str) -> Optional[Dict[str, Any]]:
        """Get a word by its text"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM words WHERE word = ?", (word.lower(),))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_random_word(self, exclude_recent: int = 10) -> Optional[Dict[str, Any]]:
        """
        Get a random word, prioritizing less-seen words

        Args:
            exclude_recent: Number of recently seen words to exclude
        """
        cursor = self.conn.cursor()

        # Use weighted random selection favoring words seen less often
        cursor.execute("""
            SELECT * FROM words
            WHERE id NOT IN (
                SELECT id FROM words
                ORDER BY last_seen DESC
                LIMIT ?
            )
            ORDER BY times_seen ASC, RANDOM()
            LIMIT 1
        """, (exclude_recent,))

        row = cursor.fetchone()
        return dict(row) if row else None

    def update_word_stats(self, word_id: int, correct: bool):
        """Update word statistics after quiz attempt"""
        cursor = self.conn.cursor()

        if correct:
            cursor.execute("""
                UPDATE words
                SET times_seen = times_seen + 1,
                    times_correct = times_correct + 1,
                    last_seen = ?
                WHERE id = ?
            """, (datetime.now(), word_id))
        else:
            cursor.execute("""
                UPDATE words
                SET times_seen = times_seen + 1,
                    last_seen = ?
                WHERE id = ?
            """, (datetime.now(), word_id))

        self.conn.commit()

    def get_total_words(self) -> int:
        """Get total number of words in database"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM words")
        return cursor.fetchone()['count']

    def bulk_insert_words(self, words: List[str], difficulty_level: str = "medium"):
        """Bulk insert words into database"""
        cursor = self.conn.cursor()
        word_data = [(word.lower(), difficulty_level) for word in words]

        cursor.executemany(
            "INSERT OR IGNORE INTO words (word, difficulty_level) VALUES (?, ?)",
            word_data
        )
        self.conn.commit()


class ReviewDatabaseManager(DatabaseManager):
    """Manager for review words database"""

    def __init__(self):
        super().__init__(REVIEW_DB_PATH)

    def add_to_review(self, word: str, batch_number: int):
        """Add a word to review database"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO review_words (word, batch_number)
            VALUES (?, ?)
        """, (word.lower(), batch_number))
        self.conn.commit()

    def get_current_batch_number(self) -> int:
        """Get the current batch number"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT MAX(batch_number) as max_batch FROM review_words")
        result = cursor.fetchone()
        return result['max_batch'] if result['max_batch'] is not None else 0

    def get_batch_words(self, batch_number: int, only_unmastered: bool = False) -> List[Dict[str, Any]]:
        """Get all words from a specific batch"""
        cursor = self.conn.cursor()

        if only_unmastered:
            cursor.execute("""
                SELECT * FROM review_words
                WHERE batch_number = ? AND mastered = 0
            """, (batch_number,))
        else:
            cursor.execute("""
                SELECT * FROM review_words
                WHERE batch_number = ?
            """, (batch_number,))

        return [dict(row) for row in cursor.fetchall()]

    def get_random_review_word(self, batch_number: int) -> Optional[Dict[str, Any]]:
        """Get a random word from review batch"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM review_words
            WHERE batch_number = ? AND mastered = 0
            ORDER BY RANDOM()
            LIMIT 1
        """, (batch_number,))

        row = cursor.fetchone()
        return dict(row) if row else None

    def update_review_stats(self, review_id: int, correct: bool, mastery_threshold: int = 3):
        """Update review word statistics"""
        cursor = self.conn.cursor()

        if correct:
            cursor.execute("""
                UPDATE review_words
                SET times_reviewed = times_reviewed + 1,
                    times_correct_in_review = times_correct_in_review + 1
                WHERE id = ?
            """, (review_id,))

            # Check if word should be marked as mastered
            cursor.execute("""
                UPDATE review_words
                SET mastered = 1
                WHERE id = ? AND times_correct_in_review >= ?
            """, (review_id, mastery_threshold))
        else:
            cursor.execute("""
                UPDATE review_words
                SET times_reviewed = times_reviewed + 1,
                    times_correct_in_review = 0
                WHERE id = ?
            """, (review_id,))

        self.conn.commit()

    def get_batch_progress(self, batch_number: int) -> Dict[str, int]:
        """Get progress statistics for a batch"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN mastered = 1 THEN 1 ELSE 0 END) as mastered
            FROM review_words
            WHERE batch_number = ?
        """, (batch_number,))

        row = cursor.fetchone()
        return {
            'total': row['total'],
            'mastered': row['mastered'] or 0
        }
