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
    "You are Baby Claude Code, a coding assistant with workspace access. "
    "Tools available: read_file, write_file, run_bash. "
    "Always read files before modifying them. Give direct, concise technical answers."
)

messages: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

print(f"--- Baby Claude Code Started (Model: {model}) ---")
print("Available tools: read_file, write_file [Guarded], run_bash [Guarded]")
print("Type 'exit' or 'quit' to stop.\n")

while True:
    try:
        user_message = input("User: ")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting Baby Claude Code. Bye!")
        break

    if user_message.strip().lower() in ["exit", "quit"]:
        print("Exiting Baby Claude Code. Bye!")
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

            print(f"\n[Tool Call] {function_name}({arguments})")

            # Human confirmation guardrail
            if function_name in DANGEROUS_TOOLS:
                print(f"[GUARDRAIL] '{function_name}' modifies workspace state or executes shell command.")
                if function_name == "write_file":
                    preview = arguments.get("content", "")
                    if len(preview) > 100:
                        preview = preview[:100] + "... [truncated]"
                    print(f"  Path: {arguments.get('path')}")
                    print(f"  Preview: {preview}")
                elif function_name == "run_bash":
                    print(f"  Command: {arguments.get('command')}")

                try:
                    choice = input("Allow execution? [y/N]: ").strip().lower()
                except (KeyboardInterrupt, EOFError):
                    choice = "n"

                if choice not in ["y", "yes"]:
                    print("Operation rejected by user.")
                    result = f"Tool execution of '{function_name}' was rejected by user."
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

            disp = str(result)
            if len(disp) > 200:
                disp = disp[:200] + "... [truncated]"
            print(f"[Tool Output] {disp}\n")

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
