"""
Data models for GRE Flashcard application
Using Pydantic for data validation
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class Word(BaseModel):
    """Model for a GRE word"""
    id: Optional[int] = None
    word: str
    difficulty_level: str = "medium"
    times_seen: int = 0
    times_correct: int = 0
    last_seen: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class QuizOption(BaseModel):
    """Model for a quiz option (bilingual)"""
    en: str = Field(..., description="English definition")
    zh: str = Field(..., description="Traditional Chinese definition")


class QuizResponse(BaseModel):
    """Model for LLM quiz generation response"""
    definition_en: str
    definition_zh: str
    options: List[QuizOption] = Field(..., min_length=5, max_length=5)
    correct_index: int = Field(..., ge=0, le=4)
    etymology: str
    etymology_zh: str
    example_sentence: str
    example_sentence_zh: str
    memory_tip: str
    memory_tip_zh: str

    class Config:
        json_schema_extra = {
            "example": {
                "definition_en": "difficult to understand; obscure",
                "definition_zh": "難以理解的；晦澀的",
                "options": [
                    {"en": "difficult to understand", "zh": "難以理解的"},
                    {"en": "very clear", "zh": "非常清楚的"},
                    {"en": "simple", "zh": "簡單的"},
                    {"en": "obvious", "zh": "明顯的"},
                    {"en": "shallow", "zh": "膚淺的"}
                ],
                "correct_index": 0,
                "etymology": "From Latin 'abstrusus' meaning 'hidden away'",
                "etymology_zh": "源自拉丁語 'abstrusus'，意為「隱藏的」",
                "example_sentence": "The professor's abstruse lecture confused the students.",
                "example_sentence_zh": "教授深奧的講座讓學生們感到困惑。",
                "memory_tip": "Think 'abs-TRUCE' - the truth is hidden and hard to understand",
                "memory_tip_zh": "記住「困難」+ 「抽象」= 難懂"
            }
        }


class ReviewWord(BaseModel):
    """Model for a review word"""
    id: Optional[int] = None
    word: str
    added_date: Optional[datetime] = None
    batch_number: int
    mastered: bool = False
    times_reviewed: int = 0
    times_correct_in_review: int = 0

    class Config:
        from_attributes = True


class SessionStats(BaseModel):
    """Model for session statistics"""
    words_studied: int = 0
    correct_answers: int = 0
    incorrect_answers: int = 0
    accuracy: float = 0.0
    mode: str = "study"  # 'study' or 'review'

    def update(self, correct: bool):
        """Update statistics after an answer"""
        self.words_studied += 1
        if correct:
            self.correct_answers += 1
        else:
            self.incorrect_answers += 1

        # Calculate accuracy
        if self.words_studied > 0:
            self.accuracy = (self.correct_answers / self.words_studied) * 100

    def get_summary(self) -> str:
        """Get formatted summary of session"""
        return (
            f"Session Summary ({self.mode} mode):\n"
            f"  Words Studied: {self.words_studied}\n"
            f"  Correct: {self.correct_answers}\n"
            f"  Incorrect: {self.incorrect_answers}\n"
            f"  Accuracy: {self.accuracy:.1f}%"
        )
