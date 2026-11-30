import json, re, unicodedata
from sutra_lookup import lookup_sutra

MODEL = "claude-sonnet-4-6"

TOOL_DESC = ("Look up an Ashtadhyayi sutra in a verified table. Input is a sutra number like '6.1.88' "
             "or the sutra text in IAST or Devanagari. Returns matching sutra number(s) and text. "
             "Use ONLY when the question asks for a sutra's number or exact wording. Do NOT call it for "
             "sandhi splitting, word roots, cases, tenses, compounds or meanings: it holds only sutra numbers and texts.")

TOOL_RULES = (" Call lookup_sutra ONLY when the question asks for a sutra's number or exact wording, and report what it returns. "
              "For every other question (sandhi, roots, cases, tenses, compounds, translation) answer directly without calling any tool. "
              "If the tool finds no match, say so; do not keep searching.")

TOOLS = [{
    "name": "lookup_sutra",
    "description": TOOL_DESC,
    "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
}]

def _ascii(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()

def is_sutra_question(q):
    return bool(re.search(r"sutra|ashtadhyayi|astadhyayi", _ascii(q)) or "\u0938\u0942\u0924\u094d\u0930" in q)

def ask(client, question, system, use_tools=False, max_tokens=1500):
    use_tools = use_tools and is_sutra_question(question)
    if use_tools:
        system = system + TOOL_RULES
    messages = [{"role": "user", "content": question}]
    for _ in range(8):
        kwargs = dict(model=MODEL, max_tokens=max_tokens, system=system, messages=messages)
        if use_tools:
            kwargs["tools"] = TOOLS
        r = client.messages.create(**kwargs)
        if r.stop_reason != "tool_use":
            return "".join(b.text for b in r.content if b.type == "text")
        messages.append({"role": "assistant", "content": r.content})
        results = []
        for b in r.content:
            if b.type == "tool_use":
                print("  [tool call]", b.input)
                results.append({"type": "tool_result", "tool_use_id": b.id,
                                "content": lookup_sutra(b.input.get("query", ""))})
        messages.append({"role": "user", "content": results})
    return "Answer: (tool loop limit reached)"
