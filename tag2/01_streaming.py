"""Streaming: Welche Events kommen, und woran erkennt man das echte Ende?

Doku: https://platform.claude.com/docs/en/build-with-claude/streaming
"""
import anthropic

client = anthropic.Anthropic()


def stream_antwort(frage: str, max_tokens: int):
    stop_reason = None
    fertig = False

    with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=max_tokens,
        # Haiku 5.5 denkt sonst von sich aus nach, und das zählt in max_tokens.
        thinking={"type": "disabled"},
        messages=[{"role": "user", "content": frage}],
    ) as stream:
        for event in stream:
            if event.type == "content_block_delta" and event.delta.type == "text_delta":
                print(event.delta.text, end="", flush=True)
            elif event.type == "content_block_stop":
                # Nur EIN Block ist zu Ende, nicht die ganze Nachricht.
                print("\n[content_block_stop]")
            elif event.type == "message_delta":
                # Hier steht, warum Claude aufgehört hat.
                stop_reason = event.delta.stop_reason
                print(f"[message_delta] stop_reason={stop_reason}")
            elif event.type == "message_stop":
                fertig = True
                print("[message_stop]")

    if not fertig:
        print("FEHLER: Der Stream ist vor message_stop abgebrochen.")
    elif stop_reason == "max_tokens":
        print("ACHTUNG: Die Antwort ist abgeschnitten.")
    else:
        print("OK: Die Antwort ist vollständig.")


FRAGE = "Erkläre in drei Sätzen, was ein Token ist."

print("--- Genug Platz ---")
stream_antwort(FRAGE, max_tokens=500)

print("\n--- Zu wenig Platz ---")
stream_antwort(FRAGE, max_tokens=20)
