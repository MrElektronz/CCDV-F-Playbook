"""Stop reasons: Every response says why it ended. The code has to react to that.

Docs: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
"""
import anthropic

client = anthropic.Anthropic()


def what_to_do(stop_reason: str) -> str:
    match stop_reason:
        case "end_turn":
            return "Done, use the answer."
        case "max_tokens" | "model_context_window_exceeded":
            return "Truncated, do not present it as complete."
        case "stop_sequence":
            return "Hit our own stop_sequence."
        case "tool_use":
            return "Run the tool and send back a tool_result."
        case "pause_turn":
            return "Server tool paused: send the response back and continue."
        case "refusal":
            return "Refused: read stop_details, do not retry blindly."
        case "schema_enforcement_failed":
            return "Output does not match the schema: discard it."
        case _:
            return "Unknown: log it and do not treat it as success."


def run_test(name: str, **extra):
    params = {
        "model": "claude-haiku-5-5",
        "max_tokens": 300,
        "thinking": {"type": "disabled"},
        "messages": [
            {"role": "user", "content": "Count from 1 to 10, digits only, separated by commas."}
        ],
    }
    params.update(extra)
    response = client.messages.create(**params)
    text = "".join(block.text for block in response.content if block.type == "text")
    print(f"\n--- {name} ---")
    print("Text:       ", text)
    print("stop_reason:", response.stop_reason)
    print("Reaction:   ", what_to_do(response.stop_reason))


run_test("Normal")
run_test("max_tokens too small", max_tokens=5)
run_test("stop_sequence at 5", stop_sequences=["5"])
