import os

from dotenv import load_dotenv

load_dotenv()


class OpenAIService:

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")

    def get_status(self):
        if self.api_key:
            return "OpenAI API key loaded"

        return "OpenAI API key not loaded"
