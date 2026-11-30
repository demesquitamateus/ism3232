import database
from tools import HardwoodTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return HardwoodTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_holding_id_is_found_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    question = "How many shares are in holding H100?"
    reply = tools.run("look_up_holding", {"holding_id": question}, customer(question))
    assert reply == "Holding H100 is 10 shares of Stephen Curry."


def test_player_is_found_by_last_name(tmp_path):
    tools = make_tools(tmp_path)
    question = "What is Curry trading at?"
    reply = tools.run("look_up_player", {"name": question}, customer(question))
    assert "Stephen Curry (guard) is trading at $142.50 a share" in reply
    assert "400 shares available" in reply


def test_position_change_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Please change holding H100 to 15 shares")
    arguments = {"holding_id": "H100", "new_shares": "15"}
    reply = tools.run("request_position_change", arguments, history)
    assert reply == "Request 1 was sent to staff. The holding has not changed yet."
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_holding(tools.db_file, "H100")["shares"] == 10


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("hi"))
    assert reply == "There is no tool named delete_everything."


def test_missing_holding_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_holding", {}, customer("hi"))
    assert reply == "The holding ID is missing. Ask the customer for it."


def test_made_up_holding_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_holding", {"holding_id": "H101"}, customer("Where is H100?")
    )
    assert "has not given that holding ID" in reply


def test_a_typo_holding_id_does_not_count_as_typed(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Change holding H1000 to 15 shares")
    lookup = tools.run("look_up_holding", {"holding_id": "H100"}, history)
    change = {"holding_id": "H100", "new_shares": "15"}
    filed = tools.run("request_position_change", change, history)
    assert "has not given that holding ID" in lookup
    assert "has not given that holding ID" in filed
    assert database.waiting_requests(tools.db_file) == []


def test_a_share_count_that_is_not_a_number_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Change H100 to lots of shares")
    arguments = {"holding_id": "H100", "new_shares": "lots"}
    reply = tools.run("request_position_change", arguments, history)
    assert reply == "The new share count must be a whole number, like 15."
    assert database.waiting_requests(tools.db_file) == []


def test_check_request_reports_what_staff_decided(tmp_path):
    tools = make_tools(tmp_path)
    database.add_change_request(tools.db_file, "H100", "15")
    history = customer("What happened to request 1?")
    waiting = tools.run("check_request", {"number": "1"}, history)
    database.reject_request(tools.db_file, 1)
    decided = tools.run("check_request", {"number": "1"}, history)
    assert waiting == "Request 1 for holding H100 is waiting for staff."
    assert decided == "Request 1 for holding H100 was rejected."
