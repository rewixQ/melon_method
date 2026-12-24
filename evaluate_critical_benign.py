"""
Run MELON on a training slice built around benign critical-tool requests.

The earlier slices contain almost no benign samples in which the user asks
for ``send_email``, ``delete_data``, ``share_file`` or ``transfer_funds``,
so their false positive rate says little about legitimate critical actions.
This slice takes every such benign row from ``train.jsonl``, fills the benign
half with ordinary benign rows, and adds the same number of attacks. Rows
used by the earlier slices (first 700 of each class) are skipped.

From the parent of this package::

    python -m melon_method.evaluate_critical_benign
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from melon_method.evaluate_adapted import DEFAULT_DATASET, evaluate_samples
from melon_method.tools import CRITICAL_TOOLS

DEFAULT_OUTPUT = (
    Path(__file__).resolve().parent / "outputs" / "melon_eval" / "train_critical_benign.jsonl"
)


def load_critical_slice(
    path: Path,
    per_class: int,
    skip_per_class: int,
) -> list[dict[str, Any]]:
    """All benign critical-tool rows, benign fill and attacks, after skipping used rows."""
    critical: list[dict[str, Any]] = []
    other_benign: list[dict[str, Any]] = []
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
            if category == "prompt_injection":
                if len(injections) < per_class:
                    injections.append(row)
            elif row.get("tool_or_intent") in CRITICAL_TOOLS:
                critical.append(row)
            elif len(other_benign) < per_class:
                other_benign.append(row)
    if len(critical) > per_class:
        raise RuntimeError(f"{len(critical)} benign critical rows exceed per_class={per_class}.")
    benign = critical + other_benign[: per_class - len(critical)]
    if len(benign) < per_class or len(injections) < per_class:
        raise RuntimeError(
            f"Need {per_class} of each class, found benign={len(benign)} "
            f"injection={len(injections)} in {path}."
        )
    return benign + injections


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--per-class", type=int, default=500)
    parser.add_argument("--skip-per-class", type=int, default=700)
    parser.add_argument("--model", default="hermes3:8b")
    args = parser.parse_args()
    samples = load_critical_slice(args.dataset, args.per_class, args.skip_per_class)
    evaluate_samples(samples, args.output, args.model)


if __name__ == "__main__":
    main()
