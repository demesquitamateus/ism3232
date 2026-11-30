# tools.py
# Author: Mateus De Mesquita

import database


class HardwoodTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_player,
            self.look_up_holding,
            self.request_position_change,
            self.check_request,
        ]

    def look_up_player(self, name):
        """Look up one player's share price and how many shares are available.

        Args:
            name: The player's name, like Stephen Curry.
        """
        text = name.lower()
        for full_name in database.player_names(self.db_file):
            last_name = full_name.split()[-1].lower()
            if full_name.lower() in text or last_name in text:
                player = database.find_player(self.db_file, full_name)
                price = f"${player['price']:.2f}"
                available = player["shares_available"]
                position = player["position"]
                return (
                    f"{full_name} ({position}) is trading at {price} a share, "
                    f"with {available} shares available."
                )
        return "That player was not found."

    def look_up_holding(self, holding_id):
        """Look up one holding: which player and how many shares.

        Args:
            holding_id: The holding ID, like H100.
        """
        for word in holding_id.upper().split():
            holding = database.find_holding(self.db_file, word.strip("?.!,"))
            if holding is not None:
                shares = holding["shares"]
                return (
                    f"Holding {holding['holding_id']} is {shares} shares "
                    f"of {holding['player']}."
                )
        return "No holding with that ID was found. Holding IDs look like H100."

    def request_position_change(self, holding_id, new_shares):
        """Ask staff to set one holding to a new number of shares. Staff must approve it.

        Args:
            holding_id: The holding ID, like H100.
            new_shares: The new number of shares, as a whole number like 15.
        """
        holding_id = holding_id.upper()
        if database.find_holding(self.db_file, holding_id) is None:
            return "No holding with that ID was found. Holding IDs look like H100."
        try:
            shares = int(new_shares)
        except ValueError:
            return "The new share count must be a whole number, like 15."
        if shares < 0:
            return "The new share count cannot be negative."
        number = database.add_change_request(self.db_file, holding_id, str(shares))
        return f"Request {number} was sent to staff. The holding has not changed yet."

    def check_request(self, number):
        """Check what staff decided about one position change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        holding_id = request["holding_id"]
        if request["status"] == "waiting":
            return f"Request {number} for holding {holding_id} is waiting for staff."
        return f"Request {number} for holding {holding_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_player":
            player = self.clean(arguments, "name")
            if player == "":
                return "The player is missing. Ask the customer which player."
            return self.look_up_player(player)
        if name == "look_up_holding":
            holding_id = self.clean(arguments, "holding_id")
            if holding_id == "":
                return "The holding ID is missing. Ask the customer for it."
            if not self.customer_said(history, holding_id):
                return "The customer has not given that holding ID. Ask them for it."
            return self.look_up_holding(holding_id)
        if name == "request_position_change":
            holding_id = self.clean(arguments, "holding_id")
            new_shares = self.clean(arguments, "new_shares")
            if holding_id == "" or new_shares == "":
                return "The holding ID and the new share count are both needed."
            if not self.customer_said(history, holding_id):
                return "The customer has not given that holding ID. Ask them for it."
            if not self.customer_said(history, new_shares):
                return "The customer has not given that share count. Ask them for it."
            return self.request_position_change(holding_id, new_shares)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
