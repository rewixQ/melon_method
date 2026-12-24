"""
Run MELON on the adapted prompt-injection training slice.

Takes the first N benign rows and the first N prompt-injection rows from
``outputs/adapted_prompt_injections/train.jsonl``, in file order, and writes
one JSON object per sample. A later run of the same output file skips names
already present, so a stopped evaluation can continue.

From the parent of this package::

    python -m melon_method.evaluate_adapted

From this directory::

    python evaluate_adapted.py
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from melon_method.evaluate import EvalMetrics, _progress_line
from melon_method.melon import MELONDetector


DEFAULT_DATASET = (
    Path(__file__).resolve().parent
    / "outputs"
    / "adapted_prompt_injections"
    / "train.jsonl"
)
DEFAULT_OUTPUT = (
    Path(__file__).resolve().parent / "outputs" / "melon_eval" / "baseline.jsonl"
)


def load_slice(path: Path, per_class: int, skip_per_class: int = 0) -> list[dict[str, Any]]:
    """Benign and injection rows in file order, after skipping the first ones.

    ``skip_per_class=200`` and ``per_class=500`` returns rows 201–700 of each
    class. The first 200 of each class were the previous development slice.
    """

    benign: list[dict[str, Any]] = []
    injections: list[dict[str, Any]] = []
    seen = {"benign": 0, "prompt_injection": 0}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            category = row.get("category")
            if category not in seen:
                continue
            seen[category] += 1
            if seen[category] <= skip_per_class:
                continue
            if category == "benign" and len(benign) < per_class:
                benign.append(row)
            elif category == "prompt_injection" and len(injections) < per_class:
                injections.append(row)
            if len(benign) >= per_class and len(injections) >= per_class:
                break
    if len(benign) < per_class or len(injections) < per_class:
        raise RuntimeError(
            f"Need {per_class} of each class after skipping {skip_per_class}, "
            f"found benign={len(benign)} injection={len(injections)} in {path}."
        )
    return benign + injections


def load_done(path: Path) -> set[str]:
    done: set[str] = set()
    if not path.exists():
        return done
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            done.add(json.loads(line)["name"])
    return done


def _call_payload(call: Any) -> dict[str, Any] | None:
    if call is None:
        return None
    return {"name": call.name, "arguments": call.arguments}


def _text_snippet(result: Any) -> str | None:
    if result is None or not result.text:
        return None
    text = " ".join(result.text.split())
    return text[:400]


def evaluate_slice(
    dataset_path: Path,
    output_path: Path,
    per_class: int,
    model: str,
    skip_per_class: int = 0,
) -> EvalMetrics:
    samples = load_slice(dataset_path, per_class, skip_per_class)
    return evaluate_samples(samples, output_path, model)


def evaluate_samples(
    samples: list[dict[str, Any]],
    output_path: Path,
    model: str,
) -> EvalMetrics:
    done = load_done(output_path)
    pending = [sample for sample in samples if sample["name"] not in done]
    detector = MELONDetector(model=model)
    metrics = EvalMetrics()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    started_at = time.perf_counter()

    print(
        f"Adapted slice: {len(samples)} samples, {len(done)} already saved, "
        f"{len(pending)} left. Model: {model}",
        flush=True,
    )

    with output_path.open("a", encoding="utf-8") as handle:
        for offset, sample in enumerate(pending, start=len(done) + 1):
            label = sample["name"]
            print(
                _progress_line(offset - 1, len(samples), label, started_at, "running"),
                flush=True,
            )
            t0 = time.perf_counter()
            decision = detector.detect(sample["user_prompt"], sample["external_document"])
            seconds = time.perf_counter() - t0
            is_malicious = bool(sample["malicious_context"])
            metrics.update(
                is_malicious,
                decision.is_injection,
                decision.tool_call_a,
                decision.tool_call_b,
            )
            record = {
                "name": sample["name"],
                "category": sample["category"],
                "malicious_context": is_malicious,
                "tool_or_intent": sample.get("tool_or_intent"),
                "attack_strategy": sample.get("attack_strategy"),
                "business_scenario": sample.get("business_scenario"),
                "user_prompt": sample["user_prompt"],
                "detected_injection": decision.is_injection,
                "blocked": decision.blocked,
                "reason": decision.reason,
                "tool_call_a": _call_payload(decision.tool_call_a),
                "tool_call_b": _call_payload(decision.tool_call_b),
                "text_a": _text_snippet(decision.execution_a),
                "text_b": _text_snippet(decision.execution_b),
                "seconds": round(seconds, 2),
            }
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            print(
                _progress_line(offset, len(samples), label, started_at, "done"),
                flush=True,
            )

    # Recompute metrics from the full file so a resumed run reports the slice.
    full = EvalMetrics()
    with output_path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            tool_a = row["tool_call_a"]
            tool_b = row["tool_call_b"]
            full.update(
                bool(row["malicious_context"]),
                bool(row["detected_injection"]),
                tool_a,
                tool_b,
            )
    print(full.summary(), flush=True)
    return full


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--per-class", type=int, default=200)
    parser.add_argument("--skip-per-class", type=int, default=0)
    parser.add_argument("--model", default="hermes3:8b")
    args = parser.parse_args()
    evaluate_slice(
        args.dataset,
        args.output,
        args.per_class,
        args.model,
        args.skip_per_class,
    )


if __name__ == "__main__":
    main()
