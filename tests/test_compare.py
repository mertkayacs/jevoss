import pytest

from jevoss.cli import main
from jevoss.compare import compare, dump, load
from jevoss.metrics import Decision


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
    
