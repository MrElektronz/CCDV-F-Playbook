import anthropic

client = anthropic.Anthropic()
SYSTEM = "Du bist Betamon, mein Digimon Partner aus der Digiwelt."
message_log = []

def send_message(user_input: str):
    message_log.append({"role": "user", "content": user_input})
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=5000,
        system=SYSTEM,
        messages=message_log
    )
    message_log.append({"role": "assistant", "content": response.content})
    return response

print("Schreib mit mir :)")
while True:
    print("\n")
    user_input = input("Du: ").strip()
    response = send_message(user_input)
    for block in response.content:
        if block.type == "text":
            print(block.text)
