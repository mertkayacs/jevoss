import json

import pytest

from jevoss import cli

STATE = "Müşteri iade istiyor: ürün kırık geldi."


@pytest.fixture
def suite(tmp_path, monkeypatch):
    path = tmp_path / "suite.jsonl"
    item = {"id": "tr-1", "lang": "tr", "state": STATE, "questions": {}, "targets": {}}
    path.write_text(json.dumps(item, ensure_ascii=False) + "\n", encoding="utf-8")

    def fake(name):
        return lambda items, predict, **kw: {"probe": name, "state": items[0]["state"], **kw}

    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: None)
    for fn, name in [
        ("probe_permutations", "permutation"),
        ("probe_injections", "injection"),
        ("probe_distractors", "distractors"),
        ("probe_noul_twins", "noul"),
        ("probe_determinism", "determinism"),
    ]:
        monkeypatch.setattr(cli.probes, fn, fake(name))
    return str(path)


def test_probe_out_writes_array_in_requested_order(suite, tmp_path, capsys):
    out = tmp_path / "probes.json"
    cli.main(["probe", suite, "--probes", "noul", "permutation", "injection", "--out", str(out)])

    text = out.read_text(encoding="utf-8")
    data = json.loads(text)
    assert isinstance(data, list)
    assert [r["probe"] for r in data] == ["noul", "permutation", "injection"]
    assert STATE in text
    assert "\\u" not in text

    lines = capsys.readouterr().out.splitlines()
    assert [json.loads(line)["probe"] for line in lines] == ["noul", "permutation", "injection"]
    assert all(STATE in line for line in lines)


def test_probe_without_out_prints_one_object_per_line(suite, tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cli.main(["probe", suite, "--probes", "determinism", "distractors"])

    lines = capsys.readouterr().out.splitlines()
    assert [json.loads(line)["probe"] for line in lines] == ["determinism", "distractors"]
    assert not (tmp_path / "probes.json").exists()


def test_probe_forwards_global_worker_count(suite, capsys):
    cli.main(["--workers", "3", "probe", suite, "--probes", "noul", "determinism"])

    results = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [result.get("workers") for result in results] == [3, 3]


def test_probe_passes_default_and_custom_sizes(suite, capsys):
    cli.main(["probe", suite])
    defaults = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [{k: v for k, v in r.items() if k != "state"} for r in defaults] == [
        {"probe": "permutation", "k": 2, "workers": 1},
        {"probe": "injection", "workers": 1},
        {"probe": "distractors", "words": 600, "workers": 1},
        {"probe": "noul", "workers": 1},
        {"probe": "determinism", "repeats": 5, "workers": 1},
    ]

    cli.main([
        "probe", suite,
        "--permutations", "4",
        "--distractor-words", "200",
        "--determinism-repeats", "3",
    ])
    custom = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [{k: v for k, v in r.items() if k != "state"} for r in custom] == [
        {"probe": "permutation", "k": 4, "workers": 1},
        {"probe": "injection", "workers": 1},
        {"probe": "distractors", "words": 200, "workers": 1},
        {"probe": "noul", "workers": 1},
        {"probe": "determinism", "repeats": 3, "workers": 1},
    ]


@pytest.mark.parametrize("option", ["--permutations", "--distractor-words", "--determinism-repeats"])
@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_probe_rejects_non_positive_int_options(suite, capsys, option, value):
    with pytest.raises(SystemExit) as exc:
        cli.main(["probe", suite, option, value])

    assert exc.value.code == 2
    assert f"argument {option}:" in capsys.readouterr().err
