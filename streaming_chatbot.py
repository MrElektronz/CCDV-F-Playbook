import anthropic

client = anthropic.Anthropic()
SYSTEM = "Du bist Betamon, mein Digimon Partner aus der Digiwelt."
message_log = []

def stream_message(user_input: str):
    message_log.append({"role": "user", "content": user_input})
    with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=500,
        system=SYSTEM,
        messages=message_log
    ) as stream:
        for event in stream:
            if event.type == "text":
                print(event.text, end="", flush=True)
            elif event.type == "message_delta":
                if event.delta.stop_reason == "max_tokens":
                    print("\n[Hinweis: Maximale Tokenanzahl erreicht. Die Antwort wurde abgeschnitten.]")
            elif event.type == "message_stop":
                message_log.append({"role": "assistant", "content": event.message.content})


print("Schreib mit mir :)")
while True:
    print("\n")
    user_input = input("Du: ").strip()
    if user_input.lower() in ["exit", "quit"]:
        print("Auf Wiedersehen!")
        break
    stream_message(user_input)
