#!/usr/bin/env python3
"""Muster's rules as code (D-027): one self-contained file, so a project that does not load the plugin can copy just this.

It reads one hook event from standard input and acts only in a crew chat (the chat's FIRST message names agents/<role>.md
or <Role>_<project>_<digits>); it is silent in the owner's own chats and on any error. It sends nothing; the only thing it writes is a one-line note beside a chat's transcript (a note is told to the chat once, never a refusal).

PreToolUse (a chat is about to act):
  SendMessage    a message between chats must be a six-line report (FIRST WORD, What, Where with touches:, Why, How, Need,
                 and a Usage line on DONE and READY; a READY shows a test count) or an order (To, Job, Owner's words with
                 his words in quotes, Owns, Out, Done); no "noted/thanks" replies; no ID sent twice; no new order while the week is at 90% (usage.py).
  Write/Edit/Bash  only the manager changes the owner's list, the decisions log, the crew list, the rules pages and
                 muster/CLAUDE.md; nobody saves or pushes anything under muster/.
Stop (a chat is about to end its turn; blocks at most once, never loops):
  manager        the reply to the owner is a question with its choices, a yes he must give, or "The crew is idle"; and an answer to a choice card is recorded (record-choice.py).
  other workers  the reply is a card: a bold "WORD . job" title, then two or three bullets; a card headed DONE, READY, PASS, FAIL, STUCK or NEED
                 needs a message to the manager in the same turn (item 65).
Exit 0 always; a refusal is printed as the hook's JSON.
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys

ROLE = (r"(?:Manager|Builder [A-Za-z]|Designer|Design Inspector|Inspector|Sketchpad|AI Socket|Agent Teacher)(?: [A-Z][A-Za-z0-9]+)?")
CREW_RE = re.compile(r"agents[/\\](?:manager|builder|designer|inspector|design-inspector|sketchpad|ai-socket|agent-teacher)\.md|\b%s_[^\s_][^_\n]*?(?:_\d{3})?\b" % ROLE)
MANAGER_RE = re.compile(r"agents[/\\]manager\.md|\bManager(?: [A-Z][A-Za-z0-9]+)?_[^_\n]*?(?:_\d{3})?\b")


def load_profile():
    """A project profile (profile.json beside this file, or the file named in MUSTER_PROFILE) lets another project's chat
    names, report shape, board path and choice recorder be checked. No profile means exactly Muster's own rules."""
    for cand in (os.environ.get("MUSTER_PROFILE"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "profile.json")):
        if cand and os.path.isfile(cand):
            try:
                with open(cand, encoding="utf-8") as fh:
                    d = json.load(fh)
                return d if isinstance(d, dict) else {}
            except (OSError, ValueError):
                return {}
    return {}


PROFILE = load_profile()
if PROFILE.get("crew_names"):
    CREW_RE = re.compile(CREW_RE.pattern + "|" + "|".join("(?:%s)" % x for x in PROFILE["crew_names"]))
if PROFILE.get("manager_names"):
    MANAGER_RE = re.compile(MANAGER_RE.pattern + "|" + "|".join("(?:%s)" % x for x in PROFILE["manager_names"]))
REPORT_ID = PROFILE.get("report", {}).get("require_id", True)
REPORT_USAGE = PROFILE.get("report", {}).get("require_usage", True)
ORDERS_FREE = PROFILE.get("orders") == "free"
RECORDER = PROFILE.get("record_choice", "record-choice.py")
# Between chats a message is a data record (muster-checks, the ready-made program, checks every key). This older Python copy only
# runs where no ready-made program exists; it still refuses plain sentences. "text" keeps the older six-line report.
TEXT_FORM = (os.environ.get("MUSTER_MESSAGE_FORM") or PROFILE.get("message_form") or "records") == "text"
FIRST = r"(DONE|READY|PASS|FAIL|OWNER CALL|STUCK|NEED)"
LINK = re.compile(r"\[[^\]]*\]\([^)]*\)")


# ---- the report shape (same rules as scripts/check-report.py) -------------------------------------------------
def report_problem(text):
    lines = [l for l in text.strip().splitlines() if l.strip()]
    usage = None
    if len(lines) == 7 and lines[6].startswith("Usage:"):
        usage = lines.pop()
    if len(lines) != 6:
        return "expected 6 lines%s, found %d" % (" (and a Usage line on DONE and READY)" if REPORT_USAGE else "", len(lines))
    faults = []
    if REPORT_ID:
        m = re.match(r"^%s: .+ \[ID [^\]]+-\d+\]$" % FIRST, lines[0])
    else:
        m = re.match(r"^%s: .+$" % FIRST, lines[0])
    if not m:
        faults.append("first line must be 'FIRST WORD: job name%s'" % (" [ID role-job-number]" if REPORT_ID else ""))
    bad = [label for line, label in zip(lines[1:], ["What:", "Where:", "Why:", "How:", "Need:"]) if not line.startswith(label)]
    if bad:
        faults.append("expected lines starting %s" % ", ".join(bad))
    if "touches:" not in lines[2]:
        faults.append("Where line lacks 'touches:'")
    word = m.group(1) if m else lines[0].split(":")[0].strip()
    if REPORT_USAGE and word in ("DONE", "READY") and usage is None:
        faults.append("a DONE or READY needs a Usage line (scripts/usage.py prints it)")
    if word == "READY" and not re.search(r"\d+\s*(/|of)\s*\d+|\d+ passed", lines[4]):
        faults.append("READY's How line shows no test count (write it like 'How: 12/12 passed')")
    return "; ".join(faults) if faults else None


def order_problem(text):
    """An order: lines To, Job, Owner's words (his words in quotes), Owns, Out, Accept, Done, each starting its label.
    A Contract line is optional (a hand-off between workers) but, when it is there, it must be filled."""
    labels = {}
    for l in text.splitlines():
        m = re.match(r"^\s*(To|Job|Owner'?s words|Owns|Out|Accept|Contract|Done)\s*:\s*(.*)$", l, re.I)
        if m:
            labels.setdefault(m.group(1).lower().replace("owners", "owner's"), m.group(2))
    faults = []
    missing = [n.capitalize() for n in ("to", "job", "owner's words", "owns", "out", "accept", "done") if n not in labels or not labels[n].strip()]
    if missing:
        faults.append("an order needs a filled %s line%s" % (", ".join("'%s:'" % n for n in missing), "s" if len(missing) > 1 else ""))
    if "contract" in labels and not labels["contract"].strip():
        faults.append("the Contract line is empty: name what is handed over and its shape, or leave the line out")
    if "Owner's words" not in missing and not re.search(r"[\"“][^\"”]{3,}[\"”]", labels["owner's words"]):
        faults.append("the Owner's words line must quote his words in quotation marks")
    return "; ".join(faults) if faults else None


def _token_is_manager(tok):
    """tok is a crew name or an agents/<role>.md path, as CREW_RE matched it."""
    if re.match(r"agents[/\\]", tok):
        return re.search(r"agents[/\\]manager\.md$", tok) is not None
    return re.fullmatch(r"Manager(?: [A-Z][A-Za-z0-9]+)?_[^_\n]*?(?:_\d{3})?", tok) is not None or any(
        re.fullmatch(x, tok) for x in PROFILE.get("manager_names", []))


def _own_token(first):
    """The chat's own crew name (or agents/<role>.md) in its starting note, or None (see is_manager)."""
    best = None
    for lead in (r"\bJob:\s*[*`]{0,2}", r"\b(?:you are|i am|i'm)\s+(?:the\s+)?[*`]{0,2}"):
        for m in re.finditer(lead, first, re.I):
            c = CREW_RE.match(first, m.end())
            if c and (best is None or m.start() < best[0]):
                best = (m.start(), re.sub(r"^(?:you are|i am|i'm)\s+(?:the\s+)?[*`]{0,2}", "", c.group(0), flags=re.I))  # a profile pattern may swallow "You are " before the name
                break
    return best[1] if best else None


def is_manager(first):
    """Only the chat's OWN name makes it the manager. Its own name is the first crew name that follows 'Job:', 'You are' or 'I am' (a summary says "I am **Manager_X_001**") in
    its starting note (every such place is tried: 'You are operating in a git worktree' holds no name). Else the first
    agents/<role>.md it names, else a Job line that says 'go-between' or 'record keeper'. A crew name that is merely
    mentioned ("report to Manager_X_002", "Manager_X_001 gives every order") never makes a chat the manager."""
    tok = _own_token(first)
    if tok:
        return _token_is_manager(tok)
    m = re.search(r"agents[/\\](?:manager|builder|designer|inspector|design-inspector|sketchpad|ai-socket|agent-teacher)\.md", first)
    if m:
        return _token_is_manager(m.group(0))
    return re.search(r"\bJob:[^\n]*(go-between|record keeper)", first, re.I) is not None


# ---- reading the event ----------------------------------------------------------------------------------------
def remember_first(path, first):
    """Keep a crew chat's own first message beside its transcript so it still knows who it is after a compaction (D-039)."""
    side = path + ".muster-first"
    try:
        if path and not os.path.exists(side):
            with open(side, "w", encoding="utf-8") as fh:
                fh.write(first[:6000])
    except OSError:
        pass


def first_message(path):
    # D-039: after a compaction the file may open with the summary; the chat's own first message is kept beside it
    try:
        with open(path + ".muster-first", encoding="utf-8") as fh:
            kept = fh.read()
        if kept.strip():
            return kept[:6000]
    except OSError:
        pass
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user" or d.get("isCompactSummary"):
                    continue
                c = (d.get("message") or {}).get("content", "")
                if isinstance(c, list):  # only the text blocks: a line holding only tool results is not the chat's first message
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                if not str(c).strip():
                    continue
                return str(c)[:6000]
    except OSError:
        pass
    return ""


def compact_summary(path):
    """The compaction summary's text (item 113/box-check-two): when no .muster-first file was kept, it is the one place left that names the chat."""
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") == "user" and d.get("isCompactSummary"):
                    c = (d.get("message") or {}).get("content", "")
                    if isinstance(c, list):
                        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                    return str(c)[:6000]
    except OSError:
        pass
    return ""


def first_or_summary(path, crew=None):
    """The chat's first message; but when that names no crew chat (a compaction rewrote it and no .muster-first was kept), the compaction
    summary if it says who the chat is ('I am Builder A_X', 'Job: ...')."""
    first = first_message(path)
    if not (crew or CREW_RE).search(first):
        summ = compact_summary(path)
        if summ and _own_token(summ) is not None:
            return summ
    return title_identity(path, first, crew)


TITLE_USED = []  # paths whose identity came from the title (not kept beside the transcript: a rename must take effect)


def chat_title(path):
    """The chat's own title: the last custom-title record in its transcript. "" when it cannot be read."""
    title = ""
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if "custom-title" not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") == "custom-title" and isinstance(d.get("customTitle"), str):
                    title = d["customTitle"]
    except OSError:
        return ""
    return title.strip()


def title_identity(path, first, crew=None):
    """When the first message holds no name the chat calls itself by (a compaction summary opens the file), the chat's own title does:
    'You are <title>'. A first message that names its own chat is never overridden, and a worker whose first message merely
    mentions its manager is decided by its own title, never by that mention."""
    if _own_token(first) is not None:
        return first
    t = chat_title(path)
    if t and (crew or CREW_RE).match(t):
        TITLE_USED.append(path)
        return "You are " + t
    return first


def turn_blocks(path):
    """(tool_use blocks, results text) of the current turn: everything after the last real user message."""
    uses, texts = [], []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                if d.get("type") == "user":
                    if isinstance(c, str) or any(isinstance(b, dict) and b.get("type") == "text" for b in c):
                        uses, texts = [], []
                    continue
                if d.get("type") == "assistant" and isinstance(c, list):
                    for b in c:
                        if isinstance(b, dict) and b.get("type") == "tool_use":
                            uses.append(b)
    except OSError:
        pass
    return uses


def all_sent_pairs(path):
    """The (recipient, text) of messages that were really sent: a SendMessage whose result came back without an error. A call still
    waiting for its result (this one, or a sibling sent in the same turn) and a call a hook refused do not count, so a
    refused send does not use up its ID."""
    calls, failed, done = {}, set(), set()
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                if not isinstance(c, list):
                    continue
                for b in c:
                    if not isinstance(b, dict):
                        continue
                    if d.get("type") == "assistant" and b.get("type") == "tool_use" and b.get("name") == "SendMessage":
                        calls[b.get("id")] = (str((b.get("input") or {}).get("to", "")), str((b.get("input") or {}).get("message", "")))
                    elif d.get("type") == "user" and b.get("type") == "tool_result":
                        done.add(b.get("tool_use_id"))
                        rc = b.get("content", "")
                        rc = " ".join(x.get("text", "") for x in rc if isinstance(x, dict)) if isinstance(rc, list) else str(rc)
                        if b.get("is_error") or rc.lstrip().startswith("Muster rule:") or "Muster rule:" in rc[:200]:
                            failed.add(b.get("tool_use_id"))
    except OSError:
        pass
    return [c for i, c in calls.items() if i in done and i not in failed]


def all_sent_text(path):
    return [t for _, t in all_sent_pairs(path)]


DUP_WHY = "this report (same job and first word) was already sent to this chat with nothing changed; send it again only when something changed (item 97)"


def same_report(a, b):
    """Item 97: two reports of the same job and first word with nothing changed (only the ID differs)."""
    def norm(m):
        try:
            d = json.loads(m)
            if isinstance(d, dict):
                d.pop("id", None)
                return json.dumps(d, sort_keys=True)
        except ValueError:
            pass
        mm = re.match(r"^\s*%s: (.+?) \[ID [^\]]+\]\s*\n(.*)$" % FIRST, m, re.S)
        return None if not mm else "%s|%s|%s" % (mm.group(1), mm.group(2), re.sub(r"\s+", " ", mm.group(3).strip()))
    na, nb = norm(a), norm(b)
    return na is not None and na == nb


def dup_report(to, msg, path):
    return any(t == to and same_report(m, msg) for t, m in all_sent_pairs(path))


ENDS_TURN = re.compile(r"<cross-session-message|<task-notification|<side-sessions-event|<ci-monitor-event|\[SYSTEM NOTIFICATION", re.I)
NEUTRAL = re.compile(r"^\s*(<system-reminder|Stop hook feedback)", re.I)


def bounced_this_turn(path):
    """True when a Stop hook already bounced a reply in this turn (the turn starts at the last message that is not hook feedback);
    a check bounces at most once per turn (item 57)."""
    bounced = False
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user":
                    continue
                c = (d.get("message") or {}).get("content", "")
                if isinstance(c, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        continue
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                t = str(c).strip()
                if not t:
                    continue
                if t.startswith("Stop hook feedback") or t.startswith("Stop hook blocking error"):
                    bounced = True
                elif not t.startswith("<system-reminder"):
                    bounced = False
    except OSError:
        pass
    return bounced


ASKING = re.compile(r"^\s*(what|why|how|when|where|who|which|can|could|would|will|did|does|do|is|are|was|were|should|tell|show|explain|look|check|find|list|give|say|read|open|run)\b|\b(tell me|show me|let me know|how come|what's|look at|or (is|are|do|does|should|can|would)|is (that|it|this)|do (i|we)|should (i|we)|can (i|we))\b", re.I)


def owner_asked(path):
    """True if this turn was started by the owner's typed message and it holds a question mark. The turn's starting message is
    the owner's last typed message; a message from another chat or an app event (cross-session, task, side-sessions, CI)
    ends it (an earlier question of his does not carry over), while hook feedback and system reminders change nothing."""
    last = ""
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user":
                    continue
                c = (d.get("message") or {}).get("content", "")
                if isinstance(c, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        continue
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                c = str(c)
                if not c.strip():
                    continue
                if ENDS_TURN.search(c):
                    last = ""
                elif not NEUTRAL.match(c):
                    last = c
    except OSError:
        pass
    return "?" in last or bool(ASKING.search(last))


def peer_started(path):
    """True when this turn was started by a message from another chat or an app event (cross-session, task, side-sessions,
    CI), not by the owner's typed words; hook feedback and system reminders change nothing (item 75)."""
    last = False
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user":
                    continue
                c = (d.get("message") or {}).get("content", "")
                if isinstance(c, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        continue
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                c = str(c)
                if not c.strip():
                    continue
                if ENDS_TURN.search(c):
                    last = True
                elif not NEUTRAL.match(c):
                    last = False
    except OSError:
        pass
    return last


def short_report(text):
    """A one-to-three line reply of at most 300 characters: a routine report, not a long narration."""
    t = text.strip()
    return len(t) <= 300 and len(t.splitlines()) <= 3


LETTER_ANSWER = re.compile(r"^\s*\(?([A-Da-d])\)?[.:!]*\s*$")
LETTERED = re.compile(r"^\s*\*{2,3}[A-D]\.\*{2,3}", re.M)


LETTER_LINE = re.compile(r"^\s*(?:[-+*]\s+)?(?:\*{1,3}|_)?\(?([A-D])[.)]\*{0,3}\s", re.M)  # a list marker before the letter counts as a letter line, and never a good one
GOOD_LETTER_LINE = re.compile(r"^\s*\*\*\*[A-D]\.\*\*\*\s")


TITLE_LINE = re.compile(r"^\s*\*\*[^*\n]+\s[\u00b7.]\s[^*\n]+\*\*\s*$")


def title_above_choices(text):
    """True when a bold 'WORD \u00b7 job' heading line stands above the first lettered choice line (item 120)."""
    for l in text.splitlines():
        if re.match(r"^\*\*\*[A-D]\.\*\*\*", l):
            return False
        if TITLE_LINE.match(l):
            return True
    return False


def letters_not_bold_italic(text):
    """True when the reply writes two or more lettered choice lines and any of them is not ***A.*** (bold and italic) (item 80)."""
    lines = [l for l in text.splitlines() if LETTER_LINE.match(l)]
    return len(lines) >= 2 and any(not GOOD_LETTER_LINE.match(l) for l in lines)


def typed_letter_answer(path):
    """The letter he typed (A to D) when this turn was started by his bare typed letter and the manager's last text asked a
    lettered question (***A.*** ...); else None. A message from another chat or an app event, hook feedback and system
    reminders are not his words (item 80, D-037)."""
    prev, last = "", None
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                if d.get("type") == "assistant" and isinstance(c, list):
                    t = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text").strip()
                    if t:
                        prev = t
                elif d.get("type") == "user":
                    if isinstance(c, list):
                        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                            continue
                        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                    c = str(c)
                    if not c.strip() or NEUTRAL.match(c):
                        continue
                    if ENDS_TURN.search(c):
                        last = None
                        continue
                    m = LETTER_ANSWER.match(c)
                    last = m.group(1).upper() if m and LETTERED.search(prev) else None
    except OSError:
        pass
    return last


def main_folder(cwd):
    """The project's main folder: the parent of git's common dir (a worktree copy points at it), else cwd."""
    try:
        r = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=cwd or None, capture_output=True, text=True, timeout=10)
        p = r.stdout.strip()
        if p:
            p = os.path.abspath(os.path.join(cwd or ".", p))
            return os.path.dirname(p) if os.path.basename(p) == ".git" else cwd
    except Exception:
        pass
    return cwd


NOREPEAT = " Your reply already reached the owner: do not write it again. Do what this asks, then end with at most one new line, or nothing."
# Two groups (docs/checks.md lists every check): a SAFETY STOP is on for every project, with no switch; a HOUSE RULE (everything about how a chat
# talks, asks, reports and orders) has its own switch per project, "house_rules": {"<name>": false} in the project's profile. A house rule
# switched off never reaches that project. A house rule made after this list starts off for every project but Muster (NEW_HOUSE).
SAFETY = {"guard", "helper-ships", "note-secret", "usage-limit", "muster-not-saved"}
NEW_HOUSE = {"ready-to-inspector", "verdict-from-inspector", "crew-records", "order-solved"}


def rule_on(rid):
    if rid in SAFETY:
        return True
    sw = PROFILE.get("house_rules")
    if isinstance(sw, dict) and rid in sw:
        return bool(sw[rid])
    if rid in NEW_HOUSE:
        return str(PROFILE.get("name") or "Muster") == "Muster"
    return True


def group_label(rid):
    """Every refusal names its group and the project whose rule it is, so a meshing of two projects' rules is seen at once."""
    if rid in SAFETY:
        return " [safety stop \"%s\": on for every project, no switch]" % rid
    return " [house rule \"%s\" of Muster; a project's profile can switch it off]" % rid


def deny(rid, reason):
    """Refuse a tool call; False (and nothing said) when the rule is a house rule this project has switched off."""
    if not rule_on(rid):
        return False
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": "Muster rule: " + reason + group_label(rid)}}))
    return True


def block(rid, reason):
    if not rule_on(rid):
        return False
    print(json.dumps({"decision": "block", "reason": "Muster rule: " + reason + group_label(rid) + NOREPEAT}))
    return True


# ---- PreToolUse -----------------------------------------------------------------------------------------------
_SOC = r"(?:noted|received|thanks|thank you|got it|ok(?:ay)?|ack(?:nowledged)?|will do|and)"
SOCIAL = re.compile(r"^\s*%s\b(?:[\s.,!;&-]+%s\b)*[\s.,!;&-]*$" % (_SOC, _SOC), re.I)  # only social words, however many ("noted, thanks")
PROTECTED = re.compile(r"/muster/(?:crews/[^/]+/)?(OWNERS-LIST\.md|DECISIONS-LOG\.md|CREW\.md|CLAUDE\.md|rules/|RULES-PAGE\.md|REPORT\.md)")
PROFILE_PROTECTED = None
if PROFILE.get("protected"):  # a project's own manager-only paths (regexes on the path with forward slashes)
    PROFILE_PROTECTED = re.compile("|".join("(?:%s)" % x for x in PROFILE["protected"]))
    PROTECTED = re.compile(PROTECTED.pattern + "|" + PROFILE_PROTECTED.pattern)


def shell_write_targets(cmd):
    """Paths a shell command writes to: a redirect (> or >>), tee, sed -i, and the destination of cp, mv or install."""
    import shlex
    out = []
    for seg in re.split(r"[;&|\n]+", cmd):
        for m in re.finditer(r"(?<![<>&0-9])\d?>>?\s*(\"[^\"]+\"|'[^']+'|[^\s;&|<>]+)", seg):
            out.append(m.group(1).strip("\"'"))
        seg2 = re.sub(r"\d?>>?\s*(\"[^\"]+\"|'[^']+'|[^\s;&|<>]+)", " ", seg)
        try:
            words = shlex.split(seg2)
        except ValueError:
            words = seg2.split()
        if not words:
            continue
        i = 0
        while i < len(words) and (words[i] in ("sudo", "command", "env") or "=" in words[i].split("/")[0]):
            i += 1
        if i >= len(words):
            continue
        prog, args = os.path.basename(words[i]), [w for w in words[i + 1:]]
        files = [w for w in args if not w.startswith("-")]
        if prog == "tee":
            out += files
        elif prog == "sed" and any(re.match(r"-[A-Za-z]*i", w) or w.startswith("--in-place") for w in args):
            out += files[1:] if len(files) > 1 else []
        elif prog in ("cp", "mv", "install", "rsync", "ln") and files:
            out.append(files[-1])
        elif prog == "dd":
            out += [w[3:] for w in args if w.startswith("of=")]
    return out


NAME_NUM = re.compile(r"^(.+?_[^_\s|]+?)(?:_(\d{3}))?$")  # D-040: a name is <Role>_<project>; old names may still carry a number
ID_RE = re.compile(r"local_[^\s|]+")


def crew_of_name(name):
    """Several crews in one project (item 134): the crew word in a chat name ("Builder A Evidence_Muster" is crew evidence), else None."""
    m = re.match(r"^(?:Manager|Builder [A-Za-z]|Designer|Design Inspector|Inspector|Sketchpad|AI Socket|Agent Teacher) ([A-Z][A-Za-z0-9]+)_", (name or "").strip())
    return m.group(1).lower() if m else None


def _crew_names(root):
    """[(crew, chat name)] of every chat the crews' own lists (muster/crews/<crew>/CREW.md, 'Running now') name, read live."""
    base = os.path.join(root or "", "muster", "crews")
    out = []
    try:
        crews = sorted(os.listdir(base))
    except OSError:
        return out
    for crew in crews:
        try:
            text = open(os.path.join(base, crew, "CREW.md"), encoding="utf-8").read()
        except OSError:
            continue
        mm = re.search(r"## Running now(.*?)(?:\n## |\Z)", text, re.S)
        for l in (mm.group(1) if mm else "").splitlines():
            if l.lstrip().startswith("|"):
                cell = l.strip().strip("|").split("|")[0].strip().strip("*`")
                if cell and cell != "Name" and not set(cell) <= set("-: "):
                    out.append((crew.lower(), cell))
    return out


def _name_key(name):
    m = NAME_NUM.match(name or "")
    return m.group(1) if m else (name or "")


def own_crew(first, root=None):
    """This chat's crew (item 134): the crew list that names it (whatever the owner called it), else the crew word in its name; None is
    the main crew. A name the built-in shapes do not know (Shapes_MyProject) is found by the listed names after 'Job:' / 'You are'."""
    listed = _crew_names(root) if root else []
    tok = _own_token(first) or ""
    if listed and tok:
        for crew, name in listed:
            if _name_key(name) == _name_key(tok):
                return crew
    if tok:
        return crew_of_name(tok)
    best = None
    for lead in (r"\bJob:\s*[*`]{0,2}", r"\b(?:you are|i am|i'm)\s+(?:the\s+)?[*`]{0,2}"):
        for m in re.finditer(lead, first or "", re.I):
            tail = first[m.end():]
            for crew, name in listed:
                if re.match(re.escape(_name_key(name)) + r"(?![A-Za-z0-9])", tail) and (best is None or m.start() < best[0]):
                    best = (m.start(), crew)
    return best[1] if best else None


def listed_chat(first, data):
    """item 134: a chat whose name the built-in shapes do not know is still a crew chat when a crew's own list names it. Cheap: only a first note
    holding a Name_Project-looking word is looked up, and only the crews' lists are read."""
    if not re.search(r"[A-Za-z0-9]_[A-Za-z0-9]", first or ""):
        return False
    return own_crew(first, main_folder(data.get("cwd") or os.getcwd())) is not None


def crew_records_problem(first, path, cwd=None):
    """A crew's records live in muster/crews/<crew>/; the main crew's stay in muster/. A chat writes only its own crew's records; the shared
    ones (decisions, rules pages, muster/CLAUDE.md, the main board) only the main crew. Off with no crew word, no crew list and no muster/crews/ path."""
    p = str(path).replace("\\", "/")
    m = re.search(r"/muster/crews/([^/]+)/", p)
    shared = re.search(r"/muster/(?:BOARD\.md|BOARD-ARCHIVE\.md|OWNERS-LIST\.md|DECISIONS-LOG\.md|CREW\.md|GOAL\.md|RULES-PAGE\.md|REPORT\.md|CLAUDE\.md|rules/|handovers/)", p)
    if not m and not shared:
        return None
    mine = own_crew(first, main_folder(cwd) if cwd is not None else None)
    base = p.rsplit("/", 1)[-1]
    if m:
        theirs = m.group(1).lower()
        if mine != theirs:
            return "%s is crew %s's record: only that crew's own chats write it; send its manager a NEED (a record with a crew key) or put the question to the owner" % (base, theirs)
        return None
    if mine:
        return "%s belongs to the main crew or is shared by all crews (one named writer, the main manager): write your own crew's records under muster/crews/%s/ and send the main manager a NEED for a shared change" % (base, mine)
    return None


def _crew_lists(root, crew=None):
    """[(path, is Muster's own crew.md)]: the crew lists, read live every time (item 94). A crew worker reads only its own crew's list."""
    if crew:
        return [(os.path.join(root, "muster", "crews", crew, "CREW.md"), True)]
    lists = [(os.path.join(root, "muster", "CREW.md"), True)]
    if PROFILE.get("crew_list"):
        lists.append((os.path.join(root, PROFILE["crew_list"]), False))
    return lists


def _is_manager_name(name):
    return re.fullmatch(r"Manager(?: [A-Z][A-Za-z0-9]+)?_[^_\s|]+(?:_\d{3})?", name) is not None or any(re.search("^(?:%s)$" % x, name) for x in PROFILE.get("manager_names", []))


def crew_rows(root, crew=None):
    """[(name, chat id, is a manager)] of the crew list rows that are running: the 'Running now' table. A profile's list with no such heading is read
    in full; one that has it keeps its archived and history rows out. A note in brackets after a name is not part of the name."""
    out = []
    for path, own in _crew_lists(root, crew):
        try:
            text = open(path, encoding="utf-8").read()
        except OSError:
            continue
        m = re.search(r"(?m)^## Running now((?s:.*?))(?:\n## |\Z)", text)
        if own or m:
            text = m.group(1) if m else ""
        for l in text.splitlines():
            if not l.lstrip().startswith("|"):
                continue
            cells = [c.strip().strip("*`") for c in l.strip().strip("|").split("|")]
            idm = ID_RE.search(l)
            if cells:
                cells[0] = re.sub(r"\s*\([^()]*\)$", "", cells[0]).strip("*`")
            if cells and NAME_NUM.match(cells[0]) and (idm or not own):
                out.append((cells[0], idm.group(0) if idm else "", _is_manager_name(cells[0])))
    return out


def managers_in_force(root, crew=None):
    """[(name, id)] the newest manager of each project in the crew lists: the manager a worker's report goes to, never the one in its memory."""
    best = {}
    for name, cid, mgr in crew_rows(root, crew):
        m = NAME_NUM.match(name)
        if mgr and m and (m.group(1) not in best or int(m.group(2) or 0) >= int(NAME_NUM.match(best[m.group(1)][0]).group(2) or 0)):
            best[m.group(1)] = (name, cid)
    return list(best.values())


def recipient_is_manager(to, root, crew=None):
    """True when `to` is the manager in force (item 101). With a crew list that names managers, only the newest one counts: an
    older manager's name or id, from a worker's memory, no longer does. With no readable list: any Manager name, as before."""
    to = str(to).strip()
    force = managers_in_force(root, crew)
    if force:
        return any(to and to in (n, i) for n, i in force)
    if crew:
        return re.search(r"(?i)\bManager %s_" % re.escape(crew), to) is not None
    if re.search(r"\bManager", to):
        return True
    for path, _ in _crew_lists(root):
        try:
            for l in open(path, encoding="utf-8"):
                if to and to in l and (l.lstrip("| ").startswith("Manager") or MANAGER_RE.match(l.lstrip("| "))):
                    return True
        except OSError:
            pass
    return False


def manager_now(root):
    force = managers_in_force(root)
    return "; the manager in force is " + " / ".join("%s (%s)" % (n, i) if i else n for n, i in force) + " (from the crew list)" if force else ""


def sessions_dir():
    d = os.environ.get("MUSTER_SESSIONS_DIR")
    if d:
        return d
    home = os.path.expanduser("~")
    for c in (os.path.join(home, "Library", "Application Support", "Claude", "claude-code-sessions"),
              os.path.join(os.environ.get("APPDATA", ""), "Claude", "claude-code-sessions"),
              os.path.join(home, ".config", "Claude", "claude-code-sessions")):
        if os.path.isdir(c):
            return c
    return ""


def session_record(cid):
    """The app's session record for a chat id (read-only), or None."""
    import glob
    base = sessions_dir()
    for f in glob.glob(os.path.join(base, "*", "*", cid + ".json")) if base and cid else []:
        try:
            return json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return None


def sends_all(path):
    """[(recipient, text)] of every message the chat sent (SendMessage 'to', or the app's send_message 'session_id')."""
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                for b in c if isinstance(c, list) else []:
                    if isinstance(b, dict) and d.get("type") == "assistant" and b.get("type") == "tool_use" and (b.get("name") == "SendMessage" or str(b.get("name")).endswith("send_message")):
                        i = b.get("input") or {}
                        out.append((str(i.get("to") or i.get("session_id") or ""), str(i.get("message") or "")))
    except OSError:
        pass
    return out


TIMED_NUM = re.compile(r"\b(?:\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty|forty|forty-five|sixty|ninety|a|an|half(?: an?)?|a couple of|couple of|a few|few|several)[\s-]*(?:minutes?|mins?|hours?|hrs?)\b", re.I)
TIMED_WORD = re.compile(r"\b(?:wait(?:s|ing)?|sampl\w*|soak\w*|watch\w*|poll\w*|observ\w*|live run|overnight|apart)\b", re.I)
TIMED_NOTE = ("an order that asks for a timed wait (item 132): prove it from saved history, stored data, logs or a replay instead of waiting on the clock; "
              "a deploy's one-time 'verify live' and the deploy lock's 'wait and rerun' stay allowed")


def timed_wait_in_order(text):
    """Item 132, flag only: an ORDER whose Accept or Do line (or a JSON order's note) asks for a number of minutes or hours to wait, a soak, or two reads
    N apart. Chosen: a plain pattern (a time number AND a wait word on one line, or 'soak', or 'read twice ... apart'); a line about the deploy lock is skipped."""
    for line in str(text or "").splitlines():
        if re.search(r"\block\b", line, re.I):
            continue
        if re.search(r"\bsoak\w*\b", line, re.I) or (TIMED_NUM.search(line) and TIMED_WORD.search(line)) or re.search(r"\b(?:read|reads|pull|pulls)\b[^.\n]{0,30}\btwice\b[^.\n]{0,40}\bapart\b", line, re.I):
            return True
    return False


SOLVED_WHY = "an order carries a filled 'Who has solved this:' line: who already solved this problem (code, data, services, people), what you read to judge it, and why building is still justified if nothing does"


def solved_missing(text):
    return re.search(r"(?im)^\s*Who has solved this[^:\n]*:[ \t]*\S", str(text or "")) is None


def board_order_unsolved(root, job):
    """True when the main board's newest ORDER entry for this job has no filled 'Who has solved this:' line (no entry: nothing to check)."""
    try:
        text = open(os.path.join(root, "muster", "BOARD.md"), encoding="utf-8").read()
    except OSError:
        return False
    last = None
    for block in re.split(r"(?m)^(?=### )", text):
        head = block.splitlines()[0] if block else ""
        if re.search(r"\|\s*ORDER\s*\|", head) and head.rstrip().split("|")[-1].strip() == job:
            last = block
    return last is not None and solved_missing(last)


def new_order_unsolved(path, text):
    """True when the text brings a new ORDER entry (a '### ' heading the file does not hold yet, with a Do: line) that has no 'Who has solved this:' line;
    older entries in a whole-file write neither count for it nor against it."""
    try:
        old = open(path, encoding="utf-8").read()
    except OSError:
        old = ""
    for block in re.split(r"(?m)^(?=### )", text):
        head = block.splitlines()[0] if block else ""
        if head.startswith("### ") and head in old.splitlines():
            continue
        if board_order_lines(block) and re.search(r"(?m)^Do[^:\n]*:", block) and solved_missing(block):
            return True
    return False


def board_order_lines(text):
    """The Accept: and Do: lines of an ORDER entry written to a board (empty when the text holds no ORDER header)."""
    t = str(text or "")
    if not re.search(r"\|\s*ORDER\s*\||\bORDER\b\s*\|", t):
        return ""
    return "\n".join(l for l in t.splitlines() if re.match(r"\s*(?:Accept|Do)\b[^:\n]*:", l))


def goal_problem(root, job):
    """The weekly goal (muster/GOAL.md, set by the manager from the owner's words): an ORDER whose job is not on its set list waits.
    No goal, or a goal with no set list, enforces nothing; the owner can change it any time (scripts/goal.py set)."""
    try:
        text = open(os.path.join(root or ".", "muster", "GOAL.md"), encoding="utf-8").read()
    except OSError:
        return None
    m = re.search(r"^Set list.*?:\s*\n((?:- .*\n?)*)", text, re.M)
    jobs = [l[2:].strip() for l in (m.group(1).splitlines() if m else []) if l.startswith("- ") and l[2:].strip()]
    if not jobs or job in jobs:
        return None
    w = re.search(r'^Goal \(his words\):\s*"(.*)"\s*$', text, re.M)
    d = re.search(r"^Done when:\s*(.*)$", text, re.M)
    return ('the owner\'s goal for the team is "%s" (done when: %s) and the job %s is not on its set list, so it waits. '
            "He can change the goal any time: ask him, then run scripts/goal.py set" % (w.group(1) if w else "", d.group(1).strip() if d else "not said", job))


def usage_at_limit(root):
    for cand in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "usage.py"),
                 os.path.join(root or ".", ".muster-checks", "usage.py")):
        if os.path.isfile(cand):
            try:
                return subprocess.run([sys.executable, cand], capture_output=True, text=True, timeout=20).returncode == 3
            except Exception:
                return False
    return False


NOTE_SECRET = re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9]{12,}|ghp_[A-Za-z0-9]{12,}|AKIA[A-Z0-9]{12,}|BEGIN [A-Z ]*PRIVATE KEY|password\s*[:=]|api[_-]?key\s*[:=]|token\s*[:=]", re.I)
HELPER_ROLES = ("manager", "builder", "designer", "inspector", "design-inspector", "sketchpad", "ai-socket", "agent-teacher")
HELPER_ASK = re.compile(r"scripts[/\\]ship\.sh|\bgit\s+push\b|\bSendMessage\b|\bAskUserQuestion\b", re.I)
HELPER_NEG = re.compile(r"\b(never|not|no|without|don't|do not)\b|n't\b", re.I)


def helper_problem(inp, manager):
    """Helpers (item 36): a subagent may not stand in for a worker (only the manager's fresh checker uses the inspector
    definition), and its brief may not ask it to ship, push, message other chats or ask the owner."""
    kind = str(inp.get("subagent_type", "")).strip().lower()
    if kind.startswith("muster:"):
        kind = kind[7:]
    if kind in HELPER_ROLES and not (manager and kind == "inspector"):
        if deny("helper-stand-in", "a helper never stands in for a worker or the Inspector chat (%s); use a plain helper for the side job "
                    "(only the manager's fresh checker for a small piece uses the inspector definition)" % kind): return
    for line in str(inp.get("prompt", "")).splitlines():
        if HELPER_ASK.search(line) and not HELPER_NEG.search(line):
            if deny("helper-ships", "a helper never ships, pushes, messages other chats or talks to the owner; take that out of its brief and do it yourself"): return


# item 88: a question is about how something looks on screen when it holds a picture word, or a word like look/design/style
# together with a word for something on a screen; "looks right" in a rules choice is not that
LOOK = re.compile(r"\b(colou?rs?|mock-?ups?|layouts?|fonts?|icons?|logos?|pictures?|images?|screenshots?|appearance|visuals?|dark mode|light mode|spacing|banners?)\b", re.I)
LOOK_WEAK = re.compile(r"\b(looks?|looking|designs?|styl(?:e|es|ing)|themes?)\b", re.I)
LOOK_SCREEN = re.compile(r"\b(pages?|screens?|sites?|websites?|apps?|buttons?|headers?|footers?|tiles?|cards?|charts?|dashboards?|tabs?|menus?|ui|display|phones?|mobile|windows?|panes?|panels?|texts?|on screen|homepage|web)\b", re.I)
IMG = re.compile(r"\.(png|jpe?g|gif|webp|svg|html?|pdf)\b", re.I)


def pictures_shown(uses):
    """Show first (item 63): pictures were shown to him in this turn (send-file, an artifact, or card option previews)."""
    for u in uses:
        inp = u.get("input") or {}
        name = u.get("name")
        if name == "SendUserFile" and (IMG.search(json.dumps(inp)) or inp.get("display") == "render"):
            return True
        if name == "Artifact":
            return True
        if name == "AskUserQuestion":
            for q in inp.get("questions") or []:
                if any(isinstance(o, dict) and o.get("preview") for o in q.get("options") or []):
                    return True
    return False


def question_part(text):
    """Item 88: only the sentences that end in a question mark, never a lettered choice line; a word like layout elsewhere in the reply is not a look question."""
    out = []
    for line in text.splitlines():
        if re.match(r"^\s*\W*[A-Z]\.\W", line):
            continue
        out += re.findall(r"[^.!?\n]*\?", line)
    return " ".join(out)


def look_unshown(question, uses):
    return bool(LOOK.search(question) or (LOOK_WEAK.search(question) and LOOK_SCREEN.search(question))) and not pictures_shown(uses)


# item 108: a chat's own memory folder (~/.claude/projects/<project>/memory/) never holds crew rules
MEMORY_DIR = re.compile(r"/\.claude/projects/[^/]+/memory/")
CREW_RULE_WORDS = re.compile(r"\b[Mm]uster\b|\bcrew\b|rules page|\bD-0\d\d\b|\bitem \d{2,3}\b|\b(?:Manager|Builder|Inspector|Designer)[ _]|\b(?:READY|STUCK)\b")
MEMORY_WHY = "the Muster files are the only rulebook (item 108): do not write crew rules into your own memory; if a rule is missing or wrong, send the manager a NEED"

# ---- blocking guards (item 117): a project's own config ("guard" in its profile) says which folders are protected and which public repos it may push to
SECRET_SHAPES = re.compile(
    r"AKIA[0-9A-Z]{16}|\bgh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|\bxox[abprs]-[A-Za-z0-9-]{10,}|\b[sr]k_live_[A-Za-z0-9]{16,}"
    r"|\bsk-ant-[A-Za-z0-9_-]{20,}|\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}|\bAIza[0-9A-Za-z_-]{35}|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")
ENV_LINE = re.compile(r"^[ \t]*(?:export[ \t]+)?[A-Za-z][A-Za-z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD|PASSWD|PRIVATE)[A-Za-z0-9_]*[ \t]*=[ \t]*[\"']?([^\s\"'#]{8,})", re.M)
PLACEHOLDER = re.compile(r"^(?:<.*>|\$.*|\{\{.*|%.*%|\.{3,}|\*{3,}|x{3,}.*|X{3,}.*|your[-_ ].*|my[-_ ].*|changeme.*|change[-_]me.*|replace.*|example.*|placeholder.*|dummy.*|redacted.*|secret|password|token|none|null|todo|test.*|(.)\1{5,})$", re.I)
SECRET_WHY = "a key or secret value is about to be written into %s (item 117): keep it in an ignored .env file, never in a tracked file, a commit message or a message; a placeholder like <your-key> or a .env.example is fine"


def secret_in(text):
    """The first key-shaped or .env-style secret in the text, or None. Placeholders and examples never count."""
    m = SECRET_SHAPES.search(text)
    if m:
        return m.group(0)[:6] + "..."
    for mm in ENV_LINE.finditer(text):
        if not PLACEHOLDER.match(mm.group(1)):
            return mm.group(0).split("=")[0].strip() + "=..."
    return None


def guard_conf():
    g = PROFILE.get("guard")
    return g if isinstance(g, dict) else None


def under(path, folder):
    path, folder = path.replace("\\", "/").rstrip("/"), folder.replace("\\", "/").rstrip("/")
    return path == folder or path.startswith(folder + "/")


def in_protected(path, conf):
    """Inside a protected main folder, but not in a crew copy under its .claude/worktrees (those are the crew's own to change)."""
    p = os.path.normpath(path).replace("\\", "/")
    for f in conf.get("protected_folders") or []:
        if under(p, f) and not under(p, f.rstrip("/") + "/.claude/worktrees"):
            return True
    return False


def repo_of(url):
    m = re.search(r"github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", url.strip())
    return (m.group(1), m.group(2)) if m else None


def repo_public(owner, name):
    """True/False from the GitHub CLI; None when it cannot be told (offline, no gh): then nothing is refused."""
    forced = os.environ.get("MUSTER_GUARD_PUBLIC")  # the self-tests say which repos count as public, with no network
    if forced is not None:
        return name in [x.strip() for x in forced.split(",") if x.strip()]
    try:
        r = subprocess.run(["gh", "repo", "view", "%s/%s" % (owner, name), "--json", "isPrivate", "-q", ".isPrivate"], capture_output=True, text=True, timeout=8)
    except (OSError, subprocess.SubprocessError):
        return None
    out = r.stdout.strip()
    return {"false": True, "true": False}.get(out)


def git_words(seg):
    import shlex
    try:
        return shlex.split(seg)
    except ValueError:
        return seg.split()


def guard_shell(cmd, cwd, conf):
    cur = cwd or os.getcwd()
    for seg in re.split(r"&&|\|\||[;&|\n]", cmd):
        w = git_words(seg)
        if not w:
            continue
        if w[0] == "cd" and len(w) > 1:
            cur = os.path.normpath(os.path.join(cur, os.path.expanduser(w[1])))
            continue
        i = 0
        while i < len(w) and (w[i] in ("sudo", "command", "env") or "=" in w[i].split("/")[0]):
            i += 1
        if i >= len(w) or os.path.basename(w[i]) != "git":
            continue
        a = w[i + 1:]
        where = cur
        while a and a[0].startswith("-"):
            if a[0] == "-C" and len(a) > 1:
                where = os.path.normpath(os.path.join(cur, os.path.expanduser(a[1])))
                a = a[2:]
            else:
                a = a[1:]
        if not a:
            continue
        sub, rest = a[0], a[1:]
        if conf.get("protected_folders") and in_protected(where, conf):
            bad = (sub == "reset" or (sub == "stash" and not (rest and rest[0] in ("list", "show")))
                   or (sub == "checkout" and any(r in (".", "-f", "--force") for r in rest))
                   or (sub == "restore" and any(r == "." for r in rest)))
            if bad:
                return "git %s is not run in a protected main folder (item 117): it can throw away other chats' unsaved work; do it in your own copy, or ask the manager" % sub
        if sub == "push":
            pos = [r for r in rest if not r.startswith("-")]
            remote = pos[0] if pos else "origin"
            url = remote
            if not re.search(r"github\.com", remote):
                try:
                    url = subprocess.run(["git", "-C", where, "remote", "get-url", remote], capture_output=True, text=True, timeout=5).stdout.strip()
                except (OSError, subprocess.SubprocessError):
                    url = ""
            rp = repo_of(url)
            if rp:
                named = [x for x in conf.get("public_repos") or [] if isinstance(x, dict) and x.get("name") == rp[1]]
                if named:
                    return "a push to %s goes only through its scanner (item 117): run %s" % (rp[1], named[0].get("scanner") or "the project's scanner")
                if rp[1] not in (conf.get("push_allowed") or []) and repo_public(*rp):
                    return "%s is a public repo and this project does not allow pushing to it (item 117): ask the manager" % rp[1]
    return None


def guard_problem(tool, inp, cwd, conf):
    """Item 117: the blocking hooks. Returns the one-line reason to refuse, or None."""
    if tool == "Bash":
        cmd = str(inp.get("command", ""))
        why = guard_shell(cmd, cwd, conf)
        if why:
            return why
        if re.search(r"\bgit\s+(?:-C\s+\S+\s+)?commit\b", cmd) and secret_in(cmd):
            return SECRET_WHY % "a commit message"
        return None
    if tool == "SendMessage":
        return SECRET_WHY % "a message" if secret_in(str(inp.get("message", ""))) else None
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        path = str(inp.get("file_path", ""))
        body = " ".join(str(inp.get(k, "")) for k in ("content", "new_string", "new_source"))
        if re.search(r"\.env\.(?:example|sample|template|dist)$", path):
            return None
        if secret_in(body):
            folder = os.path.dirname(path) or "."
            try:
                ignored = subprocess.run(["git", "-C", folder, "check-ignore", "-q", path], capture_output=True, timeout=5).returncode == 0
            except (OSError, subprocess.SubprocessError):
                ignored = False
            if not ignored:
                return SECRET_WHY % "a tracked file"
    return None


def news_route_problem(manager, first, to, msg, root):
    """One-message-once: news reaches each chat once. A READY goes to the inspector, never the manager's chat (the inspector copies
    the manager with its verdict); a PASS or FAIL comes only from an inspector (or the manager), never relayed by a builder or designer.
    Returns (rule id, plain reason) or None. A chat whose own name is not known is let through."""
    if manager:
        return None
    try:
        kind = str(json.loads(msg).get("kind", ""))
    except (ValueError, AttributeError):
        m = re.match(r"^\s*\**(READY|PASS|FAIL)\b", msg)
        kind = m.group(1) if m else ""
    if kind == "READY" and recipient_is_manager(to, root, own_crew(first, root)):
        return ("ready-to-inspector", "a READY goes to the inspector only, never to the manager's chat: the inspector sends the manager its copy with its verdict, so the manager's chat wakes once, not three times; send this READY to the inspector")
    if kind in ("PASS", "FAIL"):
        tok = _own_token(first)
        if tok and "inspector" not in tok.lower():
            return ("verdict-from-inspector", "only an inspector sends PASS or FAIL, and never as a relay: the inspector's own message already reaches the manager, so do not pass it on; send nothing, or a READY to the inspector for new work")
    return None


def pretool(data, manager):
    tool = data.get("tool_name", "")
    inp = data.get("tool_input") or {}
    root = main_folder(data.get("cwd"))
    conf = guard_conf()
    if conf is not None:
        why = guard_problem(tool, inp, data.get("cwd") or "", conf)
        if why:
            if deny("guard", why): return
    if manager and playback_turn(data.get("transcript_path") or "") and (tool in PLAYBACK_TOOLS or tool.endswith("start_session")
                                                                       or (tool == "Bash" and PLAYBACK_BASH.search(str(inp.get("command", ""))))):
        if deny("playback", PLAYBACK_WHY): return
    if tool in ("Agent", "Task"):
        return helper_problem(inp, manager)
    if tool.endswith("start_session"):
        t = str(inp.get("title", ""))
        if re.match(r"^\s*start\s+\S+_\S+?(?:_\d{3})?\s*$", t, re.I):
            if deny("start-title", "a started chat's card title is its final name: use the worker's full name without a prefix (not \"%s\")" % t): return
        return
    if tool.endswith("__wrap_up"):  # item 119: the app's next-step box is not used; questions go only through Muster's clickable choices
        if str(inp.get("ask", "")).strip() or inp.get("actions"):
            if deny("wrapup-box", "no question or buttons in the app's wrap-up call (item 119): call it again with recap only (leave ask and actions out), so no grey next-step box is drawn; put any question to the owner in the chat as lettered choices (***A.*** ... with a blank line between, your pick marked \"my pick\")"): return
        return
    if tool == "AskUserQuestion":
        if manager:  # item 80, D-037: a card locks the chat until he answers
            if deny("choice-card", "no choice card (it locks the chat until he answers): write the question in the chat as lettered lines, ***A.*** ... one per line with a blank line between, your pick marked \"my pick\"; he answers by typing a letter. Keep working on anything that does not depend on his answer"): return
        return
    if tool == "SendMessage":
        msg = str(inp.get("message", ""))
        if SOCIAL.match(msg):
            if deny("no-thanks", "no 'noted' or 'thanks' replies; send a message only when someone must act"): return
        route = news_route_problem(manager, first_message(data.get("transcript_path") or ""), str(inp.get("to", "")), msg, root)
        if route and route[0] == "ready-to-inspector":
            if deny("ready-to-inspector", route[1]): return
        if route and route[0] == "verdict-from-inspector":
            if deny("verdict-from-inspector", route[1]): return
        if not TEXT_FORM:
            try:
                ok = isinstance(json.loads(msg), dict)
            except ValueError:
                ok = False
            if not ok:
                if deny("record-form", "a message between chats is a data record (one JSON object with fixed keys), never sentences; see muster/REPORT.md"): return
            rec = json.loads(msg)
            why = question_order_problem(manager, root, msg, rec, data.get("transcript_path") or "")
            if why:
                if deny("question-order", why): return
            note = rec.get("note")
            NOTE_WHY = "a note is one plain line of text, 1 to 400 characters, with no key, password or token; longer detail goes in a notes file the note names"
            if isinstance(note, str) and NOTE_SECRET.search(note):
                if deny("note-secret", NOTE_WHY): return  # a safety stop: a key, password or token in a note
            if note is not None and (not isinstance(note, str) or not note.strip() or len(note) > 400 or any(ord(c) < 32 for c in note)):
                if deny("note-shape", NOTE_WHY): return
            if rec.get("kind") == "ORDER" and isinstance(note, str) and timed_wait_in_order(note):
                note_add(data.get("transcript_path") or "", "note-timed-wait", TIMED_NOTE)
            if rec.get("kind") == "ORDER" and rec.get("action") not in ("ship", "hold", "start"):
                if deny("order-action", "an ORDER needs action: ship, hold or start (what happens after the work)"): return
            if rec.get("kind") == "ORDER" and board_order_unsolved(root, str(rec.get("job", ""))):
                if deny("order-solved", SOLVED_WHY): return
            if rec.get("kind") == "ORDER":
                why = goal_problem(root, str(rec.get("job", "")))
                if why:
                    if deny("order-goal", why): return
                if usage_at_limit(root):  # the standing rule: at 90% of the week no new order (D-016); the text form has always held it
                    if deny("usage-limit", "the week is at 90% or more (scripts/usage.py exits 3): start no new order; finish and park what is running"): return
            if dup_report(str(inp.get("to", "")), msg, data.get("transcript_path") or ""):
                if deny("dup-report", DUP_WHY): return
            return
        why = question_order_problem(manager, root, msg, None, data.get("transcript_path") or "")
        if why:
            if deny("question-order", why): return
        if ORDERS_FREE and not re.match(r"^\s*%s\s*:" % FIRST, msg):
            return  # this project has no order shape: only a message that claims to be a report is checked
        bad_report = report_problem(msg)
        bad_order = order_problem(msg)
        if bad_report and bad_order:
            first = msg.strip().splitlines()[0] if msg.strip() else ""
            if re.match(r"^\s*(To|Job)\s*:", first, re.I) or re.search(r"^\s*Job\s*:", msg, re.M | re.I):
                if deny("report-shape", "a message between chats is a six-line report or an order, and this order is wrong: " + bad_order): return
            if deny("report-shape", "a message between chats is a six-line report or an order, and this report is wrong: " + bad_report): return
        m = re.match(r"^\s*%s: .+ \[ID ([^\]]+)\]" % FIRST, msg)
        if m:
            sent = all_sent_text(data.get("transcript_path") or "")
            if any(("[ID %s]" % m.group(2)) in s for s in sent):
                if deny("dup-id", "this report's ID [%s] was already sent; a repeat is dropped" % m.group(2)): return
        if m and dup_report(str(inp.get("to", "")), msg, data.get("transcript_path") or ""):
            if deny("dup-report", DUP_WHY): return
        if not bad_order and solved_missing(msg):
            if deny("order-solved", SOLVED_WHY): return
        if not bad_order and timed_wait_in_order("\n".join(l for l in msg.splitlines() if re.match(r"\s*(?:Accept|Do)\b[^:\n]*:", l, re.I))):
            note_add(data.get("transcript_path") or "", "note-timed-wait", TIMED_NOTE)
        if not bad_order and usage_at_limit(root):
            if deny("usage-limit", "the week is at 90% or more (scripts/usage.py exits 3): start no new order; finish and park what is running"): return
        return
    # item 108, D-027: the Muster files are the only rulebook; no crew chat writes crew rules into its own memory
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        mp = str(inp.get("file_path", "")).replace("\\", "/")
        body = " ".join(str(inp.get(k, "")) for k in ("content", "new_string", "new_source"))
        if MEMORY_DIR.search(mp) and CREW_RULE_WORDS.search(body):
            if deny("memory-rules", MEMORY_WHY): return
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        _ot = " ".join(str(inp.get(k, "")) for k in ("content", "new_string"))
        _ol = board_order_lines(_ot)
        if os.path.basename(str(inp.get("file_path", ""))) == "BOARD.md" and new_order_unsolved(str(inp.get("file_path", "")), _ot):
            if deny("order-solved", SOLVED_WHY): return
        if _ol and timed_wait_in_order(_ol):
            note_add(data.get("transcript_path") or "", "note-timed-wait", TIMED_NOTE)
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        why = crew_records_problem(first_message(data.get("transcript_path") or ""), inp.get("file_path", ""), data.get("cwd") or os.getcwd())
        if why and deny("crew-records", why): return
    if tool in ("Write", "Edit", "NotebookEdit") and not manager:
        p = str(inp.get("file_path", "")).replace("\\", "/")
        if PROTECTED.search(p):
            if deny("protected-files", "only the manager changes the owner's list, decisions, crew list, rules pages and muster/CLAUDE.md (%s)" % os.path.basename(p)): return
    if tool == "Bash":
        cmd = str(inp.get("command", ""))
        # only paths being added or committed count; a branch such as muster/builder-a-002 is not a path
        for seg in re.split(r"[;&|\n]+", cmd):
            mg = re.match(r"\s*git\s+(?:-C\s+\S+\s+)?(add|commit)\b(.*)", seg)
            if not mg:
                continue
            args = re.sub(r"(\"[^\"]*\"|'[^']*')", " ", mg.group(2))
            if re.search(r"(?<![\w/.-])(muster/?|muster/[^\s]*\.\w+|muster/(rules|handovers|superseded|x-post)/\S*)(?=\s|$)", args):
                if deny("muster-not-saved", "nothing under muster/ is ever saved or committed"): return
        if CREW_RULE_WORDS.search(re.sub(r"\S*/\.claude/projects/\S*", " ", cmd)) and any(MEMORY_DIR.search(os.path.normpath(os.path.join(data.get("cwd") or os.getcwd(), os.path.expanduser(t))).replace("\\", "/")) for t in shell_write_targets(cmd)):
            if deny("memory-rules", MEMORY_WHY): return
        _first = first_message(data.get("transcript_path") or "")
        _base = data.get("cwd") or os.getcwd()
        for tgt in shell_write_targets(cmd):
            why = crew_records_problem(_first, os.path.normpath(os.path.join(_base, os.path.expanduser(tgt))).replace("\\", "/"), _base)
            if why and deny("crew-records", why): return
        if not manager and PROFILE_PROTECTED is not None:
            base = data.get("cwd") or os.getcwd()
            for tgt in shell_write_targets(cmd):
                full = os.path.normpath(os.path.join(base, os.path.expanduser(tgt))).replace("\\", "/")
                if PROFILE_PROTECTED.search(full):
                    if deny("manager-only-files", "only the manager changes this project's manager-only files (%s)" % os.path.basename(full)): return
        if not manager and re.search(r"(>|>>|tee\s+|sed\s+-i\S*\s+(''\s+)?\S*\s*)\s*\S*muster/(OWNERS-LIST|DECISIONS-LOG|CREW|CLAUDE|RULES-PAGE|REPORT)\.md", cmd):
            if deny("protected-files", "only the manager changes the owner's list, decisions, crew list and muster/CLAUDE.md"): return


# ---- Stop -----------------------------------------------------------------------------------------------------
def card_skipped(path, use_id):
    """True when the choice card got no answer from him: its result is an error ("the user doesn't want to proceed", a rejected
    or interrupted card) or never came back. Then there is nothing to record (item 53)."""
    if not use_id:
        return False
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                if d.get("type") == "user" and isinstance(c, list):
                    for b in c:
                        if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") == use_id:
                            body = json.dumps(b.get("content", ""))
                            return bool(b.get("is_error")) or "doesn't want to proceed" in body or "has not answered" in body
    except OSError:
        return False  # an unreadable transcript is never "skipped"
    return True


def recorder_path(root):
    """Where the choice recorder really is: the project's own scripts folder, else this plugin's, else just its name."""
    for cand in (os.path.join(root or ".", "scripts", RECORDER), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", RECORDER)):
        if os.path.isfile(cand):
            return os.path.normpath(os.path.abspath(cand))
    return RECORDER


def status_line(t):
    """Item 123: while the crew works and nothing needs the owner, ONE status line is allowed: "Working: Mill on tree-list-seed, Baker on picking-days-show"."""
    t = t.strip()
    return len(t.splitlines()) == 1 and len(t) <= 300 and re.match(r"Working: \S.* on \S", t) is not None


def manager_reply_ok(text):
    t = LINK.sub(lambda m: m.group(0), text)
    if status_line(t):
        return True
    if len(t) <= 300 and len(t.strip().splitlines()) <= 3 and re.search(r"\bon the board\b", t, re.I):
        return True  # a short pointer to the news (item 60)
    if re.search(r"\bThe crew is idle\b", t, re.I):
        return len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", t, re.M)) >= 2  # item 124: never a bare idle card; the top next steps ride along as lettered lines
    if re.search(r"\b(I need your yes|needs? your yes|your yes (is needed|to))\b", t, re.I):
        return True
    has_q = "?" in t
    letters = len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", t, re.M))  # lettered lines are the question form (D-037)
    return letters >= 2 or (has_q and letters >= 1)  # two or more lettered choices are the question, with or without a "?" (item 91)


NEWS_BADGE = re.compile(r"^\*\*(READY|PASS|FAIL|DONE|STUCK|NEED) \u00b7 (\S[^*\n]*)\*\*$")
EMPTY_NEWS = re.compile(r"\bneeds? nothing from you\b", re.I)


NEWS_PATH = re.compile(r"(?<![\w./-])(?:/Users/|/home/|[A-Za-z]:\\|(?:[\w.-]+/)+[\w.-]+\.\w{1,5}\b|[\w-]+\.(?:md|py|sh|json|html|yml|yaml|jsx?|tsx?|css|toml)\b)")
NEWS_HEX = re.compile(r"\b(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b")
NEWS_VER = re.compile(r"\bv?\d+\.\d+\.\d+\b")


def news_leaks(t):
    """A saved-version code, a bare path or file name, or a version number in the news line (links are fine)."""
    body = re.sub(r"https?://\S+", " ", re.sub(r"```.*?```", " ", re.sub(r"\[[^\]]*\]\([^)]*\)", " ", t, flags=re.S), flags=re.S))
    return bool(NEWS_PATH.search(body) or NEWS_HEX.search(body) or NEWS_VER.search(body))


def worker_news_ok(t):
    """Worker-news-line (item 118): on a turn a worker's message started, the manager's reply may be a badge, a bold '**WORD \u00b7 job**'
    (WORD the report's first word), and ONE plain line saying who did what: nothing else, no bullets, no 'needs nothing from you'."""
    lines = [l.strip() for l in t.strip().splitlines() if l.strip()]
    if len(lines) != 2 or not NEWS_BADGE.match(lines[0]):
        return False
    one = lines[1]
    return len(one) <= 300 and not news_leaks(one) and not re.match(r"^([-*\u2022#>]|\*\*|\d+[.)] )", one) and not EMPTY_NEWS.search(one) and "\n" not in one


def news_line_repeated(path, text):
    """A report the owner already had a line for gets no second line: the same badge in an earlier reply of this chat
    (a reply the Stop hook bounced does not count)."""
    badge = text.strip().splitlines()[0].strip() if text.strip() else ""
    seen = False
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                if d.get("type") == "assistant" and isinstance(c, list):
                    t = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                    if t.strip() and t.strip().splitlines()[0].strip() == badge and worker_news_ok(t):
                        seen = True
                elif d.get("type") == "user":
                    u = c if isinstance(c, str) else " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                    if re.match(r"^\s*(Stop hook feedback|Stop hook blocking error)", u, re.I):
                        seen = False
    except OSError:
        pass
    return seen


NEWS_UP = re.compile(r"\b(PASS|LIVE|DONE)\b")
NEWS_LO = re.compile(r"\b(shipped|passed|merged|released|progress|landed|finished)\b", re.I)


def owner_form_ok(t):
    """The forms a manager may use to the owner (item 97): a lettered question, a yes he must give, the idle card, the one working status line (never "type in <chat>", item 103)."""
    if status_line(t):
        return True
    if re.search(r"\bThe crew is idle\b", t, re.I):
        return len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", t, re.M)) >= 2  # item 124: never a bare idle card; the top next steps ride along as lettered lines
    if re.search(r"\b(I need your yes|needs? your yes|your yes (is needed|to))\b", t, re.I):
        return True
    letters = len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", t, re.M))
    return letters >= 2 or ("?" in t and letters >= 1)


def is_news(t):
    return bool(NEWS_UP.search(t) or NEWS_LO.search(t))


CHOICE_LINE = re.compile(r"^\*\*\*[A-D]\.\*\*\*\s*(.*)$", re.M)


def question_key(text):
    """The choices of a lettered question, each reduced to its words (no letter, no 'my pick'); empty unless there are two or more."""
    opts = []
    for body in CHOICE_LINE.findall(text):
        b = re.sub(r"\(?\*?my pick\*?\)?", " ", body, flags=re.I)
        b = re.sub(r"[^a-z0-9]+", " ", b.lower()).strip()
        if b:
            opts.append(b[:60])
    return frozenset(opts) if len(opts) >= 2 else frozenset()


QTOK = re.compile(r"[a-z0-9]{3,}")


def one_line_question(text):
    """A plain question of any length (the owner said any form): a reply holding a '?' outside a web address (for example 'Coverage order: A (...) or B (...)?')."""
    return "?" in re.sub(r"https?://\S+", " ", text)


def question_info(text):
    """What a reply asks him, in any form (item 114): (the lettered choices' key or empty, its content words, whether it is a one-line question); None when it asks nothing."""
    key = question_key(text)
    if not key and not one_line_question(text):
        return None
    toks = frozenset(w for w in QTOK.findall(re.sub(r"\(?\*?my pick\*?\)?", " ", text.lower())) if w != "pick")
    return key, toks, (not key)


def same_question(a, b):
    """The same question put again, whatever its form: two lettered ones by their choices; otherwise the one-liner's words (three or more) found 70% or more in the other reply."""
    if a[0] and b[0]:
        return len(a[0] & b[0]) / len(a[0] | b[0]) >= 0.7
    small, big = (a, b) if (a[2] and (not b[2] or len(a[1]) <= len(b[1]))) else (b, a)
    return len(small[1]) >= 3 and len(small[1] & big[1]) / len(small[1]) >= 0.7


def question_repeated(path, text):
    """Item 114: True when this question, in any form (a lettered one, a one-line one, a long card), matches one already put to him since his
    last typed words and not yet answered. A reply the Stop hook bounced does not count (the rewrite is the same question); his typed message
    clears the list; a message from another chat does not."""
    mine = question_info(text)
    if not mine:
        return False
    seen = []  # (info, text) of the manager's earlier questions since he last typed
    user_after = False  # a message came in after the last question
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                if d.get("type") == "assistant" and isinstance(c, list):
                    t = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                    k = question_info(t)
                    if k:
                        seen.append((k, t))
                        user_after = False
                elif d.get("type") == "user":
                    if isinstance(c, list):
                        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                            continue
                        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                    c = str(c)
                    if not c.strip():
                        continue
                    user_after = True
                    if re.match(r"\s*Stop hook (feedback|blocking error)", c):
                        if seen:
                            seen.pop()  # the reply that was bounced never counted as asked
                    elif ENDS_TURN.search(c) or NEUTRAL.match(c):
                        pass
                    else:
                        seen = []
    except OSError:
        return False
    if seen and not user_after and seen[-1][1].strip() == text.strip():
        seen.pop()  # this very reply, already in the file
    return any(same_question(mine, k) for k, _ in seen)


FACTS_LINE = re.compile(r"^\s*(?:[-*\u2022]\s+)?(?:\*\*)?Facts(?:\*\*)?:")


def news_with_question(text):
    """Item 114: news words on a line that is neither a choice nor a question, in a reply that carries a lettered question."""
    if len(CHOICE_LINE.findall(text)) < 2:
        return False
    for ln in text.splitlines():
        if CHOICE_LINE.match(ln.strip()) or "?" in ln or FACTS_LINE.match(ln):  # the facts a choice needs (bold or bulleted too)
            continue
        if is_news(ln):
            return True
    return False


QUESTION_WORD = re.compile(r"^\s*(what|why|how|when|where|who|which|can|could|would|will|did|does|do|is|are|was|were|should)\b", re.I)


def owner_questioned(path):
    """Item 115: True when this turn was started by his typed words and they are a question: a '?' or a question word first. An instruction
    ("check the board") is not one. Messages from other chats and app events end his turn; hook feedback and reminders change nothing."""
    last = ""
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user":
                    continue
                c = (d.get("message") or {}).get("content", "")
                if isinstance(c, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        continue
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                c = str(c)
                if not c.strip():
                    continue
                if ENDS_TURN.search(c):
                    last = ""
                elif not NEUTRAL.match(c):
                    last = c
    except OSError:
        pass
    return "?" in last or bool(QUESTION_WORD.match(last))


def choice_recorded(root, item):
    """True when the owner's list (the profile's founder list, else muster/OWNERS-LIST.md) holds a recorded 'Choice (' under that item."""
    rel = (PROFILE or {}).get("founder_list") or "muster/OWNERS-LIST.md"
    try:
        lines = open(os.path.join(root or ".", rel), encoding="utf-8").read().split("\n")
    except OSError:
        return False
    fenced, start = False, None
    for i, l in enumerate(lines):
        if l.strip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced and start is None and re.match(r"^%d\.\s" % item, l):
            start = i
    if start is None:
        return False
    end = start + 1
    while end < len(lines) and not re.match(r"^(\d+\.\s|#)", lines[end]):
        end += 1
    return any(re.match(r"^\s+Choice \(", l) for l in lines[start:end])


def order_cites(root, msg, rec):
    """Part 7 (right-hand-vision): an order that cites a decision number (one that stands in the project's decision log) or a vision line (a
    'Serves:' line of three or more words, with a muster/VISION.md in the project) is a fix against a decision or the vision, and is let through."""
    if rec is not None:
        d = (rec.get("owner_words") or {}).get("decision")
        text = rec.get("note") or ""
        ds = [d] if isinstance(d, str) else []
    else:
        text = msg
        ds = re.findall(r"\bD-\d{3}\b", msg)
    rel = (PROFILE or {}).get("decision_log") or "muster/DECISIONS-LOG.md"
    try:
        log = open(os.path.join(root or ".", rel), encoding="utf-8", errors="replace").read()
    except OSError:
        log = ""
    if any(re.search(r"(?m)^###\s+%s\b" % re.escape(x), log) for x in ds):
        return True
    m = re.search(r"(?i)\bServes\s*:\s*([^\n.;]+)", text) if rec is not None else re.search(r"(?mi)^\s*Serves\s*:\s*(.+)$", text)
    return bool(m) and len(m.group(1).split()) >= 3 and os.path.isfile(os.path.join(root or ".", "muster", "VISION.md"))


def question_order_problem(manager, root, msg, rec, path):
    """Item 115: his question gets an answer, not an order. A manager's order to a worker in a turn his question started is refused unless
    it cites his recorded choice (owner_words item with a Choice line under it)."""
    if not manager or not owner_questioned(path):
        return None
    if rec is not None:
        if rec.get("kind") != "ORDER":
            return None
        item = (rec.get("owner_words") or {}).get("item")
    else:
        if not re.search(r"^\s*(Job|Owner'?s words)\s*:", msg, re.M | re.I):
            return None
        m = re.search(r"\bitem\s+(\d+)", msg, re.I)
        item = int(m.group(1)) if m else None
    if isinstance(item, int) and choice_recorded(root, item):
        return None
    if order_cites(root, msg, rec):
        return None
    return ("his question gets an answer, not an order (item 115): answer it in plain words; any action it might lead to goes back to him as "
            "lettered choices with your pick, and an order follows only after his recorded choice (cite that list item, with its Choice line); a fix that cites a decision number or a vision line (a Serves: line) is let through")


def group_unfiled(uses):
    """Group check (item 79): a chat really started this turn (not a card that only proposes one) must be followed by move_sessions into the
    project's group and then a list_sessions read-back."""
    names = [(u.get("name") or "", (u.get("input") or {}).get("initiation")) for u in uses]
    last = -1
    for i, (n, init) in enumerate(names):
        if n.endswith("start_session") and init not in ("offer", "own_initiative"):
            last = i
    if last < 0:
        return False
    moved = next((i for i in range(last + 1, len(names)) if names[i][0].endswith("move_sessions")), None)
    if moved is None:
        return True
    return not any(n.endswith("list_sessions") for n, _ in names[moved + 1:])


CANNOT = re.compile(r"\b(i\s+can['’]?t|i\s+cannot|i\s+won['’]?t|i['’]?m\s+unable|i\s+am\s+unable|i['’]?m\s+not\s+able|i\s+am\s+not\s+able|i\s+(?:am\s+)?not\s+going\s+to|that\s+is\s+not\s+possible|that['’]?s\s+not\s+possible)\b", re.I)  # "cannot" and its kin (item 76; 2e: allowed in a reply that gives the reason and lettered choices)
ARGUE = re.compile(r"\b(i\s+(?:would|'d)\s+advise\s+against|i\s+don['’]?t\s+think\s+(?:we|you)\s+should|i\s+disagree|i\s+don['’]?t\s+agree|that['’]?s\s+a\s+bad\s+idea|would\s+be\s+a\s+mistake|i\s+took\s+(?:that|this)\s+to\s+mean|i\s+assumed|i\s+interpreted|you\s+(?:probably|likely|really)\s+mean|what\s+you\s+(?:really|probably)\s+mean|i\s+read\s+(?:that|this)\s+as|i['’]ll\s+do\s+[^.]{0,60}\s+instead|i\s+will\s+do\s+[^.]{0,60}\s+instead)\b", re.I)  # arguing with or reinterpreting the order


def refuses_order(text, titled=False, choices=False):
    """True when the reply refuses, argues with or reinterprets a task (item 76). "I can't tell which one" is a question's lead-in, not a refusal.
    A reply titled ANSWER or VIEW may give its view (the arguing words pass); one with two or more lettered choices may say an order is not possible as asked (2e)."""
    t = re.sub(r"\bi\s+(?:can['\u2019]?t|cannot)\s+(?:tell|know|see|find|work\s+out|be\s+sure|understand|decide)\b", " ", text, flags=re.I)
    return bool((CANNOT.search(t) and not choices) or (ARGUE.search(t) and not titled))


def owner_typed_last(path):
    """True when this turn was started by his own typed message (not an app event, another chat or hook feedback)."""
    typed = False
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user":
                    continue
                c = (d.get("message") or {}).get("content", "")
                if isinstance(c, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        continue
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                c = str(c)
                if not c.strip():
                    continue
                if ENDS_TURN.search(c):
                    typed = False
                elif not re.match(r"^\s*(<system-reminder|Stop hook feedback|Stop hook blocking error)", c, re.I):
                    typed = True
    except OSError:
        pass
    return typed


def open_order_held(root):
    """Item 125: True/False when the board is readable; None when there is no board to judge by. A worker holds an open order when a board entry
    '### <date> | ORDER | <from> -> <to> | <job>' says Status: open and <to> is not a manager."""
    try:
        board = open(os.path.join(root or ".", "muster", "BOARD.md"), encoding="utf-8").read()
    except OSError:
        return None
    for blk in re.split(r"\n(?=### )", board):
        h = re.match(r"### \S+ \| ORDER \| .*? -> ([^|]+?) \|", blk)
        if h and re.search(r"^Status:\s*open", blk, re.M | re.I) and not re.match(r"\s*Manager", h.group(1)):
            return True
    return False


REPORT_KIND = re.compile(r"\"kind\"\s*:\s*\"(READY|PASS|FAIL|DONE|NEED|REPORT|SHIP)\"|^\s*(READY|PASS|FAIL|DONE)\b", re.I | re.M)
CARD_ID = re.compile(r"\"id\"\s*:\s*\"([^\"]+)\"")


def _iso_epoch(ts):
    """'2026-11-17T20:32:30.123Z' as seconds since 1970, or None."""
    m = re.match(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)", str(ts or ""))
    if not m:
        return None
    import calendar
    return calendar.timegm(tuple(int(x) for x in m.groups()) + (0, 0, 0))


def idle_changed(path, root):
    """Item 118 (idle-card-when-changed): True when something changed since the manager's last idle card: a new owner message, a new report
    (an id not seen before the card), a ship, or a board change (BOARD.md newer than the card). With no earlier card, or no transcript, True.
    Background, other-chat and repeat-report turns with nothing new are not a change."""
    entries = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    entries.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        return True
    seen, card_at, card_ts, changed = set(), None, None, False
    for i, d in enumerate(entries):
        c = (d.get("message") or {}).get("content", "")
        blocks = c if isinstance(c, list) else [{"type": "text", "text": str(c)}]
        text = " ".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")
        if d.get("type") == "assistant":
            if re.search(r"\bThe crew is idle\b", text, re.I):
                card_at, card_ts, changed = i, d.get("timestamp"), False
            if card_at is not None and card_at != i:
                for b in blocks:
                    if isinstance(b, dict) and b.get("type") == "tool_use" and re.search(r"\bship\.sh\b|git push\b[^\n]*\bmain\b", str((b.get("input") or {}).get("command", ""))):
                        changed = True
            continue
        if d.get("type") != "user" or any(isinstance(b, dict) and b.get("type") == "tool_result" for b in blocks) or not text.strip():
            continue
        if card_at is None:
            if "<cross-session-message" in text:
                seen.add(CARD_ID.search(text).group(1) if CARD_ID.search(text) else text)
            continue
        if "<cross-session-message" in text:
            key = CARD_ID.search(text).group(1) if CARD_ID.search(text) else text
            if key not in seen and REPORT_KIND.search(text):
                changed = True
            seen.add(key)
        elif not ENDS_TURN.search(text) and not re.match(r"^\s*(<system-reminder|Stop hook feedback|Stop hook blocking error)", text, re.I):
            changed = True
    if card_at is None:
        return True
    if changed:
        return True
    t0 = _iso_epoch(card_ts)
    try:
        return t0 is not None and os.path.getmtime(os.path.join(root or ".", "muster", "BOARD.md")) > t0
    except OSError:
        return False


def idle_card_ok(t):
    """The working status line, the idle card (two or more lettered next steps), or a question or yes he must give."""
    if status_line(t):
        return True
    if re.search(r"\b(I need your yes|needs? your yes|your yes (is needed|to))\b", t, re.I):
        return True
    return len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", t, re.M)) >= 2


PLAYBACK_END = re.compile(r"(?<!\?)\?\?\s*$")
PLAYBACK_TOOLS = ("SendMessage", "Write", "Edit", "NotebookEdit", "Agent", "Task")
PLAYBACK_BASH = re.compile(r"(?:^|[\s;&|(])(?:rm|mv|cp|tee|touch|mkdir|ln|chmod|git\s+(?:add|commit|push|merge|rebase|checkout|switch|reset|apply|cherry-pick|stash)|sed\s+-i|python3?\s+\S*record-\S*)\b|(?<![0-9&>])>>?(?!\s*&?\d?\s*/dev/null)\s*[^\s&>]")
PLAYBACK_WHY = ("his message ended with ?? (play back): this turn you order nothing, message no worker, start no chat and change no file; "
                "play back in plain words what you heard, then ask ONE lettered question, ***A.*** yes, that's it (my pick) and ***B.*** something is off. You act only after his yes")


def typed_text(path):
    """The text of his own typed message when it started this turn, else ''. A message from another chat, an app event, hook feedback
    and a system reminder do not count."""
    typed = ""
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user":
                    continue
                c = (d.get("message") or {}).get("content", "")
                if isinstance(c, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        continue
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                c = str(c)
                if not c.strip():
                    continue
                if ENDS_TURN.search(c):
                    typed = ""
                elif not re.match(r"^\s*(<system-reminder|Stop hook feedback|Stop hook blocking error)", c, re.I):
                    typed = c
    except OSError:
        pass
    return typed


def playback_turn(path):
    """True when this turn was started by his own typed message that ENDS with two question marks (play back, change nothing)."""
    t = typed_text(path)
    return bool(t) and PLAYBACK_END.search(t) is not None


def playback_start(data):
    """UserPromptSubmit: when the prompt is his own and ends with ??, give the manager the instruction for this turn."""
    pr = str(data.get("prompt") or "")
    if not pr.strip() or ENDS_TURN.search(pr) or re.match(r"^\s*<", pr) or not PLAYBACK_END.search(pr):
        return False
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Muster rule: " + PLAYBACK_WHY}}))
    return True


TITLED = re.compile(r"^\s*\*\*(ANSWER|VIEW|RELAY BACK) \u00b7 \S[^*\n]*\*\*\s*$")


def reply_title(text):
    """ANSWER or VIEW when the reply's first line is the bold title '**ANSWER \u00b7 job**' or '**VIEW \u00b7 job**' (right-hand part 2), else ''."""
    lines = [l for l in text.strip().splitlines() if l.strip()]
    m = TITLED.match(lines[0]) if lines else None
    return m.group(1) if m else ""


TOLD = re.compile(r"\b(?:(?:tell|let) me(?: know)?|ping me|notify me|message me) when\b([^.?!\n]*)", re.I)
TOLD_STOP = {"live", "done", "ready", "finished", "shipped", "when", "that", "this", "with", "have", "been", "deployed", "fixed", "working", "there", "they", "their",
             "then", "from", "into", "about", "goes", "going", "gets", "ship", "published", "publish", "released", "release", "complete", "completed", "happens", "happen", "starts", "start"}


def told_words(s):
    return {w for w in re.findall(r"[a-z][a-z0-9-]{3,}", s.lower()) if w not in TOLD_STOP}


def told_when_asked(path, text):
    """True when the owner once typed a standing request to be told ("tell me when the safari fix is live", "let me know when ...", "ping me when ...")
    and this ANSWER reply is about it (shares a key word of the request) and no earlier ANSWER of this chat already answered that request (a reply
    the Stop hook bounced does not count). One reply per request. A request with no key word (only words like "live" or "done") ties to nothing (told-when-asked)."""
    events = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                c = (d.get("message") or {}).get("content", "")
                if d.get("type") == "assistant" and isinstance(c, list):
                    t = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                    if t.strip():
                        events.append(("a", t))
                elif d.get("type") == "user":
                    if isinstance(c, list):
                        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                            continue
                        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                    c = str(c)
                    if c.strip():
                        events.append(("u", c))
    except OSError:
        return False
    if events and events[-1][0] == "a" and events[-1][1].strip() == text.strip():
        events.pop()  # this very reply, if the transcript already holds it
    reqs, last = [], []
    for kind, t in events:
        if kind == "u":
            if re.match(r"^\s*(Stop hook feedback|Stop hook blocking error)", t, re.I):
                for r in last:
                    r[1] = False
            elif not ENDS_TURN.search(t) and not NEUTRAL.match(t):
                m = TOLD.search(t)
                if m and told_words(m.group(1)):
                    reqs.append([told_words(m.group(1)), False])
            last = []
        elif reply_title(t) == "ANSWER":
            have = told_words(t)
            last = [r for r in reqs if not r[1] and r[0] & have]
            for r in last:
                r[1] = True
    have = told_words(text)
    return any(not r[1] and r[0] & have for r in reqs)


def note_add(path, rid, text):
    """A note is not a refusal: it is kept beside the transcript and told to the chat once, at its next prompt or tool call.
    A note whose house rule is switched off is never kept."""
    if not rule_on(rid):
        return
    side = path + ".muster-notes"
    try:
        if path:
            old = open(side, encoding="utf-8").read().split("\n") if os.path.exists(side) else []
            if text not in old:
                with open(side, "a", encoding="utf-8") as fh:
                    fh.write(text + "\n")
    except OSError:
        pass


def note_take(path):
    side = path + ".muster-notes"
    try:
        if path and os.path.exists(side):
            out = [l for l in open(side, encoding="utf-8").read().split("\n") if l.strip()]
            os.remove(side)
            return out
    except OSError:
        pass
    return []


def notes_out(data, event):
    """Tell the chat its pending notes (once) as added context; prints nothing when there are none."""
    notes = note_take(data.get("transcript_path") or "")
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": "Muster note (your reply was let through, nothing was refused; do it this way next time): " + " ".join(notes)}}))


def stop(data, manager):
    text = data.get("last_assistant_message") or ""
    # Founder orders (item 76): NOT subject to the once-per-turn pass; the only way through is doing it, or one short question
    title = reply_title(text) if manager else ""
    if manager and text and refuses_order(text, bool(title), len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", text, re.M)) >= 2) and owner_typed_last(data.get("transcript_path") or ""):
        if block("owner-order", "he gave you an order in his own words, and a coded rule says you do it: no refusing, no \"cannot\", no arguing, no reinterpreting (item 76). "
                     "Do the task now, or if you are unsure ask him ONE short question, nothing else; if it is not possible as asked, say so in one plain line with the reason and the nearest thing that is possible as lettered choices"): return
    if manager and not data.get("stop_hook_active") and playback_turn(data.get("transcript_path") or "") \
            and len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", text, re.M)) < 2:
        if block("playback", PLAYBACK_WHY): return
    # Item 125: a manager's turn ends with the idle card or the Working line when no worker holds an open order on the board (even with no text)
    if manager and not data.get("stop_hook_active") and not bounced_this_turn(data.get("transcript_path") or "") \
            and not owner_typed_last(data.get("transcript_path") or "") and open_order_held(main_folder(data.get("cwd"))) is False and not idle_card_ok(text) \
            and idle_changed(data.get("transcript_path") or "", main_folder(data.get("cwd"))):
        if block("idle-card", "no worker holds an open order on the board, and the owner has not been told (item 125): end this turn with the idle card, a bold 'IDLE \u00b7 crew' title, then 'The crew is idle. Here's what's next toward your goal,' and the top next steps as lettered lines (***A.*** ... with your pick marked); or give a worker its next order first"): return
    if not text or data.get("stop_hook_active") or bounced_this_turn(data.get("transcript_path") or ""):
        return
    uses = turn_blocks(data.get("transcript_path") or "")
    if manager and group_unfiled(uses) and not re.search(r"\bdrag\b", text, re.I):
        if block("file-started-chat", "you started a chat this turn but did not file it: after start_session call move_sessions into the project's group, then read it back with list_sessions (skill start-the-crew). If the app refuses a step, say so and name what to drag"): return
    asked = any(u.get("name") == "AskUserQuestion" for u in uses)
    if manager:
        letter = typed_letter_answer(data.get("transcript_path") or "")
        if letter:
            if any(u.get("name") == "Bash" and RECORDER in str((u.get("input") or {}).get("command", "")) for u in uses):
                return  # recorded: a turn that answers his typed letter is handled
            if block("record-answer", "he answered your lettered question by typing \"%s\", and it is not recorded: run %s with the question, every option's text and the one he picked (word for word) under its list item before ending the turn" % (letter, recorder_path(main_folder(data.get("cwd"))))): return
        idx = max((i for i, u in enumerate(uses) if u.get("name") == "AskUserQuestion"), default=-1)
        if asked and not card_skipped(data.get("transcript_path") or "", uses[idx].get("id")):
            recorded = any(u.get("name") == "Bash" and RECORDER in str((u.get("input") or {}).get("command", "")) for u in uses[idx + 1:])
            if not recorded:
                # never name a flag the project's recorder lacks
                if block("record-answer", "a choice card was answered but not recorded: run %s with his exact answer%s under its list item before ending the turn" % (recorder_path(main_folder(data.get("cwd"))), " (or --no-pick if he skipped the card or typed his own words)" if RECORDER == "record-choice.py" else "")): return
            return
        if letters_not_bold_italic(text):
            note_add(data.get("transcript_path") or "", "note-letters", "write each choice letter bold and italic, like ***A.*** red, one line per choice, starting with the letter (no bullet), with a blank line between (item 80)")
        if len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", text, re.M)) >= 2 and not re.search(r"\bmy pick\b", text, re.I):
            if block("pick-marked", "every lettered question carries your pick: mark one choice *(my pick)* and give a one-line reason, looks included; a pick is advice only and nothing is ordered until he answers (item 100)"): return
        if len(re.findall(r"^\*\*\*[A-D]\.\*\*\*", text, re.M)) >= 2 and not title_above_choices(text):
            note_add(data.get("transcript_path") or "", "note-heading", "a question to the owner opens with a bold heading line 'WORD \u00b7 job' (like **ASK \u00b7 score-audit**) above the lettered choices, so it draws as a card (item 120)")
        if re.search(r"\btype (?:it |your \w+ |anything )?in (?:the |that |this )?[\w .-]*\b(?:chat|window)\b", text, re.I):
            if block("no-send-owner", "never send the owner to type in a worker's chat (item 103): carrying his approval is your job; forward his quoted go to the worker that asked, by message, and say nothing to him"): return
        if title == "VIEW" or (title in ("ANSWER", "RELAY BACK") and not peer_started(data.get("transcript_path") or "") and not is_news(text)) or (title == "ANSWER" and (owner_asked(data.get("transcript_path") or "") or told_when_asked(data.get("transcript_path") or "", text))):
            # right-hand part 2: an answer to his question (on a turn he started with one) and a view (on any turn) are let through at any length; the hard stops above and below stay
            if title == "VIEW" and question_repeated(data.get("transcript_path") or "", text):
                if block("asked-twice", "he has already been asked this question and has not answered (item 114): do not put it to him again; keep working on what does not depend on his answer, and end this turn with no text"): return
            return
        if worker_news_ok(text) and peer_started(data.get("transcript_path") or ""):  # worker-news-line: the badge and one plain line
            if news_line_repeated(data.get("transcript_path") or "", text):
                if block("news-repeat", "the owner already had a line for this report (same badge): no second line; end this turn with no text"): return
            return
        if NEWS_BADGE.match(text.strip().splitlines()[0].strip()) and peer_started(data.get("transcript_path") or "") and not worker_news_ok(text):
            note_add(data.get("transcript_path") or "", "note-badge-line", "a worker's news is the bold badge and ONE plain line under it, nothing more: no bullets, no second news line, no saved-version code, version number or bare file path (a link is fine), no 'needs nothing from you'")
            if not EMPTY_NEWS.search(text):  # the empty line is still refused below
                return
        if EMPTY_NEWS.search(text) and not owner_asked(data.get("transcript_path") or ""):
            if block("empty-line", "an empty \"needs nothing from you\" line tells him nothing: when a worker's message needs nothing from him, reply with a bold badge '**WORD \u00b7 job**' "
                         "(WORD is the report's first word: READY, PASS, FAIL, DONE, STUCK or NEED) and ONE plain line saying who did what, like '**READY \u00b7 login screen**' then 'The builder finished the login screen; the inspector has it.'"): return
        if is_news(text) and not owner_form_ok(text) and not owner_asked(data.get("transcript_path") or ""):
            if block("no-news", "never tell the owner PASS, LIVE, DONE, shipped or progress news (item 97): his chat gets only a lettered question, a yes he must give, "
                         "or the idle card with its lettered next steps (item 124). When nothing needs him, end this turn with no text at all. When he typed to you, answer under a bold '**ANSWER \u00b7 job**' or '**RELAY BACK \u00b7 job**' title"): return
        if news_with_question(text) and not owner_asked(data.get("transcript_path") or ""):
            if block("news-with-question", "news does not ride along with a question (item 114): his chat gets the question alone, with each fact the choice needs on its own line starting 'Facts:'; other news goes to the board only"): return
        if question_repeated(data.get("transcript_path") or "", text):
            if block("asked-twice", "he has already been asked this question and has not answered (item 114): do not put it to him again; keep working on what does not depend on his answer, and end this turn with no text"): return
        if "?" in text and look_unshown(question_part(text), uses):
            if block("pictures-first", "a question about how something looks comes after the pictures: show them to him first in this turn (send-file with render, or card previews), then ask"): return
        if not manager_reply_ok(text) and not owner_asked(data.get("transcript_path") or "") \
                and not (peer_started(data.get("transcript_path") or "") and short_report(text)):  # a short routine reply to another chat's message is not bounced (item 75)
            if block("manager-says", "to the owner the manager says only a question with its choices as lettered lines (***A.*** ...), a yes he must give, 'The crew is idle' with \"Here's what's next toward your goal,\" and the top next steps as two or more lettered lines (a bare idle card is refused, item 124), or the one status line 'Working: <who> on <job>, ...' while the crew works; never send him to type in a worker's chat, relay his answer yourself (item 103). Rewrite the reply as one of those, or put the news on the board"): return
        return
    if asked or re.match(r"\s*Messages paused", text):
        return
    body = text.strip()
    bullets = [l for l in body.splitlines() if re.match(r"^\s*[-*•] \S", l)]
    title_ok = bool(re.match(r"^\s*\*\*[^*\n]+\s[·.]\s[^*\n]+\*\*\s*$", body.splitlines()[0])) if body else False
    if not title_ok or not 2 <= len(bullets) <= 3:
        note_add(data.get("transcript_path") or "", "note-card", "your end-of-turn reply is a card: a bold title line 'WORD · job', then two or three '- ' bullets (what, the result with real numbers, what is left or what you need)")
    if re.match(r"^\s*\*\*(DONE|READY|PASS|FAIL|STUCK|NEED)\b", body) and not (re.match(r"^\s*\*\*READY\b", body) and rule_on("ready-to-inspector")):  # item 65; a READY goes to the inspector, who copies the manager: every report reaches the manager as a message
        root = main_folder(data.get("cwd"))
        crew_now = own_crew(first_message(data.get("transcript_path") or ""), root)
        # SendMessage (to) or the app's older send_message tool (session_id); either reaches the manager
        if not any((u.get("name") == "SendMessage" and recipient_is_manager((u.get("input") or {}).get("to", ""), root, crew_now))
                   or ((u.get("name") or "").endswith("send_message") and recipient_is_manager((u.get("input") or {}).get("session_id", ""), root, crew_now)) for u in uses):
            if block("report-to-manager", "a report reaches the manager as a message as well as the board (item 65): send the manager your %s report with SendMessage (a different ID from any copy to someone else), then end the turn with the card%s" % (body.split()[0].strip("*"), manager_now(root))): return


def stood_down(data):
    """The plugin's copy stands down where the project has its own installed copy (.muster-checks/<this file>), so a check never runs twice."""
    me = os.path.abspath(__file__)
    if os.path.basename(os.path.dirname(me)) == ".muster-checks":
        return False
    start = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    d = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(d, ".muster-checks", os.path.basename(me))):
            return True
        if os.path.isfile(os.path.join(d, ".git")):  # a linked worktree's root: the installed copy of the main folder above is not this chat's
            return False
        parent = os.path.dirname(d)
        if parent == d:
            return False
        d = parent


def project_profile(data):
    """The profiles of the project this chat works in, joined: the file named in MUSTER_PROFILE, and in the chat's folder or any
    folder above it both .muster-checks/profile.json and the profile a live stand-in (.muster-checks/live.json) points to. The
    first guard found wins; crew names from all are kept."""
    cands = [os.environ.get("MUSTER_PROFILE")]
    d = os.path.abspath(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd())
    while True:
        mc = os.path.join(d, ".muster-checks")
        try:
            with open(os.path.join(mc, "live.json"), encoding="utf-8") as fh:
                lj = json.load(fh)
            if isinstance(lj, dict) and lj.get("muster") and lj.get("profile"):
                cands.append(os.path.join(str(lj["muster"]), str(lj["profile"])))
        except (OSError, ValueError):
            pass
        cands.append(os.path.join(mc, "profile.json"))
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    out = {}
    for cand in cands:
        if cand and os.path.isfile(cand):
            try:
                with open(cand, encoding="utf-8") as fh:
                    j = json.load(fh)
            except (OSError, ValueError):
                continue
            if not isinstance(j, dict):
                continue
            if isinstance(j.get("guard"), dict) and "guard" not in out:
                out["guard"] = j["guard"]
            out["crew_names"] = (out.get("crew_names") or []) + [x for x in (j.get("crew_names") or []) if x not in (out.get("crew_names") or [])]
    return out


def guard_main():
    """Item 117, run on its own: the guard in a project's own profile blocks even where the project runs its own older installed copy of
    the checks (the plugin's copy stands down there, and the older copy has no guard)."""
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except Exception:
        return 0
    if data.get("hook_event_name") != "PreToolUse":
        return 0
    prof = project_profile(data)
    conf = prof.get("guard")
    if not isinstance(conf, dict):
        return 0
    crew = CREW_RE
    if prof.get("crew_names"):
        crew = re.compile(CREW_RE.pattern + "|" + "|".join("(?:%s)" % x for x in prof["crew_names"]))
    if not crew.search(first_or_summary(data.get("transcript_path") or "", crew)) and os.environ.get("MUSTER_ASSUME_CREW") != "1":
        return 0
    why = guard_problem(data.get("tool_name", ""), data.get("tool_input") or {}, data.get("cwd") or "", conf)
    if why:
        deny("guard", why)
    return 0


def main():
    if sys.argv[1:2] == ["guard"]:
        return guard_main()
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except Exception:
        return 0
    if stood_down(data):
        return 0
    path = data.get("transcript_path") or ""
    first = first_or_summary(path)
    if not CREW_RE.search(first) and os.environ.get("MUSTER_ASSUME_CREW") != "1" and not listed_chat(first, data):
        return 0
    if path not in TITLE_USED:
        remember_first(path, first)
    manager = is_manager(first) or os.environ.get("MUSTER_ASSUME_MANAGER") == "1"
    ev = data.get("hook_event_name", "")
    if ev == "PreToolUse":
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            pretool(data, manager)
        if buf.getvalue():
            sys.stdout.write(buf.getvalue())  # a refusal goes first; the notes wait for the next event
        else:
            notes_out(data, "PreToolUse")
    elif ev == "Stop":
        stop(data, manager)
    elif ev == "UserPromptSubmit":
        if not (manager and playback_start(data)):
            notes_out(data, "UserPromptSubmit")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
