import json

import pytest

from jevoss import suites
from jevoss.cli import main


@pytest.mark.parametrize(
    "argv",
    [
        ["--help"],
        ["eval", "--help"],
        ["probe", "--help"],
        ["calibrate", "--help"],
        ["compare", "--help"],
        ["ask", "--help"],
    ],
)
def test_help_exits_zero(argv):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 0


def test_probe_rejects_unknown_probe(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["probe", "typed-decisions", "--probes", "permutaton"])
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "permutaton" in err
    for valid in ("permutation", "injection", "distractors", "noul", "determinism"):
        assert valid in err


@pytest.mark.parametrize("command", ["eval", "probe", "calibrate"])
def test_suite_commands_reject_unknown_suite(command, capsys):
    with pytest.raises(SystemExit) as exc:
        main([command, "typd-decisions"])

    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "typd-decisions" in err
    assert "Traceback" not in err
    for valid in suites.registry():
        assert valid in err


def _write_one_item_suite(tmp_path):
    path = tmp_path / "suite.jsonl"
    item = {"id": "q1", "lang": "en", "state": "alpha", "questions": {}, "targets": {}}
    path.write_text(json.dumps(item) + "\n", encoding="utf-8")
    return path


@pytest.mark.parametrize("value", ["0", "-1", "1.5", "abc"])
@pytest.mark.parametrize("argv", [
    ["eval", "missing.jsonl"],
    ["probe", "missing.jsonl"],
    ["calibrate", "missing.jsonl"],
    ["ask", "{}"],
    ["compare", "a.jsonl", "b.jsonl"],
])
def test_invalid_workers_fail_before_command_dispatch(value, argv, monkeypatch, capsys):
    monkeypatch.setattr("jevoss.cli.http_predictor", lambda *a, **kw: pytest.fail("unexpected predictor"))
    with pytest.raises(SystemExit) as exc:
        main(["--workers", value, *argv])

    assert exc.value.code == 2
    assert "argument --workers:" in capsys.readouterr().err


def test_timeout_is_passed_to_http_predictor(tmp_path, monkeypatch):
    from jevoss import cli

    calls = []

    def fake_predictor(*args, **kwargs):
        calls.append((args, kwargs))
        return lambda request: {"answers": {}}

    monkeypatch.setattr(cli, "http_predictor", fake_predictor)
    suite = _write_one_item_suite(tmp_path)

    cli.main(["--timeout", "5", "eval", str(suite)])

    assert len(calls) == 1
    assert calls[0][0] == ("http://127.0.0.1:8000",)
    assert calls[0][1] == {"model": "jev-latest", "api_key": "local", "timeout": 5}


def test_timeout_defaults_to_120_and_appears_in_help(tmp_path, monkeypatch, capsys):
    from jevoss import cli

    calls = []

    def fake_predictor(*args, **kwargs):
        calls.append((args, kwargs))
        return lambda request: {"answers": {}}

    monkeypatch.setattr(cli, "http_predictor", fake_predictor)
    suite = _write_one_item_suite(tmp_path)

    cli.main(["eval", str(suite)])
    assert calls[0][1]["timeout"] == 120

    with pytest.raises(SystemExit) as exc:
        cli.main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "--timeout" in out
    assert "120" in out


@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_timeout_rejects_non_positive_or_non_integer(value, capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--timeout", value, "eval", "typed-decisions"])

    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "--timeout" in err
