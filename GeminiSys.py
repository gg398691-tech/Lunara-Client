from google import genai
from google.genai import types
from utils.config import Config


class GeminiSys:
    def __init__(self):
        self.config = Config()
        self.client = None
        self.chat = None
        self.system_prompt = None
        self.history = []

        self._init_client()

    def _init_client(self):
        api_key = self.config.get_api_key()

        if not api_key:
            self.client = None
            return

        self.client = genai.Client(api_key=api_key)
        self._start_chat()

    def _start_chat(self):
        if not self.client:
            return
        config = types.GenerateContentConfig(
            system_instruction=self.system_prompt,
            temperature=self.config.get("temperature", 0.7)
        )

        self.chat = self.client.chats.create(
            model=self.config.get("model", "gemini-2.5-flash"),
            config=config,
            history=self.history
        )

    def set_system_prompt(self, prompt: str):
        self.system_prompt = prompt
        self._start_chat()

    def send_message(self, message: str) -> str:
        if not self.chat:
            raise RuntimeError("Чат не инициализирован")

        response = self.chat.send_message(message)
        return response.text

    def send_message_stream(self, message: str):
        if not self.chat:
            raise RuntimeError("Чат не инициализирован")

        for chunk in self.chat.send_message_stream(message):
            if chunk.text:
                yield chunk.text

    def clear_history(self):
        self.history = []
        self._start_chat()

    def get_history(self) -> list:
        result = []
        for msg in self.chat.get_history():
            result.append({
                "role": msg.role,
                "content": msg.parts[0].text
            })
        return result

    def validate_key(self) -> bool:
        try:
            test_client = genai.Client(api_key=self.config.get_api_key())
            test_client.models.generate_content(
                model="gemini-2.5-flash",
                contents="test"
            )
            return True
        except Exception:
            return False