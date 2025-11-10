#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GRE Flashcard - AI-Powered Vocabulary Learning
Main entry point for the application
"""
import sys
from pathlib import Path

from config.settings import PROJECT_ROOT, MAIN_DB_PATH, REVIEW_DB_PATH
from database.db_manager import MainDatabaseManager, ReviewDatabaseManager
from services.quiz_service import QuizService
from ui.terminal_ui import TerminalUI


def initialize_databases():
    """Initialize databases if they don't exist"""
    schema_path = PROJECT_ROOT / "database" / "schema.sql"

    # Initialize main database
    if not MAIN_DB_PATH.exists():
        with MainDatabaseManager() as db:
            db.initialize_schema(schema_path)
        print(f"Initialized main database at {MAIN_DB_PATH}")

    # Initialize review database
    if not REVIEW_DB_PATH.exists():
        with ReviewDatabaseManager() as db:
            db.initialize_schema(schema_path)
        print(f"Initialized review database at {REVIEW_DB_PATH}")


def run_quiz_session(ui: TerminalUI, quiz_service: QuizService, mode: str):
    """
    Run a quiz session

    Args:
        ui: Terminal UI instance
        quiz_service: Quiz service instance
        mode: 'study' or 'review'
    """
    # Start session
    quiz_service.start_session(mode)

    # Show review progress if in review mode
    if mode == "review":
        progress = quiz_service.get_review_progress()
        if progress['total'] == 0:
            ui.show_error("No review words available yet. Complete 30 study words first!")
            return
        ui.show_review_progress(progress)

    word_count = 0

    try:
        while True:
            # Get next question
            ui.show_loading("Generating quiz...")
            result = quiz_service.get_next_question()

            if not result:
                ui.show_error("No more words available or failed to generate quiz.")
                break

            word, quiz_response = result
            word_count += 1

            # Clear loading message and show question
            ui.clear_screen()

            # Display question and get answer
            user_answer = ui.show_question(
                word.word,
                quiz_response.options,
                word_count
            )

            # Handle Ctrl+C or invalid input
            if user_answer == -1:
                if ui.confirm_quit():
                    break
                continue

            # Check answer
            correct = quiz_service.check_answer(word, quiz_response, user_answer)

            # Show result
            ui.show_result(correct, word.word, quiz_response, user_answer)

            # Show review progress after each question in review mode
            if mode == "review":
                progress = quiz_service.get_review_progress()
                if progress['mastered'] >= progress['total']:
                    ui.show_info("Congratulations! You've mastered all words in this batch!")
                    break

    except KeyboardInterrupt:
        ui.show_info("\nQuiz interrupted by user.")

    # Show session summary
    summary = quiz_service.get_session_summary()
    ui.show_session_summary(summary)


def main():
    """Main application entry point"""
    # Initialize UI
    ui = TerminalUI()

    try:
        # Show welcome screen
        ui.clear_screen()
        ui.show_welcome()

        # Initialize databases
        initialize_databases()

        # Initialize quiz service
        quiz_service = QuizService()

        # Test LM Studio connection
        ui.show_loading("Connecting to LM Studio...")
        if not quiz_service.test_llm_connection():
            ui.clear_screen()
            ui.show_connection_error()
            sys.exit(1)

        ui.clear_screen()
        ui.show_info("Connected to LM Studio successfully!")

        # Main application loop
        while True:
            # Show mode selection
            mode = ui.show_mode_selection()

            if mode == "exit":
                ui.show_info("Thanks for studying! Goodbye!")
                break

            # Check if review is available
            if mode == "review" and not quiz_service.is_review_available():
                ui.show_error(
                    "Review mode not available yet.\n"
                    "You need to study at least 30 words in Study Mode first."
                )
                continue

            # Run quiz session
            ui.clear_screen()
            run_quiz_session(ui, quiz_service, mode)

            ui.console.print()

    except KeyboardInterrupt:
        ui.show_info("\nApplication terminated by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        ui.show_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
