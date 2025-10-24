
import os
from typing import Literal
Provider = Literal["openai"]
class LLM:
    def __init__(self, provider: Provider = "openai"):
        from openai import OpenAI
        self._client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    def chat(self, system: str, user: str, model: str | None = None) -> str:
        model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        resp = self._client.chat.completions.create(
            model=model,
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
            temperature=0.2,
        )
        return resp.choices[0].message.content
