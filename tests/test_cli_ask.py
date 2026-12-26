from __future__ import annotations

import json
from pathlib import Path

import pytest

from jevoss import cli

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
