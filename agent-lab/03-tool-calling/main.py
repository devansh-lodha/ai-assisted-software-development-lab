import json
import os
import sys
from openai.types.chat import ChatCompletionMessageParam

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from common import DEFAULT_MODEL

from llm import call_llm, create_initial_messages
from tools import AVAILABLE_TOOLS, TOOLS_SCHEMA

model = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL
messages: list[ChatCompletionMessageParam] = create_initial_messages()

print(f"--- Chat with Tools Started (Model: {model}) ---")
print("Available tools: get_current_time, get_time_in, get_current_weather, roll_dice, calculator")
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
    response_message = call_llm(messages, tools=TOOLS_SCHEMA, model=model)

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

            print(f"\nTool Call: {function_name}({arguments})")

            tool_fn = AVAILABLE_TOOLS.get(function_name)
            result = tool_fn(**arguments) if tool_fn else f"Error: Tool '{function_name}' not found"

            print(f"Tool Output: {result}\n")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )

        response_message = call_llm(messages, tools=TOOLS_SCHEMA, model=model)

    assistant_reply = response_message.content or ""
    print(f"\nModel: {assistant_reply}\n")
    messages.append({"role": "assistant", "content": assistant_reply})
