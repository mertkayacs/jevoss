"""Group decision records and write result tables."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Sequence

from .metrics import Decision, summarize


def breakdown(ds: Sequence[Decision], key: str) -> dict[str, dict]:
    groups: dict[str, list[Decision]] = defaultdict(list)
    for d in ds:
        if key == "type":
            groups[d.kind].append(d)
        elif key == "lang":
            groups[d.lang].append(d)
        else:
            for tag in d.tags:
                if tag.startswith(key + ":"):
                    groups[tag.split(":", 1)[1]].append(d)
    return {name: summarize(group) for name, group in sorted(groups.items())}


def result(ds: Sequence[Decision], *, suite: str, model: str, extra: dict | None = None) -> dict:
    return {
        "suite": suite,
        "model": model,
        **(extra or {}),
        "overall": summarize(ds),
        "by_type": breakdown(ds, "type"),
        "by_lang": breakdown(ds, "lang"),
    }


METRICS = ("accuracy", "brier", "ece", "kl_to_gold", "auroc")


def _cells(summary: dict, metrics) -> str:
    return " | ".join("-" if summary.get(m) is None else f"{summary[m]:.3f}" for m in metrics)


def table(results: Sequence[dict], metrics=METRICS) -> str:
    """Markdown table, one row per (model, suite)."""
    head = "| model | suite | n | errors | " + " | ".join(metrics) + " |"
    rows = [head, "|" + "---|" * (4 + len(metrics))]
    for r in results:
        o = r["overall"]
        errors = r.get("errors", 0) or 0
        rows.append(f"| {r['model']} | {r['suite']} | {o['n']} | {errors} | {_cells(o, metrics)} |")
    return "\n".join(rows)


def breakdown_table(res: dict, by: str, metrics=METRICS) -> str:
    """Markdown table of one result, one row per question type or language."""
    rows = [f"| {by} | n | " + " | ".join(metrics) + " |", "|" + "---|" * (2 + len(metrics))]
    groups = res[f"by_{by}"] or {"-": summarize([])}
    rows += [f"| {name or '-'} | {o['n']} | {_cells(o, metrics)} |" for name, o in groups.items()]
    return "\n".join(rows)


def dump(path: str, payload) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
