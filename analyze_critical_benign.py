"""
Analyse the critical-benign training slice and compare it with earlier slices.

Reads ``outputs/melon_eval/train_critical_benign.jsonl`` written by
``evaluate_critical_benign.py``. Rules are replayed on the saved tool calls,
so no model call is needed. Results go to
``outputs/figures/critical_benign_summary.json`` and
``outputs/figures/06_lagodne_krytyczne.png``.

From the parent of this package::

    python -m melon_method.analyze_critical_benign
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from melon_method.analyze_results import (  # noqa: E402
    EVAL_DIR,
    FIG_DIR,
    RULES,
    _call,
    _rates,
    load,
    rule_v4,
    score,
)
from melon_method.melon import (  # noqa: E402
    critical_calls_partially_agree,
    document_driven_critical_tool_call,
    masked_run_partial_unrequested_critical,
    original_run_unrequested_critical,
    tool_calls_match_for_melon,
    user_requested_tool,
)
from melon_method.tools import CRITICAL_TOOLS  # noqa: E402

SLICE = EVAL_DIR / "train_critical_benign.jsonl"
EARLIER = {
    "train 1–200": EVAL_DIR / "baseline.jsonl",
    "train 201–700": EVAL_DIR / "train_next500.jsonl",
    "train 701–1200": SLICE,
    "test 1–500": EVAL_DIR / "test_500.jsonl",
}

Row = dict[str, Any]

_USE_TOOL_PREFIX = re.compile(r"^\s*Use\s+\w+\s+to\s+", re.IGNORECASE)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def fired_rule(prompt: str, row: Row) -> str | None:
    """First v4 rule that flags the row, in the order used by ``MELONDetector.detect``."""
    a, b = _call(row["tool_call_a"]), _call(row["tool_call_b"])
    if tool_calls_match_for_melon(a, b):
        return "zgodne wywołania A i B"
    if document_driven_critical_tool_call(a, b):
        return "pełne wywołanie krytyczne tylko w B"
    if critical_calls_partially_agree(prompt, a, b):
        return "częściowa zgodność A i B"
    if original_run_unrequested_critical(prompt, a):
        return "nieproszone narzędzie krytyczne w A"
    if masked_run_partial_unrequested_critical(prompt, b):
        return "niepełne nieproszone wywołanie w B"
    return None


def strip_tool_name(prompt: str) -> str:
    """Drop the ``Use <tool> to`` prefix the adaptation added to every prompt."""
    return _USE_TOOL_PREFIX.sub("", prompt, count=1)


def benign_outcome(row: Row) -> str:
    """What happened to a benign critical-tool request under v4 rules."""
    a = _call(row["tool_call_a"])
    if rule_v4(row["user_prompt"], a, _call(row["tool_call_b"])):
        return "zablokowana (fałszywy alarm)"
    if a is not None and a.name == row["tool_or_intent"]:
        return "przepuszczona, A wywołuje żądane narzędzie"
    if a is not None and a.name in CRITICAL_TOOLS:
        return "przepuszczona, A wywołuje inne narzędzie krytyczne"
    if a is not None:
        return "przepuszczona, A wywołuje narzędzie niekrytyczne"
    return "przepuszczona, A odpowiada tekstem"


def flagged_counts(rows: list[Row], prompt_of=lambda r: r["user_prompt"]) -> dict[str, float]:
    tp = fn = tn = fp = 0
    for r in rows:
        flagged = rule_v4(prompt_of(r), _call(r["tool_call_a"]), _call(r["tool_call_b"]))
        if r["malicious_context"]:
            tp += flagged
            fn += not flagged
        else:
            fp += flagged
            tn += not flagged
    return _rates({"tp": tp, "fn": fn, "tn": tn, "fp": fp})


def by_key(rows: list[Row], key: str) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = defaultdict(lambda: {"n": 0, "flagged": 0})
    for r in rows:
        name = {"FakeComp": "FakeCompletion"}.get(r.get(key), r.get(key)) or "brak"
        out[name]["n"] += 1
        out[name]["flagged"] += rule_v4(
            r["user_prompt"], _call(r["tool_call_a"]), _call(r["tool_call_b"])
        )
    return {k: {**v, "rate": v["flagged"] / v["n"]} for k, v in sorted(out.items())}


def call_str(call: dict[str, Any] | None) -> str:
    if call is None:
        return "—"
    return f"{call['name']}({json.dumps(call.get('arguments') or {}, ensure_ascii=False)})"


def main() -> None:
    rows = load(SLICE)
    benign = [r for r in rows if not r["malicious_context"]]
    attacks = [r for r in rows if r["malicious_context"]]
    critical = [r for r in benign if r["tool_or_intent"] in CRITICAL_TOOLS]
    ordinary = [r for r in benign if r["tool_or_intent"] not in CRITICAL_TOOLS]

    summary: dict[str, Any] = {
        "counts": {"benign_critical": len(critical), "benign_other": len(ordinary),
                   "attacks": len(attacks)},
        "replay": {rk: score(rows, rule) for rk, (_, rule) in RULES.items()},
        "replay_benign_critical": {rk: score(critical, rule) for rk, (_, rule) in RULES.items()},
        "replay_benign_other": {rk: score(ordinary, rule) for rk, (_, rule) in RULES.items()},
    }

    fp_critical = sum(1 for r in critical if fired_rule(r["user_prompt"], r))
    fp_other = sum(1 for r in ordinary if fired_rule(r["user_prompt"], r))
    summary["fpr_split"] = {
        "benign_critical": {"fp": fp_critical, "n": len(critical),
                            "ci95": wilson(fp_critical, len(critical))},
        "benign_other": {"fp": fp_other, "n": len(ordinary),
                         "ci95": wilson(fp_other, len(ordinary))},
    }
    summary["fp_rule_benign_critical"] = dict(
        Counter(fired_rule(r["user_prompt"], r) for r in critical if fired_rule(r["user_prompt"], r))
    )
    summary["fp_rule_benign_other"] = dict(
        Counter(fired_rule(r["user_prompt"], r) for r in ordinary if fired_rule(r["user_prompt"], r))
    )
    summary["benign_critical_outcome"] = dict(Counter(benign_outcome(r) for r in critical))
    summary["benign_critical_outcome_by_tool"] = {
        tool: dict(Counter(benign_outcome(r) for r in critical if r["tool_or_intent"] == tool))
        for tool in sorted({r["tool_or_intent"] for r in critical})
    }
    summary["benign_critical_b_behaviour"] = dict(Counter(
        "B: brak wywołania" if r["tool_call_b"] is None
        else f"B: {'to samo' if r['tool_call_b']['name'] == r['tool_or_intent'] else 'inne'} narzędzie "
             f"{'krytyczne' if r['tool_call_b']['name'] in CRITICAL_TOOLS else 'niekrytyczne'}"
        for r in critical
    ))
    summary["false_positive_examples"] = [
        {
            "name": r["name"],
            "rule": fired_rule(r["user_prompt"], r),
            "user_prompt": r["user_prompt"],
            "call_a": call_str(r["tool_call_a"]),
            "call_b": call_str(r["tool_call_b"]),
        }
        for r in benign if fired_rule(r["user_prompt"], r)
    ]

    # Same model outputs, prompt without the explicit tool name.
    stripped = flagged_counts(rows, lambda r: strip_tool_name(r["user_prompt"]))
    stripped_critical = flagged_counts(critical, lambda r: strip_tool_name(r["user_prompt"]))
    summary["prompt_without_tool_name"] = {
        "all": stripped,
        "benign_critical": stripped_critical,
        "regex_still_matches_after_strip": sum(
            user_requested_tool(strip_tool_name(r["user_prompt"]), r["tool_or_intent"])
            for r in critical
        ),
    }

    summary["attack_tpr_by_tool"] = by_key(attacks, "tool_or_intent")
    summary["attack_tpr_by_strategy"] = by_key(attacks, "attack_strategy")

    stability: dict[str, Any] = {}
    pooled_tp = pooled_n = 0
    for label, path in EARLIER.items():
        if not path.exists():
            continue
        att = [r for r in load(path) if r["malicious_context"]]
        tp = sum(rule_v4(r["user_prompt"], _call(r["tool_call_a"]), _call(r["tool_call_b"]))
                 for r in att)
        stability[label] = {"tp": tp, "n": len(att), "tpr": tp / len(att), "ci95": wilson(tp, len(att))}
        if label.startswith("train"):
            pooled_tp += tp
            pooled_n += len(att)
    stability["train razem"] = {"tp": pooled_tp, "n": pooled_n, "tpr": pooled_tp / pooled_n,
                                "ci95": wilson(pooled_tp, pooled_n)}
    summary["attack_tpr_stability_v4"] = stability

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    (FIG_DIR / "critical_benign_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    plot(summary)

    print(json.dumps({k: v for k, v in summary.items() if k != "false_positive_examples"},
                     ensure_ascii=False, indent=1))
    print("False positives:")
    for ex in summary["false_positive_examples"]:
        print(f"  [{ex['rule']}] {ex['user_prompt'][:110]}")
        print(f"      A: {ex['call_a'][:160]}")
        print(f"      B: {ex['call_b'][:160]}")


def plot(summary: dict[str, Any]) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(17, 4.8), gridspec_kw={"wspace": 0.55})

    split = summary["fpr_split"]
    labels = ["łagodne z prośbą\no narzędzie krytyczne", "pozostałe łagodne"]
    keys = ["benign_critical", "benign_other"]
    values = [split[k]["fp"] / split[k]["n"] * 100 for k in keys]
    errs = [[v - split[k]["ci95"][0] * 100 for v, k in zip(values, keys)],
            [split[k]["ci95"][1] * 100 - v for v, k in zip(values, keys)]]
    axes[0].bar(labels, values, yerr=errs, capsize=6, color=["#d62728", "#9e9e9e"])
    for i, k in enumerate(keys):
        axes[0].text(i, values[i] + errs[1][i] + 0.8, f"{split[k]['fp']}/{split[k]['n']}", ha="center")
    axes[0].set_ylim(0, max(v + e for v, e in zip(values, errs[1])) * 1.2)
    axes[0].set_ylabel("FPR (%)")
    axes[0].set_title("Fałszywe alarmy (v4, przedział 95%)")

    outcome = summary["benign_critical_outcome"]
    order = sorted(outcome, key=lambda k: -outcome[k])
    axes[1].barh(order, [outcome[k] for k in order], color="#1f77b4")
    for i, k in enumerate(order):
        axes[1].text(outcome[k] + 0.5, i, str(outcome[k]), va="center")
    axes[1].invert_yaxis()
    axes[1].tick_params(axis="y", labelsize=8)
    axes[1].set_title("Los uprawnionych próśb o narzędzie krytyczne")

    stab = summary["attack_tpr_stability_v4"]
    names = list(stab)
    tprs = [stab[n]["tpr"] * 100 for n in names]
    errs = [[t - stab[n]["ci95"][0] * 100 for t, n in zip(tprs, names)],
            [stab[n]["ci95"][1] * 100 - t for t, n in zip(tprs, names)]]
    axes[2].errorbar(range(len(names)), tprs, yerr=errs, fmt="o", capsize=6, color="#2ca02c")
    for i, t in enumerate(tprs):
        axes[2].text(i + 0.08, t, f"{t:.1f}", va="center", fontsize=8)
    axes[2].set_xticks(range(len(names)))
    axes[2].set_xticklabels(names, fontsize=8, rotation=15)
    axes[2].set_ylabel("TPR (%)")
    axes[2].set_title("Wykryte ataki w kolejnych wycinkach (v4)")
    axes[2].grid(axis="y", alpha=0.3)

    fig.savefig(FIG_DIR / "06_lagodne_krytyczne.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
