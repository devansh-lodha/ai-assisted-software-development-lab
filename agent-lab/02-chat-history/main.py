import os
import sys
from openai.types.chat import ChatCompletionMessageParam

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from common import DEFAULT_MODEL, get_client, loading

client = get_client()
model = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL

messages: list[ChatCompletionMessageParam] = [
    {
        "role": "system",
        "content": "You are a helpful demo model interacting with students in a computer science lab.",
    }
]

print(f"--- Chat Session Started (Model: {model}) ---")
print("Type 'exit' or 'quit' to stop.\n")

while True:
    user_message = input("User: ")
    if user_message.strip().lower() in ["exit", "quit"]:
        print("Exiting chat. Bye!")
        break

    messages.append({"role": "user", "content": user_message})

    with loading("Thinking"):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
        )

    assistant_reply = response.choices[0].message.content or ""
    print(f"\nModel: {assistant_reply}\n")

    messages.append({"role": "assistant", "content": assistant_reply})
