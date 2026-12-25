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
