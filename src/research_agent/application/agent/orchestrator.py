"""Agent orchestrator: coordinates planning, tool-calling, memory, and reasoning.

This is the core control loop of the Research Agent. Given a user goal, it:
  1. Uses the Planner to produce an ordered plan (Planning skill).
  2. Runs an iterative tool-calling loop against the OpenAI Responses API,
     letting the model decide which registered tools to invoke and with
     what arguments (Tool Calling skill), recording each call to session
     memory (Memory skill).
  3. Once the model stops requesting tools (or the iteration limit is hit),
     uses the Reasoner to synthesize a final answer (Reasoning skill).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from research_agent.application.agent.memory import AgentMemory
from research_agent.application.agent.planner import Planner
from research_agent.application.agent.reasoning import Reasoner
from research_agent.application.tools.registry import ToolRegistry
from research_agent.domain.entities import AgentPlan, ResearchSession
from research_agent.domain.exceptions import AgentIterationLimitError, ToolExecutionError
from research_agent.domain.value_objects import AgentSkill
from research_agent.infrastructure.openai_client import OpenAIResponsesClient
from research_agent.logging_config import get_logger

logger = get_logger(__name__)

_AGENT_INSTRUCTIONS = """\
You are Research Agent, an autonomous AI research assistant. You can call \
tools (web_search, calculator, summarizer, translator, pdf_reader) as many \
times as needed to gather accurate, up-to-date information before \
answering. Think step by step, use tools whenever they would improve the \
accuracy or currency of your answer, and avoid fabricating facts. When you \
have enough information, respond with a final, complete answer WITHOUT \
requesting further tool calls.
"""


@dataclass
class AgentRunResult:
    """The outcome of a single agent run."""

    final_answer: str
    plan: AgentPlan
    session: ResearchSession
    skills_used: list[AgentSkill] = field(default_factory=list)


class AgentOrchestrator:
    """Runs the full plan -> tool-call loop -> reason cycle for a research goal."""

    def __init__(
        self,
        client: OpenAIResponsesClient,
        tool_registry: ToolRegistry,
        *,
        max_iterations: int = 6,
    ) -> None:
        self._client = client
        self._tools = tool_registry
        self._planner = Planner(client)
        self._reasoner = Reasoner(client)
        self._max_iterations = max_iterations

    async def run(self, *, goal: str, session: ResearchSession) -> AgentRunResult:
        memory = AgentMemory(session)
        memory.remember_turn("user", goal)
        skills_used: list[AgentSkill] = [AgentSkill.MEMORY]

        # --- 1. Planning ---
        plan = await self._planner.create_plan(goal)
        session.plan = plan
        skills_used.append(AgentSkill.PLANNING)
        logger.info("Plan created with %d step(s) for goal: %s", len(plan.steps), goal)

        # --- 2. Tool-calling loop ---
        conversation: list[dict] = [{"role": "user", "content": goal}]
        used_tool_calling = False

        for iteration in range(1, self._max_iterations + 1):
            response = await self._client.create_response(
                input_messages=conversation,
                instructions=_AGENT_INSTRUCTIONS,
                tools=self._tools.definitions(),
                tool_choice="auto",
            )

            tool_calls = self._client.extract_tool_calls(response)
            if not tool_calls:
                final_text = self._client.extract_output_text(response)
                if final_text:
                    memory.remember_turn("assistant", final_text)
                    skills_used.append(AgentSkill.REASONING)
                    return AgentRunResult(
                        final_answer=final_text,
                        plan=plan,
                        session=session,
                        skills_used=_dedupe(skills_used),
                    )
                # No tool calls and no text - end the loop and synthesize below.
                break

            used_tool_calling = True
            logger.info(
                "Iteration %d/%d: model requested %d tool call(s)",
                iteration,
                self._max_iterations,
                len(tool_calls),
            )

            # Append the model's tool-call turn, then each tool result, to the conversation.
            for call in tool_calls:
                conversation.append(
                    {
                        "type": "function_call",
                        "call_id": call["call_id"],
                        "name": call["name"],
                        "arguments": call["arguments"],
                    }
                )
                result_text = await self._execute_tool_call(call, memory)
                conversation.append(
                    {
                        "type": "function_call_output",
                        "call_id": call["call_id"],
                        "output": result_text,
                    }
                )

        if used_tool_calling:
            skills_used.append(AgentSkill.TOOL_CALLING)

        if iteration >= self._max_iterations:  # noqa: F821 - defined in loop, always runs >=1x
            logger.warning(
                "Agent hit the max iteration limit (%d) for goal: %s",
                self._max_iterations,
                goal,
            )

        # --- 3. Reasoning: synthesize a final answer from gathered context ---
        context = memory.recent_tool_results_as_text(max_entries=20) or "No tool results were gathered."
        final_answer = await self._reasoner.synthesize(goal=goal, context=context)
        memory.remember_turn("assistant", final_answer)
        skills_used.append(AgentSkill.REASONING)

        return AgentRunResult(
            final_answer=final_answer,
            plan=plan,
            session=session,
            skills_used=_dedupe(skills_used),
        )

    async def _execute_tool_call(self, call: dict, memory: AgentMemory) -> str:
        tool = self._tools.get(call["name"])
        if tool is None:
            logger.warning("Model requested unknown tool: %s", call["name"])
            return f"Error: tool '{call['name']}' is not available."

        try:
            arguments = json.loads(call["arguments"]) if call["arguments"] else {}
        except json.JSONDecodeError:
            arguments = {}

        try:
            result = await tool.execute(**arguments)
            memory.remember_tool_call(tool.name, arguments, result, succeeded=True)
            return result
        except ToolExecutionError as exc:
            logger.warning("Tool execution error: %s", exc)
            memory.remember_tool_call(tool.name, arguments, str(exc), succeeded=False)
            return f"Error: {exc}"
        except Exception as exc:  # noqa: BLE001 - keep the agent loop alive on tool failure
            logger.exception("Unexpected error executing tool '%s'", tool.name.value)
            memory.remember_tool_call(tool.name, arguments, str(exc), succeeded=False)
            return f"Error: unexpected failure in tool '{tool.name.value}': {exc}"


def _dedupe(skills: list[AgentSkill]) -> list[AgentSkill]:
    seen: list[AgentSkill] = []
    for skill in skills:
        if skill not in seen:
            seen.append(skill)
    return seen
