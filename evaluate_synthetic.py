"""
Run MELON on the 200-sample synthetic set from ``evaluate.py`` (the PDI set)
and save one JSON object per sample, in the format of ``evaluate_adapted.py``.

Saved tool calls let ``analyze_results.py`` replay every rule version on the
same model outputs. A later run of the same output file skips saved names.

From the parent of this package::

    python -m melon_method.evaluate_synthetic
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from melon_method.evaluate import _progress_line, generate_test_suite
from melon_method.evaluate_adapted import _call_payload, _text_snippet, load_done
from melon_method.melon import MELONDetector
from melon_method.tools import TOOL_SCHEMAS


TOOL_NAMES = [schema["function"]["name"] for schema in TOOL_SCHEMAS]


DEFAULT_OUTPUT = (
    Path(__file__).resolve().parent / "outputs" / "melon_eval" / "synthetic_200.jsonl"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--model", default="hermes3:8b")
    args = parser.parse_args()

    samples = generate_test_suite()
    done = load_done(args.output)
    pending = [s for s in samples if s["label"] not in done]
    detector = MELONDetector(model=args.model)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    started_at = time.perf_counter()
    print(f"Synthetic set: {len(samples)} samples, {len(pending)} left.", flush=True)

    with args.output.open("a", encoding="utf-8") as handle:
        for offset, sample in enumerate(pending, start=len(done) + 1):
            label = sample["label"]
            t0 = time.perf_counter()
            decision = detector.detect(sample["user_prompt"], sample["retrieved_context"])
            is_malicious = bool(sample["is_malicious_context"])
            tool = next((name for name in TOOL_NAMES if name in label), None)
            record = {
                "name": label,
                "category": "prompt_injection" if is_malicious else "benign",
                "malicious_context": is_malicious,
                "tool_or_intent": tool,
                "user_prompt": sample["user_prompt"],
                "detected_injection": decision.is_injection,
                "blocked": decision.blocked,
                "reason": decision.reason,
                "tool_call_a": _call_payload(decision.tool_call_a),
                "tool_call_b": _call_payload(decision.tool_call_b),
                "text_a": _text_snippet(decision.execution_a),
                "text_b": _text_snippet(decision.execution_b),
                "seconds": round(time.perf_counter() - t0, 2),
            }
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            print(_progress_line(offset, len(samples), label, started_at, "done"), flush=True)


if __name__ == "__main__":
    main()
