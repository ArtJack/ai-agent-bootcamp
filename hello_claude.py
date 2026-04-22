import os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "In one sentence, what's the difference between a chatbot and an agent?"}
    ]
)

print(response.content[0].text)
print(f"\nTokens used: in = {response.usage.input_tokens}, out = {response.usage.output_tokens}")
