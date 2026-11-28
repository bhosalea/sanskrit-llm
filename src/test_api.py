import os
from dotenv import load_dotenv
import anthropic
load_dotenv()
client = anthropic.Anthropic()
r = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=100,
    messages=[{"role": "user", "content": "Say नमस्ते and its IAST form."}],
)
print(r.content[0].text)
