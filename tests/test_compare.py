import json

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
