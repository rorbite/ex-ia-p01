from __future__ import annotations

import logging
import os

from openai import OpenAI

from app.services.summarizer.base import Summarizer

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "Você é um analista de notícias. Receba as manchetes/trechos abaixo e produza "
    "um resumo conciso em português, destacando os pontos principais e tendências. "
    "Seja objetivo e factual."
)


class OpenAISummarizer(Summarizer):
    """Summarizer backed by the OpenAI Chat Completions API."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ):
        self._api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self._model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self._client: OpenAI | None = None

    @property
    def client(self) -> OpenAI:
        if self._client is None:
            self._client = OpenAI(api_key=self._api_key)
        return self._client

    def summarize(self, theme_name: str, news_texts: list[str]) -> str:
        if not news_texts:
            return "Nenhuma notícia disponível para resumir."

        if not self._api_key:
            raise RuntimeError("OPENAI_API_KEY not configured")

        numbered = "\n".join(
            f"{i}. {text}" for i, text in enumerate(news_texts, 1)
        )
        user_prompt = (
            f"Tema: {theme_name}\n\n"
            f"Notícias coletadas:\n{numbered}\n\n"
            "Produza um resumo analítico."
        )

        response = self.client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=1024,
        )

        return response.choices[0].message.content or ""
