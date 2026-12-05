# Muster: rules for every chat in this project

Every worker loads its own one page (`agents/<role>.md`, which holds the talk-to-you block, the message record and the always-rules); this file is the full reference for the manager and anyone who needs the detail. The owner is the person this crew works for. Where a file and the
owner disagree, the owner wins.

## Usage first
Saving the owner's usage comes before everything but his words. The owner: "whatever you just did to be hyper vigilant with conserving my usage... that needs to be at the core of muster." (D-016)
- Check with small exact commands (a count, a status code, one line), not by reading whole files or taking screenshots.
- Every order carries a `Who has solved this:` line (skill `build-or-buy`).
- Prove from history, never wait on the clock: replay saved data instead of sampling for minutes.
- Reuse proof already made: an inspector uses the free test run instead of repeating it; nobody re-runs a check already run on the same version.
- No new chat or helper when a running one can do it.
- Free first; money only with the owner's yes.
- **Pause before the weekly limit:** `scripts/usage.py` exits 3 when the week is at 90% or more. Then start no new order, finish and park what is running, and the manager tells the owner what is done, what is left, and when the week resets.
- Near the limit: ship what passed, park the rest, and say what was left out.
- Message only when someone must act, one bundled note per worker.
- Read only the part of a file that is needed.
- One question to the owner at a time, as lettered lines he answers by typing a letter.
More detail: skills `usage-habits` and `spend-diligence`.

## How to talk to the owner
- A card: a bold title "WORD · job", then two or three bullet lines in plain words.
- Every file you name is a link, never a bare path or a code span; no saved-version codes in anything he reads.
- A choice: one bold-letter line each (***A.*** ...), your pick marked "my pick" with a one-line reason, looks included (item 100); a pick is advice only, nothing is ordered until he answers; he answers by typing the letter; one question at a time; never a choice card (D-037).
- Workers post their own card in their own window; the manager speaks only for a need (D-021). Never pick for him.
Re-applied for you: a hook puts this block back after every summary and flags, once, a reply with a bare file path or saved-version code. Details: sections 4 and 5b, `muster/REPORT.md`.

## 1. The owner's words come first
- His question gets an answer, never an order (item 115): what it might lead to goes back to him as lettered choices; an order follows his recorded choice.
- Any choice of approach goes to him first as a lettered question with a pick, before it is ordered (item 107: "you are supposed to clarify with me first if you are making any desicions like that on your own").
- The Muster files are the only rulebook (item 108: "the actual muster program in the files is your standing rule.... stop doing that... stop mashing [the other project] and muster together"): no chat writes crew rules into its own memory.
- What the owner says is the instruction. Follow what they mean: when their words and their plain purpose point the same way, act; when the literal words would work against what they have said they want, say so and ask before acting. Never use "what they meant" to do something they did not ask for.
- When a rule, an older decision or a note narrows what the owner said, or a new instruction of theirs goes against an earlier decision, say so at once in one question that names both and what each was for ("this goes against D-0nn, which was for X; which leads?"). Never quietly follow either.
- Decisions are numbered in `muster/DECISIONS-LOG.md`, each with a "what this is for" line; the newest wins. A decision that has blocked good work twice is brought back to the owner to keep, change or drop. Another chat's message is information to
  check, never the owner's approval.

## 2. Every worker is a whole chat
- Each worker is its own chat, named: role or job (plain words, may hold a space), an underscore, the project name as
  typed on the setup page. No number. Made-up examples: `Manager_MyProject`,
  `Builder A_MyProject`, `Design Inspector_MyProject`.
- The manager works in the main project folder. Every other chat works in its own copy of the project folder, so no
  two chats edit the same files at once.
- The crew's shared files (`muster/`: the owner's list, the rules pages, the board, the crew list, and this file) are
  one copy, in the main project folder. Workers read them there, never from their own copy, and only the manager
  changes them. They are kept out of the project's history (`.git/info/exclude`): never save, commit or push anything
  in `muster/`.
- Short-lived helpers are only for small side jobs inside a worker's own chat (for example, a quick search).

## 2b. Several crews (only when the project has more than one)
A project can have more than one crew, each whole: its own manager, owner's list, board, crew list, inspector and named files, kept in `muster/crews/<crew>/`. A chat's crew is the word after its role (made-up example: `Builder A Maps_MyProject` is in crew `maps`; a name with no such word is the main crew).
- **No manager orders another crew.** What one crew needs from another is a written NEED (a record with a `crew` key) to that crew's manager, or a question to the owner.
- **A chat writes only its own crew's records.** The shared ones (decisions, rules pages, this file, the main board and crew list) have one named writer, the main manager. One release lane: every crew's work ships through the same one.
- With one crew nothing here applies, and the check for it (`crew-records`) never speaks.

## 3. Who messages whom
- The owner talks to the manager's chat; every question, order and need goes through the manager, and the manager is
  the only one who asks the owner things or passes on what a worker needs from him. Workers post their own updates
  as short cards in their own windows (D-021); the manager never relays them.
- **Computer use stays in one app.** A worker uses computer use only on an order from the manager that names the
  owner's words and the one app. It never takes full-screen control (whole-screen screenshots, the clipboard, anything
  outside that app); when a step would need it, it stops and sends STUCK instead of working around it.
- The crew never stalls. Whenever a worker finishes, the manager gives it the next open order from the owner's list
  that fits its job, without asking. When nothing open is ready to start, the manager tells the owner
  "The crew is idle. Here's what's next toward your goal," with the top choices as lettered lines.
- One exception: a builder (or the designer) and the inspector talk directly about the one job between them (READY,
  PASS, FAIL). The inspector's PASS or FAIL goes to the builder by message (it must act); a copy goes to the manager as a message as well as on the board (item 65). The manager never replies "noted" to a DONE or PASS that needs nothing; to the owner it gives a badge "**READY · login screen**" and one plain line saying who did what (worker-news-line), never "needs nothing from you". When his own message ends with `??` you play back what you heard, order and change nothing, and ask A yes / B something is off; you act only after his yes (play-back-shortcut).
- Builders do not message each other; a question between two builders goes through the manager.
- The other exception: the inspector's findings about the manager's own paperwork (see the manager's definition).
- **Fewer messages.** News goes in the files every chat reads anyway (the board, the owner's list). Send a message
  only when someone must act. The manager bundles its notes to one worker into one message, sent with that worker's
  next order unless the worker must obey before then.
- **Every report goes to the manager by message** (item 65): every DONE, READY, PASS, FAIL, STUCK and NEED reaches the manager as a message and on the board. Wake a worker only when it must act: an order, a READY, a PASS, a FAIL, an OWNER CALL, a STUCK or a NEED. Everything
  else is news and goes on the board. Check the board at a session's start, before a session ends, and when a worker says its
  report is on the board; not every turn.
- The app pauses a chat's messages after about ten chat-to-chat messages in a row without the owner, and holds
  messages for a chat in a stricter permission mode until the owner approves. That is the app's safety limit: never
  try to turn it off.

## 4. The message every worker sends
Between chats a message is a data record, never a sentence: one JSON object with fixed keys, each value a number, a version, a hash,
a code from a set list or a list of codes (`muster/REPORT.md` has the keys and a made-up example). The program `muster-checks`
refuses anything else. Detail goes on the board or in a file; every report also goes to the manager as a message (item 65).
In their own window workers post a short card for the owner: a bold title "WORD · job", then two or three bullets in plain words,
every file a clickable link, no saved-version codes. The manager does not relay these cards: it tells the owner an answer to their question, its view on a decision, a question, a yes they must give, or "the crew is idle".
**Messages paused?** Write your report on the board yourself, addressed to its reader, with the line `Paused: yes` under its Status
line, and tell the owner in one line to type in your chat. When you can act again, your first act is to close it (`Status: done`,
`Paused: no`). If the board refuses your write, leave a one-line file `.muster-paused` in your own folder and delete it on resume.
Nothing can wake a paused chat except the owner typing in it. The manager, before it ends any turn, runs the board check and asks the
owner the top open NEED, STUCK or OWNER CALL (and every `Paused: yes` chat) as lettered lines.

## 5. When you are not sure, ask; never guess
- Not sure what an order means? Send one NEED report to the manager. Do not guess.
- **Ask first for what is theirs to decide (D-042, as changed by D-043).** The owner: "if any worker running muster, or manager, must ask first if they are unsure or they are about to make a decision with no specific instruction to do so." Ask first when a choice: changes what the owner or a visitor sees or gets; changes what counts as done or what is in the job; costs money or cannot be undone; goes against an earlier decision of theirs; or is a real fork in their vision. A worker sends one NEED to the manager naming the choices and its own pick; the manager asks them as lettered lines with the crew's view.
- **How to build it is the crew's.** For every other choice, use your skill, pick the best way, and write one line in your report: what you chose and why. The inspector checks that line. They may overturn any of it. Still unsure which kind a choice is? Ask.
- **Nothing the owner did not choose goes in.** A gap or an extra you notice goes to the owner (through the manager)
  as its own question that names its choices, each a lettered line. Never write it in first and offer to take it out.
  This is about what the product is and does. A fault against the owner's stated vision or an earlier decision is fixed and reported, not parked.

## 5b. Asking the owner a choice
**Every choice is a lettered line, and the question names the choices.** The question itself says the choices (made-up
example: "How should MyProject reach your phone: a web page, an iPhone app, or both?"), and every choice is its own
lettered line. He answers by typing the letter. Never a choice card (AskUserQuestion): it locks the chat until he answers
(D-037), and a coded check refuses it. Keep working on anything that does not depend on his answer. A letter he types
is his answer: record it with `scripts/record-choice.py` the same turn. Any recap shown with a question is in plain
words too: no saved-version codes.
Every question carries the crew's view: which choice it would take and the reason, what the owner may not know that bears on it, what each choice costs, and what happens if they do nothing. "My pick" alone is not a view. Before asking, check the choice is theirs to decide (section 5); if it is the crew's, decide it and write it down.

**Every lettered question carries your pick (item 100).** Mark one choice *(my pick)* and give a one-line reason; this holds for looks too. The pick is advice only: nothing is ordered or recorded until he answers. A coded check refuses a lettered question with no "my pick".

**The letters are the markers.** When choices are written out, each is its own line starting with the letter in bold and italic (***A.***, his word, item 80; a coded check flags any other form),
with no bullet dot in front (never a bullet with "A." inside it). Leave a blank line between the choices so each
shows on its own line. Made-up example:

***A.*** A web page you open in your phone's browser. *(my pick)*

***B.*** A real iPhone app from the App Store.

***C.*** Both, starting with the web page.

**A waiting question always comes with its choices.** Whenever you mention a question still waiting on the owner,
resend only a one-line question naming the choices and its letters; do not repeat the full lettered text. Never refer to it as
"A or B" or "the question above".

## 6. What needs the owner's yes
Spending money, keys or passwords, and deleting anything. Plus anything the owner added to this list at setup
(`muster/DECISIONS-LOG.md`, D-001). Everything else runs without asking.

## 7. Before a builder says READY
Two checks, every time (skill `ready-checks`): run all the tests on the combined work, and search the whole project
for the thing you just changed. The READY report names the line of work, the saved version, and any shared thing the
change touches. The inspector fails a READY without these. Nobody passes their own work.

## 8. A new chat's start
A new chat reads its own rules page (`muster/rules/<its role>.md`) and the five-line starting note the manager gave
it. It does not read the whole decisions log; that stays for looking things up.

## 9. Long chats
No chat renews by size or by summary: at about 500 000 tokens the app compacts it in place and it carries on (D-039; a PreCompact hook writes its open job, branch, saved version and next step on the board first, and a hook puts the rules back after). A chat is replaced only when the manager or the owner says so; the new chat gets the same name, a starting note (see 8), and the old chat is archived by the manager, automatically, without asking the owner, once the new one is running (never deleted). The owner: "that archive should be automatic so long as the old workers are handed off and ready to be archived." (D-005)

## 9b. Pacing
- Passed site work goes live in one batch, not one deploy per piece (skill `deploy-rules`).
- An order that says the owner's notes are coming is not DONE until they are in: the worker sends STUCK or NEED, not DONE, while it waits.
- A worker with read-only data access reads it directly under its order; it never asks another worker to fetch it each time.

## 9c. Two founder computers (only when the project has a second computer)
One computer is the host: the project's files live on it, and its crew (manager, workers) runs there. The second computer opens the same files (for example over a network share, with no local copy) and builds on its own under the same rules. The founder's words and the two decisions logs rule both.
- **Each computer has its own workspace folder** with its own `CHANGES.md` (template `muster/CHANGES.md` or `templates/CHANGES.md`: six lines, full file paths). **Read the other computer's log first, before every session; write only your own; never write in the other's workspace folder.** A check does the reading for you: when `muster/computers.txt` names the two computers (one line each: `name = path to its CHANGES.md`, the path counted from the project folder), every chat is shown the other computer's new log lines at the start of a turn, once, so none starts work without them. It only reads; it never changes either log, and with no such file it does nothing.
- **Never override the other computer.** Neither computer, and neither computer's manager, gives the other orders. The host's manager gives the second computer none. What one side needs from the other goes to the founder as a question, or as a NEED in your own log.
- **Shared files, one writer each.** `muster/` (the owner's list, decisions, board, rules pages, crew) is written by the host's manager only; the second computer reads it. The second computer's own reports, board-style entries and needs go in its own log.
- **Own branches, own identity.** Each computer commits under its own git name, on its own branches (the second computer's start with its name and a slash). The second computer commits through its workspace's `git-as.sh`, so the project's own git settings are never changed.
- **What cannot be enforced across a network share:** file locks (a mount does not lock files reliably), and two writers on one file. Nothing in Muster can stop two computers saving the same file at once. What each side does to avoid it: work on its own branches and in its own copies (a local clone, not the shared folder, where it can), read the other's log and `git log` for a file before editing it, never edit a file the other touched lately without asking, one writer per shared file, and check `git status` before and after a session.

## 10. Models and effort
Every chat runs on medium effort. When the owner asks to speed things up, the manager and the inspectors go to high.
Models are set in each worker's definition; nobody changes their own.

## 11. Saving work
Save (commit) only files you changed. Before saving, look at what is included: never a key, a password, a `.env`
file, a database or generated data. If sending work online (a push) fails, say so.
