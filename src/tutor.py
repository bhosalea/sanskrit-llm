import json, re, unicodedata
from sutra_lookup import lookup_sutra
import sanskrit_tools as st

MODEL = "claude-sonnet-4-6"

def _tool(name, description, properties, required):
    return {"name": name, "description": description,
            "input_schema": {"type": "object", "properties": properties, "required": required}}

SUTRA_TOOL = _tool(
    "lookup_sutra",
    ("Look up an Ashtadhyayi sutra in a verified table. Input is a sutra number like '6.1.88' "
     "or the sutra text in IAST or Devanagari. Returns matching sutra number(s) and text. "
     "Use ONLY when the question asks for a sutra's number or exact wording."),
    {"query": {"type": "string"}}, ["query"])

VERB_TOOL = _tool(
    "lookup_verb_form",
    ("Generate one conjugated verb form from a rule-based Paninian generator. Use ONLY when asked to produce a form of a root "
     "(tense or mood, person, number). It cannot analyse a given form, and it does NOT support causative, desiderative, "
     "intensive, participles or prefixed roots. Give the root in IAST, or a Dhatupatha code like '08.0010'. "
     "If status is 'ambiguous' or 'not_found', candidates are returned with code, gana and meaning: pick the entry whose meaning "
     "fits the question and call again with its code."),
    {"root": {"type": "string"},
     "tense": {"type": "string", "enum": sorted(st._LAKARA)},
     "person": {"type": "integer", "enum": [1, 2, 3]},
     "number": {"type": "string", "enum": ["singular", "dual", "plural"]},
     "voice": {"type": "string", "enum": ["active", "passive", "impersonal"]}},
    ["root", "tense"])

SANDHI_TOOL = _tool(
    "lookup_sandhi",
    ("Join two words with sandhi using a rule table. Use ONLY when asked to join or combine two words. "
     "Input words in IAST or Devanagari. Returns every result the rules give and where it came from. "
     "Status 'not_covered' means there is no rule in the table, which does NOT mean the words join unchanged."),
    {"first": {"type": "string"}, "second": {"type": "string"}}, ["first", "second"])

GENERAL_RULE = " Use a tool only for the task it describes; for everything else answer directly without any tool."
SUTRA_RULES = (" Call lookup_sutra ONLY when the question asks for a sutra's number or exact wording, and report what it returns. "
               "If the tool finds no match, say so; do not keep searching.")
VERB_RULES = (" For a conjugated form of a root, call lookup_verb_form and report what it returns, naming the root entry used (gana and meaning). "
              "If the question does not say which pada, and both are returned, mention both with their labels and put the parasmaipada form in the Answer line. "
              "If the request is outside what the tool supports (causative, desiderative, intensive, participles, prefixed roots), "
              "answer from your own knowledge and say it is unchecked.")
SANDHI_RULES = (" To join two words with sandhi, call lookup_sandhi and report what it returns. "
                "If a result is marked as a hand-written or unverified rule, say so. "
                "If the status is not_covered, say the table has no rule and that your answer is unchecked.")
TOOL_RULES = SUTRA_RULES

def _ascii(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()

def is_sutra_question(q):
    return bool(re.search(r"sutra|ashtadhyayi|astadhyayi", _ascii(q)) or "\u0938\u0942\u0924\u094d\u0930" in q)

_VERB_WORDS = ("aorist", "perfect", "potential", "benedictive", "imperfect", "imperative", "conditional",
               "future", "present", "person", "conjugat", "lakara", "parasmaipada", "atmanepada")

def is_verb_form_question(q):
    a = _ascii(q)
    return bool(re.search(r"\b(give|generate|conjugate|write|derive)\b", a)) and any(w in a for w in _VERB_WORDS)

def is_sandhi_join_question(q):
    a = _ascii(q)
    return "sandhi" in a and bool(re.search(r"\b(join|combine|apply)\b", a))

def _gate(question):
    tools, rules = [], ""
    if is_sutra_question(question):
        tools.append(SUTRA_TOOL); rules += SUTRA_RULES
    if is_verb_form_question(question):
        tools.append(VERB_TOOL); rules += VERB_RULES
    if is_sandhi_join_question(question):
        tools.append(SANDHI_TOOL); rules += SANDHI_RULES
    return tools, (rules + GENERAL_RULE if tools else "")

def _run_tool(name, args):
    try:
        if name == "lookup_sutra":
            return lookup_sutra(args.get("query", ""))
        if name == "lookup_verb_form":
            return json.dumps(st.verb_form(args.get("root", ""), args.get("tense", ""), int(args.get("person", 3)),
                                           args.get("number", "singular"), args.get("voice", "active")), ensure_ascii=False)
        if name == "lookup_sandhi":
            return json.dumps(st.join_sandhi(args.get("first", ""), args.get("second", "")), ensure_ascii=False)
    except Exception as ex:
        return "tool error: " + repr(ex)[:200]
    return "unknown tool"

def ask(client, question, system, use_tools=False, max_tokens=1500):
    tools, rules = _gate(question) if use_tools else ([], "")
    if tools:
        system = system + rules
    messages = [{"role": "user", "content": question}]
    for _ in range(8):
        kwargs = dict(model=MODEL, max_tokens=max_tokens, system=system, messages=messages)
        if tools:
            kwargs["tools"] = tools
        r = client.messages.create(**kwargs)
        if r.stop_reason != "tool_use":
            return "".join(b.text for b in r.content if b.type == "text")
        messages.append({"role": "assistant", "content": r.content})
        results = []
        for b in r.content:
            if b.type == "tool_use":
                print("  [tool call]", b.name, b.input)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": _run_tool(b.name, b.input)})
        messages.append({"role": "user", "content": results})
    return "Answer: (tool loop limit reached)"
