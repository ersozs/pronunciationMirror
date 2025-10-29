"""
Database module for storing pronunciation practice sessions
Uses SQLite for offline operation
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import os


class Database:
    """SQLite database manager for pronunciation sessions"""

    def __init__(self, db_path: str = "data/pronunciation.db"):
        """
        Initialize database connection and create tables if they don't exist

        Args:
            db_path: Path to SQLite database file
        """
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        self.db_path = db_path
        self.conn = None
        self._connect()
        self._create_tables()

    def _connect(self) -> None:
        """Establish database connection"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name

    def _create_tables(self) -> None:
        """Create database tables if they don't exist"""
        cursor = self.conn.cursor()

        # Sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                target_sentence TEXT NOT NULL,
                recognized_text TEXT NOT NULL,
                wer REAL NOT NULL,
                score REAL NOT NULL,
                word_count INTEGER NOT NULL,
                data TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Word attempts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS word_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                word TEXT NOT NULL,
                confidence REAL NOT NULL,
                matched BOOLEAN NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions (id)
            )
        """)

        # Create indexes for better query performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_timestamp
            ON sessions(timestamp DESC)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_word_attempts_session
            ON word_attempts(session_id)
        """)

        self.conn.commit()

    def save_session(self, session_data: Dict[str, Any]) -> int:
        """
        Save a pronunciation practice session

        Args:
            session_data: Dictionary containing session information
                - target_sentence: Original sentence
                - recognized_text: What was recognized
                - wer: Word Error Rate (0-1)
                - score: Accuracy score (0-100)
                - word_count: Number of words in target
                - recognized_words: List of word analysis results

        Returns:
            session_id: ID of the created session
        """
        cursor = self.conn.cursor()

        timestamp = datetime.now().isoformat()

        # Insert session
        cursor.execute("""
            INSERT INTO sessions
            (timestamp, target_sentence, recognized_text, wer, score, word_count, data)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            session_data['target_sentence'],
            session_data['recognized_text'],
            session_data['wer'],
            session_data['score'],
            session_data['word_count'],
            json.dumps(session_data)
        ))

        session_id = cursor.lastrowid

        # Insert word attempts
        if 'recognized_words' in session_data:
            for word_data in session_data['recognized_words']:
                cursor.execute("""
                    INSERT INTO word_attempts
                    (session_id, word, confidence, matched)
                    VALUES (?, ?, ?, ?)
                """, (
                    session_id,
                    word_data['word'],
                    word_data['confidence'],
                    word_data.get('matched', False)
                ))

        self.conn.commit()
        return session_id

    def get_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent practice sessions

        Args:
            limit: Maximum number of sessions to return

        Returns:
            List of session dictionaries
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id, timestamp, target_sentence, recognized_text,
                   wer, score, word_count
            FROM sessions
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()

        return [
            {
                'id': row['id'],
                'timestamp': row['timestamp'],
                'target_sentence': row['target_sentence'],
                'recognized_text': row['recognized_text'],
                'wer': row['wer'],
                'score': row['score'],
                'word_count': row['word_count']
            }
            for row in rows
        ]

    def get_statistics(self) -> Dict[str, Any]:
        """
        Calculate user statistics

        Returns:
            Dictionary with statistics:
                - total_sessions: Total practice sessions
                - average_score: Average pronunciation score
                - best_score: Highest score achieved
                - total_words: Total words practiced
                - average_wer: Average Word Error Rate
        """
        cursor = self.conn.cursor()

        # Get overall statistics
        cursor.execute("""
            SELECT
                COUNT(*) as total_sessions,
                AVG(score) as average_score,
                MAX(score) as best_score,
                SUM(word_count) as total_words,
                AVG(wer) as average_wer
            FROM sessions
        """)

        row = cursor.fetchone()

        return {
            'total_sessions': row['total_sessions'] or 0,
            'average_score': round(row['average_score'] or 0, 1),
            'best_score': round(row['best_score'] or 0, 1),
            'total_words': row['total_words'] or 0,
            'average_wer': round(row['average_wer'] or 0, 3) if row['average_wer'] else 0
        }

    def get_session_detail(self, session_id: int) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific session

        Args:
            session_id: ID of the session

        Returns:
            Session data dictionary or None if not found
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT data FROM sessions WHERE id = ?
        """, (session_id,))

        row = cursor.fetchone()

        if row:
            return json.loads(row['data'])
        return None

    def close(self) -> None:
        """Close database connection"""
        if self.conn:
            self.conn.close()
