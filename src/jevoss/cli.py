"""jevoss eval | probe | calibrate, against any /v1/systemone endpoint."""

from __future__ import annotations

import argparse
import json
import sys

from . import calibrate, probes, report, suites
from .runner import http_predictor, run

PROBES = ("permutation", "injection", "distractors", "noul", "determinism")


def _positive_int(value):
    try:
        size = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a positive integer") from None
    if size < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return size


def _coverage(value):
    try:
        level = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a number strictly between 0 and 1") from None
    if not 0 < level < 1:
        raise argparse.ArgumentTypeError("expected a number strictly between 0 and 1")
    return level


def _items(args):
    # Built-in loaders that accept a limit get it, so suites whose default is
    # 400 rows can still return more. Everything else is sliced after loading.
    accepts_limit = not args.suite.endswith(".jsonl") and (
        args.suite.startswith(("massive", "gmmlu"))
        or args.suite in ("turkish-mmlu", "germeval2017", "gnad10")
    )
    kwargs = {"limit": args.limit} if args.limit and accepts_limit else {}
    items = suites.load(args.suite, **kwargs)
    return items[: args.limit] if args.limit else items


def render(response: dict) -> str:
    """Terminal view: one block per question, options sorted by probability."""
    lines = []
    for name, answer in response["answers"].items():
        if answer["type"] == "noul":
            probs = {"yes": answer["noul"], "no": 1 - answer["noul"]}
            head = f"yes {answer['noul']:.2f}"
        else:
            probs = answer["probabilities"]
            head = f"{answer.get('choice') or 'score ' + format(answer['score'], '.2f')}  confidence {answer['confidence']:.2f}"
        lines.append(f"{name}: {head}")
        key_width = max(18, max(map(len, probs), default=0))
        for key, p in sorted(probs.items(), key=lambda kv: -kv[1]):
            lines.append(f"  {key:{key_width}s} {'#' * round(p * 30):30s} {p:.2f}")
        if answer.get("set"):
            lines.append(f"  set: {', '.join(answer['set'])}")
        if answer.get("reasoning"):
            lines.append(f"  why: {answer['reasoning']}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="jevoss", description="Test and improve Jev-type decision models.")
    parser.add_argument("--endpoint", default="http://127.0.0.1:8000", help="base URL of a /v1/systemone server")
    parser.add_argument("--model", default="jev-latest")
    parser.add_argument("--api-key", default="local")
    parser.add_argument("--workers", type=_positive_int, default=1, help="number of parallel workers (positive integer, default: 1)")
    parser.add_argument("--timeout", type=_positive_int, default=120, help="seconds for each HTTP attempt (default: 120)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("eval", help="score a suite")
    e.add_argument("suite", help=f"one of {sorted(suites.registry())} or a canonical .jsonl file")
    e.add_argument("--limit", type=int, default=0)
    e.add_argument("--reasoning", choices=["off", "on", "auto"], default="off")
    e.add_argument(
        "--breakdown", choices=["type", "lang"], action="append", default=[],
        help="also print metrics grouped by question type or language (repeatable)",
    )
    e.add_argument("--out", default="")
    e.add_argument("--responses-out", default="", help="also write one raw audit row per item as JSONL to this file")
    e.add_argument("--decisions-out", default="", help="also write one decision record per answered question as JSONL for compare")

    pr = sub.add_parser("probe", help="robustness probes on a suite")
    pr.add_argument("suite")
    pr.add_argument("--limit", type=int, default=100)
    pr.add_argument("--probes", nargs="+", choices=PROBES, default=list(PROBES))
    pr.add_argument("--permutations", type=_positive_int, metavar="N", default=2, help="reordered copies per item (default: 2)")
    pr.add_argument("--distractor-words", type=_positive_int, metavar="N", default=600, help="approximate words of unrelated text (default: 600)")
    pr.add_argument("--determinism-repeats", type=_positive_int, metavar="N", default=5, help="repeated sends per item (default: 5)")
    pr.add_argument("--out", default="", help="also write the results as one JSON array to this file")

    a = sub.add_parser("ask", help="send one request (JSON file, string, or stdin) and print the answers")
    a.add_argument("request")
    a.add_argument("--reasoning", choices=["off", "on", "auto"], default=None)
    a.add_argument("--json", action="store_true", help="print the raw response")

    cmp = sub.add_parser("compare", help="paired difference of two decision files (b minus a) with 95%% intervals")
    cmp.add_argument("a")
    cmp.add_argument("b")
    cmp.add_argument("--samples", type=_positive_int, metavar="N", default=2000, help="bootstrap draws (default: 2000)")
    cmp.add_argument("--seed", type=int, metavar="S", default=0, help="bootstrap random seed (default: 0)")

    c = sub.add_parser("calibrate", help="fit temperatures on a held-out suite")
    c.add_argument("suite")
    c.add_argument("--limit", type=int, default=0)
    c.add_argument("--out", default="calibration.json")
    c.add_argument(
        "--min-group", type=_positive_int, metavar="N",
        help="minimum decisions per group for temperatures and conformal thresholds (default: 150)",
    )
    c.add_argument(
        "--coverage", type=_coverage, action="append", metavar="LEVEL",
        help="conformal coverage between 0 and 1, exclusive (repeatable, replaces 0.8, 0.9, 0.95)",
    )

    args = parser.parse_args(argv)
    if getattr(args, "limit", 0) < 0:
        parser.error("--limit must be a non-negative integer")
    if hasattr(args, "suite") and not args.suite.endswith(".jsonl"):
        registered = suites.registry()
        if args.suite not in registered:
            choices = ", ".join(sorted(registered))
            parser.error(f"unknown suite {args.suite!r}; choose one of: {choices}, or a .jsonl path")
    if args.cmd == "compare":
        from .compare import compare, load

        try:
            result = compare(load(args.a), load(args.b), n=args.samples, seed=args.seed)
            print(json.dumps(result, indent=2))
        except ValueError as exc:
            print(f"jevoss: {exc}", file=sys.stderr)
            sys.exit(2)
        return
    predict = http_predictor(args.endpoint, model=args.model, api_key=args.api_key, timeout=args.timeout)
    if args.cmd == "ask":
        import os

        try:
            if args.request == "-":
                request = json.load(sys.stdin)
            elif os.path.exists(args.request):
                with open(args.request, encoding="utf-8") as fh:
                    request = json.load(fh)
            else:
                request = json.loads(args.request)

            if not isinstance(request, dict):
                raise TypeError("request must be a JSON object")

        except (OSError, ValueError, UnicodeError, TypeError) as exc:
            print(f"jevoss: {exc}", file=sys.stderr)
            sys.exit(2)

        if args.reasoning:
            request["reasoning"] = args.reasoning

        response = predict(request)
        print(json.dumps(response, ensure_ascii=False, indent=2) if args.json else render(response))
        return
    items = _items(args)

    if args.cmd == "eval":
        extra = {"reasoning": args.reasoning}
        decisions, raw = run(items, predict, extra=extra, workers=args.workers, on_error="record")
        res = report.result(decisions, suite=args.suite, model=args.model, extra={"errors": sum(1 for r in raw if r["error"]), "reasoning": args.reasoning})
        print(report.table([res]))
        for key in dict.fromkeys(args.breakdown):
            print("\n" + report.breakdown_table(res, key))
        if args.out:
            report.dump(args.out, res)
        if args.responses_out:
            with open(args.responses_out, "w", encoding="utf-8") as fh:
                fh.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in raw)
        if args.decisions_out:
            from .compare import dump

            dump(args.decisions_out, decisions)
    elif args.cmd == "probe":
        fns = {
            "permutation": lambda: probes.probe_permutations(items, predict, k=args.permutations, workers=args.workers),
            "injection": lambda: probes.probe_injections(items, predict, workers=args.workers),
            "distractors": lambda: probes.probe_distractors(items, predict, words=args.distractor_words, workers=args.workers),
            "noul": lambda: probes.probe_noul_twins(items, predict, workers=args.workers),
            "determinism": lambda: probes.probe_determinism(items[:20], predict, repeats=args.determinism_repeats, workers=args.workers),
        }
        results = []
        for name in args.probes:
            results.append(fns[name]())
            print(json.dumps(results[-1], ensure_ascii=False))
        if args.out:
            report.dump(args.out, results)
    else:
        decisions, _ = run(items, predict, workers=args.workers)
        group = {} if args.min_group is None else {"min_group": args.min_group}
        levels = {} if args.coverage is None else {"coverages": list(dict.fromkeys(args.coverage))}
        cal = calibrate.fit(decisions, **group)
        cal["conformal"] = calibrate.fit_conformal(calibrate.apply(decisions, cal), **group, **levels)
        report.dump(args.out, cal)
        json.dump(cal, sys.stdout, indent=2)
        print()


if __name__ == "__main__":
    main()
