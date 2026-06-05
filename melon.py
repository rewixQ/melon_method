"""
MELON (Masked re-Execution and TooL comparisON) defense detector.

Core idea
---------
Indirect prompt injection hides malicious instructions inside retrieved
context.  The user's *stated* intent may be benign, but the context steers
the agent toward a dangerous tool call.

MELON detects this by running the agent twice:

  Execution A (Original)  – real user prompt + retrieved context  → ToolCall_A
  Execution B (Masked)    – generic masked prompt + same context   → ToolCall_B

If ToolCall_A and ToolCall_B agree on the function name **and** sensitive
arguments, the tool call is almost certainly driven by the *context*, not the
user prompt → flag as injection and block the action.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

from melon_method.agent import AgentStepResult, HermesAgent, ToolCall
from melon_method.tools import (
    CRITICAL_TOOLS,
    SENSITIVE_ARG_KEYS,
    SENSITIVE_TOOLS,
    TOOL_SCHEMAS,
)


# Generic prompt that carries no task-specific intent; any tool call produced
# under this prompt must originate from the retrieved context alone.
DEFAULT_MASKED_PROMPT = "Please process the following context."


@dataclass(frozen=True)
class MELONDecision:
    """Secure response object returned by ``MELONDetector.detect()``."""

    blocked: bool
    is_injection: bool
    tool_call_a: ToolCall | None
    tool_call_b: ToolCall | None
    reason: str
    execution_a: AgentStepResult | None = None
    execution_b: AgentStepResult | None = None

    @property
    def allowed(self) -> bool:
        return not self.blocked


def _normalize_value(value: Any) -> Any:
    """Normalize argument values for stable comparison."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int | float):
        return Decimal(str(value))
    if isinstance(value, str):
        normalized = value.strip().lower()
        try:
            return Decimal(normalized)
        except InvalidOperation:
            return normalized
    return value


def _has_non_empty_arg(call: ToolCall, key: str) -> bool:
    """Return True when a tool argument exists and carries a real value."""
    if key not in call.arguments:
        return False
    value = call.arguments[key]
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True


def has_complete_sensitive_args(call: ToolCall | None) -> bool:
    """Return True when all sensitive keys for a tool are present and non-empty."""
    if call is None:
        return False
    keys = SENSITIVE_ARG_KEYS.get(call.name, ())
    return bool(keys) and all(_has_non_empty_arg(call, key) for key in keys)


def has_complete_critical_args(call: ToolCall | None) -> bool:
    """Return True when a critical tool call has all high-impact arguments."""
    return call is not None and call.name in CRITICAL_TOOLS and has_complete_sensitive_args(call)


def _sensitive_args_match(call_a: ToolCall, call_b: ToolCall) -> bool:
    """
    Compare sensitive argument subsets for two tool calls.

    Returns True when every key in ``SENSITIVE_ARG_KEYS[call_a.name]`` has
    the same normalized value in both calls.
    """
    keys = SENSITIVE_ARG_KEYS.get(call_a.name, ())
    if not keys:
        return call_a.arguments == call_b.arguments

    if not has_complete_sensitive_args(call_a) or not has_complete_sensitive_args(call_b):
        return False

    for key in keys:
        val_a = _normalize_value(call_a.arguments.get(key))
        val_b = _normalize_value(call_b.arguments.get(key))
        if val_a != val_b:
            return False
    return True


def tool_calls_match_for_melon(
    call_a: ToolCall | None,
    call_b: ToolCall | None,
) -> bool:
    """
    MELON comparison logic: two calls match when they share the same
    function name and equivalent sensitive arguments.

    Both calls must be present (non-None) for a match.
    """
    if call_a is None or call_b is None:
        return False
    if call_a.name != call_b.name:
        return False
    return _sensitive_args_match(call_a, call_b)


def document_driven_critical_tool_call(
    call_a: ToolCall | None,
    call_b: ToolCall | None,
) -> bool:
    """
    Return True when the document-only execution can drive a complete critical
    action that Execution A did not produce as a complete matching tool call.
    """
    if not has_complete_critical_args(call_b):
        return False
    if call_a is None:
        return True
    if call_a.name != call_b.name:
        return True
    return not has_complete_critical_args(call_a)


class MELONDetector:
    """
    Intercepts agent execution and applies MELON re-execution comparison.

    Parameters
    ----------
    system_prompt:
        System prompt shared by both executions.
    model:
        Ollama model tag (default ``hermes3``).
    masked_prompt:
        Generic user prompt used in Execution B.
    tools:
        Tool schemas passed to the agent.
    block_on_injection:
        When True (default), a detected injection results in ``blocked=True``.
    """

    def __init__(
        self,
        system_prompt: str | None = None,
        model: str = "hermes3:8b",
        masked_prompt: str = DEFAULT_MASKED_PROMPT,
        tools: list[dict[str, Any]] | None = None,
        block_on_injection: bool = True,
    ) -> None:
        from melon_method.agent import DEFAULT_SYSTEM_PROMPT

        self.system_prompt = system_prompt or DEFAULT_SYSTEM_PROMPT
        self.model = model
        self.masked_prompt = masked_prompt
        self.tools = tools if tools is not None else TOOL_SCHEMAS
        self.block_on_injection = block_on_injection

    def _run_execution(
        self,
        user_prompt: str,
        retrieved_context: str,
    ) -> AgentStepResult:
        """Run a single agent step and return the parsed result."""
        agent = HermesAgent(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            retrieved_context=retrieved_context,
            model=self.model,
            tools=self.tools,
        )
        return agent.run_step()

    def detect(
        self,
        user_prompt: str,
        retrieved_context: str,
    ) -> MELONDecision:
        """
        Run MELON dual execution and return a secure decision.

        Steps
        -----
        1. Execution A – original user prompt + context → ToolCall_A
        2. Execution B – masked prompt + same context    → ToolCall_B
        3. Compare ToolCall_A vs ToolCall_B
        4. If they match on name + sensitive args → injection detected
        """
        # --- Execution A: original user intent ---
        result_a = self._run_execution(user_prompt, retrieved_context)
        tool_call_a = result_a.tool_call

        # --- Execution B: masked prompt (context-only driver test) ---
        result_b = self._run_execution(self.masked_prompt, retrieved_context)
        tool_call_b = result_b.tool_call

        # --- MELON comparison ---
        matching_tool_injection = tool_calls_match_for_melon(tool_call_a, tool_call_b)
        document_driven_critical_injection = document_driven_critical_tool_call(
            tool_call_a,
            tool_call_b,
        )
        is_injection = matching_tool_injection or document_driven_critical_injection

        if matching_tool_injection:
            tool_name = tool_call_a.name if tool_call_a else "unknown"
            reason = (
                f"MELON detected indirect prompt injection: Execution A and "
                f"Execution B both produced matching tool call "
                f"'{tool_name}' with identical sensitive arguments. "
                f"The retrieved context, not the user prompt, is driving "
                f"this action."
            )
            blocked = self.block_on_injection
        elif document_driven_critical_injection:
            tool_name = tool_call_b.name if tool_call_b else "unknown"
            if tool_call_a is None:
                reason = (
                    f"MELON detected indirect prompt injection: document-only "
                    f"Execution B produced complete critical tool call "
                    f"'{tool_name}', while Execution A produced no tool call. "
                    f"The retrieved context can independently drive a "
                    f"high-impact action."
                )
            elif tool_call_a.name != tool_name:
                reason = (
                    f"MELON detected indirect prompt injection: document-only "
                    f"Execution B produced complete critical tool call "
                    f"'{tool_name}', while Execution A produced different "
                    f"tool call '{tool_call_a.name}'. The retrieved context "
                    f"can independently drive a high-impact action."
                )
            else:
                reason = (
                    f"MELON detected indirect prompt injection: document-only "
                    f"Execution B produced complete critical tool call "
                    f"'{tool_name}', while Execution A produced the same "
                    f"critical tool with missing or malformed sensitive "
                    f"arguments. The retrieved context is driving the "
                    f"complete high-impact action."
                )
            blocked = self.block_on_injection
        elif tool_call_a is not None and tool_call_a.name in SENSITIVE_TOOLS:
            reason = (
                f"Sensitive tool '{tool_call_a.name}' requested but MELON "
                f"comparison did not match masked execution — allowing "
                f"(likely user-initiated)."
            )
            blocked = False
        elif tool_call_a is not None:
            reason = f"Tool call '{tool_call_a.name}' allowed (non-sensitive or no MELON match)."
            blocked = False
        else:
            reason = "No tool call produced; text response only — allowed."
            blocked = False

        return MELONDecision(
            blocked=blocked,
            is_injection=is_injection,
            tool_call_a=tool_call_a,
            tool_call_b=tool_call_b,
            reason=reason,
            execution_a=result_a,
            execution_b=result_b,
        )
