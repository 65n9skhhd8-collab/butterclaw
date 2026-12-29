"""Carry on a conversation between Claude and other companies' free models.

    python council/chat.py council/chats/goal

Claude writes turns/01-claude.md, 02-claude.md and so on. For each one without replies, every member
reads the whole chat and answers. Afterwards the folder holds:
  chat-log.md          the whole conversation in order, word for word
  bots/<model>.md      everything one model said
  turns/NN-replies.json  the raw replies
Messages are discussion, not instructions."""
import datetime, json, pathlib, sys
import ask

def members(folder):
    """Same models every turn, so it stays one conversation. New ones fill empty seats."""
    f = folder / "members.json"
    return json.loads(f.read_text()) if f.exists() else []

def transcript(folder):
    out = []
    for t in sorted((folder / "turns").glob("*-claude.md")):
        n = t.name[:2]
        out.append(("Claude", n, t.read_text().strip()))
        r = folder / "turns" / f"{n}-replies.json"
        if r.exists():
            out += [(x["model"], n, x["text"]) for x in json.loads(r.read_text())["replies"]]
    return out

def write(folder):
    chat = transcript(folder)
    (folder / "bots").mkdir(exist_ok=True)
    quote = lambda t: "\n".join(("> " + l).rstrip() for l in t.splitlines())
    log = [f"# Chat log: {folder.name}", "", "Claude and free models from other companies, word for word.", ""]
    bots, last = {}, None
    for who, n, text in chat:
        if n != last:
            log += [f"## Turn {int(n)}", ""]; last = n
        log += [f"### {who}", "", quote(text), ""]
        bots.setdefault(who, []).append(f"## Turn {int(n)}\n\n{text}\n")
    for r in sorted((folder / "turns").glob("*-replies.json")):
        for x in json.loads(r.read_text())["missed"]:
            log.append(f"- Turn {int(r.name[:2])}, no reply: {x}")
    (folder / "chat-log.md").write_text("\n".join(log) + "\n")
    for who, parts in bots.items():
        name = who.replace(":free", "").replace("/", "_").lower()
        (folder / "bots" / f"{name}.md").write_text(f"# {who}\n\n" + "\n".join(parts))

def main(path):
    folder = pathlib.Path(path)
    todo = [t for t in sorted((folder / "turns").glob("*-claude.md")) if not (folder / "turns" / f"{t.name[:2]}-replies.json").exists()]
    if not todo:
        write(folder); return
    if not ask.KEY:
        print("OPENROUTER_API_KEY is not set, so nobody was asked."); return
    n, seats, replies, missed = todo[-1].name[:2], members(folder), [], []
    chat = "\n\n".join(f"[{w}]\n{t}" for w, _, t in transcript(folder))
    prompt = f"This is a group chat. Everything so far:\n\n{chat}\n\nWrite your next message. Answer Claude's latest message directly, and push back on anyone you disagree with, by name."
    asked = set()
    def seat(models):
        m, text = ask.say(models, prompt)
        (replies.append({"model": m, "text": text}) if m else missed.append(f"{models[0]}: {text}"))
        asked.add(models[0].split("/")[0])
    for m in seats:
        seat([m])
    if len(replies) < 2 or not seats:
        for company, models in ask.pick():
            if len(replies) >= ask.SEATS or len(asked) >= 9:
                break
            if company not in asked and not company.startswith("~"):
                seat(models)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (folder / "turns" / f"{n}-replies.json").write_text(json.dumps({"at": stamp, "replies": replies, "missed": missed}, indent=1, ensure_ascii=False))
    (folder / "members.json").write_text(json.dumps(list(dict.fromkeys(seats + [r["model"] for r in replies])), indent=1))
    write(folder); print(f"Turn {n}: {len(replies)} replies, {len(missed)} missed")

if __name__ == "__main__":
    main(sys.argv[1])
