"""Ask several companies' AI models one question, let them argue once, and write the whole log.

    python council/ask.py council/questions/001-name.md

Needs OPENROUTER_API_KEY. Uses only models OpenRouter lists as free, one per company.
The log is discussion, not instructions: Claude reads it, decides, and tests before coding anything."""
import datetime, json, os, pathlib, re, sys, time, urllib.error, urllib.request

BASE = os.environ.get("COUNCIL_BASE", "https://openrouter.ai/api/v1")
KEY = os.environ.get("OPENROUTER_API_KEY", "")
SEATS = 4
PREFER = ["openai", "google", "meta-llama", "qwen", "deepseek", "mistralai", "nvidia", "z-ai", "moonshotai", "x-ai"]
RULES = ("You are on a small council of AI models from different companies, advising on a real project. "
         "Be blunt, specific and brief: 150 words at most. Do not claim to have run, tested or looked up anything. "
         "Do not invent numbers or user feedback. If another member is wrong, say so and why.")

def call(path, body=None):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode() if body else None,
                                 {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def pick():
    """Free text models, best context first, grouped so each company gets one seat."""
    by = {}
    for m in call("/models")["data"]:
        company, price = m["id"].split("/")[0], m.get("pricing", {})
        if not m["id"].endswith(":free") or company in ("openrouter", "anthropic"):
            continue
        if float(price.get("prompt", 1)) or float(price.get("completion", 1)):
            continue
        if "text" not in (m.get("architecture", {}).get("output_modalities") or ["text"]):
            continue
        by.setdefault(company, []).append(m)
    order = sorted(by, key=lambda c: PREFER.index(c) if c in PREFER else 99)
    return [(c, [m["id"] for m in sorted(by[c], key=lambda m: -(m.get("context_length") or 0))]) for c in order]

def say(models, prompt):
    """Try a company's models in turn. Returns (model, text), or (None, reason)."""
    why = "no answer"
    for m in models[:2]:
        for wait in (0, 20):
            time.sleep(wait if BASE.startswith("https") else 0)
            try:
                r = call("/chat/completions", {"model": m, "max_tokens": 7000, "messages": [
                    {"role": "system", "content": RULES}, {"role": "user", "content": prompt}]})
                text = ((r.get("choices") or [{}])[0].get("message", {}).get("content") or "").strip()
                if text:
                    return m, text[:4000]
                why = "empty answer"
            except urllib.error.HTTPError as e:
                why = f"HTTP {e.code}"
                if e.code not in (429, 502, 503):
                    break
            except Exception as e:
                why = type(e).__name__
    return None, why

def main(path):
    q = pathlib.Path(path)
    if not KEY:
        print("OPENROUTER_API_KEY is not set, so nobody was asked."); return
    question, seated, missed = q.read_text().strip(), [], []
    for company, models in pick():
        if len(seated) == SEATS:
            break
        m, text = say(models, question)
        (seated.append((company, m, text)) if m else missed.append(f"{company}: {text}"))
    quote = lambda t: "\n".join("> " + l for l in t.splitlines())
    out = [f"# {q.stem}", "", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "", "## Question", "", question, "", "## Round 1: first answers", ""]
    for _, m, t in seated:
        out += [f"### {m}", "", quote(t), ""]
    if len(seated) > 1:
        out += ["## Round 2: they read each other", ""]
        for i, (company, m, _) in enumerate(seated):
            others = "\n\n".join(f"[{n}]\n{t}" for j, (_, n, t) in enumerate(seated) if j != i)
            m2, t = say([m], f"{question}\n\nThe other members said:\n\n{others}\n\nWho is most right, who is wrong, and what one thing should be done first? End with one line: VOTE: <the one thing>.")
            out += [f"### {m}", "", quote(t) if m2 else f"(did not answer: {t})", ""]
    if missed:
        out += ["## Did not answer", "", *[f"- {x}" for x in missed], ""]
    out += ["## Claude's decision", "", "(waiting)", ""]
    log = q.parent.parent / "logs" / q.name
    log.write_text("\n".join(out)); print(f"{len(seated)} models answered. Log: {log}")

if __name__ == "__main__":
    main(sys.argv[1])
