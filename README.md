# GRE Flashcard - AI-Powered Vocabulary Learning

An interactive terminal-based GRE vocabulary flashcard application powered by local AI through LM Studio. Features bilingual support (English and Traditional Chinese) with arrow key navigation.

## Features

- **AI-Generated Quizzes**: Uses local LLM via LM Studio to generate multiple-choice questions
- **Bilingual Support**: All definitions, examples, and tips in both English and Traditional Chinese (繁體中文)
- **Arrow Key Navigation**: Easy answer selection using ↑↓ arrows
- **Smart Review System**: Automatically creates review batches every 30 words
- **Detailed Explanations**: Etymology, example sentences, and memory tips for incorrect answers
- **Progress Tracking**: Track your learning progress and accuracy
- **Two Study Modes**:
  - **Study Mode**: Learn new words from the main database
  - **Review Mode**: Practice words you've recently studied

## Prerequisites

- Python 3.10 or higher
- [LM Studio](https://lmstudio.ai/) installed and running
- A loaded model in LM Studio (recommended: Qwen2.5 or Yi models for good Chinese support)

## Installation

### 1. Clone or Navigate to Project Directory

```bash
cd /Users/jimmyho/Project/GRE_FlashCard
```

### 2. Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure LM Studio

1. Open LM Studio
2. Download and load a model (recommended: Qwen2.5-7B-Instruct or larger)
3. Start the local server:
   - Click "Local Server" tab
   - Click "Start Server"
   - Note the URL (usually `http://localhost:1234`)

### 5. Configure Environment Variables

The `.env` file is already created. Update it if needed:

```env
LM_STUDIO_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=local-model
LM_STUDIO_TEMPERATURE=0.7
LM_STUDIO_MAX_TOKENS=1500
WORDS_PER_REVIEW_BATCH=30
MASTERY_THRESHOLD=3
API_TIMEOUT=30
```

### 6. Seed the Database

Load the initial GRE words into the database:

```bash
python seed_database.py
```

This will populate the database with 100 common GRE words.

## Usage

### Start the Application

```bash
python main.py
```

### Study Flow

1. **Select Mode**:
   - Choose "Study Mode" to learn new words
   - Choose "Review Mode" to practice recent words (available after studying 30 words)

2. **Answer Questions**:
   - Use ↑↓ arrow keys to navigate options
   - Press Enter to submit your answer
   - Each option shows both English and Traditional Chinese

3. **Learn from Mistakes**:
   - Incorrect answers show detailed explanations
   - View etymology, example sentences, and memory tips
   - Information provided in both languages

4. **Track Progress**:
   - Review batch automatically created every 30 words
   - Words marked as "mastered" after 3 consecutive correct answers
   - View session summary at the end

### Example Interaction

```
┌────────────────────────────────────────────────────────┐
│  GRE Flashcard - Word 15/30                            │
├────────────────────────────────────────────────────────┤
│  Word: ABSTRUSE                                        │
│                                                        │
│  Select the correct definition (Use ↑↓ arrows):        │
│                                                        │
│  ❯ ○ Difficult to understand | 難以理解的                │
│    ○ Extremely simple | 極其簡單的                       │ 
│    ○ Very clear | 非常清楚的                             │
│    ○ Common knowledge | 常識                            │
│    ○ Easy to grasp | 容易掌握的                          │
│                                                        │
│  Press Enter to submit                                 │
└────────────────────────────────────────────────────────┘
```

## Project Structure

```
GRE_FlashCard/
├── config/              # Configuration management
│   ├── settings.py      # App settings
│   └── __init__.py
├── database/            # Database operations
│   ├── db_manager.py    # Database managers
│   ├── schema.sql       # Database schema
│   └── __init__.py
├── models/              # Data models
│   ├── word.py          # Pydantic models
│   └── __init__.py
├── services/            # Business logic
│   ├── llm_service.py   # LM Studio API integration
│   ├── word_service.py  # Word selection logic
│   ├── quiz_service.py  # Quiz orchestration
│   └── __init__.py
├── ui/                  # User interface
│   ├── terminal_ui.py   # Terminal UI with arrow keys
│   └── __init__.py
├── prompts/             # LLM prompt templates
│   ├── templates.py     # Prompt engineering
│   └── __init__.py
├── data/                # Data files (gitignored)
│   ├── gre_words.db     # Main word database
│   ├── review_words.db  # Review batch database
│   └── seed_words.json  # Initial word list
├── tests/               # Test files
├── .env                 # Environment variables
├── .gitignore
├── main.py             # Application entry point
├── seed_database.py    # Database seeding script
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## How It Works

### Study Mode

1. Random word selected from main database
2. LLM generates 5 multiple-choice options with bilingual definitions
3. User selects answer using arrow keys
4. If wrong, detailed explanation shown
5. Statistics updated in database
6. Every 30 words, a review batch is automatically created

### Review Mode

1. Words from the most recent review batch are quizzed
2. Same quiz flow as Study Mode
3. Words marked as "mastered" after 3 correct answers
4. Progress tracked separately for review batches

## Adding More Words

You can add more words to the database:

### Method 1: Edit seed_words.json

Add words to `data/seed_words.json` and run:

```bash
python seed_database.py
```

### Method 2: Programmatically

```python
from services.word_service import WordService

service = WordService()
service.add_words_to_database(['aberration', 'abridge', 'accolade'], difficulty='medium')
```

## Troubleshooting

### LM Studio Connection Failed

**Error**: "Failed to connect to LM Studio!"

**Solutions**:
- Ensure LM Studio is running
- Check that the local server is started in LM Studio
- Verify the URL in `.env` matches LM Studio's server URL
- Try loading a different model

### Poor Chinese Translation Quality

**Solutions**:
- Use a model with strong multilingual support (Qwen2.5, Yi)
- Increase `LM_STUDIO_MAX_TOKENS` in `.env`
- Lower `LM_STUDIO_TEMPERATURE` for more consistent responses

### Quiz Generation Fails

**Solutions**:
- Check LM Studio console for errors
- Increase timeout in `.env` (`API_TIMEOUT`)
- Try a smaller, faster model
- Ensure model has enough context length

### Database Issues

**Reset databases**:

```bash
rm data/gre_words.db data/review_words.db
python seed_database.py
```

## Customization

### Change Review Batch Size

Edit `.env`:

```env
WORDS_PER_REVIEW_BATCH=50  # Default: 30
```

### Change Mastery Threshold

Edit `.env`:

```env
MASTERY_THRESHOLD=5  # Default: 3 correct answers
```

### Adjust LLM Behavior

Edit `.env`:

```env
LM_STUDIO_TEMPERATURE=0.5  # Lower = more consistent, Higher = more creative
LM_STUDIO_MAX_TOKENS=2000  # Increase for longer responses
```

## Tech Stack

- **Python 3.10+**: Core language
- **SQLite**: Lightweight database
- **Pydantic**: Data validation
- **OpenAI SDK**: LM Studio API client
- **Questionary**: Arrow key navigation
- **Rich**: Terminal formatting
- **LM Studio**: Local LLM hosting

## License

This project is open source and available for educational purposes.

## Contributing

Contributions are welcome! Feel free to:
- Add more GRE words
- Improve prompt engineering
- Enhance UI/UX
- Add new features

## Future Enhancements

- [ ] Spaced repetition algorithm (SRS)
- [ ] Word difficulty adjustment based on performance
- [ ] Export/import word lists
- [ ] Statistics dashboard
- [ ] Audio pronunciation support
- [ ] Multiple review batches management
- [ ] Custom word lists

## Support

For issues or questions:
- Check the Troubleshooting section above
- Review LM Studio documentation
- Check that all dependencies are installed correctly

---

Happy studying! 加油！ 💪
