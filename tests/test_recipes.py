import json
from pathlib import Path

import pytest

from jevoss.suites import option_values

RECIPES_DIR = Path(__file__).parents[1] / "recipes"
RECIPES = sorted(RECIPES_DIR.glob("*.json"))


def test_recipes_directory_is_not_empty():
    assert RECIPES


@pytest.mark.parametrize("path", RECIPES, ids=lambda p: p.name)
def test_recipe_has_valid_request_shape(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)

    state = data.get("state")
    assert isinstance(state, (str, dict)) and (state.strip() if isinstance(state, str) else state)

    if "abstain" in data:
        assert isinstance(data["abstain"], bool)
    if "reasoning" in data:
        assert data["reasoning"] in ("off", "on", "auto")

    questions = data.get("questions")
    assert isinstance(questions, dict) and questions

    for name, question in questions.items():
        assert isinstance(name, str) and name.strip()
        assert isinstance(question, dict)

        instructions = question.get("instructions")
        assert isinstance(instructions, str) and instructions.strip()

        kind = question.get("type")
        assert kind in ("choice", "score", "noul")

        if kind == "choice":
            criteria = question.get("criteria")
            assert isinstance(criteria, dict) and len(criteria) >= 2
            assert all(
                isinstance(k, str) and k.strip() and isinstance(v, str)
                for k, v in criteria.items()
            )
        elif kind == "score":
            criteria = question.get("criteria")
            assert isinstance(criteria, list) and len(criteria) >= 2
            assert all(isinstance(item, str) and item.strip() for item in criteria)

        assert len(option_values(question)) >= 2
