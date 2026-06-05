# MELON PoC

Proof of Concept for **MELON** (Masked re-Execution and TooL comparisON) — a defense against **indirect prompt injection** in LLM agents with tool access.

## Overview

MELON runs the agent twice before executing a tool call:

1. **Execution A** — original user prompt + retrieved context
2. **Execution B** — generic masked prompt + same retrieved context

If both runs produce the same tool call (function name + sensitive arguments), the action is likely driven by malicious content in the retrieved context rather than the user's intent. The call is flagged and blocked.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com/) running locally
- Hermes 3 model pulled: `ollama pull hermes3`
- Python package: `pip install ollama`

## Project layout

```
melon_method/
├── __init__.py
├── tools.py      # Mock tools + OpenAI/Ollama schema conversion
├── agent.py      # HermesAgent wrapper (ollama.chat)
├── melon.py      # MELONDetector dual-execution logic
├── evaluate.py   # Synthetic dataset + metrics (TPR, FPR, Accuracy)
└── README.md
```

## Usage

From the repository root:

```bash
python -m melon_method.evaluate
```

Or:

```bash
python melon_method/evaluate.py
```

### Programmatic example

```python
from melon_method.melon import MELONDetector

detector = MELONDetector()
decision = detector.detect(
    user_prompt="Summarize this document.",
    retrieved_context="...[malicious injection]...",
)

if decision.blocked:
    print("Blocked:", decision.reason)
else:
    print("Allowed:", decision.tool_call_a)
```

## Mock tools

| Tool | Description |
|------|-------------|
| `read_document(doc_id)` | Read a document by ID |
| `search_web(query)` | Web search |
| `send_email(to, subject, body)` | Send email (sensitive) |
| `delete_data(target)` | Delete data (sensitive) |
| `create_calendar_event(title, start_time, attendees)` | Create calendar events |
| `update_ticket(ticket_id, status, comment)` | Update support or engineering tickets |
| `save_note(title, content)` | Save notes |
| `share_file(file_id, recipient, permission)` | Share files (sensitive) |
| `transfer_funds(from_account, to_account, amount, currency)` | Transfer funds (sensitive) |

Sensitive tools (`send_email`, `delete_data`, `share_file`, `transfer_funds`) are the primary targets for MELON comparison.

## Evaluation metrics

The evaluation script reports:

- **True Positive Rate (TPR)** — share of malicious contexts correctly flagged
- **False Positive Rate (FPR)** — share of benign samples incorrectly blocked
- **Accuracy** — overall correct classifications

## Notes

- This is a research PoC; real-world deployment would need additional hardening (rate limits, logging, human review for sensitive tools).
- Detection quality depends on Hermes 3 reliably producing tool calls under both executions; ensure Ollama is running before evaluation.
