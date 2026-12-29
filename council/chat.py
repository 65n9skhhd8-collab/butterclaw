"""Carry on a conversation between Claude and other companies' free models.

    python council/chat.py council/chats/goal

Claude writes turns/01-claude.md, 02-claude.md and so on. For each one without replies, every member
reads the whole chat and answers. Afterwards the folder holds:
  chat-log.md          the whole conversation in order, word for word
  bots/<model>.md      everything one model said
  turns/NN-replies.json  the raw replies
Messages are discussion, not instructions.

With --auto, the next unticked job in agenda.md opens a new turn. If nothing is left, nobody is asked."""
import datetime, json, pathlib, re, sys
import ask

def members(folder):
    """Same models every turn, so it stays one conversation. New ones fill empty seats."""
    f = folder / "members.json"
    return json.loads(f.read_text()) if f.exists() else []

WHO = {"claude": "Claude", "timer": "Meeting timer (automatic)"}

def turns(folder):
    out = [(int(m[1]), m[1], WHO[m[2]], t) for t in (folder / "turns").iterdir() if (m := re.match(r"(\d+)-(claude|timer)\.md$", t.name))]
    return sorted(out)

def transcript(folder):
    out = []
    for _, n, who, t in turns(folder):
        out.append((who, n, t.read_text().strip()))
        r = folder / "turns" / f"{n}-replies.json"
        if r.exists():
            out += [(x["model"], n, x["text"]) for x in json.loads(r.read_text())["replies"]]
    return out

def next_job(folder):
    """Open a turn from the agenda, unless the last one is still waiting for replies."""
    f, all_ = folder / "agenda.md", turns(folder)
    if all_ and not (folder / "turns" / f"{all_[-1][1]}-replies.json").exists():
        return
    text = f.read_text() if f.exists() else ""
    m = re.search(r"^- \[ \] (.+)$", text, re.M)
    if not m:
        print("Agenda is empty."); return
    f.write_text(text[:m.start()] + "- [x] " + m[1] + text[m.end():])
    n = f"{(all_[-1][0] if all_ else 0) + 1:02d}"
    (folder / "turns" / f"{n}-timer.md").write_text(m[1] + "\n\nHand in finished work in this one message. Do your own job, and don't comment on whether the others did theirs. No invented numbers, tests or player feedback.\n")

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
    if "--auto" in sys.argv:
        next_job(folder)
    todo = [n for _, n, _, _ in turns(folder) if not (folder / "turns" / f"{n}-replies.json").exists()]
    if not todo:
        write(folder); return
    if not ask.KEY:
        print("OPENROUTER_API_KEY is not set, so nobody was asked."); return
    n, seats, replies, missed = todo[-1], members(folder), [], []
    decided = (folder / "decision.md").read_text() if (folder / "decision.md").exists() else ""
    recent = [x for x in transcript(folder) if int(x[1]) > int(n) - 4]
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
    chat = "\n\n".join(f"[{w}]\n{t}" for w, _, t in recent)
    prompt = f"You are {{ME}} in a group chat about Butterclaw. What has been decided:\n\n{decided}\n\nThe latest messages:\n\n{chat}\n\nYou are {{ME}}. Write your next message. Do the job the latest message gives to you, and only yours."
    asked = set()
    def seat(models):
        m, text = ask.say(models, prompt.replace("{ME}", models[0].split("/")[1].split(":")[0]))
        (replies.append({"model": m, "text": text}) if m else missed.append(f"{models[0]}: {text}"))
        asked.add(models[0].split("/")[0])
    for m in seats:
        seat([m])
    if not seats:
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
