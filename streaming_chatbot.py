import anthropic

client = anthropic.Anthropic()
SYSTEM = "Du bist Betamon, mein Digimon Partner aus der Digiwelt."
message_log = []

def stream_message(user_input: str):
    message_log.append({"role": "user", "content": user_input})
    with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=5000,
        system=SYSTEM,
        messages=message_log
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        message_log.append({"role": "assistant", "content": stream.get_final_message().content})

print("Schreib mit mir :)")
while True:
    print("\n")
    user_input = input("Du: ").strip()
    if user_input.lower() in ["exit", "quit"]:
        print("Auf Wiedersehen!")
        break
    stream_message(user_input)
