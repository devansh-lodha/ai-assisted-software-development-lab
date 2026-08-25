import os
import sys
from openai.types.chat import ChatCompletionMessageParam

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from common import DEFAULT_MODEL, get_client, loading

client = get_client()

budget_limit = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 4000
model = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_MODEL

SYSTEM_PROMPT = "You are a concise software assistant. Answer directly."

messages: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

session_prompt_tokens = 0
session_completion_tokens = 0
session_total_tokens = 0


def prune_history_if_over_budget(
    msgs: list[ChatCompletionMessageParam],
    total_tokens: int,
    limit: int,
) -> list[ChatCompletionMessageParam]:
    """Drop oldest user-assistant turn if cumulative session tokens exceed budget."""
    if total_tokens >= limit and len(msgs) > 3:
        print(f"[BUDGET] Cumulative tokens ({total_tokens}) reached limit ({limit}). Pruning oldest turn.")
        system_msg = msgs[0]
        remaining = msgs[3:]
        return [system_msg] + remaining
    return msgs


print(f"--- Chat with Token Budget Started (Model: {model}) ---")
print(f"Budget Limit: {budget_limit} tokens")
print("Type 'exit' or 'quit' to stop.\n")

while True:
    try:
        user_message = input("User: ")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting chat. Bye!")
        break

    if user_message.strip().lower() in ["exit", "quit"]:
        print("\nSession Token Statistics:")
        print(f"  Prompt Tokens:     {session_prompt_tokens}")
        print(f"  Completion Tokens: {session_completion_tokens}")
        print(f"  Session Total:     {session_total_tokens}")
        print("Exiting chat. Bye!")
        break

    messages.append({"role": "user", "content": user_message})

    # Prune before call if prior turns crossed budget
    messages = prune_history_if_over_budget(messages, session_total_tokens, budget_limit)

    with loading("Thinking"):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
        )

    assistant_reply = response.choices[0].message.content or ""
    print(f"\nModel: {assistant_reply}\n")

    messages.append({"role": "assistant", "content": assistant_reply})

    usage = response.usage
    if usage:
        session_prompt_tokens += usage.prompt_tokens
        session_completion_tokens += usage.completion_tokens
        session_total_tokens += usage.total_tokens

        print(
            f"[Turn Tokens] Prompt: {usage.prompt_tokens} | Completion: {usage.completion_tokens} | Turn Total: {usage.total_tokens}"
        )
        print(
            f"[Session Tokens] Prompt: {session_prompt_tokens} | Completion: {session_completion_tokens} | Total: {session_total_tokens} / {budget_limit}"
        )
        print(f"[Context Size] Active messages: {len(messages)}\n")
