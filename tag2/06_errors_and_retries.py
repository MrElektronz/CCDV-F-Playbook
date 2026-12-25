"""Error classes: What is my own mistake, and when is a retry worthwhile?

Docs: https://platform.claude.com/docs/en/api/errors
"""
import anthropic
import httpx2  # ships with the Anthropic SDK

MESSAGES = [{"role": "user", "content": "Hello"}]
GOOD_REQUEST = {"model": "claude-haiku-5-5", "max_tokens": 50, "messages": MESSAGES}


def evaluate(name: str, client: anthropic.Anthropic, **request):
    print(f"\n--- {name} ---")
    try:
        client.messages.create(**request)
        print("No error")
    except anthropic.APITimeoutError:
        print("Timeout. Retry makes sense.")
    except anthropic.APIConnectionError:
        print("No connection. Retry makes sense.")
    except anthropic.APIStatusError as error:
        retry = error.status_code in (408, 409, 429) or error.status_code >= 500
        print(f"{error.status_code} {error.type}: {error.api_message}")
        print("Retry makes sense." if retry else "Retry is pointless, fix the request.")


# Part 1: real errors from the API. max_retries=0 so we see them immediately.
client = anthropic.Anthropic(max_retries=0)

evaluate(
    "400: content contains a string instead of a block",
    client,
    **{**GOOD_REQUEST, "messages": [{"role": "user", "content": ["Hello"]}]},
)
evaluate("404: model does not exist", client, **{**GOOD_REQUEST, "model": "claude-does-not-exist"})
evaluate("401: wrong key", anthropic.Anthropic(api_key="wrong", max_retries=0), **GOOD_REQUEST)
evaluate("Timeout after 1 ms", client.with_options(timeout=0.001), **GOOD_REQUEST)


# Part 2: a 529 cannot be triggered on demand, so a simulated server answers here.
attempts = 0


def simulated_server(request: httpx2.Request) -> httpx2.Response:
    global attempts
    attempts += 1
    if attempts < 3:
        print(f"Attempt {attempts}: 529 overloaded_error")
        return httpx2.Response(
            529,
            json={"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}},
        )
    print(f"Attempt {attempts}: 200 OK")
    return httpx2.Response(
        200,
        json={
            "id": "msg_test", "type": "message", "role": "assistant",
            "model": "claude-haiku-5-5", "stop_reason": "end_turn", "stop_sequence": None,
            "content": [{"type": "text", "text": "Made it"}],
            "usage": {"input_tokens": 1, "output_tokens": 1},
        },
    )


print("\n--- 529 simulated: the SDK retries by itself (default: 2 retries) ---")
sim_client = anthropic.Anthropic(
    api_key="simulated",
    http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(simulated_server)),
)
print("Answer:", sim_client.messages.create(**GOOD_REQUEST).content[0].text)
