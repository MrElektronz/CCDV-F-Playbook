import anthropic

client = anthropic.Anthropic()
message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1000,
    messages=[{"role": "user", "content": "Erkläre stop_reason in zwei Sätzen."}],
)
for block in message.content:
    if block.type == "text":
        print(block.text)
print(message.stop_reason, message.usage)