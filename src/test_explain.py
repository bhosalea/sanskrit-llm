import re
from dotenv import load_dotenv
import anthropic
import sanskrit_tools as st
from tutor import ask, _gate

load_dotenv()
client = anthropic.Anthropic()
SYSTEM = "You are a Sanskrit tutor for students. Be accurate and say so when unsure. Show Sanskrit in both Devanagari and IAST."

print("=== derivation from the tool: bhū aorist 3sg ===")
r = st.verb_form("01.0001", "aorist", explain=True)
print(r.get("forms"), "| derivation keys:", list(r.get("derivation", {}).keys()))
for step in r.get("derivation", {}).get("parasmaipada", {}).get("steps", []):
    print("  ", step["rule"], "|", step["text"], "|", step["result"])

QS = [
    ("Why is the aorist 3rd person singular of bhū abhūt and not abhūṣīt?", "01.0001", "aorist"),
    ("Explain how gacchati is formed from gam in the present tense.", "01.1137", "present"),
    ("Why is the 3rd person singular aorist of gam agamat?", "01.1137", "aorist"),
]
NUM = re.compile(r"\b\d{1,2}\.\d\.\d{1,3}\b")
for q, code, tense in QS:
    names = [t["name"] for t in _gate(q)[0]]
    allowed = set()
    for v in st.verb_form(code, tense, explain=True).get("derivation", {}).values():
        allowed |= {x["rule"] for x in v["steps"]}
    ans = ask(client, q, SYSTEM, use_tools=True)
    cited = set(NUM.findall(ans))
    print("\n###", q, "| tools offered:", names)
    print(ans[:1800])
    print("CITED:", sorted(cited), "| NOT IN DERIVATION:", sorted(cited - allowed))
