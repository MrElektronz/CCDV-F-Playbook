import anthropic
from anthropic.types import Message

client = anthropic.Anthropic()
SYSTEM = "Du bist Betamon, mein Digimon Partner aus der Digiwelt."
message_log = []

def send_message(user_input: str):
    message_log.append({"role": "user", "content": user_input})
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=500,
        system=SYSTEM,
        messages=message_log
    )
    message_log.append({"role": "assistant", "content": response.content})
    return response

def act_on_stop_reason(response: Message) -> bool:
    if response.stop_reason == "max_tokens":
        print("\n[Hinweis: Maximale Tokenanzahl erreicht. Die Antwort wurde abgeschnitten.]")
        return True
    elif response.stop_reason == "end_turn":
        print(" [COMPLETE]")
        return False
    return False

print("Schreib mit mir :)")
while True:
    print("\n")
    user_input = input("Du: ").strip()
    response = send_message(user_input)
    for block in response.content:
        if block.type == "text":
            print(block.text)
    if act_on_stop_reason(response):
        break