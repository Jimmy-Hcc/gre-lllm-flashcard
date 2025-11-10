"""
Prompt templates for LLM interactions
"""


def get_quiz_prompt(word: str) -> str:
    """
    Generate the prompt for creating a quiz question

    Args:
        word: The GRE word to create a quiz for

    Returns:
        Formatted prompt string
    """
    return f"""Generate a multiple-choice quiz for the GRE word: "{word}"

            Provide definitions in BOTH Traditional Chinese (繁體中文) and English.

            Return ONLY valid JSON in this exact format (no additional text or markdown):
            {{
            "definition_en": "the correct English definition",
            "definition_zh": "正確的繁體中文定義",
            "options": [
                {{"en": "correct definition in English", "zh": "正確定義的繁體中文"}},
                {{"en": "wrong option 1 in English", "zh": "錯誤選項1的繁體中文"}},
                {{"en": "wrong option 2 in English", "zh": "錯誤選項2的繁體中文"}},
                {{"en": "wrong option 3 in English", "zh": "錯誤選項3的繁體中文"}},
                {{"en": "wrong option 4 in English", "zh": "錯誤選項4的繁體中文"}}
            ],
            "correct_index": 0,
            "etymology": "word roots and origins in English",
            "etymology_zh": "字根和起源（繁體中文）",
            "example_sentence": "example sentence using the word in English",
            "example_sentence_zh": "使用該單詞的例句（繁體中文）",
            "memory_tip": "mnemonic or memory aid in English",
            "memory_tip_zh": "記憶技巧（繁體中文）"
            }}

            IMPORTANT REQUIREMENTS:
            1. The first option (index 0) must be the CORRECT definition
            2. The other four options must be plausible but INCORRECT distractors
            3. All Chinese text MUST be in Traditional Chinese (繁體中文), NOT Simplified Chinese
            4. Make sure the distractors are believable and test real understanding
            5. The etymology should explain the word's origin and root meanings
            6. The memory tip should help with memorization using mnemonics or associations
            7. Return ONLY the JSON object, no markdown formatting or additional text
            """


def get_explanation_prompt(word: str, correct_definition: str, user_answer: str) -> str:
    """
    Generate prompt for explaining why an answer was wrong

    Args:
        word: The GRE word
        correct_definition: The correct definition
        user_answer: What the user selected

    Returns:
        Formatted prompt string
    """
    return f"""The user incorrectly answered a GRE vocabulary question.

            Word: {word}
            Correct Definition: {correct_definition}
            User's Answer: {user_answer}

            Please provide a brief explanation (2-3 sentences) in both English and Traditional Chinese explaining:
            1. Why the correct answer is correct
            2. Why the user's answer is incorrect or doesn't fit

            Keep the explanation concise and educational.
            """


def get_review_tip_prompt(word: str, definition: str) -> str:
    """
    Generate a memory tip for a word the user is struggling with

    Args:
        word: The GRE word
        definition: The correct definition

    Returns:
        Formatted prompt string
    """
    return f"""Generate a creative memory tip for this GRE word:

            Word: {word}
            Definition: {definition}

            Provide the memory tip in both English and Traditional Chinese. The tip should:
            1. Use mnemonics, sound associations, or visual imagery
            2. Be memorable and fun
            3. Help the user remember both the word and its meaning

            Format:
            Memory Tip (EN): [your tip in English]
            記憶技巧 (繁中): [your tip in Traditional Chinese]
            """
