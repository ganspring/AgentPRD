import os
import json
from typing import Any, Optional
from openai import OpenAI
from pydantic import BaseModel


class BaseAgent:
    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("MIMO_API_KEY", "demo-key"),
            base_url=os.getenv("MIMO_BASE_URL", "https://api.mimo.ai/v1"),
        )
        self.model = os.getenv("MIMO_MODEL", "mimo-7b")
        self.name = self.__class__.__name__

    def _call_llm(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=4096,
            )
            return response.choices[0].message.content
        except Exception as e:
            return self._fallback(system_prompt, user_prompt)

    def _fallback(self, system_prompt: str, user_prompt: str) -> str:
        raise RuntimeError(f"[{self.name}] LLM调用失败且无回退实现")

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1])
        return json.loads(text)

    def run(self, **kwargs) -> Any:
        raise NotImplementedError

    def log(self, message: str) -> str:
        return f"[{self.name}] {message}"
