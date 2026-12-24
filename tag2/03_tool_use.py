"""Tool Use: Claude führt nichts selbst aus. Claude bittet, unser Code handelt.

Doku: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
"""
import anthropic

client = anthropic.Anthropic()
MAX_RUNDEN = 5  # Bremse, damit der Loop nie endlos läuft

BESTELLUNGEN = {
    "A-1001": "versendet, Ankunft morgen",
    "A-1002": "in Bearbeitung",
}

TOOLS = [
    {
        "name": "get_order_status",
        "description": (
            "Liefert den Status einer Bestellung. order_id ist die Bestellnummer "
            "(Buchstabe, Bindestrich, vier Ziffern, z. B. 'A-1001'), nicht der Kundenname. "
            "Fehlt die Bestellnummer, frage den Kunden danach."
        ),
        "strict": True,  # Eingaben müssen zum Schema passen
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Bestellnummer, z. B. 'A-1001'"}
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
    }
]


def tool_ausfuehren(name: str, eingabe: dict) -> tuple[str, bool]:
    """Gibt (Ergebnis, ist_fehler) zurück."""
    if name != "get_order_status":
        return f"Unbekanntes Tool: {name}", True
    order_id = eingabe["order_id"]
    if order_id not in BESTELLUNGEN:
        return f"Keine Bestellung '{order_id}'. Erwartetes Format: 'A-1001'.", True
    return BESTELLUNGEN[order_id], False


def frage_agent(frage: str) -> str:
    messages = [{"role": "user", "content": frage}]

    for runde in range(1, MAX_RUNDEN + 1):
        response = client.messages.create(
            model="claude-haiku-5-5", max_tokens=1000, tools=TOOLS, messages=messages
        )
        print(f"[Runde {runde}] stop_reason={response.stop_reason}")

        if response.stop_reason != "tool_use":
            return "".join(block.text for block in response.content if block.type == "text")

        # 1. Antwort von Claude unverändert in den Verlauf
        messages.append({"role": "assistant", "content": response.content})

        # 2. Alle Ergebnisse zusammen in EINER user-Nachricht
        ergebnisse = []
        for block in response.content:
            if block.type == "tool_use":
                inhalt, ist_fehler = tool_ausfuehren(block.name, block.input)
                print(f"  {block.name}({block.input}) = {inhalt} (Fehler: {ist_fehler})")
                ergebnisse.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": inhalt,
                        "is_error": ist_fehler,
                    }
                )
        messages.append({"role": "user", "content": ergebnisse})

    return "Abgebrochen: zu viele Runden."


for frage in [
    "Wo sind meine Bestellungen A-1001 und A-9999?",
    "Hier ist Kevin. Wo ist meine Bestellung?",
]:
    print(f"\nFrage: {frage}")
    print("Antwort:", frage_agent(frage))
