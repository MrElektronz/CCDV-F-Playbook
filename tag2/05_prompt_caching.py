"""Prompt Caching: Gleicher Text, zwei Positionen für den Breakpoint.

Der Cache vergleicht den exakten Anfang des Requests (tools, system, messages)
bis zum Breakpoint. Bei Haiku 5.5 muss dieser Anfang mindestens 512 Tokens lang sein.

Doku: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
"""
import uuid

import anthropic

client = anthropic.Anthropic()
CACHE = {"type": "ephemeral"}  # lebt 5 Minuten

REGELN = "\n".join(
    f"Regel {i}: Beantworte Anfragen der Kategorie {i} freundlich, kurz und auf Deutsch."
    for i in range(1, 81)
)
FRAGEN = ["Was ist Regel 3?", "Was ist Regel 7?", "Was ist Regel 9?"]


def teste(name: str, breakpoint_nach_frage: bool):
    # Die ID sorgt dafür, dass kein Cache aus einem früheren Lauf stört.
    system_block = {"type": "text", "text": f"Test {uuid.uuid4()}\n{REGELN}"}
    if not breakpoint_nach_frage:
        system_block["cache_control"] = CACHE

    print(f"\n--- {name} ---")
    for frage in FRAGEN:
        frage_block = {"type": "text", "text": frage}
        if breakpoint_nach_frage:
            frage_block["cache_control"] = CACHE

        usage = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=100,
            thinking={"type": "disabled"},
            system=[system_block],
            messages=[{"role": "user", "content": [frage_block]}],
        ).usage

        geschrieben = usage.cache_creation_input_tokens or 0
        gelesen = usage.cache_read_input_tokens or 0
        # Schreiben kostet das 1,25-Fache, Lesen bei Haiku 5.5 das 0,1-Fache.
        kosten = usage.input_tokens + 1.25 * geschrieben + 0.1 * gelesen
        print(
            f"normal={usage.input_tokens:5} geschrieben={geschrieben:5} "
            f"gelesen={gelesen:5} | kostet wie {kosten:6.0f} normale Tokens"
        )


teste("Falsch: Breakpoint nach der Frage", breakpoint_nach_frage=True)
teste("Richtig: Breakpoint nach dem System-Prompt", breakpoint_nach_frage=False)
