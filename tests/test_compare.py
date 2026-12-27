import json
from dataclasses import replace

import pytest

from jevoss.cli import main
from jevoss.compare import compare, dump, load
from jevoss.metrics import Decision, accuracy, brier, ece, nll, paired_difference


def test_roundtrip_and_significance(tmp_path):
    a = [Decision(str(i), "q", "choice", "tr", ("x", "y"), (0.4, 0.6), "x") for i in range(200)]
    b = [Decision(str(i), "q", "choice", "tr", ("x", "y"), (0.9, 0.1), "x") for i in range(200)]
    dump(tmp_path / "a.jsonl", a)
    dump(tmp_path / "b.jsonl", b)
    res = compare(load(tmp_path / "a.jsonl"), load(tmp_path / "b.jsonl"), n=200)
    assert res["accuracy"]["diff"] == 1.0 and res["accuracy"]["significant"]
    assert res["brier"]["diff"] < 0 and res["paired_decisions"] == 200


def test_compare_no_overlap_exits_with_code_2(tmp_path, capsys):
    a = [Decision("1", "q", "choice", "tr", ("x", "y"), (0.4, 0.6), "x")]
    b = [Decision("2", "q", "choice", "tr", ("x", "y"), (0.9, 0.1), "x")]
    dump(tmp_path / "a.jsonl", a)
    dump(tmp_path / "b.jsonl", b)
    with pytest.raises(SystemExit) as exc:
        main(["compare", str(tmp_path / "a.jsonl"), str(tmp_path / "b.jsonl")])
    assert exc.value.code == 2
    assert "share no decisions in common" in capsys.readouterr().err


@pytest.mark.parametrize("field, value", [("kind", "score"), ("lang", "en"), ("gold", "y"), ("values", ("x", "z"))])
def test_compare_rejects_each_incompatible_field(field, value):
    row = Decision("1", "q", "choice", "tr", ("x", "y"), (0.4, 0.6), "x")
    with pytest.raises(ValueError, match=field):
        compare([row], [replace(row, **{field: value})], n=10)


def test_compare_reports_first_incompatible_pair_before_scoring(tmp_path, capsys):
    row = Decision("item-7", "answer", "choice", "tr", ("x", "y"), (0.4, 0.6), "x")
    other = replace(row, item="item-2")
    left, right = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    dump(left, [other, row])
    dump(right, [replace(row, kind="score", lang="en", gold="z", values=("x", "z")), replace(other, lang="en")])

    with pytest.raises(SystemExit) as exc:
        main(["compare", str(left), str(right), "--samples", "10"])
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert all(part in output.err for part in ("item-7", "answer", "kind", "lang", "gold", "values"))
    assert "item-2" not in output.err and "Traceback" not in output.err


def test_compare_allows_reordered_options_and_different_predictions_and_tags():
    row = Decision("1", "q", "choice", "tr", ("x", "y"), (0.4, 0.6), "x")
    candidate = replace(row, values=("y", "x"), probs=(0.1, 0.9), tags=("new",))
    result = compare([row, replace(row, field="other")], [replace(row, item="2"), candidate], n=10)
    assert result["paired_decisions"] == 1
    assert result["accuracy"]["diff"] == 1.0


@pytest.mark.parametrize("args, samples, seed", [([], 2000, 0), (["--samples", "500", "--seed", "7"], 500, 7)])
def test_compare_bootstrap_settings(tmp_path, capsys, args, samples, seed):
    def run(probs):
        return [Decision(str(i), "q", "choice", "tr", ("x", "y"), (p, 1 - p), "x") for i, p in enumerate(probs)]

    a = run([0.1, 0.7, 0.3, 0.9, 0.6, 0.2, 0.1, 0.9, 0.6, 0.9, 0.8, 0.2])
    b = run([0.9, 0.4, 0.7, 0.8, 0.2, 0.4, 0.6, 0.5, 0.4, 0.6, 0.9, 0.3])
    left, right = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    dump(left, a)
    dump(right, b)
    command = ["compare", str(left), str(right), *args]
    main(command)
    output = capsys.readouterr().out
    main(command)
    assert capsys.readouterr().out == output

    result = json.loads(output)
    assert (result["samples"], result["seed"]) == (samples, seed)
    for metric in (accuracy, brier, nll, ece):
        point, interval = paired_difference(a, b, metric, n=samples, seed=seed)
        assert result[metric.__name__]["diff"] == round(point, 4)
        assert result[metric.__name__]["ci95"] == [round(x, 4) for x in interval]


@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_compare_rejects_invalid_samples(value, capsys):
    with pytest.raises(SystemExit) as exc:
        main(["compare", "a.jsonl", "b.jsonl", "--samples", value])
    assert exc.value.code == 2
    assert "--samples: expected a positive integer" in capsys.readouterr().err
