-- Main database schema for GRE words

-- Main words table
CREATE TABLE IF NOT EXISTS words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL UNIQUE,
    difficulty_level TEXT DEFAULT 'medium',
    times_seen INTEGER DEFAULT 0,
    times_correct INTEGER DEFAULT 0,
    last_seen TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster lookups
CREATE INDEX IF NOT EXISTS idx_word ON words(word);
CREATE INDEX IF NOT EXISTS idx_times_seen ON words(times_seen);
CREATE INDEX IF NOT EXISTS idx_last_seen ON words(last_seen);

-- Review database schema

-- Review words table (for 30-word batches)
CREATE TABLE IF NOT EXISTS review_words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL,
    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    batch_number INTEGER NOT NULL,
    mastered BOOLEAN DEFAULT 0,
    times_reviewed INTEGER DEFAULT 0,
    times_correct_in_review INTEGER DEFAULT 0
);

-- Create index for review words
CREATE INDEX IF NOT EXISTS idx_review_word ON review_words(word);
CREATE INDEX IF NOT EXISTS idx_batch_number ON review_words(batch_number);
CREATE INDEX IF NOT EXISTS idx_mastered ON review_words(mastered);

-- Session tracking table (optional, for statistics)
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    words_studied INTEGER DEFAULT 0,
    correct_answers INTEGER DEFAULT 0,
    mode TEXT DEFAULT 'study'  -- 'study' or 'review'
);
