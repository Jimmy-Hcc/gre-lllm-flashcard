"""
Quiz service for managing quiz flow and logic
"""
from typing import Optional
from models.word import Word, QuizResponse, SessionStats
from services.llm_service import LLMService
from services.word_service import WordService


class QuizService:
    """Service for managing quiz flow"""

    def __init__(self):
        """Initialize quiz service"""
        self.llm_service = LLMService()
        self.word_service = WordService()
        self.session_stats = SessionStats()
        self.current_mode = "study"

    def start_session(self, mode: str = "study"):
        """
        Start a new quiz session

        Args:
            mode: 'study' or 'review'
        """
        self.current_mode = mode
        self.session_stats = SessionStats(mode=mode)

    def get_next_question(self) -> Optional[tuple[Word, QuizResponse]]:
        """
        Get the next quiz question

        Returns:
            Tuple of (Word, QuizResponse) or None if no words available
        """
        # Get next word
        word = self.word_service.get_next_word(self.current_mode)

        if not word:
            return None

        # Generate quiz using LLM
        quiz_response = self.llm_service.generate_quiz(word.word)

        if not quiz_response:
            print(f"Failed to generate quiz for word: {word.word}")
            return None

        return word, quiz_response

    def check_answer(self, word: Word, quiz_response: QuizResponse, user_answer: int) -> bool:
        """
        Check if the user's answer is correct

        Args:
            word: The word being quizzed
            quiz_response: The quiz data
            user_answer: The index of user's selected answer

        Returns:
            True if correct, False otherwise
        """
        correct = (user_answer == quiz_response.correct_index)

        # Update statistics
        self.session_stats.update(correct)

        # Update word in database
        self.word_service.update_word_result(word, correct, self.current_mode)

        return correct

    def get_session_summary(self) -> str:
        """Get formatted session summary"""
        return self.session_stats.get_summary()

    def test_llm_connection(self) -> bool:
        """Test if LM Studio is accessible"""
        return self.llm_service.test_connection()

    def get_review_progress(self) -> dict:
        """Get review batch progress"""
        return self.word_service.get_review_progress()

    def is_review_available(self) -> bool:
        """Check if review mode is available"""
        return self.word_service.check_review_available()
