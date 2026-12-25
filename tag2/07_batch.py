"""Batch: half the price, but asynchronous. Good for anything nobody is waiting for.

Start:           python tag2/07_batch.py
Fetch results:   python tag2/07_batch.py msgbatch_...

Docs: https://platform.claude.com/docs/en/build-with-claude/batch-processing
"""
import sys

import anthropic

client = anthropic.Anthropic()

TEXTS = {
    "review-1": "Super fast delivery, thanks!",
    "review-2": "Arrived broken, nobody replies.",
    "review-3": "It's okay, nothing special.",
}


def start():
    batch = client.messages.batches.create(
        requests=[
            {
                "custom_id": custom_id,  # lets us match the result to its request
                "params": {
                    "model": "claude-haiku-5-5",
                    "max_tokens": 50,
                    "thinking": {"type": "disabled"},
                    "messages": [
                        {
                            "role": "user",
                            "content": f"Reply only with positive, neutral or negative: {text}",
                        }
                    ],
                },
            }
            for custom_id, text in TEXTS.items()
        ]
    )
    print("Started. Fetch the results with:")
    print(f"python tag2/07_batch.py {batch.id}")


def fetch(batch_id: str):
    batch = client.messages.batches.retrieve(batch_id)
    if batch.processing_status != "ended":
        print("Not finished yet:", batch.processing_status)
        return
    # The order is not guaranteed, so only the custom_id counts.
    for entry in client.messages.batches.results(batch_id):
        if entry.result.type == "succeeded":
            print(f"{entry.custom_id}: {entry.result.message.content[0].text}")
        else:  # errored, canceled or expired
            print(f"{entry.custom_id}: {entry.result.type}")


if len(sys.argv) > 1:
    fetch(sys.argv[1])
else:
    start()
