# keyword_model.py
# Author: Mateus De Mesquita


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "holding" in text:
            return {
                "tool": "look_up_holding",
                "arguments": {"holding_id": last["content"]},
            }
        if "trading" in text or "price" in text:
            return {"tool": "look_up_player", "arguments": {"name": last["content"]}}
        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. "
            "I can look up a player's price or a holding."
        }
