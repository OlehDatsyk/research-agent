"""Reasoning skill: synthesizes gathered information into a final answer.

This module is deliberately thin - reasoning in this architecture happens
primarily inside the tool-calling loop of `AgentOrchestrator`, where the
model iteratively decides what to do next. This module provides the final
synthesis step once enough information has been gathered.
"""

from __future__ import annotations

from research_agent.infrastructure.openai_client import OpenAIResponsesClient

_SYNTHESIS_INSTRUCTIONS = """\
You are the reasoning module of a research agent. You are given the original \
goal, the agent's plan, and the results of any tools that were called. \
Synthesize all of this into a single clear, well-organized, factual answer \
for the user. Cite sources by name/URL where available. Do not fabricate \
information that isn't supported by the gathered context. If information is \
insufficient, say so explicitly rather than guessing.
"""


class Reasoner:
    """Synthesizes tool outputs and context into a coherent final answer."""

    def __init__(self, client: OpenAIResponsesClient) -> None:
        self._client = client

    async def synthesize(self, *, goal: str, context: str) -> str:
        prompt = f"Goal: {goal}\n\nGathered context:\n{context}\n\nProvide the final answer now."
        return await self._client.simple_completion(
            prompt=prompt,
            instructions=_SYNTHESIS_INSTRUCTIONS,
            temperature=0.3,
        )
