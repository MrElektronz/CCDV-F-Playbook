"""Fehlerklassen: Was ist mein Fehler, und wo lohnt sich ein Retry?

Doku: https://platform.claude.com/docs/en/api/errors
"""
import anthropic
import httpx2  # kommt mit dem Anthropic SDK

FRAGE = [{"role": "user", "content": "Hallo"}]
GUTER_REQUEST = {"model": "claude-haiku-5-5", "max_tokens": 50, "messages": FRAGE}


def bewerte(name: str, client: anthropic.Anthropic, **request):
    print(f"\n--- {name} ---")
    try:
        client.messages.create(**request)
        print("Kein Fehler")
    except anthropic.APITimeoutError:
        print("Timeout. Retry sinnvoll.")
    except anthropic.APIConnectionError:
        print("Keine Verbindung. Retry sinnvoll.")
    except anthropic.APIStatusError as fehler:
        retry = fehler.status_code in (408, 409, 429) or fehler.status_code >= 500
        print(f"{fehler.status_code} {fehler.type}: {fehler.api_message}")
        print("Retry sinnvoll." if retry else "Retry sinnlos, den Request reparieren.")


# Teil 1: echte Fehler von der API. max_retries=0, damit wir sie sofort sehen.
client = anthropic.Anthropic(max_retries=0)

bewerte(
    "400: content enthält einen String statt eines Blocks",
    client,
    **{**GUTER_REQUEST, "messages": [{"role": "user", "content": ["Hallo"]}]},
)
bewerte("404: Modell gibt es nicht", client, **{**GUTER_REQUEST, "model": "claude-gibt-es-nicht"})
bewerte("401: falscher Key", anthropic.Anthropic(api_key="falsch", max_retries=0), **GUTER_REQUEST)
bewerte("Timeout nach 1 ms", client.with_options(timeout=0.001), **GUTER_REQUEST)


# Teil 2: 529 lässt sich nicht bestellen. Darum antwortet hier ein simulierter Server.
versuche = 0


def simulierter_server(request: httpx2.Request) -> httpx2.Response:
    global versuche
    versuche += 1
    if versuche < 3:
        print(f"Versuch {versuche}: 529 overloaded_error")
        return httpx2.Response(
            529,
            json={"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}},
        )
    print(f"Versuch {versuche}: 200 OK")
    return httpx2.Response(
        200,
        json={
            "id": "msg_test", "type": "message", "role": "assistant",
            "model": "claude-haiku-5-5", "stop_reason": "end_turn", "stop_sequence": None,
            "content": [{"type": "text", "text": "Geschafft"}],
            "usage": {"input_tokens": 1, "output_tokens": 1},
        },
    )


print("\n--- 529 simuliert: Das SDK wiederholt selbst (Standard: 2 Retries) ---")
sim_client = anthropic.Anthropic(
    api_key="simuliert",
    http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(simulierter_server)),
)
print("Antwort:", sim_client.messages.create(**GUTER_REQUEST).content[0].text)
