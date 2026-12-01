import json, re, unicodedata
from sutra_lookup import lookup_sutra
import sanskrit_tools as st

MODEL = "claude-sonnet-4-6"

def _tool(name, description, properties, required):
    return {"name": name, "description": description,
            "input_schema": {"type": "object", "properties": properties, "required": required}}

SUTRA_TOOL = _tool(
    "lookup_sutra",
    ("Look up an Ashtadhyayi sutra in Vidyut's sutra table (the wording can contain small spelling errors, so report the number and say the wording comes from the table). Input is a sutra number like '6.1.88' "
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
     "voice": {"type": "string", "enum": ["active", "passive", "impersonal"], "description": "Default is active. Use passive or impersonal ONLY if the question asks for it."},
     "explain": {"type": "boolean", "description": "Set true ONLY when the question asks why or how a form arises, or which rules apply."}},
    ["root", "tense"])

SANDHI_TOOL = _tool(
    "lookup_sandhi",
    ("Join two words with sandhi using a rule table. Use ONLY when asked to join or combine two words. "
     "Input words in IAST or Devanagari. Returns every result the rules give and where it came from. "
     "Status 'not_covered' means there is no rule in the table, which does NOT mean the words join unchanged."),
    {"first": {"type": "string"}, "second": {"type": "string"}}, ["first", "second"])

GENERAL_RULE = " Use a tool only for the task it describes; for everything else answer directly without any tool."
SUTRA_RULES = (" Call lookup_sutra ONLY when the question asks for a sutra's number or exact wording, and report what it returns. "
               "If the tool finds no match, say so; do not keep searching. If a result is marked partial or close, say it is an approximate match and show its text so the student can check it. If several sutras are returned, list all of them with their numbers; do not choose one.")
VERB_RULES = (" For a conjugated form of a root, call lookup_verb_form and report what it returns, naming the root entry used (gana and meaning). "
              "If the question does not say which pada, and both are returned, mention both with their labels and put the parasmaipada form in the Answer line. "
              "If the request is outside what the tool supports (causative, desiderative, intensive, participles, prefixed roots), "
              "answer from your own knowledge and say it is unchecked. "
              "If the question asks why or how a form arises, call the tool with explain=true and explain only from the returned derivation steps, naming each rule by its number and wording as given; never add steps or rules that are not in the derivation. For each step quote the rule's wording and show the result before and after it, using the strings in the derivation; do not add your own claims about what a rule means or does beyond what the before and after strings show. Marker letters such as ~ are not part of the final word.")
SANDHI_RULES = (" To join two words with sandhi, call lookup_sandhi and report what it returns. "
                "If a result is marked as a hand-written or unverified rule, say so. "
                "If the status is not_covered, say the table has no rule and that your answer is unchecked.")
TOOL_RULES = SUTRA_RULES

STYLE_RULES = (" Style: keep explanations short and give the final answer directly, with no self-corrections or thinking aloud. Do not open with praise or filler. "
               "Do not cite Ashtadhyayi sutra numbers or sutra wording unless you got them from lookup_sutra or from a derivation returned by lookup_verb_form in this conversation; describe the rule in words instead. "
               "If you are not sure how a form is derived, say so rather than inventing a derivation. "
               "When a tool returns forms, report them exactly as returned, with the labels the tool gives, and only for the tense, person, number and voice that were asked.")

def _ascii(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()

def is_sutra_question(q):
    return bool(re.search(r"sutra|ashtadhyayi|astadhyayi", _ascii(q)) or "\u0938\u0942\u0924\u094d\u0930" in q)

_TENSES = ("aorist", "perfect", "potential", "optative", "benedictive", "imperfect", "imperative",
           "conditional", "future", "present")
_ANALYSIS = ("which tense", "what tense", "identify", "name the", "what is the root", "verbal root",
             "parse", "analy")
_SPLIT = ("split", "break", "separate", "dissolve", "undo")

def is_verb_form_question(q):
    a = _ascii(q)
    if any(w in a for w in _ANALYSIS):
        return False
    has_tense = any(w in a for w in _TENSES) or "conjugat" in a
    has_slot = bool(re.search(r"\b(1st|2nd|3rd|first|second|third|person|singular|dual|plural)\b", a)) or "conjugat" in a or bool(re.search(r"\b(why|how)\b", a))
    return has_tense and has_slot

def is_sandhi_join_question(q):
    a = _ascii(q)
    if any(w in a for w in _SPLIT):
        return False
    plus = re.search(r"[^\s\d+]\s*\+\s*[^\s\d+]", q)
    joinish = re.search(r"\b(join|joins|joined|combine|combined|meets|meet|merge)\b", a)
    return bool(plus or joinish)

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
                                           args.get("number", "singular"), args.get("voice", "active"),
                                           explain=bool(args.get("explain", False))), ensure_ascii=False)
        if name == "lookup_sandhi":
            return json.dumps(st.join_sandhi(args.get("first", ""), args.get("second", "")), ensure_ascii=False)
    except Exception as ex:
        return "tool error: " + repr(ex)[:200]
    return "unknown tool"

def ask(client, question, system, use_tools=False, max_tokens=1500):
    tools, rules = _gate(question) if use_tools else ([], "")
    if tools:
        system = system + rules
    system = system + STYLE_RULES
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
