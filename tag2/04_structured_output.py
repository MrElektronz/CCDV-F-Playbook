"""Structured Output: JSON nach Schema, und trotzdem prüfen, bevor man es benutzt.

Doku: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
"""
from typing import Literal

import anthropic
from pydantic import BaseModel, Field, ValidationError

client = anthropic.Anthropic()


class Ticket(BaseModel):
    kategorie: Literal["lieferung", "rechnung", "sonstiges"]
    bestellnummer: str | None
    # Den Wertebereich garantiert die API nicht. Pydantic prüft ihn bei uns.
    dringlichkeit: int = Field(ge=1, le=5, description="1 = niedrig, 5 = hoch")


def lies_ticket(text: str, max_tokens: int = 500) -> Ticket | None:
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=max_tokens,
        thinking={"type": "disabled"},
        messages=[{"role": "user", "content": f"Ordne dieses Ticket ein:\n{text}"}],
        output_config={
            "format": {"type": "json_schema", "schema": anthropic.transform_schema(Ticket)}
        },
    )

    # 1. Erst stop_reason prüfen: Abgeschnittenes JSON ist kaputtes JSON.
    if response.stop_reason != "end_turn":
        print(f"Nicht verwendbar, stop_reason={response.stop_reason}")
        return None

    # 2. Dann validieren.
    roh = "".join(block.text for block in response.content if block.type == "text")
    try:
        return Ticket.model_validate_json(roh)
    except ValidationError as fehler:
        print("Passt nicht zum Modell:", fehler)
        return None


TICKET = "Meine Bestellung A-1001 ist seit zwei Wochen nicht da! Ich brauche sie morgen!"

print("--- Normal ---")
print(lies_ticket(TICKET))

print("\n--- Abgeschnitten ---")
print(lies_ticket(TICKET, max_tokens=5))
