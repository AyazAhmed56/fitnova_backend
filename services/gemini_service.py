import logging
import os
import re

from dotenv import load_dotenv
from google import genai

load_dotenv()

logger = logging.getLogger(__name__)


def to_plain_text(text: str) -> str:
    """Remove Markdown symbols the model adds despite the instructions."""
    text = re.sub(r"^[ \t]*(#{1,6}|>)[ \t]*", "", text, flags=re.M)
    text = re.sub(r"^[ \t]*([-*_])(\1|[ \t]){2,}$", "", text, flags=re.M)
    text = re.sub(r"^([ \t]*)[*+-][ \t]+", "\\1• ", text, flags=re.M)
    text = re.sub(r"\*+|__|`", "", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


class GeminiService:

    def __init__(self):

        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        self.model = "gemini-2.5-flash"

    def generate_json(self, prompt: str) -> str:
        """Raw JSON text. Errors are raised so the caller can report them."""
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "http_options": {"timeout": 40_000},
            },
        )
        return response.text or ""

    def generate(self, prompt: str):

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            return to_plain_text(response.text)

        except Exception as e:

            # Details go to the server log, not to the app user.
            logger.exception("Gemini request failed: %s", e)
            return (
                "The AI Coach is busy right now. "
                "Please try again in a moment."
            )


if __name__ == "__main__":

    gemini = GeminiService()

    answer = gemini.generate(
        "Say hello in one sentence."
    )

    print(answer)