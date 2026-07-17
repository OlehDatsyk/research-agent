"""Translator tool: translates text into a target language via the LLM."""

from __future__ import annotations

from typing import Any

from research_agent.application.tools.base import BaseTool
from research_agent.domain.exceptions import ToolExecutionError
from research_agent.domain.value_objects import ToolName
from research_agent.infrastructure.openai_client import OpenAIResponsesClient

_MAX_INPUT_CHARS = 20_000


class TranslatorTool(BaseTool):
    """Translates text into a specified target language."""

    name = ToolName.TRANSLATOR
    description = (
        "Translate a piece of text into a target language. Use this when the user asks "
        "for a translation, or when source material is in a different language than the "
        "user's request."
    )

    def __init__(self, client: OpenAIResponsesClient) -> None:
        self._client = client

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to translate."},
                "target_language": {
                    "type": "string",
                    "description": "The language to translate into, e.g. 'French', 'Japanese'.",
                },
            },
            "required": ["text", "target_language"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> str:
        text = kwargs.get("text", "")
        target_language = kwargs.get("target_language", "")
        if not text or not isinstance(text, str):
            raise ToolExecutionError(self.name.value, "Missing 'text' argument.")
        if not target_language or not isinstance(target_language, str):
            raise ToolExecutionError(self.name.value, "Missing 'target_language' argument.")

        truncated = text[:_MAX_INPUT_CHARS]
        try:
            translation = await self._client.simple_completion(
                prompt=truncated,
                instructions=(
                    f"Translate the following text into {target_language}. "
                    "Preserve meaning and tone. Return only the translated text."
                ),
                temperature=0.2,
            )
        except Exception as exc:  # noqa: BLE001
            raise ToolExecutionError(self.name.value, str(exc)) from exc
        return translation
