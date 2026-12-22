import json
import os

from openai import OpenAI, OpenAIError

from src import config


class LLM:
    def __init__(self):
        self.client = OpenAI(base_url=config.LLM_BASE_URL,api_key=os.environ.get("LLM_API_KEY", "ollama"))

    def ask_json(self, system: str, user: str, schema: dict) -> dict:
        """Send one prompt and get back a dict in the shape of the schema."""
        try:
            reply = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                temperature=0,
                messages=[{"role": "system", "content": system},{"role": "user", "content": user}],
                response_format={"type": "json_schema", "json_schema": {
                    "name": "reply", "strict": True, "schema": schema}},
            )
        except OpenAIError as error:
            raise ValueError(f"the LLM call failed ({config.LLM_MODEL}): {error}") from error

        content = reply.choices[0].message.content or ""
        try:
            return json.loads(content)
        except json.JSONDecodeError as error:
            raise ValueError(f"the LLM did not return valid JSON: {content[:200]!r}") from error