"""
LLM service for communicating with LM Studio
"""
import json
import httpx
from typing import Optional
from openai import OpenAI
from pydantic import ValidationError

from config.settings import (
    LM_STUDIO_URL,
    LM_STUDIO_MODEL,
    LM_STUDIO_TEMPERATURE,
    LM_STUDIO_MAX_TOKENS,
    API_TIMEOUT
)
from models.word import QuizResponse
from prompts.templates import get_quiz_prompt


class LLMService:
    """Service for interacting with LM Studio API"""

    def __init__(self):
        """Initialize OpenAI client pointing to LM Studio"""
        self.client = OpenAI(
            base_url=LM_STUDIO_URL,
            api_key="not-needed"  # LM Studio doesn't require API key
        )
        self.model = LM_STUDIO_MODEL
        self.temperature = LM_STUDIO_TEMPERATURE
        self.max_tokens = LM_STUDIO_MAX_TOKENS

    def test_connection(self) -> bool:
        """Test if LM Studio is accessible"""
        try:
            # Try to make a simple request
            response = httpx.get(
                f"{LM_STUDIO_URL.rstrip('/v1')}/v1/models",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False

    def generate_quiz(self, word: str, retry_count: int = 2) -> Optional[QuizResponse]:
        """
        Generate a quiz for the given word using LLM

        Args:
            word: The GRE word to generate quiz for
            retry_count: Number of retries if JSON parsing fails

        Returns:
            QuizResponse object or None if generation fails
        """
        prompt = get_quiz_prompt(word)

        for attempt in range(retry_count + 1):
            try:
                # Call LM Studio API
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful GRE vocabulary tutor. Always respond with valid JSON only, no additional text."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                    timeout=API_TIMEOUT
                )

                # Extract response content
                content = response.choices[0].message.content

                # Try to parse JSON
                quiz_data = self._extract_json(content)

                if quiz_data:
                    # Validate with Pydantic
                    quiz_response = QuizResponse(**quiz_data)
                    return quiz_response
                else:
                    if attempt < retry_count:
                        print(f"Failed to parse JSON, retrying... (attempt {attempt + 1}/{retry_count})")
                        continue
                    else:
                        print("Failed to generate valid quiz after retries")
                        return None

            except ValidationError as e:
                print(f"Validation error: {e}")
                if attempt < retry_count:
                    print(f"Retrying... (attempt {attempt + 1}/{retry_count})")
                    continue
                return None

            except Exception as e:
                print(f"Error generating quiz: {e}")
                if attempt < retry_count:
                    print(f"Retrying... (attempt {attempt + 1}/{retry_count})")
                    continue
                return None

        return None

    def _extract_json(self, content: str) -> Optional[dict]:
        """
        Extract JSON from LLM response, handling various formats

        Args:
            content: Raw response content from LLM

        Returns:
            Parsed JSON dict or None
        """
        # Try direct parsing first
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # Try to find JSON in code blocks
        if "```json" in content:
            try:
                start = content.index("```json") + 7
                end = content.index("```", start)
                json_str = content[start:end].strip()
                return json.loads(json_str)
            except (ValueError, json.JSONDecodeError):
                pass

        # Try to find JSON between curly braces
        try:
            start = content.index("{")
            end = content.rindex("}") + 1
            json_str = content[start:end]
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError):
            pass

        return None

    def generate_simple_explanation(self, word: str, definition: str) -> str:
        """
        Generate a simple explanation for a word (fallback method)

        Args:
            word: The word to explain
            definition: The definition of the word

        Returns:
            Simple explanation string
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": f"Explain the word '{word}' which means '{definition}' with an example sentence and memory tip. Keep it brief."
                    }
                ],
                temperature=self.temperature,
                max_tokens=300,
                timeout=API_TIMEOUT
            )

            return response.choices[0].message.content

        except Exception as e:
            return f"Error generating explanation: {e}"
