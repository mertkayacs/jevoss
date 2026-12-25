
from __future__ import annotations

import json
from pathlib import Path

from jevoss import cli, report


def _write_suite(tmp_path: Path) -> Path:
    path = tmp_path / "suite.jsonl"
    items = [
        {
            "id": "i1",
            "state": {"text": "alpha"},
            "questions": {"q1": {"type": "noul", "prompt": "Is this alpha?"}},
            "targets": {"q1": {"label": "yes"}},
        },
        {
            "id": "i2",
            "state": {"text": "beta"},
            "questions": {"q1": {"type": "noul", "prompt": "Is this beta?"}},
            "targets": {"q1": {"label": "yes"}},
        },
    ]
    path.write_text("\n".join(json.dumps(x) for x in items), encoding="utf-8")
    return path


def _ok_reply() -> dict:
    return {"answers": {"q1": {"noul": 0.9}}}


def test_eval_table_shows_zero_errors(tmp_path: Path, monkeypatch, capsys) -> None:
    suite = _write_suite(tmp_path)
    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: lambda req: _ok_reply())

    cli.main(["eval", str(suite)])
    out = capsys.readouterr().out
    assert "| model | suite | n | errors |" in out
    assert f"| {suite} | 2 | 0 |" in out


def test_eval_table_shows_recorded_errors_without_changing_n(tmp_path: Path, monkeypatch, capsys) -> None:
    suite = _write_suite(tmp_path)
    calls = 0

    def fake_predict(req):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise RuntimeError("boom")
        return _ok_reply()

    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: fake_predict)

    cli.main(["eval", str(suite)])
    out = capsys.readouterr().out
    assert "| model | suite | n | errors |" in out
    assert f"| {suite} | 1 | 1 |" in out


def test_eval_table_all_failed(tmp_path: Path, monkeypatch, capsys) -> None:
    suite = _write_suite(tmp_path)

    def failing_predict(req):
        raise RuntimeError("down")

    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: failing_predict)

    cli.main(["eval", str(suite)])
    out = capsys.readouterr().out
    assert f"| {suite} | 0 | 2 |" in out


def test_report_table_defaults_missing_errors_to_zero() -> None:
    row = {
        "model": "m",
        "suite": "s",
        "overall": {"n": 0, "accuracy": None, "brier": None, "ece": None, "kl_to_gold": None, "auroc": None},
    }
    rendered = report.table([row])
    assert "| m | s | 0 | 0 |" in rendered

import json

import pytest

from jevoss import cli

STATE = "The customer asks for a refund on a broken item."


@pytest.fixture
def capture(tmp_path, monkeypatch):
    path = tmp_path / "suite.jsonl"
    item = {
        "id": "en-1",
        "lang": "en",
        "state": STATE,
        "questions": {
            "q1": {
                "type": "choice",
                "instructions": "Which outcome?",
                "criteria": {"refund": "Refund", "no_refund": "No refund"},
            }
        },
        "targets": {"q1": {"label": "refund"}},
    }
    path.write_text(json.dumps(item) + "\n", encoding="utf-8")

    requests = []

    def predict(request):
        requests.append(request)
        return {
            "answers": {
                "q1": {
                    "type": "choice",
                    "choice": "refund",
                    "probabilities": {"refund": 0.8, "no_refund": 0.2},
                    "confidence": 0.8,
                }
            }
        }

    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: predict)
    return requests, str(path)


@pytest.mark.parametrize(
    "flags,expected",
    [
        ([], "off"),
        (["--reasoning", "off"], "off"),
        (["--reasoning", "on"], "on"),
        (["--reasoning", "auto"], "auto"),
    ],
)
def test_eval_sends_reasoning_mode(capture, flags, expected):
    requests, suite = capture

    cli.main(["eval", suite, *flags])

    assert len(requests) == 1
    assert requests[0]["reasoning"] == expected

