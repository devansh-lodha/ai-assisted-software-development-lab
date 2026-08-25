import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from common import DEFAULT_MODEL, get_client, loading

DEFAULT_PROMPT = "hello! how are you? tell me an interesting fact about India"

prompt = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PROMPT
model = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_MODEL

client = get_client()

print(f"Calling model: {model}")
print(f"Prompt: {prompt}\n")

with loading("Thinking"):
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )

reply = response.choices[0].message.content
usage = response.usage

print("--- Response ---")
print(reply)
print("----------------")

print("\nStats:")
print(f"  * Model:             {response.model}")
if usage:
    print(f"  * Prompt Tokens:     {usage.prompt_tokens}")
    print(f"  * Completion Tokens: {usage.completion_tokens}")
    print(f"  * Total Tokens:      {usage.total_tokens}")
