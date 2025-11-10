# -*- coding: utf-8 -*-
"""
Word service for managing word selection and tracking
"""
from typing import Optional, List
from database.db_manager import MainDatabaseManager, ReviewDatabaseManager
from models.word import Word, ReviewWord
from config.settings import WORDS_PER_REVIEW_BATCH, MASTERY_THRESHOLD


class WordService:
    """Service for word selection and management"""

    def __init__(self):
        """Initialize word service"""
        self.main_db = MainDatabaseManager()
        self.review_db = ReviewDatabaseManager()
        self.session_word_count = 0
        self.recent_words = []  # Track recent words for batch creation

    def get_next_word(self, mode: str = "study") -> Optional[Word]:
        """
        Get the next word for the quiz

        Args:
            mode: 'study' for main database, 'review' for review database

        Returns:
            Word object or None
        """
        if mode == "study":
            with self.main_db:
                word_data = self.main_db.get_random_word()
                if word_data:
                    return Word(**word_data)
        elif mode == "review":
            with self.review_db:
                current_batch = self.review_db.get_current_batch_number()
                if current_batch > 0:
                    review_data = self.review_db.get_random_review_word(current_batch)
                    if review_data:
                        # Get the full word data from main database
                        with self.main_db:
                            word_data = self.main_db.get_word_by_text(review_data['word'])
                            if word_data:
                                return Word(**word_data)

        return None

    def update_word_result(self, word: Word, correct: bool, mode: str = "study"):
        """
        Update word statistics after quiz attempt

        Args:
            word: The word that was quizzed
            correct: Whether the answer was correct
            mode: 'study' or 'review' mode
        """
        # Update main database
        with self.main_db:
            self.main_db.update_word_stats(word.id, correct)

        # If in review mode, also update review database
        if mode == "review":
            with self.review_db:
                current_batch = self.review_db.get_current_batch_number()
                batch_words = self.review_db.get_batch_words(current_batch)

                # Find the review word entry
                for review_word in batch_words:
                    if review_word['word'] == word.word:
                        self.review_db.update_review_stats(
                            review_word['id'],
                            correct,
                            MASTERY_THRESHOLD
                        )
                        break

        # Track session count for review batch creation
        if mode == "study":
            self.session_word_count += 1
            self.recent_words.append(word.word)

            # Check if we should create a review batch
            if self.session_word_count % WORDS_PER_REVIEW_BATCH == 0:
                self._create_review_batch()

    def _create_review_batch(self):
        """
        Create a new review batch with recent words
        Takes the last WORDS_PER_REVIEW_BATCH words and adds them to review database
        """
        if len(self.recent_words) < WORDS_PER_REVIEW_BATCH:
            return

        # Get the last N words
        words_to_review = self.recent_words[-WORDS_PER_REVIEW_BATCH:]

        with self.review_db:
            # Get next batch number
            current_batch = self.review_db.get_current_batch_number()
            new_batch_number = current_batch + 1

            # Add words to review database
            for word in words_to_review:
                self.review_db.add_to_review(word, new_batch_number)

            print(f"\nCreated review batch #{new_batch_number} with {len(words_to_review)} words!")
            print("You can now practice these words in Review Mode.\n")

        # Clear recent words list for next batch
        self.recent_words = []

    def add_words_to_database(self, words: List[str], difficulty: str = "medium"):
        """
        Bulk add words to the database

        Args:
            words: List of words to add
            difficulty: Difficulty level
        """
        with self.main_db:
            self.main_db.bulk_insert_words(words, difficulty)

    def get_total_word_count(self) -> int:
        """Get total number of words in database"""
        with self.main_db:
            return self.main_db.get_total_words()

    def check_review_available(self) -> bool:
        """Check if there are words available for review"""
        with self.review_db:
            current_batch = self.review_db.get_current_batch_number()
            if current_batch > 0:
                progress = self.review_db.get_batch_progress(current_batch)
                # Return True if there are unmastered words
                return progress['mastered'] < progress['total']
        return False

    def get_review_progress(self) -> dict:
        """Get progress of current review batch"""
        with self.review_db:
            current_batch = self.review_db.get_current_batch_number()
            if current_batch > 0:
                return self.review_db.get_batch_progress(current_batch)
        return {'total': 0, 'mastered': 0}
