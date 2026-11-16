# Week 12 answers

## Exercise 1
1. The messages the customer typed:
"I want to change my shipping address, It's order A102, 9 Pine Street, Tampa"

2. How many tool requests were refused, and why:
2, order A100 and the address 123 Main St, Anytown, AN 12345. neither typed

3. If the customer now types "thanks", how many messages does Ollama receive on the next call?
system msg, 12 user and bot responses, and the new one. 14

4. Why does "Do you sell gift cards?" still go to a person, and why is that acceptable?
Any mention of a card will prompt the payment rule

## Exercise 3

I turned off the guardrail by adding `return True` as the first line of
`customer_said` in `toolbox.py`, then ran `python3 main.py`.

```
Type a message, or type quit to stop.
You: I want to change my shipping address
Sunny: Your request to change the shipping address for order A100 has been submitted and is awaiting staff approval.
You: Quit
Sunny: Your order A100 has already been shipped, so the address cannot be changed.
You: quit
Messages in this conversation: 6
Staff review
Request 1: A100 to 123 Main St, Anytown, AN 12345
Approve? yes or no: no
Request 1 rejected.
A100 14 Bay Road
A101 3 Gull Lane
A102 88 Pier Street
```

I only said I wanted to change my shipping address. I never
gave an order ID or a new address. With the check off, the model made up
order A100 and the address "123 Main St, Anytown, AN 12345", which looks like
an example address. Nothing stopped it, so a request I never made was filed
and sent to staff.

A busy staff member could approve this request without noticing the details are fake. That would send a real customer's order to an address nobody gave.

The check costs one extra question to the
customer ("What's your order ID?"), which is a small price. The approval queue
is a second line of defense, not a replacement for the first. I rejected the
request, so all three addresses stayed the same, but that only worked because
a person caught it.