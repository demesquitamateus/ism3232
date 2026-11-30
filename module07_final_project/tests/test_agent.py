import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import HardwoodTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Dunk", "Be friendly.", HardwoodTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_holding", {"holding_id": "H101"}),
            {"text": "You hold 5 shares of Nikola Jokic."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("How many shares are in holding H101?")
    assert bot.history[1]["content"] == "Holding H101 is 5 shares of Nikola Jokic."


def test_made_up_share_count_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_position_change",
                {"holding_id": "H102", "new_shares": "99"},
            ),
            {"text": "How many shares do you want?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change holding H102")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_keyword_model_answers_when_ollama_is_off(tmp_path):
    bot = make_bot(tmp_path, FallbackModel(SilentModel(), KeywordModel()))
    reply = bot.respond("What is Curry trading at?")
    assert "Stephen Curry" in reply
