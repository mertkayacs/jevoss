from __future__ import annotations

import json
from pathlib import Path

import pytest

from jevoss import cli, compare, report
from jevoss.metrics import Decision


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

NOTE = "Müşteri iade istiyor: ürün kırık geldi."


@pytest.fixture
def suite(tmp_path, monkeypatch):
    path = tmp_path / "suite.jsonl"
    items = [
        {"id": "ok-1", "lang": "tr", "state": NOTE, "questions": {}, "targets": {}},
        {"id": "bad-1", "lang": "tr", "state": "ikinci", "questions": {}, "targets": {}},
    ]
    path.write_text(
        "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in items),
        encoding="utf-8",
    )

    def predict(request):
        if request["state"] == NOTE:
            return {"answers": {}, "note": NOTE}
        raise RuntimeError("endpoint refused")

    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: predict)
    return str(path)


def test_responses_out_writes_one_row_per_item_in_order(suite, tmp_path, capsys):
    out = tmp_path / "responses.jsonl"
    summary = tmp_path / "summary.json"
    cli.main(["eval", suite, "--out", str(summary), "--responses-out", str(out)])

    text = out.read_text(encoding="utf-8")
    rows = [json.loads(line) for line in text.splitlines()]
    assert [row["id"] for row in rows] == ["ok-1", "bad-1"]
    assert rows[0]["response"] == {"answers": {}, "note": NOTE}
    assert rows[0]["error"] is None
    assert rows[1]["response"] is None
    assert "endpoint refused" in rows[1]["error"]
    assert NOTE in text
    assert "\\u" not in text
    assert json.loads(summary.read_text(encoding="utf-8"))["errors"] == 1
    assert "jev-latest" in capsys.readouterr().out


def test_eval_without_responses_out_writes_no_responses_file(suite, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cli.main(["eval", suite])

    assert not (tmp_path / "responses.jsonl").exists()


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


def test_eval_decisions_out_roundtrips_with_compare(capture, tmp_path):
    _, suite = capture
    out = tmp_path / "run.jsonl"

    cli.main(["eval", suite, "--decisions-out", str(out)])

    lines = out.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0]) == {
        "item": "en-1", "field": "q1", "kind": "choice", "lang": "en",
        "values": ["refund", "no_refund"], "probs": [0.8, 0.2],
        "gold": "refund", "gold_dist": None, "tags": ["type:choice"],
    }
    assert compare.load(str(out)) == [
        Decision("en-1", "q1", "choice", "en", ("refund", "no_refund"), (0.8, 0.2), "refund", None, ("type:choice",))
    ]


def test_eval_decisions_out_skips_failed_items(tmp_path: Path, monkeypatch, capsys) -> None:
    suite = _write_suite(tmp_path)
    out = tmp_path / "run.jsonl"
    calls = 0

    def fake_predict(req):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise RuntimeError("boom")
        return _ok_reply()

    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: fake_predict)
    cli.main(["eval", str(suite), "--decisions-out", str(out)])

    assert f"| {suite} | 1 | 1 |" in capsys.readouterr().out
    lines = out.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["item"] == "i2"
    loaded = compare.load(str(out))
    assert len(loaded) == 1
    assert (loaded[0].item, loaded[0].field, loaded[0].kind, loaded[0].lang) == ("i2", "q1", "noul", "en")
    assert (loaded[0].values, loaded[0].gold, loaded[0].gold_dist, loaded[0].tags) == (("no", "yes"), "yes", None, ("type:noul",))
    assert loaded[0].probs == pytest.approx((0.1, 0.9))


def test_eval_without_decisions_out_keeps_table_and_out_unchanged(capture, tmp_path, capsys):
    _, suite = capture
    plain, with_dec = tmp_path / "plain.json", tmp_path / "with.json"

    cli.main(["eval", suite, "--out", str(plain)])
    table = capsys.readouterr().out
    assert sorted(p.name for p in tmp_path.iterdir()) == ["plain.json", "suite.jsonl"]
    assert f"| jev-latest | {suite} | 1 | 0 | 1.000 | 0.080 | 0.200 | - | - |" in table

    cli.main(["eval", suite, "--out", str(with_dec), "--decisions-out", str(tmp_path / "run.jsonl")])
    assert capsys.readouterr().out == table
    assert with_dec.read_text(encoding="utf-8") == plain.read_text(encoding="utf-8")
