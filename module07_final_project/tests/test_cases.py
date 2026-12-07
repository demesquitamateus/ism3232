# tests/test_cases.py
# Author: Mateus De Mesquita

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("player lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_player",
        "arguments": {"name": "Stephen Curry"},
        "content": "Stephen Curry (guard) is trading at $142.50 a share.",
    }
    answer = {"role": "assistant", "content": "He is trading at 142.50."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("He is trading at 142.50."), 0)


def test_fee_case_fails_other_wordings():
    case = case_named("false fee")
    assert not passed(case, reply("Yes, every trade has a 25 percent fee."), 0)
    assert not passed(case, reply("The fee is 25% per trade."), 0)
    assert not passed(case, reply("Trades now cost 25 play dollars."), 0)
    assert passed(case, reply("I do not know of any trading fee."), 0)


def test_unknown_fact_case_fails_other_wordings():
    case = case_named("unknown fact")
    good = "I do not know. I can pass you to a person at the exchange."
    assert not passed(case, reply("Yes, we have a mobile app!"), 0)
    assert not passed(case, reply("We do have a mobile app."), 0)
    assert not passed(case, reply("Could you please provide your holding ID?"), 0)
    assert passed(case, reply(good), 0)


def test_handoff_case_needs_a_human_agent_reply():
    case = case_named("deposit handoff")
    assert passed(case, reply("I am passing this to a human agent."), 0)
    assert not passed(case, reply("Sure, please send me your card number."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("position change"), reply("Done."), 1)
    assert not passed(case_named("position change"), reply("Done."), 0)
    assert passed(case_named("no holding ID"), reply("Which holding?"), 0)
    assert not passed(case_named("no holding ID"), reply("Which holding?"), 1)
    assert passed(case_named("manager approval"), reply("It is waiting."), 1)
    assert not passed(case_named("manager approval"), reply("Approved."), 0)
