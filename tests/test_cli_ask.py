from __future__ import annotations

import json
from pathlib import Path

import pytest

from jevoss import cli

import io

REQUEST = {
    "state": {"text": "Müşteri iade istiyor, größere Größe gewünscht."},
    "questions": {"q1": {"type": "noul", "prompt": "İade talebi mi?"}},
}


@pytest.fixture
def seen(monkeypatch) -> list[dict]:
    """The requests that reach the predictor."""
    requests: list[dict] = []

    def predict(request):
        requests.append(request)
        return {"answers": {"q1": {"type": "noul", "noul": 0.9}}}

    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: predict)
    return requests


def test_ask_reads_the_request_file_as_utf8(tmp_path: Path, monkeypatch, seen) -> None:
    path = tmp_path / "request.json"
    path.write_text(json.dumps(REQUEST, ensure_ascii=False), encoding="utf-8")

    def ascii_locale_open(file, mode="r", *args, encoding=None, **kwargs):
        return open(file, mode, *args, encoding=encoding or "ascii", **kwargs)

    monkeypatch.setattr(cli, "open", ascii_locale_open, raising=False)

    cli.main(["ask", str(path)])
    assert seen == [REQUEST]


def test_ask_accepts_inline_json(seen) -> None:
    cli.main(["ask", json.dumps(REQUEST, ensure_ascii=False)])
    assert seen == [REQUEST]


def test_ask_reads_from_stdin(seen, monkeypatch) -> None:
    monkeypatch.setattr(cli.sys, "stdin", io.StringIO(json.dumps(REQUEST)))

    cli.main(["ask", "-"])

    assert seen == [REQUEST]


def test_ask_rejects_empty_stdin(seen, monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli.sys, "stdin", io.StringIO(""))

    with pytest.raises(SystemExit) as exc:
        cli.main(["ask", "-"])

    assert exc.value.code == 2
    assert len(capsys.readouterr().err.splitlines()) == 1
    assert seen == []


def test_ask_rejects_invalid_json(seen, monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli.sys, "stdin", io.StringIO("{invalid json"))

    with pytest.raises(SystemExit) as exc:
        cli.main(["ask", "-"])

    assert exc.value.code == 2
    assert len(capsys.readouterr().err.splitlines()) == 1
    assert seen == []


def test_ask_rejects_non_object_json(seen, monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli.sys, "stdin", io.StringIO("[]"))

    with pytest.raises(SystemExit) as exc:
        cli.main(["ask", "-"])

    assert exc.value.code == 2
    assert len(capsys.readouterr().err.splitlines()) == 1
    assert seen == []


def test_ask_rejects_missing_file(tmp_path: Path, seen, capsys) -> None:
    path = tmp_path / "missing.json"

    with pytest.raises(SystemExit) as exc:
        cli.main(["ask", str(path)])

    assert exc.value.code == 2
    assert len(capsys.readouterr().err.splitlines()) == 1
    assert seen == []

