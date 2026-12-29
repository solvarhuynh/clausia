import json

import pytest

from clausia.assistant.router import Route, RouteRequest, build_messages
from clausia.training.chat_data import Example, drop_leaks, mask_prompt, split_groups, to_messages


def example(group, message, action="review"):
    return Example(group, RouteRequest(message, [], "en"), Route(action=action))


EXAMPLES = [example(f"g{i}", f"câu {i} cách {j}") for i in range(100) for j in range(3)]


def test_groups_never_cross_the_split():
    train, validation = split_groups(EXAMPLES)
    assert len(train) + len(validation) == len(EXAMPLES)
    assert not {e.group for e in train} & {e.group for e in validation}
    assert 0.1 < len(validation) / len(EXAMPLES) < 0.3


def test_adding_data_does_not_move_old_groups():
    before = {e.group for e in split_groups(EXAMPLES)[1]}
    grown = [example(f"new{i}", "câu mới") for i in range(50)] + EXAMPLES[::-1]
    after = {e.group for e in split_groups(grown)[1]}
    assert before == {g for g in after if not g.startswith("new")}


def test_leaks_ignore_case_and_punctuation():
    kept = drop_leaks(
        [example("a", "Rà soát hợp đồng giúp tôi!"), example("b", "Có rủi ro nào không?")],
        ["rà soát hợp đồng giúp tôi"],
    )
    assert [e.group for e in kept] == ["b"]


def test_messages_match_what_runs_in_production():
    item = example("a", "Tìm bảo mật", "search")
    messages = to_messages(item)
    assert messages[:-1] == build_messages(item.request)
    assert messages[-1]["role"] == "assistant"
    assert json.loads(messages[-1]["content"]) == item.route.model_dump()


def test_only_the_answer_counts_towards_the_loss():
    assert mask_prompt([5, 6, 7], [5, 6, 7, 8, 9]) == [-100, -100, -100, 8, 9]


@pytest.mark.parametrize(("prompt", "full"), [([5, 6], [5, 7, 8]), ([5, 6], [5]), ([5], [5])])
def test_broken_template_is_reported(prompt, full):
    with pytest.raises(ValueError):
        mask_prompt(prompt, full)
