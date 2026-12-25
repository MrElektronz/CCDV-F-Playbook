"""Tool use: Claude does not execute anything itself. Claude asks, our code acts.

Docs: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
"""
import anthropic

client = anthropic.Anthropic()
MAX_ROUNDS = 5  # Safety brake so the loop never runs forever

ORDERS = {
    "A-1001": "shipped, arriving tomorrow",
    "A-1002": "being processed",
}

TOOLS = [
    {
        "name": "get_order_status",
        "description": (
            "Returns the status of an order. order_id is the order number "
            "(letter, hyphen, four digits, e.g. 'A-1001'), not the customer name. "
            "If the order number is missing, ask the customer for it."
        ),
        "strict": True,  # Inputs must match the schema
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order number, e.g. 'A-1001'"}
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
    }
]


def run_tool(name: str, tool_input: dict) -> tuple[str, bool]:
    """Returns (result, is_error)."""
    if name != "get_order_status":
        return f"Unknown tool: {name}", True
    order_id = tool_input["order_id"]
    if order_id not in ORDERS:
        return f"No order '{order_id}'. Expected format: 'A-1001'.", True
    return ORDERS[order_id], False


def ask_agent(question: str) -> str:
    messages = [{"role": "user", "content": question}]

    for round_number in range(1, MAX_ROUNDS + 1):
        response = client.messages.create(
            model="claude-haiku-5-5", max_tokens=1000, tools=TOOLS, messages=messages
        )
        print(f"[Round {round_number}] stop_reason={response.stop_reason}")

        if response.stop_reason != "tool_use":
            return "".join(block.text for block in response.content if block.type == "text")

        # 1. Add Claude's response to the history unchanged
        messages.append({"role": "assistant", "content": response.content})

        # 2. All results together in ONE user message
        results = []
        for block in response.content:
            if block.type == "tool_use":
                content, is_error = run_tool(block.name, block.input)
                print(f"  {block.name}({block.input}) = {content} (error: {is_error})")
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": content,
                        "is_error": is_error,
                    }
                )
        messages.append({"role": "user", "content": results})

    return "Aborted: too many rounds."


for question in [
    "Where are my orders A-1001 and A-9999?",
    "This is Kevin. Where is my order?",
]:
    print(f"\nQuestion: {question}")
    print("Answer:", ask_agent(question))
