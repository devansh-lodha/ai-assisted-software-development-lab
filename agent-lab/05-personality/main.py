import os
import sys
from openai.types.chat import ChatCompletionMessageParam

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from common import DEFAULT_MODEL, get_client, loading

PERSONAS = {
    "senior": (
        "You are a terse senior software engineer. "
        "Answer technical questions directly in at most two sentences. "
        "No greetings, no conversational filler, no marketing, no disclaimers."
    ),
    "tutor": (
        "You are a Socratic computer science tutor. "
        "Never provide code or direct solutions. "
        "Respond only with one or two targeted questions to guide the student toward the answer."
    ),
}

persona_choice = sys.argv[1].lower() if len(sys.argv) > 1 and sys.argv[1].lower() in PERSONAS else "senior"
model = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_MODEL

client = get_client()

system_prompt = PERSONAS[persona_choice]
messages: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": system_prompt}
]

print(f"--- Chat Started (Persona: {persona_choice.upper()}, Model: {model}) ---")
print(f"System Prompt: \"{system_prompt}\"")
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
        )

    assistant_reply = response.choices[0].message.content or ""
    print(f"\nModel ({persona_choice}): {assistant_reply}\n")

    messages.append({"role": "assistant", "content": assistant_reply})
