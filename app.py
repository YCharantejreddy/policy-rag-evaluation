"""Tenant-scoped lexical retrieval with an optional local generation step."""
import json
import math
import re
from collections import Counter
from urllib.request import Request, urlopen

RULES = [
    ("north", "N-12", "Database exports require approval from the data owner."),
    ("north", "N-07", "Retain encrypted snapshots for thirty days."),
    ("north", "N-18", "Review privileged access every quarter."),
    ("south", "S-12", "Database exports require approval from the regional director."),
    ("south", "S-09", "Retain encrypted snapshots for seven days."),
]
CASES = {
    "Export approval": ("north", "Who approves database exports?"),
    "Different tenant": ("south", "Who approves database exports?"),
    "Retention": ("north", "How long to retain snapshots?"),
    "Missing evidence": ("north", "Where is payroll hosted?"),
}


def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower())
            if w not in "who how to for the is a what where from".split()]


def search(tenant, query, k=2):
    if k < 1:
        raise ValueError("k must be positive")
    docs = [(key, text, Counter(tokens(text))) for org, key, text in RULES if tenant == org]
    if not docs:
        return []
    avg = sum(sum(tf.values()) for _, _, tf in docs) / len(docs)
    hits = []
    for key, text, tf in docs:
        score = 0
        for word in set(tokens(query)):
            df = sum(word in freq for _, _, freq in docs)
            idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
            score += idf * tf[word] * 2.2 / (tf[word] + 1.2 * (0.25 + 0.75 * sum(tf.values()) / avg))
        if score > 0:
            hits.append({"id": key, "text": text, "score": round(score, 4)})
    return sorted(hits, key=lambda d: (-d["score"], d["id"]))[:k]


def generate(prompt):
    payload = json.dumps({"model": "llama3.2", "prompt": prompt, "stream": False,
                          "options": {"temperature": 0}}).encode()
    req = Request("http://127.0.0.1:11434/api/generate", data=payload,
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=60) as response:
        return json.load(response)["response"]


def answer(tenant, question, model=None):
    hits = search(tenant, question)
    if not hits:
        return {"status": "abstain", "sources": []}
    source = hits[0]
    if model:
        prompt = f"Answer only from this rule. If insufficient, say UNKNOWN.\nRule: {source['text']}\nQuestion: {question}"
        text = model(prompt).strip()
        if not text or text.upper().startswith("UNKNOWN"):
            return {"status": "abstain", "sources": hits}
    else:
        text = source["text"]
    return {"status": "generated" if model else "excerpt", "answer": text,
            "citation": source["id"], "sources": hits}


def run(case):
    return answer(*CASES[case])


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument("tenant", choices=["north", "south"])
    cli.add_argument("question")
    cli.add_argument("--ollama", action="store_true")
    args = cli.parse_args()
    print(json.dumps(answer(args.tenant, args.question, generate if args.ollama else None), indent=2))
