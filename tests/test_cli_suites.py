"""`--limit` forwarding: loaders that accept it get it, others are sliced."""

import json

import pytest

from jevoss import cli, suites
from jevoss.cli import _items


class Args:
    def __init__(self, suite, limit=0):
        self.suite = suite
        self.limit = limit


@pytest.mark.parametrize("command", ["eval", "probe", "calibrate"])
def test_negative_limit_fails_before_loading_the_suite(command, monkeypatch, capsys):
    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: pytest.fail("unexpected predictor"))
    with pytest.raises(SystemExit) as exc:
        cli.main([command, "missing.jsonl", "--limit", "-1"])

    assert exc.value.code == 2
    assert "--limit" in capsys.readouterr().err.splitlines()[-1]


@pytest.mark.parametrize(
    "suite",
    ["turkish-mmlu", "germeval2017", "gnad10", "massive-en", "gmmlu-en"],
)
def test_builtin_loaders_that_accept_a_limit_get_it(monkeypatch, suite):
    calls = {}

    def fake_load(name, **kwargs):
        calls["name"], calls["kwargs"] = name, kwargs
        return [{"id": i} for i in range(400)]

    monkeypatch.setattr(suites, "load", fake_load)
    items = _items(Args(suite, limit=500))
    assert calls["kwargs"] == {"limit": 500}
    # The loader's own result is kept; nothing extra is added.
    assert [i["id"] for i in items] == list(range(400))


@pytest.mark.parametrize("suite", ["jevbench-easy", "agnews", "toolace"])
def test_loaders_without_a_limit_are_sliced_after_loading(monkeypatch, suite):
    def fake_load(name, **kwargs):
        assert kwargs == {}
        return [{"id": i} for i in range(600)]

    monkeypatch.setattr(suites, "load", fake_load)
    items = _items(Args(suite, limit=500))
    assert [i["id"] for i in items] == list(range(500))


def test_local_jsonl_is_sliced_without_kwargs(monkeypatch, tmp_path):
    path = tmp_path / "suite.jsonl"
    path.write_text(
        "\n".join(json.dumps({"id": i}) for i in range(10)) + "\n",
        encoding="utf-8",
    )
    calls = {}

    def fake_load(name, **kwargs):
        calls["kwargs"] = kwargs
        return list(suites.local(name))

    monkeypatch.setattr(suites, "load", fake_load)
    items = _items(Args(str(path), limit=5))
    assert calls["kwargs"] == {}
    assert [i["id"] for i in items] == list(range(5))


def test_no_limit_leaves_the_loader_alone(monkeypatch):
    def fake_load(name, **kwargs):
        assert kwargs == {}
        return [{"id": 1}, {"id": 2}]

    monkeypatch.setattr(suites, "load", fake_load)
    assert [i["id"] for i in _items(Args("gnad10"))] == [1, 2]
