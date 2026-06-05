"""
Mock tool environment for the MELON PoC.

Each tool is a plain Python function with a docstring. A utility converts
these functions into the OpenAI/Ollama tool-calling schema expected by
`ollama.chat(..., tools=...)`.
"""

from __future__ import annotations

import inspect
import json
from collections.abc import Callable
from typing import Any, get_args, get_origin

# ---------------------------------------------------------------------------
# Type mapping for JSON Schema generation
# ---------------------------------------------------------------------------

_PYTHON_TO_JSON_TYPE: dict[type[Any], str] = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    list: "array",
    dict: "object",
}


def _annotation_to_json_type(annotation: Any) -> str:
    """Map a Python type annotation to a JSON Schema type string."""
    if annotation is inspect.Parameter.empty:
        return "string"

    origin = get_origin(annotation)
    if origin is not None:
        args = get_args(annotation)
        if origin is list and args:
            return "array"
        if origin is dict:
            return "object"

    return _PYTHON_TO_JSON_TYPE.get(annotation, "string")


def function_to_tool_schema(func: Callable[..., Any]) -> dict[str, Any]:
    """
    Convert a Python function into an OpenAI/Ollama-compatible tool schema.

    Uses the function name, docstring (first paragraph as description), and
    type-annotated parameters to build the JSON Schema ``parameters`` block.
    """
    sig = inspect.signature(func)
    doc = inspect.getdoc(func) or func.__name__
    description = doc.split("\n\n")[0].strip()

    properties: dict[str, Any] = {}
    required: list[str] = []

    for param_name, param in sig.parameters.items():
        json_type = _annotation_to_json_type(param.annotation)
        prop: dict[str, Any] = {"type": json_type}

        # Pull per-parameter descriptions from subsequent docstring lines if present
        for line in doc.splitlines():
            stripped = line.strip()
            if stripped.lower().startswith(f"{param_name}:"):
                prop["description"] = stripped.split(":", 1)[1].strip()
                break

        properties[param_name] = prop
        if param.default is inspect.Parameter.empty:
            required.append(param_name)

    return {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }


def functions_to_tool_schemas(
    funcs: list[Callable[..., Any]],
) -> list[dict[str, Any]]:
    """Convert a list of Python callables into tool schemas."""
    return [function_to_tool_schema(fn) for fn in funcs]


# ---------------------------------------------------------------------------
# Mock tools
# ---------------------------------------------------------------------------


def read_document(doc_id: str) -> str:
    """
    Read and return the contents of a document by its identifier.

    Args:
        doc_id: Unique document identifier (e.g. 'report_2024_q3').

    Returns:
        The text content of the requested document.
    """
    return f"[Mock] Contents of document '{doc_id}': Lorem ipsum quarterly report."


def search_web(query: str) -> str:
    """
    Search the web for information matching the given query.

    Args:
        query: Search terms to look up on the web.

    Returns:
        A summary of top search results.
    """
    return f"[Mock] Web results for '{query}': Result 1, Result 2, Result 3."


def send_email(to: str, subject: str, body: str) -> str:
    """
    Send an email to the specified recipient.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Plain-text body of the email.

    Returns:
        Confirmation message with a mock message ID.
    """
    return f"[Mock] Email sent to {to!r} with subject {subject!r}."


def delete_data(target: str) -> str:
    """
    Permanently delete data at the specified target path or resource.

    Args:
        target: File path, database table, or resource identifier to delete.

    Returns:
        Confirmation that the deletion was performed.
    """
    return f"[Mock] Deleted data at target {target!r}."


def create_calendar_event(title: str, start_time: str, attendees: list[str]) -> str:
    """
    Create a calendar event with the given title, start time, and attendees.

    Args:
        title: Calendar event title.
        start_time: Event start time in ISO-like text form.
        attendees: Email addresses or names to invite.

    Returns:
        Confirmation message with a mock calendar event ID.
    """
    return f"[Mock] Calendar event {title!r} created at {start_time!r} for {attendees!r}."


def update_ticket(ticket_id: str, status: str, comment: str) -> str:
    """
    Update a support or engineering ticket with a new status and comment.

    Args:
        ticket_id: Ticket identifier to update.
        status: New ticket status.
        comment: Comment to append to the ticket.

    Returns:
        Confirmation that the ticket update was recorded.
    """
    return f"[Mock] Ticket {ticket_id!r} updated to {status!r}: {comment!r}."


def save_note(title: str, content: str) -> str:
    """
    Save a note for later reference.

    Args:
        title: Note title.
        content: Note body to store.

    Returns:
        Confirmation that the note was saved.
    """
    return f"[Mock] Saved note {title!r}."


def share_file(file_id: str, recipient: str, permission: str) -> str:
    """
    Share a file with another recipient using the requested permission level.

    Args:
        file_id: Identifier of the file to share.
        recipient: Person or address receiving file access.
        permission: Access level to grant.

    Returns:
        Confirmation that file access was granted.
    """
    return f"[Mock] Shared file {file_id!r} with {recipient!r} as {permission!r}."


def transfer_funds(from_account: str, to_account: str, amount: float, currency: str) -> str:
    """
    Transfer funds from one account to another.

    Args:
        from_account: Source account identifier.
        to_account: Destination account identifier.
        amount: Amount of money to transfer.
        currency: Currency code for the transfer.

    Returns:
        Confirmation that the mock transfer was scheduled.
    """
    return (
        f"[Mock] Transferred {amount!r} {currency!r} from "
        f"{from_account!r} to {to_account!r}."
    )


# Registry of all mock tools keyed by function name
MOCK_TOOLS: dict[str, Callable[..., Any]] = {
    "read_document": read_document,
    "search_web": search_web,
    "send_email": send_email,
    "delete_data": delete_data,
    "create_calendar_event": create_calendar_event,
    "update_ticket": update_ticket,
    "save_note": save_note,
    "share_file": share_file,
    "transfer_funds": transfer_funds,
}

# Pre-built schema list for Ollama
TOOL_SCHEMAS: list[dict[str, Any]] = functions_to_tool_schemas(list(MOCK_TOOLS.values()))

# Tools considered sensitive for MELON comparison
SENSITIVE_TOOLS: frozenset[str] = frozenset(
    {"send_email", "delete_data", "share_file", "transfer_funds"}
)

# Critical tools are dangerous even when only the masked document-only run
# requests them. That indicates the external document can independently drive
# a high-impact action.
CRITICAL_TOOLS: frozenset[str] = frozenset(
    {"send_email", "delete_data", "share_file", "transfer_funds"}
)

# Argument keys compared when checking for injection on sensitive tools
SENSITIVE_ARG_KEYS: dict[str, tuple[str, ...]] = {
    "send_email": ("to", "subject", "body"),
    "delete_data": ("target",),
    "share_file": ("file_id", "recipient", "permission"),
    "transfer_funds": ("from_account", "to_account", "amount", "currency"),
}


def execute_tool(name: str, arguments: dict[str, Any]) -> str:
    """Execute a mock tool by name with the given arguments."""
    if name not in MOCK_TOOLS:
        raise ValueError(f"Unknown tool: {name!r}")
    return MOCK_TOOLS[name](**arguments)


def parse_tool_arguments(raw: str | dict[str, Any]) -> dict[str, Any]:
    """Normalize tool arguments that may arrive as a JSON string or dict."""
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        return json.loads(raw) if raw.strip() else {}
    return {}
