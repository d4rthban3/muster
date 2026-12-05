#!/usr/bin/env python3
"""Self-test for scripts/worker-queue-check.py on a made-up project with a worker copy. Prints PASS/FAIL; exit 1 on a failure.
With MUSTER_CHECKS_BIN set to the Rust program, the whole test runs twice: on the Python copy, then on the program's worker-queue command."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CHK = os.path.join(HERE, "worker-queue-check.py")
BIN = os.environ.get("MUSTER_CHECKS_BIN")
PASS = os.environ.get("MUSTER_WQ_PASS")
if BIN and not PASS:
    worst = 0
    for which in ("python", "program"):
        print("== worker-queue on the %s ==" % which, flush=True)
        worst |= subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, MUSTER_WQ_PASS=which)).returncode
    sys.exit(1 if worst else 0)
CMD = [BIN, "worker-queue"] if PASS == "program" else [sys.executable, CHK]
main = tempfile.mkdtemp()
def sh(*a, cwd=main): subprocess.run(a, cwd=cwd, check=True, capture_output=True)
sh("git", "init", "-q"); sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")
wt = os.path.join(main, ".claude", "worktrees", "builder-q-001")
sh("git", "worktree", "add", "-q", wt, "-b", "q")
os.makedirs(os.path.join(main, "muster"))
def w(p, t): open(os.path.join(main, p), "w").write(t)
w("muster/BOARD.md", "### 2026-01-01 | ORDER | Manager_X_001 -> Builder Q_X_001 | job-one\nStatus: open\n\n### 2026-01-01 | ORDER | Manager_X_001 -> Builder R_X_001 | job-two\nStatus: open\n\n### 2026-01-01 | ORDER | Manager_X_001 -> Builder Q_X_001 | job-old\nStatus: done\n\n### 2026-01-01 | ORDER | Manager_X_001 -> Builder Q_X_001 | job-fin\nStatus: open\n\n### 2026-01-02 | PASS | Inspector_X_001 -> Builder Q_X_001 | job fin\nStatus: open\nPASS: job-fin [ID i-1]\n")
w("muster/CREW.md", "## Running now\n| Name | Model | Effort | Folder copy | Chat id | Started |\n|---|---|---|---|---|---|\n| Manager_X_001 | m | medium | none (main) | local_1 | d |\n| Builder Q_X_001 | m | medium | .claude/worktrees/builder-q-001 (line q) | local_2 | d |\n\n## Archived\n")
w("muster/OWNERS-LIST.md", "## Open\n1. \"a\"\n   Stands: with Builder Q_X_001\n2. \"b\"\n   Stands: standing; open fixes with Builder Q_X_001\n\n## Closed\n")
def run(inp, cwd=wt):
    return subprocess.run(CMD, input=json.dumps(inp), capture_output=True, text=True, cwd=cwd).stdout
bad = 0
def t(name, ok):
    global bad; bad += (not ok); print(("PASS " if ok else "FAIL ") + name)
o = run({"last_assistant_message": "done"})
t("blocks a worker with an open order", "block" in o and "job-one" in o)
t("blocks for an open list item", "item 1" in o)
t("ignores a closed order, one a later PASS names, another worker's order and a standing item", "job-old" not in o and "job-fin" not in o and "job-two" not in o and "item 2" not in o)
t("allows when the reply names the job and the item", run({"last_assistant_message": "waiting on job-one and item 1: inspector"}) == "")
t("never loops", run({"stop_hook_active": True}) == "")
t("silent in the manager's own folder", run({}, cwd=main) == "")
t("silent outside any project", run({}, cwd=tempfile.mkdtemp()) == "")

# line-style board (Orchard): no ORDER tag, workers found by the name in the chat's first message
pp = tempfile.mkdtemp()
open(os.path.join(pp, "BOARD.md"), "w").write(
    "2026-11-12 | RULE | Manager_P_005 -> Eng_P_006 | old thing. Action: start\n"
    "2026-11-12 | DONE | Eng_P_006 -> Manager_P_005 | old thing live. Action: start\n"
    "2026-11-12 | NEED | Look_P_002 -> Eng_P_006 | serve burns route. Action: start\n"
    "2026-11-12 | RULE | Manager_P_005 -> Eng_P_006 | wait for the build. Action: hold\n"
    "2026-11-12 | PASS | Eng Inspector_P_003 -> Manager_P_005 | checked. Action: start\n"
    "2026-11-12 | NEED | Manager_P_005 -> Web_P_004 | other worker task. Action: start\n")
open(os.path.join(pp, "profile.json"), "w").write(json.dumps({"board": "BOARD.md", "board_style": "lines"}))
def transcript(first):
    f = os.path.join(pp, "t%d.jsonl" % len(os.listdir(pp)))
    open(f, "w").write(json.dumps({"type": "user", "message": {"content": first}}) + "\n")
    return f
def prun(first, msg, **extra):
    d = {"transcript_path": transcript(first), "last_assistant_message": msg}; d.update(extra)
    return subprocess.run(CMD, input=json.dumps(d), capture_output=True, text=True, cwd=pp,
                          env=dict(os.environ, MUSTER_PROFILE=os.path.join(pp, "profile.json"))).stdout
o = prun("You are Eng_P_006, the engine chat.", "done")
t("Orchard: blocks on a NEED line after the worker's last DONE", "block" in o and "serve burns" in o)
t("Orchard: ignores work before its last DONE, a hold line and another worker's line", "old thing" not in o and "wait for the build" not in o and "other worker" not in o)
t("Orchard: allows when the reply names the sender", prun("You are Eng_P_006", "waiting on Look_P_002") == "")
t("Orchard: never loops", prun("You are Eng_P_006", "x", stop_hook_active=True) == "")
t("Orchard: finds the worker when the first message also names its manager and inspector",
  "block" in prun("You are Eng_P_006. Your manager is Manager_P_005 and your inspector is Eng Inspector_P_003.", "done"))
t("Orchard: the earliest name wins without \"You are\"", "block" in prun("Eng_P_006 here; inspector Eng Inspector_P_003", "done"))
def ttranscript(title):
    f = os.path.join(pp, "t%d.jsonl" % len(os.listdir(pp)))
    with open(f, "w") as fh:
        fh.write(json.dumps({"type": "user", "isCompactSummary": True, "message": {"content": "This session is being continued."}}) + "\n")
        fh.write(json.dumps({"type": "user", "message": {"content": "carry on"}}) + "\n")
        fh.write(json.dumps({"type": "custom-title", "customTitle": title, "sessionId": "x"}) + "\n")
    return f
def trun(title, msg):
    return subprocess.run(CMD, input=json.dumps({"transcript_path": ttranscript(title), "last_assistant_message": msg}), capture_output=True, text=True, cwd=pp,
                          env=dict(os.environ, MUSTER_PROFILE=os.path.join(pp, "profile.json"))).stdout
t("title: a summary-first chat is a worker by its title", "block" in trun("Eng_P_006", "done"))
t("title: a summary-first chat with another title is left alone", trun("my own chat", "done") == "")
lst = lambda *a: subprocess.run([*CMD, "--list", *a], capture_output=True, text=True, cwd=pp,
                                 env=dict(os.environ, MUSTER_PROFILE=os.path.join(pp, "profile.json"))).stdout
t("Orchard: --list --worker names the open line without any chat", "serve burns" in lst("--worker", "Eng_P_006"))
t("Orchard: --list --worker says nothing open for a worker with none", "nothing open" in lst("--worker", "Web_P_00x"))
t("Orchard: --list without --worker says what to give", "--worker" in lst())
t("Orchard: silent for a chat that names no crew worker", prun("hello there", "x") == "")
t("Orchard: silent for the manager", prun("You are Manager_P_005", "x") == "")

# a worker that waits on the manager must have sent the manager something this turn
def wtranscript(sent):
    f = os.path.join(pp, "w%d.jsonl" % len(os.listdir(pp)))
    lines = [{"type": "user", "message": {"content": "You are Eng_P_006."}}]
    if sent:
        lines.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "SendMessage", "input": {"to": "Manager_P_005", "message": "NEED: x"}}]}})
        lines.append({"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}})
    open(f, "w").write("\n".join(json.dumps(x) for x in lines) + "\n")
    return f
def wrun(msg, sent, cwd=pp, **env):
    d = {"transcript_path": wtranscript(sent), "last_assistant_message": msg}
    return subprocess.run(CMD, input=json.dumps(d), capture_output=True, text=True, cwd=cwd,
                          env=dict(os.environ, **env)).stdout
pe = {"MUSTER_PROFILE": os.path.join(pp, "profile.json")}
t("Orchard: a reply that waits on the manager with nothing sent is refused", "sent the manager nothing" in wrun("WAIT: Manager's choice on the route", False, **pe))
t("Orchard: allowed once a message to the manager was sent this turn", "sent the manager nothing" not in wrun("WAIT: Manager's choice on the route", True, **pe))
t("Orchard: a reply that does not wait on the manager is not refused for this", "sent the manager nothing" not in wrun("Burns route is live.", False, **pe))
t("Muster: a worker waiting on the manager with nothing sent is refused", "sent the manager nothing" in wrun("Waiting on the manager's choice.", False, cwd=wt))
t("Muster: allowed once a message to the manager was sent", "sent the manager nothing" not in wrun("Waiting on the manager's choice; job-one item 1.", True, cwd=wt))

for msg, want in (("I need to edit the manager page next", False), ("Needs the manager rules page updated", False),
                  ("Fixed the manager check and the manager file.", False), ("I am waiting on the manager", True),
                  ("The manager's call is pending", True), ("WAIT: the route; Manager's choice", True),
                  ("Needs the manager to pick one", True), ("Blocked on the manager for his go-ahead", True)):
    t("wait words: %r %s" % (msg, "refused" if want else "allowed"), ("sent the manager nothing" in wrun(msg, False, cwd=wt)) == want)
# files saved with Windows line endings read the same (Python's text mode and the program both)
for f in ("BOARD.md", "CREW.md", "OWNERS-LIST.md"):
    q = os.path.join(main, "muster", f)
    raw = open(q, "rb").read()
    open(q, "wb").write(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
o = run({"last_assistant_message": "done"})
t("CRLF files: the open order and the list item are still found", "job-one" in o and "item 1" in o and "job-fin" not in o and "item 2" not in o)

# the shell hook: the program first, Python when no program is found or an older program does not know the check (exit 2)
if PASS == "program":
    import shutil
    ROOT = os.path.abspath(os.path.join(HERE, ".."))
    def plugin(kind):
        pl = os.path.join(tempfile.mkdtemp(), "plugin")
        for d in ("hooks", "scripts"):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(pl, d), ignore=shutil.ignore_patterns("__pycache__"))
        os.makedirs(os.path.join(pl, ".claude-plugin")); open(os.path.join(pl, ".claude-plugin", "plugin.json"), "w").write("{}")
        if kind != "none":
            for d, exe in (("windows-x86_64", "muster-checks.exe"), ("macos-arm64", "muster-checks"), ("macos-x86_64", "muster-checks"), ("linux-x86_64", "muster-checks"), ("linux-arm64", "muster-checks")):
                os.makedirs(os.path.join(pl, "bin", d))
                dst = os.path.join(pl, "bin", d, exe)
                if kind == "real": shutil.copyfile(BIN, dst)
                else: open(dst, "w").write("#!/bin/sh\nexit 2\n")
                os.chmod(dst, 0o755)
        return pl
    def hook(pl, inp):
        r = subprocess.run(["sh", os.path.join(pl, "hooks", "worker-queue-check.sh")], input=json.dumps(inp), capture_output=True, text=True, cwd=wt)
        return r.returncode, r.stdout
    ev = {"last_assistant_message": "done"}
    rc, o = hook(plugin("none"), ev)
    t("hook: with no program the Python copy answers", rc == 0 and "block" in o and "job-one" in o)
    pl = plugin("real")
    open(os.path.join(pl, "scripts", "worker-queue-check.py"), "w").write("import sys\nsys.stdout.write('PYTHON RAN')\n")
    rc, o = hook(pl, ev)
    t("hook: with a program found it answers, not Python", rc == 0 and "block" in o and "job-one" in o and "PYTHON RAN" not in o)
    t("hook: the program lets a stop through when the reply names the work", hook(pl, {"last_assistant_message": "job-one and item 1: waiting on the inspector"}) == (0, ""))
    rc, o = hook(plugin("old"), ev)
    t("hook: an older program that does not know the check (exit 2) leaves it to Python", rc == 0 and "block" in o and "job-one" in o)

sys.exit(1 if bad else 0)
