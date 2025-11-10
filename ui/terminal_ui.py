"""
Terminal UI for GRE Flashcard application
Features arrow key navigation for answer selection
"""
import questionary
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from typing import List

from models.word import QuizResponse, QuizOption


class TerminalUI:
    """Terminal user interface with rich formatting"""

    def __init__(self):
        """Initialize terminal UI"""
        self.console = Console()

        # Custom style for questionary
        self.question_style = questionary.Style([
            ('qmark', 'fg:#673ab7 bold'),
            ('question', 'bold'),
            ('answer', 'fg:#2196f3 bold'),
            ('pointer', 'fg:#673ab7 bold'),
            ('highlighted', 'fg:#673ab7 bold'),
            ('selected', 'fg:#2196f3 bold'),
            ('separator', 'fg:#cc5454'),
            ('instruction', 'fg:#858585'),
        ])

    def clear_screen(self):
        """Clear the terminal screen"""
        self.console.clear()

    def show_welcome(self):
        """Display welcome message"""
        welcome_text = Text()
        welcome_text.append("GRE Flashcard", style="bold cyan")
        welcome_text.append("\n\nAI-Powered Vocabulary Learning", style="italic")

        panel = Panel(
            welcome_text,
            title="[bold yellow]Welcome[/bold yellow]",
            border_style="cyan",
            padding=(1, 2)
        )

        self.console.print(panel)
        self.console.print()

    def show_mode_selection(self) -> str:
        """
        Show mode selection menu

        Returns:
            Selected mode: 'study' or 'review'
        """
        mode = questionary.select(
            "Select mode:",
            choices=[
                "Study Mode (Learn new words)",
                "Review Mode (Practice recent words)",
                "Exit"
            ],
            style=self.question_style
        ).ask()

        if mode == "Study Mode (Learn new words)":
            return "study"
        elif mode == "Review Mode (Practice recent words)":
            return "review"
        else:
            return "exit"

    def show_question(self, word: str, options: List[QuizOption], word_count: int, total: int = None) -> int:
        """
        Display quiz question with arrow key navigation

        Args:
            word: The GRE word to define
            options: List of answer options
            word_count: Current word number
            total: Total words (optional)

        Returns:
            Index of selected answer (0-4)
        """
        # Display word header
        self.console.print()
        if total:
            self.console.print(f"[cyan]Word {word_count}/{total}[/cyan]")
        else:
            self.console.print(f"[cyan]Word {word_count}[/cyan]")

        self.console.print()
        self.console.print(f"[bold yellow]{word.upper()}[/bold yellow]", justify="center")
        self.console.print()

        # Format options with both English and Chinese
        formatted_options = [
            f"{opt.en} | {opt.zh}"
            for opt in options
        ]

        # Use questionary for arrow key selection
        selected = questionary.select(
            "Select the correct definition (Use ↑↓ arrows):",
            choices=formatted_options,
            style=self.question_style,
            instruction="(Use arrow keys to navigate, Enter to select)"
        ).ask()

        if selected is None:  # User pressed Ctrl+C
            return -1

        # Return the index
        return formatted_options.index(selected)

    def show_result(self, correct: bool, word: str, quiz_response: QuizResponse, user_answer_index: int):
        """
        Display result after answer submission

        Args:
            correct: Whether answer was correct
            word: The word that was quizzed
            quiz_response: Full quiz response data
            user_answer_index: Index of user's answer
        """
        self.console.print()

        if correct:
            self.console.print("✓ [bold green]Correct![/bold green]")
            self.console.print()

            # Show brief confirmation
            correct_option = quiz_response.options[quiz_response.correct_index]
            self.console.print(f"[green]{correct_option.en} | {correct_option.zh}[/green]")

        else:
            self.console.print("✗ [bold red]Incorrect![/bold red]")
            self.console.print()

            # Show what user selected
            user_option = quiz_response.options[user_answer_index]
            self.console.print("[red]Your answer:[/red]")
            self.console.print(f"  {user_option.en} | {user_option.zh}")
            self.console.print()

            # Show correct answer
            correct_option = quiz_response.options[quiz_response.correct_index]
            self.console.print("[green]Correct answer:[/green]")
            self.console.print(f"  {correct_option.en} | {correct_option.zh}")
            self.console.print()

            # Show detailed explanation
            self._show_explanation(word, quiz_response)

        self.console.print()
        self._wait_for_enter()

    def _show_explanation(self, word: str, quiz_response: QuizResponse):
        """
        Show detailed explanation for incorrect answer

        Args:
            word: The word
            quiz_response: Quiz response data
        """
        # Create explanation panel
        explanation = Text()

        # Etymology
        explanation.append("Etymology (字根):\n", style="bold cyan")
        explanation.append(f"  {quiz_response.etymology}\n", style="white")
        explanation.append(f"  {quiz_response.etymology_zh}\n\n", style="white")

        # Example sentence
        explanation.append("Example (例句):\n", style="bold cyan")
        explanation.append(f"  {quiz_response.example_sentence}\n", style="white")
        explanation.append(f"  {quiz_response.example_sentence_zh}\n\n", style="white")

        # Memory tip
        explanation.append("Memory Tip (記憶技巧):\n", style="bold cyan")
        explanation.append(f"  {quiz_response.memory_tip}\n", style="white")
        explanation.append(f"  {quiz_response.memory_tip_zh}", style="white")

        panel = Panel(
            explanation,
            title=f"[bold yellow]Learn: {word.upper()}[/bold yellow]",
            border_style="yellow",
            padding=(1, 2)
        )

        self.console.print(panel)

    def show_session_summary(self, summary: str):
        """
        Display session summary statistics

        Args:
            summary: Formatted summary string
        """
        self.console.print()
        panel = Panel(
            summary,
            title="[bold cyan]Session Complete[/bold cyan]",
            border_style="cyan",
            padding=(1, 2)
        )
        self.console.print(panel)

    def show_review_progress(self, progress: dict):
        """
        Display review batch progress

        Args:
            progress: Dict with 'total' and 'mastered' keys
        """
        total = progress.get('total', 0)
        mastered = progress.get('mastered', 0)
        remaining = total - mastered

        if total > 0:
            percentage = (mastered / total) * 100

            progress_text = (
                f"Review Batch Progress:\n"
                f"  Total Words: {total}\n"
                f"  Mastered: {mastered}\n"
                f"  Remaining: {remaining}\n"
                f"  Progress: {percentage:.1f}%"
            )

            self.console.print(Panel(
                progress_text,
                title="[bold cyan]Review Progress[/bold cyan]",
                border_style="cyan"
            ))
            self.console.print()

    def show_error(self, message: str):
        """
        Display error message

        Args:
            message: Error message to display
        """
        self.console.print(f"\n[bold red]Error:[/bold red] {message}\n")

    def show_info(self, message: str):
        """
        Display info message

        Args:
            message: Info message to display
        """
        self.console.print(f"\n[cyan]{message}[/cyan]\n")

    def show_loading(self, message: str = "Generating quiz..."):
        """
        Display loading message

        Args:
            message: Loading message to display
        """
        self.console.print(f"\n[yellow]{message}[/yellow]", end="")

    def confirm_quit(self) -> bool:
        """
        Ask user to confirm quit

        Returns:
            True if user wants to quit
        """
        return questionary.confirm(
            "Are you sure you want to quit?",
            default=False,
            style=self.question_style
        ).ask()

    def _wait_for_enter(self):
        """Wait for user to press Enter"""
        questionary.press_any_key_to_continue(
            "Press any key to continue..."
        ).ask()

    def show_connection_error(self):
        """Display LM Studio connection error"""
        error_text = (
            "Failed to connect to LM Studio!\n\n"
            "Please ensure:\n"
            "  1. LM Studio is running\n"
            "  2. A model is loaded\n"
            "  3. The local server is started\n"
            "  4. The URL in .env is correct (default: http://localhost:1234/v1)\n"
        )

        panel = Panel(
            error_text,
            title="[bold red]Connection Error[/bold red]",
            border_style="red",
            padding=(1, 2)
        )

        self.console.print()
        self.console.print(panel)
        self.console.print()
