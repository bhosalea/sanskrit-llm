import sys
from dotenv import load_dotenv
import anthropic
from tutor import ask, _gate

load_dotenv()
client = anthropic.Anthropic()
SYSTEM = "You are a Sanskrit tutor for students. Be accurate and say so when unsure. Show Sanskrit in both Devanagari and IAST."
qs = [
    "Give the aorist 3rd person singular of gam.",
    "What is the potential 3rd person singular of bhū?",
    "How do I say 'he will do' in Sanskrit?",
    "Conjugate kṛ in the present tense, 3rd person plural.",
    "Join vāk and īśa with sandhi.",
    "What happens when tat meets ca?",
    "Give the present 3rd person singular of upa-gam.",
    "Give the causative present 3rd person singular of kṛ.",
    "Which sutra says iko yaṇaci?",
    "Split the sandhi in: tadapi",
]
for q in qs:
    names = [t["name"] for t in _gate(q)[0]]
    print("\n###", q, "| tools offered:", names)
    print(ask(client, q, SYSTEM, use_tools=True)[:700])
