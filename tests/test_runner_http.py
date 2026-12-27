import io
import json
import urllib.error

import pytest

from jevoss import runner
from jevoss.runner import http_predictor

BASE_URL = "https://example.test"
URL = f"{BASE_URL}/v1/systemone"
REQ = {"state": "s", "questions": {}}


def http_error(code):
    return urllib.error.HTTPError(URL, code, f"HTTP {code}", {}, None)


def json_response(payload):
    return io.BytesIO(json.dumps(payload).encode())


def patch_http(monkeypatch, outcomes):
    attempts, sleeps = [], []
    pending = iter(outcomes)

    def fake_urlopen(req, timeout=None):
        attempts.append((req, timeout))
        outcome = next(pending)
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome

    monkeypatch.setattr(runner.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(runner.time, "sleep", sleeps.append)
    return attempts, sleeps


@pytest.mark.parametrize("code", [429, 500, 502, 503, 529])
def test_retryable_status_recovers(monkeypatch, code):
    payload = {"answers": {"q": {"type": "noul", "noul": 0.5}}}
    attempts, sleeps = patch_http(monkeypatch, [http_error(code), json_response(payload)])
    assert http_predictor(BASE_URL)(REQ) == payload
    assert len(attempts) == 2 and sleeps == [1]


@pytest.mark.parametrize("code", [400, 401, 404, 422])
def test_non_retryable_status_raises(monkeypatch, code):
    err = http_error(code)
    attempts, sleeps = patch_http(monkeypatch, [err])
    with pytest.raises(urllib.error.HTTPError) as exc:
        http_predictor(BASE_URL)(REQ)
    assert exc.value is err and len(attempts) == 1 and sleeps == []


@pytest.mark.parametrize("err_cls", [urllib.error.URLError, TimeoutError])
def test_connection_failures_exhaust_retries(monkeypatch, err_cls):
    err = err_cls("down")
    attempts, sleeps = patch_http(monkeypatch, [err] * 5)
    with pytest.raises(err_cls) as exc:
        http_predictor(BASE_URL)(REQ)
    assert exc.value is err and len(attempts) == 5 and sleeps == [1, 2, 4, 8]


def test_retryable_status_exhausts_retries(monkeypatch):
    err = http_error(503)
    attempts, sleeps = patch_http(monkeypatch, [err] * 5)
    with pytest.raises(urllib.error.HTTPError) as exc:
        http_predictor(BASE_URL)(REQ)
    assert exc.value is err and exc.value.code == 503
    assert len(attempts) == 5 and sleeps == [1, 2, 4, 8]


def test_request_fields(monkeypatch):
    attempts, sleeps = patch_http(monkeypatch, [json_response({"ok": 1}), json_response({"ok": 2})])
    predict = http_predictor(BASE_URL + "/", api_key="secret", timeout=17)
    predict(REQ)
    predict({**REQ, "model": "custom"})
    assert len(attempts) == 2 and sleeps == []
    (req1, timeout1), (req2, timeout2) = attempts
    headers = {k.lower(): v for k, v in req1.header_items()}
    assert req1.full_url == URL and req1.get_method() == "POST"
    assert headers["authorization"] == "Bearer secret" and headers["content-type"] == "application/json"
    assert json.loads(req1.data) == {**REQ, "model": "jev-latest"}
    assert json.loads(req2.data) == {**REQ, "model": "custom"}
    assert timeout1 == 17 and timeout2 == 17
