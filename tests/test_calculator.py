"""Unit tests for the CalculatorTool's safe expression evaluation."""

from __future__ import annotations

import pytest

from research_agent.application.tools.calculator import CalculatorTool
from research_agent.domain.exceptions import ToolExecutionError


@pytest.mark.asyncio
async def test_calculator_basic_arithmetic():
    tool = CalculatorTool()
    result = await tool.execute(expression="2 + 3 * 4")
    assert "14" in result


@pytest.mark.asyncio
async def test_calculator_parentheses_and_division():
    tool = CalculatorTool()
    result = await tool.execute(expression="(10 + 2) / 4")
    assert "3.0" in result


@pytest.mark.asyncio
async def test_calculator_rejects_unsafe_expression():
    tool = CalculatorTool()
    with pytest.raises(ToolExecutionError):
        await tool.execute(expression="__import__('os').system('echo hi')")


@pytest.mark.asyncio
async def test_calculator_rejects_missing_expression():
    tool = CalculatorTool()
    with pytest.raises(ToolExecutionError):
        await tool.execute()


@pytest.mark.asyncio
async def test_calculator_handles_division_by_zero():
    tool = CalculatorTool()
    with pytest.raises(ToolExecutionError):
        await tool.execute(expression="1 / 0")
