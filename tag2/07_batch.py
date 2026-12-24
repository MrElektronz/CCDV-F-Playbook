"""Batch: halber Preis, dafür asynchron. Gut für alles, worauf niemand wartet.

Starten:            python tag2/07_batch.py
Ergebnis abholen:   python tag2/07_batch.py msgbatch_...

Doku: https://platform.claude.com/docs/en/build-with-claude/batch-processing
"""
import sys

import anthropic

client = anthropic.Anthropic()

TEXTE = {
    "bewertung-1": "Super schnell geliefert, danke!",
    "bewertung-2": "Kaputt angekommen, niemand antwortet.",
    "bewertung-3": "Ist okay, nichts Besonderes.",
}


def starten():
    batch = client.messages.batches.create(
        requests=[
            {
                "custom_id": custom_id,  # damit wir das Ergebnis zuordnen können
                "params": {
                    "model": "claude-haiku-5-5",
                    "max_tokens": 50,
                    "thinking": {"type": "disabled"},
                    "messages": [
                        {
                            "role": "user",
                            "content": f"Antworte nur mit positiv, neutral oder negativ: {text}",
                        }
                    ],
                },
            }
            for custom_id, text in TEXTE.items()
        ]
    )
    print("Gestartet. Ergebnis abholen mit:")
    print(f"python tag2/07_batch.py {batch.id}")


def abholen(batch_id: str):
    batch = client.messages.batches.retrieve(batch_id)
    if batch.processing_status != "ended":
        print("Noch nicht fertig:", batch.processing_status)
        return
    # Die Reihenfolge ist nicht garantiert, deshalb zählt nur die custom_id.
    for eintrag in client.messages.batches.results(batch_id):
        if eintrag.result.type == "succeeded":
            print(f"{eintrag.custom_id}: {eintrag.result.message.content[0].text}")
        else:  # errored, canceled oder expired
            print(f"{eintrag.custom_id}: {eintrag.result.type}")


if len(sys.argv) > 1:
    abholen(sys.argv[1])
else:
    starten()
