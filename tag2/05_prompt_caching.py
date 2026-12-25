"""Prompt caching: Same text, two positions for the breakpoint.

The cache compares the exact beginning of the request (tools, system, messages)
up to the breakpoint. With Haiku 5.5 this prefix must be at least 512 tokens long.

Docs: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
"""
import uuid

import anthropic

client = anthropic.Anthropic()
CACHE = {"type": "ephemeral"}  # lives for 5 minutes

RULES = "\n".join(
    f"Rule {i}: Answer requests in category {i} in a friendly, concise way and in English."
    for i in range(1, 81)
)
QUESTIONS = ["What is rule 3?", "What is rule 7?", "What is rule 9?"]


def run_test(name: str, breakpoint_after_question: bool):
    # The ID makes sure no cache from an earlier run interferes.
    system_block = {"type": "text", "text": f"Test {uuid.uuid4()}\n{RULES}"}
    if not breakpoint_after_question:
        system_block["cache_control"] = CACHE

    print(f"\n--- {name} ---")
    for question in QUESTIONS:
        question_block = {"type": "text", "text": question}
        if breakpoint_after_question:
            question_block["cache_control"] = CACHE

        usage = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=100,
            thinking={"type": "disabled"},
            system=[system_block],
            messages=[{"role": "user", "content": [question_block]}],
        ).usage

        written = usage.cache_creation_input_tokens or 0
        read = usage.cache_read_input_tokens or 0
        # Writing costs 1.25x, reading costs 0.1x with Haiku 5.5.
        cost = usage.input_tokens + 1.25 * written + 0.1 * read
        print(
            f"normal={usage.input_tokens:5} written={written:5} "
            f"read={read:5} | costs as much as {cost:6.0f} normal tokens"
        )


run_test("Wrong: breakpoint after the question", breakpoint_after_question=True)
run_test("Right: breakpoint after the system prompt", breakpoint_after_question=False)
