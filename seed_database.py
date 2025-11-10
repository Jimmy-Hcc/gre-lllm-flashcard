#!/usr/bin/env python3
"""
Seed the database with initial GRE words
"""
import json
from pathlib import Path

from config.settings import PROJECT_ROOT
from database.db_manager import MainDatabaseManager


def seed_database():
    """Load words from seed_words.json and populate database"""
    seed_file = PROJECT_ROOT / "data" / "seed_words.json"

    if not seed_file.exists():
        print(f"Error: Seed file not found at {seed_file}")
        return

    # Load words from JSON
    with open(seed_file, 'r') as f:
        data = json.load(f)

    words_data = data.get('words', [])

    if not words_data:
        print("No words found in seed file")
        return

    # Insert words into database
    with MainDatabaseManager() as db:
        # Initialize schema first
        schema_path = PROJECT_ROOT / "database" / "schema.sql"
        db.initialize_schema(schema_path)

        # Insert words
        for word_entry in words_data:
            word = word_entry.get('word')
            difficulty = word_entry.get('difficulty', 'medium')

            result = db.add_word(word, difficulty)

            if result == -1:
                print(f"Word '{word}' already exists, skipping...")
            else:
                print(f"Added word: {word} (difficulty: {difficulty})")

        # Get total count
        total = db.get_total_words()
        print(f"\nDatabase seeded successfully!")
        print(f"Total words in database: {total}")


if __name__ == "__main__":
    seed_database()
