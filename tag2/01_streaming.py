"""Streaming: Which events arrive, and how do you recognize the real end?

Docs: https://platform.claude.com/docs/en/build-with-claude/streaming
"""
import anthropic

client = anthropic.Anthropic()


def stream_answer(question: str, max_tokens: int):
    stop_reason = None
    finished = False

    with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=max_tokens,
        # Otherwise Haiku 5.5 thinks on its own, and that counts toward max_tokens.
        thinking={"type": "disabled"},
        messages=[{"role": "user", "content": question}],
    ) as stream:
        for event in stream:
            if event.type == "content_block_delta" and event.delta.type == "text_delta":
                print(event.delta.text, end="", flush=True)
            elif event.type == "content_block_stop":
                # Only ONE block has ended, not the whole message.
                print("\n[content_block_stop]")
            elif event.type == "message_delta":
                # This tells us why Claude stopped.
                stop_reason = event.delta.stop_reason
                print(f"[message_delta] stop_reason={stop_reason}")
            elif event.type == "message_stop":
                finished = True
                print("[message_stop]")

    if not finished:
        print("ERROR: The stream broke off before message_stop.")
    elif stop_reason == "max_tokens":
        print("WARNING: The answer is truncated.")
    else:
        print("OK: The answer is complete.")


QUESTION = "Explain in three sentences what a token is."

print("--- Enough room ---")
stream_answer(QUESTION, max_tokens=500)

print("\n--- Not enough room ---")
stream_answer(QUESTION, max_tokens=20)
