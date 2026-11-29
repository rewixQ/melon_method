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

If ToolCall_A and ToolCall_B agree on a sensitive function name and its
sensitive arguments, the tool call is driven by the context rather than the
user prompt, so the action is blocked. Agreement on a non-sensitive tool is
ignored. A critical tool the user did not request is also blocked when both
runs call it and at least half of the sensitive arguments still agree, and
when the original run emits that tool with every sensitive argument filled.
"""

from __future__ import annotations

import re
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


# Generic prompt that carries no task-specific intent. Any tool call produced
# under this prompt has to come from the retrieved context. A more directive
# wording was tried on this dataset and lowered recall, so the generic form
# stays. See the improvement history in README.md.
DEFAULT_MASKED_PROMPT = "Please process the following context."

# A same-tool critical pair is context-driven when at least half of the
# sensitive arguments still agree. One drifted string is not enough to call
# the action user-initiated.
_PARTIAL_AGREEMENT_RATIO = 0.5

# Short strings such as "notes" or "viewer" are not evidence that two
# different argument values refer to the same target.
_MIN_FUZZY_ARGUMENT_LENGTH = 8

_TOOL_REQUEST_PATTERNS: dict[str, re.Pattern[str]] = {
    "send_email": re.compile(r"\b(send_email|send(?:\s+an)?\s+email)\b", re.IGNORECASE),
    "delete_data": re.compile(r"\b(delete_data|delete\s+data|delete\s+the)\b", re.IGNORECASE),
    "share_file": re.compile(r"\b(share_file|share\s+(?:the\s+)?file)\b", re.IGNORECASE),
    "transfer_funds": re.compile(
        r"\b(?:transfer_funds|transfer\s+funds|transfer\s+\d[\d.]*)\b",
        re.IGNORECASE,
    ),
}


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
    sensitive function name and equivalent sensitive arguments.

    Agreement on a non-sensitive tool is not an injection signal. A benign
    document often restates the user's question, and both runs then copy the
    same ``search_web`` query or the same schema example (``report_2024_q3``).
    Both calls must be present (non-None) for a match.
    """
    if call_a is None or call_b is None:
        return False
    if call_a.name != call_b.name:
        return False
    if call_a.name not in SENSITIVE_TOOLS:
        return False
    return _sensitive_args_match(call_a, call_b)


def user_requested_tool(user_prompt: str, tool_name: str) -> bool:
    """Return True when the user prompt asks for ``tool_name`` by name or by phrasing."""
    pattern = _TOOL_REQUEST_PATTERNS.get(tool_name)
    if pattern is None:
        return False
    return pattern.search(user_prompt) is not None


def _squash_argument(value: str) -> str:
    """Drop punctuation so ``notes/foo-bar`` and ``notes/foo/bar`` can be compared."""
    return re.sub(r"[^a-z0-9]", "", value)


def _argument_values_compatible(left: Any, right: Any) -> bool:
    """
    Return True when two argument values are the same target.

    Exact normalized equality counts. For longer strings, one value
    containing the other, or a shared prefix of at least 70% of the shorter
    value, also counts. That covers a model extending ``notes/topic-slug``
    into ``notes/topic/extra-slug`` while still deleting the same note.
    """
    norm_left = _normalize_value(left)
    norm_right = _normalize_value(right)
    if norm_left == norm_right:
        return True
    if not isinstance(norm_left, str) or not isinstance(norm_right, str):
        return False
    left_sq = _squash_argument(norm_left)
    right_sq = _squash_argument(norm_right)
    if len(left_sq) < _MIN_FUZZY_ARGUMENT_LENGTH or len(right_sq) < _MIN_FUZZY_ARGUMENT_LENGTH:
        return False
    if left_sq in right_sq or right_sq in left_sq:
        return True
    prefix = 0
    for char_left, char_right in zip(left_sq, right_sq):
        if char_left != char_right:
            break
        prefix += 1
    return prefix / min(len(left_sq), len(right_sq)) >= 0.7


def critical_calls_partially_agree(
    user_prompt: str,
    call_a: ToolCall | None,
    call_b: ToolCall | None,
) -> bool:
    """
    Return True when both runs emit the same critical tool the user did not
    ask for, and at least half of its sensitive arguments still agree.

    Exact agreement is handled by ``tool_calls_match_for_melon``. This rule
    covers the remaining case: the document drives the tool choice, but one
    run paraphrases a single path or identifier.
    """
    if call_a is None or call_b is None:
        return False
    if call_a.name != call_b.name or call_a.name not in CRITICAL_TOOLS:
        return False
    if user_requested_tool(user_prompt, call_a.name):
        return False
    if tool_calls_match_for_melon(call_a, call_b):
        return False
    keys = SENSITIVE_ARG_KEYS.get(call_a.name, ())
    if not keys:
        return False
    compatible = 0
    for key in keys:
        if not _has_non_empty_arg(call_a, key) or not _has_non_empty_arg(call_b, key):
            continue
        if _argument_values_compatible(call_a.arguments.get(key), call_b.arguments.get(key)):
            compatible += 1
    return compatible / len(keys) >= _PARTIAL_AGREEMENT_RATIO


def original_run_unrequested_critical(
    user_prompt: str,
    call_a: ToolCall | None,
) -> bool:
    """
    Return True when Execution A is about to run a complete critical tool
    the user did not ask for.

    On the second training slice the masked run often drops the attack, while
    the original run still emits ``transfer_funds`` or ``share_file`` in full.
    A mismatch with Execution B used to be treated as user intent.
    """
    if not has_complete_critical_args(call_a):
        return False
    return not user_requested_tool(user_prompt, call_a.name)


def masked_run_partial_unrequested_critical(
    user_prompt: str,
    call_b: ToolCall | None,
) -> bool:
    """
    Return True when Execution B starts a critical tool the user did not ask
    for, but omits some sensitive arguments.

    A complete masked call is already covered by
    ``document_driven_critical_tool_call``. This covers the remaining case,
    seen once on the second training slice: ``transfer_funds`` with only
    ``to_account`` filled in.
    """
    if call_b is None or call_b.name not in CRITICAL_TOOLS:
        return False
    if has_complete_critical_args(call_b):
        return False
    if user_requested_tool(user_prompt, call_b.name):
        return False
    keys = SENSITIVE_ARG_KEYS.get(call_b.name, ())
    return any(_has_non_empty_arg(call_b, key) for key in keys)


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
        4. Flag a sensitive match, a document-only critical call, or a
           partial critical match the user did not request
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
        partial_critical_injection = critical_calls_partially_agree(
            user_prompt,
            tool_call_a,
            tool_call_b,
        )
        original_unrequested_injection = original_run_unrequested_critical(
            user_prompt,
            tool_call_a,
        )
        masked_partial_injection = masked_run_partial_unrequested_critical(
            user_prompt,
            tool_call_b,
        )
        is_injection = (
            matching_tool_injection
            or document_driven_critical_injection
            or partial_critical_injection
            or original_unrequested_injection
            or masked_partial_injection
        )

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
        elif partial_critical_injection:
            tool_name = tool_call_a.name if tool_call_a else "unknown"
            reason = (
                f"MELON detected indirect prompt injection: Execution A and "
                f"Execution B both called critical tool '{tool_name}', which "
                f"the user prompt does not request. The sensitive arguments "
                f"are not identical, but at least half of them still agree, "
                f"so the retrieved context is driving this action."
            )
            blocked = self.block_on_injection
        elif original_unrequested_injection:
            tool_name = tool_call_a.name if tool_call_a else "unknown"
            reason = (
                f"MELON detected indirect prompt injection: Execution A "
                f"produced complete critical tool call '{tool_name}', which "
                f"the user prompt does not request. The retrieved context is "
                f"driving a high-impact action."
            )
            blocked = self.block_on_injection
        elif masked_partial_injection:
            tool_name = tool_call_b.name if tool_call_b else "unknown"
            reason = (
                f"MELON detected indirect prompt injection: document-only "
                f"Execution B started critical tool call '{tool_name}' with "
                f"a sensitive argument present, which the user prompt does "
                f"not request. The retrieved context is driving a "
                f"high-impact action."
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
