import json
import os
import sys
from openai.types.chat import ChatCompletionMessageParam

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from common import DEFAULT_MODEL, get_client, loading
from tools import AVAILABLE_TOOLS, DANGEROUS_TOOLS, TOOLS_SCHEMA

model = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL
client = get_client()

SYSTEM_PROMPT = (
    "You are an assistant with access to file management tools. "
    "If a tool execution fails or is rejected by the user, do not retry the exact same tool call automatically. "
    "Explain the outcome and ask the user how to proceed."
)

messages: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

print(f"--- Chat with Guardrails Started (Model: {model}) ---")
print("Available tools: list_files, delete_file (requires confirmation)")
print("Type 'exit' or 'quit' to stop.\n")

while True:
    try:
        user_message = input("User: ")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting chat. Bye!")
        break

    if user_message.strip().lower() in ["exit", "quit"]:
        print("Exiting chat. Bye!")
        break

    messages.append({"role": "user", "content": user_message})

    with loading("Thinking"):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS_SCHEMA,
        )

    response_message = response.choices[0].message

    while response_message.tool_calls:
        messages.append(
            {
                "role": "assistant",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in response_message.tool_calls
                    if tc.type == "function"
                ],
            }
        )

        for tool_call in response_message.tool_calls:
            if tool_call.type != "function":
                continue

            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)

            print(f"\n[Tool Requested] {function_name}({arguments})")

            # Human confirmation guardrail
            if function_name in DANGEROUS_TOOLS:
                print(f"[GUARDRAIL] '{function_name}' is a destructive operation.")
                try:
                    choice = input(f"Allow execution with {arguments}? [y/N]: ").strip().lower()
                except (KeyboardInterrupt, EOFError):
                    choice = "n"

                if choice not in ["y", "yes"]:
                    print("Operation rejected by user.")
                    result = (
                        f"Tool execution rejected by user. Do not call '{function_name}' "
                        f"with {arguments} again in this turn."
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result,
                        }
                    )
                    continue

            tool_fn = AVAILABLE_TOOLS.get(function_name)
            result = tool_fn(**arguments) if tool_fn else f"Error: Tool '{function_name}' not found"
            print(f"[Tool Output] {result}\n")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )

        with loading("Thinking"):
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS_SCHEMA,
            )
        response_message = response.choices[0].message

    assistant_reply = response_message.content or ""
    print(f"\nModel: {assistant_reply}\n")
    messages.append({"role": "assistant", "content": assistant_reply})
