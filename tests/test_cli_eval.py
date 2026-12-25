import json

import pytest

from jevoss import cli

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
