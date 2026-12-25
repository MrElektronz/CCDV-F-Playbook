"""Structured output: JSON that follows a schema, and still validate it before use.

Docs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
"""
from typing import Literal

import anthropic
from pydantic import BaseModel, Field, ValidationError

client = anthropic.Anthropic()


class Ticket(BaseModel):
    category: Literal["delivery", "billing", "other"]
    order_number: str | None
    # The API does not guarantee the value range. Pydantic checks it on our side.
    urgency: int = Field(ge=1, le=5, description="1 = low, 5 = high")


def parse_ticket(text: str, max_tokens: int = 500) -> Ticket | None:
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=max_tokens,
        thinking={"type": "disabled"},
        messages=[{"role": "user", "content": f"Classify this ticket:\n{text}"}],
        output_config={
            "format": {"type": "json_schema", "schema": anthropic.transform_schema(Ticket)}
        },
    )

    # 1. Check stop_reason first: truncated JSON is broken JSON.
    if response.stop_reason != "end_turn":
        print(f"Not usable, stop_reason={response.stop_reason}")
        return None

    # 2. Then validate.
    raw = "".join(block.text for block in response.content if block.type == "text")
    try:
        return Ticket.model_validate_json(raw)
    except ValidationError as error:
        print("Does not match the model:", error)
        return None


TICKET = "My order A-1001 is two weeks late! I need it tomorrow!"

print("--- Normal ---")
print(parse_ticket(TICKET))

print("\n--- Truncated ---")
print(parse_ticket(TICKET, max_tokens=5))
