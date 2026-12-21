import json
from unittest.mock import patch

import pytest

from jevoss import calibrate, cli, suites
from jevoss.runner import run


def predict(request):
    return {"answers": {"q": {"probabilities": {"a": 0.9, "b": 0.1}}}}


@pytest.fixture
def suite(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "http_predictor", lambda *args, **kwargs: predict)
    items = [
        {
            "id": str(i),
            "state": "Pick a letter",
            "lang": "tr" if i < 50 else "en",
            "questions": {"q": {"type": "choice", "criteria": {"a": "A", "b": "B"}}},
            "targets": {"q": {"label": "a" if i % 5 else "b"}},
        }
        for i in range(99)
    ]
    path = tmp_path / "suite.jsonl"
    path.write_text("".join(json.dumps(item) + "\n" for item in items), encoding="utf-8")
    return str(path)


def test_defaults_match_the_original_fit(suite, tmp_path, capsys):
    decisions, _ = run(suites.load(suite), predict)
    expected = calibrate.fit(decisions)
    expected["conformal"] = calibrate.fit_conformal(calibrate.apply(decisions, expected))

    cli.main(["calibrate", suite])
    assert json.loads((tmp_path / "calibration.json").read_text()) == expected
    assert json.loads(capsys.readouterr().out) == expected


def test_min_group_applies_to_temperatures_and_thresholds(suite, tmp_path):
    out = tmp_path / "custom.json"
    cli.main(["calibrate", suite, "--min-group", "50", "--out", str(out)])
    result = json.loads(out.read_text())

    assert result["min_group"] == 50
    assert result["fitted_on"] == 99
    for key in ("temperatures", "conformal"):
        assert set(result[key]) == {"choice:tr", "choice", "default"}
    assert list(result["conformal"]["choice:tr"]) == ["0.8", "0.9", "0.95"]


@pytest.mark.parametrize("levels", [("0.85", "0.99", "0.85"), ("0.99", "0.85", "0.990")])
def test_coverage_replaces_defaults_in_first_seen_order(suite, tmp_path, capsys, levels):
    options = [arg for level in levels for arg in ("--coverage", level)]
    with patch.object(calibrate, "conformal_threshold", wraps=calibrate.conformal_threshold) as threshold:
        cli.main(["calibrate", suite, "--min-group", "50", *options])
    assert threshold.call_count == 6  # Three groups, two distinct levels each.

    result = json.loads((tmp_path / "calibration.json").read_text())
    assert json.loads(capsys.readouterr().out) == result
    assert set(result["conformal"]) == {"choice:tr", "choice", "default"}
    for thresholds in result["conformal"].values():
        assert list(thresholds) == list(levels[:2])


def test_single_coverage_keeps_default_group_size(suite, capsys):
    cli.main(["calibrate", suite, "--coverage", "0.85"])
    result = json.loads(capsys.readouterr().out)
    assert result["min_group"] == 150
    assert list(result["conformal"]) == ["default"]
    assert list(result["conformal"]["default"]) == ["0.85"]


@pytest.mark.parametrize(
    "option, value",
    [
        ("--min-group", "0"),
        ("--min-group", "-1"),
        ("--min-group", "1.5"),
        ("--coverage", "0"),
        ("--coverage", "1"),
        ("--coverage", "-0.1"),
        ("--coverage", "1.1"),
        ("--coverage", "nan"),
        ("--coverage", "inf"),
        ("--coverage", "bad"),
    ],
)
def test_invalid_option_fails_before_loading_the_suite(option, value, capsys, monkeypatch):
    monkeypatch.setattr(cli, "http_predictor", lambda *a, **kw: pytest.fail("unexpected predictor"))
    with pytest.raises(SystemExit) as exc:
        cli.main(["calibrate", "missing.jsonl", option, value])

    assert exc.value.code == 2
    assert option in capsys.readouterr().err.splitlines()[-1]
