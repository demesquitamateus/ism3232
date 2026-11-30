# main.py
# Author: Mateus De Mesquita

from agent import SupportChatbot
from database import (
    all_holdings,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import HardwoodTools

create_tables(DB_FILE)
bot = SupportChatbot(
    "Dunk", INSTRUCTIONS, HardwoodTools(DB_FILE), OllamaModel(MODEL_NAME)
)

print("Type a message, or type quit to stop.")
user_message = input("You: ")
while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")
for request in waiting_requests(DB_FILE):
    number = request["number"]
    print(f"Request {number}: {request['holding_id']} to {request['new_value']} shares")
    answer = input("Approve? yes or no: ")
    if answer == "yes":
        print(approve_request(DB_FILE, number))
    elif answer == "no":
        print(reject_request(DB_FILE, number))
    else:
        print(f"Request {number} is still waiting.")

for holding in all_holdings(DB_FILE):
    print(holding["holding_id"], holding["player"], holding["shares"])
