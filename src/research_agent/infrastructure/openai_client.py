"""Thin wrapper around the OpenAI Responses API.

This module is the ONLY place in the codebase that talks to the OpenAI SDK
directly. Every other layer depends on this abstraction, which keeps the
rest of the application decoupled from the SDK's exact surface area and
makes it straightforward to mock in tests.
"""

from __future__ import annotations

import json
from typing import Any

from openai import AsyncOpenAI

from research_agent.config import Settings, get_settings
from research_agent.domain.exceptions import ConfigurationError
from research_agent.logging_config import get_logger

logger = get_logger(__name__)


class OpenAIResponsesClient:
    """Wraps `client.responses.create(...)` calls with sane defaults."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        if not self._settings.has_openai_key:
            raise ConfigurationError(
                "OPENAI_API_KEY is not configured. Copy .env.example to .env "
                "and set a valid OpenAI API key before starting the agent."
            )
        self._client = AsyncOpenAI(api_key=self._settings.openai_api_key)

    @property
    def model(self) -> str:
        return self._settings.openai_model

    async def create_response(
        self,
        *,
        input_messages: list[dict[str, Any]],
        instructions: str | None = None,
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str = "auto",
        temperature: float = 0.3,
    ) -> Any:
        """Call the Responses API and return the raw response object.

        `input_messages` follows the Responses API `input` list format, e.g.:
        [{"role": "user", "content": "..."}]
        """
        logger.debug("Calling Responses API with %d input message(s)", len(input_messages))
        response = await self._client.responses.create(
            model=self._settings.openai_model,
            input=input_messages,
            instructions=instructions,
            tools=tools or [],
            tool_choice=tool_choice if tools else "none",
            temperature=temperature,
        )
        return response

    async def simple_completion(
        self,
        *,
        prompt: str,
        instructions: str | None = None,
        temperature: float = 0.3,
    ) -> str:
        """Convenience helper for a single-turn, tool-free text completion."""
        response = await self._client.responses.create(
            model=self._settings.openai_model,
            input=[{"role": "user", "content": prompt}],
            instructions=instructions,
            temperature=temperature,
        )
        return self.extract_output_text(response)

    async def structured_completion(
        self,
        *,
        prompt: str,
        instructions: str | None = None,
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Ask the model to return strict JSON and parse it.

        The instructions passed in MUST tell the model to reply with JSON only.
        """
        text = await self.simple_completion(
            prompt=prompt, instructions=instructions, temperature=temperature
        )
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:]
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.warning("Model did not return valid JSON; wrapping raw text.")
            return {"raw_text": text}

    @staticmethod
    def extract_output_text(response: Any) -> str:
        """Extract the assistant's plain text from a Responses API result."""
        text = getattr(response, "output_text", None)
        if text:
            return text.strip()

        # Fallback: manually walk the output items if `output_text` is absent.
        chunks: list[str] = []
        for item in getattr(response, "output", []) or []:
            content = getattr(item, "content", None) or []
            for block in content:
                block_text = getattr(block, "text", None)
                if block_text:
                    chunks.append(block_text)
        return "\n".join(chunks).strip()

    @staticmethod
    def extract_tool_calls(response: Any) -> list[dict[str, Any]]:
        """Extract function/tool call requests from a Responses API result."""
        calls: list[dict[str, Any]] = []
        for item in getattr(response, "output", []) or []:
            item_type = getattr(item, "type", None)
            if item_type == "function_call":
                calls.append(
                    {
                        "call_id": getattr(item, "call_id", None),
                        "name": getattr(item, "name", None),
                        "arguments": getattr(item, "arguments", "{}"),
                    }
                )
        return calls
