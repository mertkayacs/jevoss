import jevoss.suites as suites


def test_jevbench_normalizes_noul_and_choice_rows(monkeypatch):
    seen_urls = []
    rows = [
        {
            "id": "jb-1",
            "state": "Request with approval flag.",
            "family": "policy",
            "question": {"type": "noul", "instructions": "Approve?"},
            "expected": True,
            "gold_probs": {"True": 0.85, "False": 0.15},
        },
        {
            "id": "jb-2",
            "state": "Ticket priority triage.",
            "family": "triage",
            "question": {"type": "choice", "instructions": "Priority?", "criteria": {"low": None, "high": None}},
            "expected": "high",
            "gold_probs": {"low": 0.2, "high": 0.8},
        },
    ]

    def fake_jsonl(url):
        seen_urls.append(url)
        return iter(rows)

    monkeypatch.setattr(suites, "_jsonl", fake_jsonl)
    items = list(suites.jevbench("hard"))

    assert seen_urls == [f"{suites.INTERN}/jevbench/hard.jsonl"]
    assert items == [
        {
            "id": "jb-1",
            "lang": "en",
            "state": "Request with approval flag.",
            "questions": {"q": {"type": "noul", "instructions": "Approve?"}},
            "targets": {"q": {"label": "yes", "dist": {"yes": 0.85, "no": 0.15}}},
            "tags": ["tier:hard", "family:policy"],
        },
        {
            "id": "jb-2",
            "lang": "en",
            "state": "Ticket priority triage.",
            "questions": {"q": {"type": "choice", "instructions": "Priority?", "criteria": {"low": None, "high": None}}},
            "targets": {"q": {"label": "high", "dist": {"low": 0.2, "high": 0.8}}},
            "tags": ["tier:hard", "family:triage"],
        },
    ]


def test_intern_canonical_normalizes_choice_and_noul_targets(monkeypatch):
    seen_urls = []
    rows = [
        {
            "id": "ic-1",
            "state": {"prompt": "Classify and flag safety."},
            "questions": {
                "topic": {"type": "choice", "instructions": "Topic?", "criteria": {"news": None, "tech": None}},
                "safe": {"type": "noul", "instructions": "Safe?"},
                "escalate": {"type": "noul", "instructions": "Escalate?"},
            },
            "targets": {
                "topic": {"label": "tech"},
                "safe": {"label": 1},
                "escalate": {"label": "false"},
            },
        }
    ]

    def fake_jsonl(url):
        seen_urls.append(url)
        return iter(rows)

    monkeypatch.setattr(suites, "_jsonl", fake_jsonl)
    items = list(suites.intern_canonical("wildjailbreak"))

    assert seen_urls == [f"{suites.INTERN}/wildjailbreak/test.jsonl"]
    assert items == [
        {
            "id": "ic-1",
            "lang": "en",
            "state": {"prompt": "Classify and flag safety."},
            "questions": rows[0]["questions"],
            "targets": {
                "topic": {"label": "tech"},
                "safe": {"label": "yes"},
                "escalate": {"label": "no"},
            },
            "tags": ["suite:wildjailbreak"],
        }
    ]
