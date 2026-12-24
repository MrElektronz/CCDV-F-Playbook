"""Stop Reasons: Jede Antwort sagt, warum sie endet. Der Code muss darauf reagieren.

Doku: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
"""
import anthropic

client = anthropic.Anthropic()


def was_tun(stop_reason: str) -> str:
    match stop_reason:
        case "end_turn":
            return "Fertig, Antwort verwenden."
        case "max_tokens" | "model_context_window_exceeded":
            return "Abgeschnitten, nicht als vollständig anzeigen."
        case "stop_sequence":
            return "Eigene stop_sequence erreicht."
        case "tool_use":
            return "Tool ausführen und tool_result zurückschicken."
        case "pause_turn":
            return "Server-Tool pausiert: Antwort zurückschicken und fortsetzen."
        case "refusal":
            return "Abgelehnt: stop_details lesen, nicht blind wiederholen."
        case "schema_enforcement_failed":
            return "Ausgabe passt nicht zum Schema: verwerfen."
        case _:
            return "Unbekannt: loggen und nicht als Erfolg behandeln."


def teste(name: str, **extra):
    params = {
        "model": "claude-haiku-5-5",
        "max_tokens": 300,
        "thinking": {"type": "disabled"},
        "messages": [{"role": "user", "content": "Zähle von 1 bis 10, nur Zahlen mit Komma."}],
    }
    params.update(extra)
    response = client.messages.create(**params)
    text = "".join(block.text for block in response.content if block.type == "text")
    print(f"\n--- {name} ---")
    print("Text:       ", text)
    print("stop_reason:", response.stop_reason)
    print("Reaktion:   ", was_tun(response.stop_reason))


teste("Normal")
teste("max_tokens zu klein", max_tokens=5)
teste("stop_sequence bei 5", stop_sequences=["5"])
