# Changelog

Each version names which workers it affects.

## 0.3.203
Affects: everyone who clicks a choice on a card.
click-plain-text (item 132): a click on a lettered choice now puts only the letter and the choice's own words in the chat box, without the crew's pick note or its reason. Answers sent the older ways are still recognised.

## 0.3.202
Affects: every crew; the manager most.
lessons-rules (item 132): seven rules the owner confirmed are on the pages that bind them (usage from the first hour; the whole crew used; a question says what it covers; a relay-back gives the principle; use what exists and prove it; done is measured as a visitor gets it; one sentence when the owner must act). An order now needs a filled "Who has solved this:" line (on in Muster; other projects switch it on). The news check lets through facts a choice needs (lines starting "Facts:"), a "RELAY BACK" reply and a plain "ANSWER" with no progress news on a turn the owner typed. The recorder no longer refuses a clicked option whose own words hold "either".

## 0.3.201
Affects: a project that installs the checks with a profile of its own.
public-repo-clean (item 129): another project's private set-up (its profile, its recorder, its names) is no longer in the published files. A project's own `profiles/<name>.json` and `scripts/decide-<name>.py` are now ignored and stay on its computer; `profiles/orchard.json` is a made-up example. Two screenshots that showed it are removed. `scripts/ship.sh` keeps such files in the main folder when a release stops publishing them. Updating the main folder any other way (a plain pull) would delete them: keep a copy first. The plugin check now also accepts the warning about files in `bin/` until the programs move.

## 0.3.200
Affects: everyone who reads Muster's guide pages in dark mode.
untested-pill-dark (item 131): the yellow "untested" pill on the ChatGPT, Grok Bot and Cursor guide pages is readable in dark mode (dark ink on yellow, contrast 12.6 to 1, was 1.2 to 1). Light mode is unchanged.

## 0.3.199
Affects: everyone who opens Muster's site.
chladni-rollout (item 131): Muster's six site pages carry the pointer-follow plate background the owner approved on the proof: sand-like grains on the still lines of a vibrating plate, bending toward the pointer, kept clear of every heading and text. It replaces the pointer glow on those pages; the setup page keeps its glow. It is fetched only after the page has loaded, draws nothing at rest or in a hidden tab, and is a still picture when motion is off or the device is slow.

## 0.3.198
Affects: everyone who opens Muster's site or setup page.
look-load-basics (item 131): one plain speed fault fixed, nothing looks different. The pointer glow on the site and setup pages is now its own layer moved by one transform: 120 pointer moves cost 400 to 840 ms of main-thread time instead of 1,190 to 3,630 ms (processor slowed 4x), with 2 repaints instead of 514 to 726. The glass background redrawing while idle and the site fonts arriving after the first paint are listed for a choice, not changed.

## 0.3.197
Affects: every crew chat (words only; no check or program changed).
changeover-rule (item 132): before a worker takes orders from a new manager it finishes each piece it holds or hands it back to the old manager with one line saying where it stands, and the old manager checks the main line before giving it to anyone else. A hand-over between managers lists every open order with its Accept line; the manager taking over writes any that is missing before an inspector gets a READY on it. Some manager-page and shared-page words were shortened or merged to stay within the start weight. Also: two skills and the rules reference page still named the old tidy-up figure (missed in 0.3.195); they now say 500,000.

## 0.3.196
Affects: every worker in a project whose profile names its own crew list (the other project).
manager-pointer (item 132): a worker's report was being asked to go to an old, archived manager chat, because Muster read the whole of that list, history included, and took the highest-numbered manager. Now, when the list has a "Running now" heading, only that table counts. A note in brackets after a name still matches. A list with no such heading is read as before.

## 0.3.195
Affects: every crew chat, in every project.
tidy-point-500k (item 132): every crew chat now tidies up at 500,000 tokens, managers too, under Muster's profile, the other project's profile and with no profile (the app caps the number at the model's own window). Folders already set up keep their old number until trimmed again.

## 0.3.194
Affects: only a project using the the other project profile.
tidy-point (item 132): a the other project chat now tidies up at 130,000 tokens instead of 250,000 (160,000 for a manager), so each call re-reads far less. No other the other project setting changes. A folder already set up keeps its old line until it is trimmed or pinned again.

## 0.3.193
Affects: the manager and every worker that writes orders (a fix to 0.3.192).
prove-from-history fix (item 132): the timed-wait note now also catches durations written in words ("a six-hour live run", "wait half an hour", "two samples an hour apart", "watch it for a few minutes"), not only ones with digits. Two manager-page words dropped by mistake in 0.3.192 ("or convenience", "only") are back.

## 0.3.192
Affects: the manager, the inspectors and the builders (one added line on each page; one new note, no refusal).
prove-from-history (item 132): the pages now say "Prove from history, never wait on the clock": a check is made on saved data or a replay, not by sitting out a timer. A new note (`note-timed-wait`) tells whoever writes an order, once, when its Accept or Do line asks for a timed wait such as a 30-minute sample, with the plain fix. A deploy's one "verify live" and the deploy lock's "wait and rerun" are not flagged.

## 0.3.191
Affects: a project that runs more than one crew (nothing changes for a one-crew project; the other project untouched).
crew-by-list (item 134): a crew's chats are now known from the crew's own list (`muster/crews/<crew>/CREW.md`, "Running now", by chat name), so a chat the owner starts by hand under any name (made-up example: `Shapes_MyProject`) writes its own crew's records, is refused the main board and other crews' boards, and reports to its crew's manager. The name shape (`Builder A Maps_MyProject`) still works as a second way; a chat in no crew list is main crew. The lists are read live each turn (one folder listing when there are no crews). The start-the-crew skill says the manager lists hand-started chats in the crew's list. Both programs agree (the Rust build and the Python copy).

## 0.3.190
Affects: the manager (one added line; nothing changes for a one-crew project).
several-crews follow-up (item 134): the manager page now says: never order another crew's chats; another crew's need is a NEED with a `crew` key to that crew's manager, or a question to the owner. The report template lists the `crew` key. A few manager-page words were shortened to keep the start weight in budget; no rule changed.

## 0.3.189
Affects: a project that runs more than one crew (nothing changes for a one-crew project, Muster's own included until a crew is split off; the other project untouched).
several-crews (item 134, the owner chose A): a project can have several whole crews, each with its own manager, owner's list, board, crew list and inspector under `muster/crews/<crew>/`. A chat's crew is the word after its role (`Builder A Maps_MyProject`). No manager orders another crew: a cross-crew need is a NEED record with a `crew` key sent to that crew's manager (one chat wakes), or a question to the owner. New house rule `crew-records` (on in Muster by default): a chat writes only its own crew's records, and the shared ones keep one writer, the main manager. A crew's reports and READYs go to its own crew's manager and inspector. Limit: the board-stop, idle and precompact checks stay main-crew only. Both programs agree (the Rust build and the Python copy).

## 0.3.188
Affects: every chat on a project with a second computer, once its `muster/computers.txt` exists (nothing changes anywhere else; Muster and the other project are off until that file is added).
changes-every-turn (item 133): at the start of a chat turn the other computer's new `CHANGES.md` lines are shown, once per chat, at most 12 lines (it says how many were left out). Off unless `muster/computers.txt` names two computers, one line each (`name = path to its CHANGES.md`, counted from the project folder); this computer is the line matching its git or login name. Reads only; a missing or unreadable log prints nothing and never stops a turn. The two-computer section of the CLAUDE.md template says so.

## 0.3.187
Affects: a manager's main folder when the owner runs the new command (nothing changes by itself; the other project untouched unless run there).
start-weight-lower part 2 (item 132, the owner chose B): `scripts/crew-plan.py trim-main` leaves the unused tool servers (browser, phone simulator, blockchain and similar) out of a manager's main folder, keeping the manager's session, sidebar, task-list and pull-request tools; `--undo` removes exactly what it added (and says so when there is nothing to undo). The owner's own chats in that folder lose those tools too.

## 0.3.186
Affects: designers, builders that show things, both inspectors (pages and two skills; no coded check: a picture is not in the READY record, so a check could not tell a repeat from a new look cheaply and surely).
pictures-light (item 132): a screenshot of every visible change before READY still stands, but costs little: a helper takes and looks at it and returns one line plus the saved file's link; saved small (region or reduced scale); the inspector opens the builder's saved file once instead of re-taking it; no picture twice on one saved version; page text is read when the question is words or structure. Worked example in ready-checks.

## 0.3.185
Affects: every chat that loads Muster (pages only).
Two rules the start-weight-lower trim had dropped are back in few words: a helper never replaces the Inspector chat (shared page), and a vision gap is never closed by a PASS alone (manager page). Still inside the size budget.

## 0.3.184
Affects: every chat that loads Muster (the other project: the refusals are the same, only their wording lists every fault at once; no rule loosened).
redo-loop-less (item 132): a refused record, report or order now names every fault it found in one answer (wrong version, id, long note, unknown key, missing READY parts together), so a message is rewritten once, not once per fault. A READY's missing test count shows the line to write ("How: 12/12 passed"); a too-long note says to shorten it or put the detail in a notes file; the wrap-up refusal names the corrected call (recap only). Both check programs, tests added.

## 0.3.183
Affects: every chat that loads Muster (the other project chats too: the plugin's pages and descriptions are shared; the other project's profile is untouched).
start-weight-lower (item 132): what Muster itself adds to a chat's start is about a third lighter: the manager's page and a worker's page say each rule once in fewer words (the message keys live in muster/REPORT.md), the skills' and agents' descriptions are shorter, and the text printed after a compaction is a third shorter. scripts/start-weight.py checks the budget in CI.

## 0.3.182
Affects: every crew that runs Muster's own profile (the other project: unchanged, the two new rules are off there).
one-message-once (item 132): each piece of news reaches each chat once. A builder's or designer's READY sent to the manager's chat is refused with the way to the inspector, who copies the manager with its verdict; a PASS or FAIL sent by anyone but an inspector or the manager (a relay) is refused. A READY card no longer needs a message to the manager. House rules ready-to-inspector and verdict-from-inspector, both copies, listed on docs/checks.md.

## 0.3.181
Affects: every project that runs Muster's checks (the other project included: its manager's ANSWER about a thing the founder asked to be told now passes once).
told-when-asked (item 128): when the owner types "tell me when X" (or "let me know when", "ping me when"), the manager's later reply titled ANSWER about X passes the no-news and manager-says checks once, on any turn. A request with no key word, an ANSWER about something else, an untitled reply and a second reply for the same request stay refused.

## 0.3.180
Affects: every crew that runs Muster's own profile (the other project: unchanged, its profile keeps 250 000).
compact-line-lower (item 132): a crew chat compacts in place at 130 000 tokens for a worker and 160 000 for a manager (was 250 000), so it stops re-reading a quarter-million tokens of its own history on every step. Changed in crew-plan's built-in default, Muster's profile, the worker and manager pages, the templates and skills, and the before-compact note in both copies (it names the number for the chat's role). The line reaches an existing crew folder with: python3 scripts/crew-plan.py pin-compact "<Role>_<project>" <folder> --profile profiles/muster.json

## 0.3.179
Affects: every crew (wording only).
shared-line-guard (item 128): the approved guard, never use "what they meant" to do something they did not ask for, is back word for word wherever the owner's-words line appears (workers' shared line, templates, Cursor core rule, Muster Lite). The page word cap rose from 1400 to 1420 to make room.

## 0.3.178
Affects: everyone who sees the look (the other project included).
look-fast-load (item 131): the look no longer waits on reads when a chat opens or a card is drawn. Opening the chat waits on nothing (the glass background, the old-plugin copy, the /look command and the app font load beside it). The first card draws after one batch of saved values only (the group's id, then its look beside the saved picks); it no longer waits on the chat's history, a git process or a file. A saved answer is drawn at once and checked against the chat after the draw; a rewound answer goes back to unpicked and the card redraws. With 20 ms reads the first card drew in about 70-200 ms instead of 220-650 ms on a loaded machine, and chat open went from about 140 ms to under 3 ms. Nothing changes in how a card looks, except that the chips may draw in the fallback font for a moment until the app font is in.

## 0.3.176
Affects: every crew (wording only).
right-hand-wording-rest (item 128): the README, setup page, Cursor rules, CREW.md, PROTOCOL.md and COMPUTER2-START.md templates, setup command, the workers' shared line and Muster Lite (pages and downloads) say the manager is the owner's right hand and give the approved wording on the owner's words; the Cursor manager rule and CREW.md carry the For: line wording. No check changes.

## 0.3.175
Affects: every project that runs Muster's checks (the other project included; a reply with choices in list lines now gets a note, never a refusal).
choice-bullet-note (item 128): the note-letters note also fires when choice letters are written inside list lines (- ***A.*** ...), and says to start each choice line with the letter, no bullet, one blank line between. Bare letter lines get no note. Both copies.

## 0.3.174
Affects: everyone who sees a question card (the other project's manager included).
choice-bullet-lines (item 128): a lettered choice written as a list line ("- ***A.*** ...", "* ", "+ ", a bullet dot, "1. ", "2) ", or an indent) is drawn in the choice design exactly like a bare letter line; the list mark is dropped and a click fills the box with the same words without it. News bullets before the choices stay plain. A bare letter line is unchanged.

## 0.3.173
Affects: every project that runs Muster's checks (the other project included; its behaviour is unchanged).
right-hand-rules-apart (part 4 of the right-hand page, item 128): every check is listed on one page, docs/checks.md, as a safety stop (on for every project, no switch) or a house rule (its own switch per project, "house_rules" in the project's profile). A house rule switched off never reaches that project (no refusal, no note); a new house rule starts off for every project but Muster; a refusal names its group and the rule. A profile with no house_rules key answers exactly as before.

## 0.3.172
Affects: the other project's manager (the recorder stand-in).
recorder-for-line: the other project's recorder stand-in takes a required --for line, writes it as "For: ..." in the log entry and shows it back to read to the founder; a decision with no For: line is refused with a plain message saying what to add. Old log entries are untouched. Nothing else in the other project's settings changes. Install step (Manager_Orchard): python3 scripts/install-checks.py --profile <name>

## 0.3.171
Affects: the manager, the inspectors and every new project (the vision page).
right-hand-vision (parts 6 and 7 of the right-hand page, item 128): setup makes an empty muster/VISION.md (its words are the owner's); the order skill adds a Serves: line and the inspector reads the real result against it; the Inspector and Design Inspector judge the real, running thing and hold it against the vision page; the manager does a weekly vision look and orders plain faults fixed at once. The check that holds an order in a turn the owner's question started lets through an order that cites a decision number in the log or a Serves: line with a vision page; Python and program alike.

## 0.3.170
Affects: the manager (every project, the other project included) and every chat that loads the project rules.
right-hand-wording (parts 1, 5 and 8a of the right-hand page, item 128): the manager is the owner's right hand (answers, gives its view, sorts a question apart, says when an instruction will not get them what they want); what the owner says is followed by meaning, and a clash with an earlier decision is asked at once naming both; the owner's list and rules pages carry what each thing is for; every decision carries a For: line (decide.py takes --for, writes and reads it back; the decision-log skill and log template say so); every question carries the crew's view. The item 76 quote is unchanged.

## 0.3.169
Affects: the manager and every worker.
right-hand-ask-first (part 3 and 8b of the right-hand page, item 128, D-043): ask-first (D-042) is narrowed to what is theirs to decide: a choice that changes what the owner or a visitor sees or gets, what counts as done or what is in the job, costs money or cannot be undone, goes against an earlier decision, or is a real fork in their vision. How to build it is the crew's: one line in the report on what was chosen and why, which the inspector checks. The manager's 'Decide alone' and 'Approach choices' lines, the template section 5, every worker page, the manager-details skill and the Cursor builder rule say so. No coded check enforced the old reach, so none changed.

## 0.3.168
Affects: the manager (every project, the other project included).
right-hand-answer-view (part 2 of the right-hand page, item 128): a manager reply titled ANSWER on a turn the owner started with a question, or VIEW on any turn, is let through at any length; the wording checks (card shape, a second news line, letter style, bare paths and saved-version codes, title above choices) become notes told once instead of refusals; the hard stops stay; 'cannot' with lettered choices is allowed, without choices still refused. The manager page and the rules text say so; Python and program alike.

## 0.3.167
Affects: the manager (every project, the other project included).
rust-difference-2: item 114 now also recognises a short plain question of a plain question of any length with a '?' (not inside a web address), not only one line or a lettered card, so it is not put to him twice. Python and program both, with tests.

## 0.3.166
Affects: the manager (every project, the other project included).
rust-difference: (1) the item 103 rule now refuses only telling the owner to type in another chat or window; 'is waiting for you' is allowed everywhere. (2) item 114 now stops any question he has not answered being put to him again in any form (lettered, one line, long card) until he types something; one-line questions stay allowed the first time. Python and program both; parity runs also under the the other project profile

## 0.3.165
Affects: the owner's chat (the look).
side-line-exact (a live try): the yellow-to-purple side line is a column that stretches to the height of the choices beside it, in 48 equal slices that fade from yellow to purple, so it ends where the last choice ends at any window width; the guessed height is gone; nothing else changes

## 0.3.164
Affects: the owner's chat (the look).
highlight-round-live (a try, to be seen live): the picked choice's highlight has rounded corners, built in the flow (a rounded strip above, the words on the filled body, a rounded strip below) so nothing is laid over the words; 4 px corners; the row keeps its height; nothing else changes

## 0.3.163
Affects: the owner's chat (the look).
highlight-square-back: the picked choice's highlight is the square row fill again (the rounded pieces drew over its words); the yellow-to-purple side line on every card stays; nothing else changes

## 0.3.162
Affects: the manager and every worker in a project with Muster installed live (as the other project).
rust-first-6-installed: a project with Muster installed live (as the other project) now runs the ready-built program first for each check, told its project and given the live profile, and falls back to Python when the program will not run. The installer writes the new small shell stand-ins. Plain-copy installs stay on Python. Same answers, nothing removed

## 0.3.161
Affects: the owner's chat (the look).
highlight-round-and-line: the highlight behind a picked choice has rounded corners (8 px) in place of square ones; the yellow-to-purple line beside a question card is drawn as a vector line on every card (the layout-sized glyph line is retired); nothing else changes

## 0.3.160
Affects: the manager.
rust-first-5-idle: the idle-crew check (the manager's stop check: idle chats with open work, the idle card, the crew sweep, held workers) now also exists in the ready-built program; its hook runs the program first and falls back to Python on any failure. Self-test runs both copies; a parity script compares them. Same answers, nothing added. Python stays as the fallback; nothing is removed

## 0.3.159
Affects: the owner's chat (the look).
look-panel-properties: the look panel is laid out as a tidy properties panel, with small titled sections (Type, Background, one per colour group), aligned rows and a colour swatch beside every colour; the title stays Change your look; every setting is the same and works the same

## 0.3.158
Affects: the manager and every worker, and the outside-AI pages.
ask-first-rule (owner's rule D-042): ask before any decision you have no instruction for, build choices included; only the plain steps of doing the order go unasked. The words are now in the project template (templates/CLAUDE.md, replacing "Two kinds of gap"), on every worker's always-page (the page word limit goes from 815 to 910 to hold them), in the Muster Lite prompts and install page (in the owner's own voice), the Cursor builder rule and the manager-details skill. The old allowance to fill a coding gap and say what you chose is removed everywhere it was written. No coded check changed

## 0.3.157
Affects: the manager and every worker.
rust-first-4-worker-queue: the worker queue check (the "do not go idle" refusal at the end of a worker's turn, Muster's board and the line-style board) now also exists in the ready-built program; its shell hook runs the program first and falls back to the Python copy when no program is found (or it is an older one that does not know the check). A new order written as a JSON message is now held at 90% of the week by the Python rules check too, as the program and the text form already did (the standing rule). The self-test runs both copies side by side, and a parity script compares them, in the automatic run on all five systems. Every hook that runs the program first (rules, guard, talk, board stop, renew, precompact, worker queue) now runs its Python copy whenever the program is missing, will not start, crashes, is killed or ends with any exit code but 0 (before, only a missing program or exit 2 did), and never prints half a program answer beside the Python one; a new self-test crashes a stand-in program in every hook. The build-or-buy page for the chrono crate (checks/BUILD-OR-BUY.md) is written. Python stays as the fallback; nothing is removed

## 0.3.156
Affects: the manager and every worker.
rust-first-3-small-hooks: the notice after a conversation is compacted, the board entry written before it, and the Usage line now also exist in the ready-built program; the two shell hooks run the program first and fall back to the Python copy when no program is found (or it is an older one that does not know the check); the 90% week stop in the rules check asks the program's own usage code. Same words and board entry as before; a new self-test runs both copies side by side, in the automatic run on all five systems. Python stays as the fallback; nothing is removed

## 0.3.155
Affects: the manager and every worker.
rust-first-2-all-five: the automatic run now runs the full self-tests against the shipped program of all five systems, the older-Mac (Intel) one included; the record fuzz can print why the program refuses each odd record that the Python copy lets through (every one is a field that breaks the written record rules: wrong type, empty, unknown key, wrong id form). No program or rule changed

## 0.3.154
Affects: the manager and every worker.
rust-first-1-parity: the Rust program now answers the way the Python checks do where it differed: it finds the choice recorder and the usage script from where the plugin keeps its programs, the board check remembers what the manager was told under the same fingerprint, a profile that only names managers still knows a summary-first manager chat by its title, and a hook field or profile switch that Python reads as true or false is read the same way; four parity scripts compare the two copies. Python stays as the fallback; nothing is removed

## 0.3.153
Affects: the owner's chat (the look).
background-loads-light: the glass background is built once per chat and kept, so a redraw no longer reads the stored settings, the picture file and rebuilds the 130,000-character scene each time; the scene is applied before the /look command is registered; the picture itself is unchanged

## 0.3.152
Affects: the manager and every worker.
manager-known-by-title: a chat whose file opens with a compaction summary is now known by its own title (a title naming a crew chat, such as Manager_Orchard) in the rules check, talk check, board stop, worker queue, renewal and pre-compact hooks, Python and Rust, so the ?? play-back and the refusal of ask and buttons in the wrap-up call reach it; a worker's first message that names its manager still does not make it a manager (a worker title decides)

## 0.3.151
Affects: the owner's chat (the look).
answer-box-yellow: words sent from the box under the choices are his answer (as before 0.3.150): the choices lock and the box fills yellow with his words, in every copy of the question and after a reload; words from the main message box still leave the choices live; undo clears it

## 0.3.150
Affects: the owner's chat (the look).
choices-stay-live-2: words sent from the card's own type-your-own-answer box are the owner's message and answer nothing, so the choices stay live and unfilled; only a click or a lone letter (there or in the chat box) fills and locks; an old stored typed answer is dropped so it cannot deaden the choices, and the 'Your answer' line is gone

## 0.3.149
Affects: the manager.
play-back-shortcut: when the owner's own typed message ends with two question marks (??), a prompt hook tells the manager to play back what it heard, order nothing, message no worker, start no chat and change no file, and ask one lettered yes-or-off question; the pre-tool and end-of-turn checks refuse an order, a message, a file change or a reply without the question until his yes; one ?, ?? mid-message, a peer's message and a letter pick do not trigger it; the manager page, manager-details, the crew template and the README say so

## 0.3.148
Affects: the owner's chat (the look).
choices-stay-live: only a real pick answers a question (a click then Enter, or a reply that is just one of its letters); other words the owner sends leave the choices live and unfilled; a pick fills the choice and locks the question everywhere it is drawn and after a reload; an older question stays live (its option line picks it) once a newer one appears; a locked question takes no second pick; undo still returns it to live

## 0.3.147
Affects: the manager.
idle-card-manager-only: in an installed project the idle card is asked for only in the chat whose own title names the manager; a worker whose first message names its manager no longer gets it, and a chat whose title cannot be read stays silent

## 0.3.146
Affects: the manager.
worker-news-line: on a turn a worker's message starts, the manager's reply to the owner is now a bold badge ('READY · login screen') and one plain line saying who did what, never the empty "needs nothing from you" line; the end-of-turn check allows that shape and refuses the empty line, a second news line, bullets, a saved-version code, a version number, a bare path and a repeat of a report he already had a line for; the manager page, manager-details and the crew template say so with a made-up example

## 0.3.145
Affects: the manager.
idle-card-when-changed: the manager's idle card is asked for only when something changed since its last one: a new owner message, a new report, a ship or a board change; background, other-chat and repeat-report turns with nothing new pass without it; a first card, or a transcript that cannot be read, is still asked for

## 0.3.144
Affects: the owner's chat (the look).
choice-click-whole-row-2: the press region of a lettered option now takes its line count from the card (a generous estimate of the wrapped lines, clipped to the row) instead of its own height, so every line of a wrapped choice, the gaps and the padding take the press; hover and fill unchanged

## 0.3.140
Affects: the owner's chat (the look).
choice-click-whole-row: the press region of a lettered option is now as tall as the whole highlight (one blank line per laid-out row), so a wrapped choice, the gaps between its lines and the padding all take the press, not only the first line; hover and fill unchanged

## 0.3.142
Affects: every worker.
compact-at-250k: every crew chat now compacts in place at 250k tokens (was 200k for workers, 250k for the manager): worker pages, the before-compact note, crew-plan trim default and both profiles. Sonnet 5.5 runs a 1M window, so 250k is reached unless CLAUDE_CODE_DISABLE_1M_CONTEXT is set.

## 0.3.139
Affects: the manager, builders and inspectors.
order-acceptance-contract-risks: every order now carries an Accept line (what counts as passed, in his words) that the inspector reads one by one; a Contract line for a hand-off between workers (what is handed over and its shape); and one risk page, muster/RISKS.md (owner, what would go wrong, what closes it), kept by the manager. The end-of-turn check refuses a To/Job order with no filled Accept line, and an empty Contract line; a Contract line may be left out when nothing is handed over

## 0.3.138
Affects: the owner's chat (the look).
choice-click-area: the whole highlighted row of a lettered option takes the press: the click region is painted almost clear and set to full width and height, so no strip of the highlight is dead; hover and fill unchanged; nothing else visible changes

## 0.3.137
Affects: the owner's chat (the look).
pick-name-every-chat: the project's name is now read in every kind of chat: a worktree copy found even when git does not answer (the folders above are walked five up, not two), names with accents kept whole, a name read from a compacted chat's summary, and the other crew roles listed in the crew file; a folder with no crew keeps (Claude pick)

## 0.3.136
Affects: the owner's chat (the look).
fast-cards: a card redraw waits on nothing: the project name, look settings and saved picks are read once per chat and kept (updated on this chat's own save or setting change), and the conversation is read once per new message, and again by the next redraw once the kept copy is 1.5 seconds old (so a rewind unpicks at once), one read for all cards, not one per card; nothing visible changes

## 0.3.135
Affects: the owner's chat (the look).
pick-marker-back: a click's filled text always keeps the pick marker, '(<project> pick)' or '(Claude pick)' with no name, and a marker with a reason keeps the reason; the project name is also read from the chat's own first message

## 0.3.134
Affects: Manager.
idle-card-required: when no worker holds an open order on the board, the manager's turn must end with the idle card or a Working line, even with no text

## 0.3.133
Affects: see .claude-plugin/releases/0.3.133.json.
pick-fallback: when no project name can be read, a click fills the option text with the (my pick) marker left out; never a folder or remote name

## 0.3.132
Affects: see .claude-plugin/releases/0.3.132.json.
badge-position: the Working and Idle badges sit where a card's title badge sits, on their own line with clear air above, and the rest of the line is laid out below like card text

## 0.3.131
Affects: see .claude-plugin/releases/0.3.131.json.
fill-pick-name: when a click fills the chat box, the option's (my pick) reads (<project name> pick), for example (Muster pick); the card itself is unchanged

## 0.3.130
Affects: see .claude-plugin/releases/0.3.130.json.
working-badge: a reply line starting Working: shows a Working badge, and one starting The crew is idle shows an Idle badge, in the ORDER title badge colour; the rest of the line stays plain text

## 0.3.129
Affects: Manager.
idle-needs-choices: the manager's reply check refuses a bare 'The crew is idle'; the idle card must carry at least two lettered next steps

## 0.3.128
Affects: see .claude-plugin/releases/0.3.128.json.
click-whole-row and click-fill: a press on a choice row lights it at once and the whole row is the click target; a click puts that option's full text in the chat box (prompt.fill) and sends nothing, the owner presses Enter

## 0.3.127
Affects: see .claude-plugin/releases/0.3.127.json.
ship-mod-version: version-check refuses a changed second plugin (a mod) whose version stayed and ship.sh raises it; publish-only now stops with a clear line when the folder changed after the version GitHub holds

## 0.3.126
Affects: Manager.
working-status-line: while the crew works and nothing needs the owner, the manager may end with one status line naming who works on what

## 0.3.125
Affects: see .claude-plugin/releases/0.3.125.json.
a click on a card drawn while its question was still streaming now sends the finished question text

## 0.3.124
Affects: see .claude-plugin/releases/0.3.124.json.
the look is folded into the main plugin (look/ with the click-live fixes); the separate look plugin is removed

## 0.3.123
Affects: see .claude-plugin/releases/0.3.123.json.
ask once: waiting questions are not re-asked

## 0.3.122
Affects: see .claude-plugin/releases/0.3.122.json.
click sends only the option text

## 0.3.121
Affects: see .claude-plugin/releases/0.3.121.json.
compact: managers 250K, workers 200K

## 0.3.120
Affects: see .claude-plugin/releases/0.3.120.json.
Smoother glass background, and one look per project crew

## 0.3.119
Affects: see .claude-plugin/releases/0.3.119.json.
Glass background settings stay with their own group

## 0.3.118
Affects: see .claude-plugin/releases/0.3.118.json.
Choice clicks answer at once, follow a rewind, and each names its own question

## 0.3.117
Affects: see .claude-plugin/releases/0.3.117.json.
Optional glass background: two soft glows, adjustable in the look settings

## 0.3.116
Affects: see .claude-plugin/releases/0.3.116.json.
Heading chips get a clear gap above them after text or a list

## 0.3.115
Affects: see .claude-plugin/releases/0.3.115.json.
One-line questions: every letter gets its own clickable circle

## 0.3.114
Affects: see .claude-plugin/releases/0.3.114.json.
Look fixes: choice gap, even circles, picked choice stays, colour code box left, pill colours, cleaner look page, own-answer box, dead clicks

## 0.3.113
Affects: see .claude-plugin/releases/0.3.113.json.
no-next-step-box: Muster chats ask only with Muster choices (item 119)

## 0.3.112
Affects: see .claude-plugin/releases/0.3.112.json.
look-settings: per-group colour pickers with live samples (item 118)

## 0.3.111
Affects: see .claude-plugin/releases/0.3.111.json.
plugin-live: keep Muster live in every chat (item 117)

## 0.3.110
Affects: see .claude-plugin/releases/0.3.110.json.
Choice chips: whole perfect circles, centred letter, purple hover fill (item 118)

## 0.3.109
Affects: see .claude-plugin/releases/0.3.109.json.
Guard reads a project's own profile guard too, so the other project's protected folders block (item 117)

## 0.3.108
Affects: see .claude-plugin/releases/0.3.108.json.
Muster look 0.2.0: picker, balanced and clickable choices, even gaps reach installs (item 118)

## 0.3.107
Affects: see .claude-plugin/releases/0.3.107.json.
Even gaps under the title and above the first choice; left line ends at the last choice (item 118)

## 0.3.106
Affects: see .claude-plugin/releases/0.3.106.json.
Clickable choices: clicking a choice chip or row sends that letter (item 118)

## 0.3.105
Affects: see .claude-plugin/releases/0.3.105.json.
Choice chips balanced: one chip width, even row spacing, left line sized to the real rows (item 118)

## 0.3.104
Affects: see .claude-plugin/releases/0.3.104.json.
Look picker: font dropdown with Other, colour swatches with hue bar, live chip preview (item 118)

## 0.3.103
Affects: see .claude-plugin/releases/0.3.103.json.
Look mod comes with the normal Muster install; Change your look help and portable style block (item 118)

## 0.3.102
Affects: see .claude-plugin/releases/0.3.102.json.
Muster look mod: Pump-style chips in Anthropic Sans, yellow-to-purple left line, user font and colour settings (item 116)

## 0.3.101
Affects: see .claude-plugin/releases/0.3.101.json.
Blocking hooks: guard against git reset/stash in protected folders, key leaks, and pushes to non-allowed public repos (item 117)

## 0.3.100
Affects: see .claude-plugin/releases/0.3.100.json.
Item 116: chips with a clean thin border like the page filters; one unbroken left rule that stops at the question's end

## 0.3.99
Affects: see .claude-plugin/releases/0.3.99.json.
Item 116: Muster look mod (smaller chips, mixed-case headings, thin left rule on questions) and a tracked top-level CHECKS.md

## 0.3.98
Affects: see .claude-plugin/releases/0.3.98.json.
Item 115: a question from the owner gets an answer; orders from his question are blocked unless they cite his choice

## 0.3.97
Affects: see .claude-plugin/releases/0.3.97.json.
the other project rule 21: the private recorder says the founder, never he/him/his

## 0.3.96
Affects: see .claude-plugin/releases/0.3.96.json.
Item 114: the manager speaks to the owner after a worker's message only for a new question or a blocker; repeated questions blocked

## 0.3.95
Affects: see .claude-plugin/releases/0.3.95.json.
Compact at 200k (D-041): chats compact in place at 200k

## 0.3.94
Affects: see .claude-plugin/releases/0.3.94.json.
Manager after compact (item 112): a manager keeps its rights after its chat compacts

## 0.3.93
Affects: see .claude-plugin/releases/0.3.93.json.
Phone menu (item 7): a Menu button at the top right of every page on a phone

## 0.3.92
Affects: see .claude-plugin/releases/0.3.92.json.
Memory rule check (item 108, D-027): a crew chat cannot write crew rules into its own memory

## 0.3.91
Affects: see .claude-plugin/releases/0.3.91.json.
Slim it all (D-040, items 106-108): no renewal or handover code, names without numbers, ask before choosing how, no crew rules in a chat's own memory

## 0.3.90
Affects: see .claude-plugin/releases/0.3.90.json.
Compact in place (D-039, item 105): no size renewals; chats compact at 300k and write their open job to the board first

## 0.3.89
Affects: see .claude-plugin/releases/0.3.89.json.
Approval relay (items 103, 104): the manager carries his yes to the worker, idle card once per idle stretch, ship.sh skips a needless rebase

## 0.3.88
Affects: see .claude-plugin/releases/0.3.88.json.
Handover quiet (items 95, 101): idle card once, old manager goes quiet, reports go to the manager in force

## 0.3.87
Affects: see .claude-plugin/releases/0.3.87.json.
Renew line 300k and trimmed start load (item 102): renew at 300k; crew chats start without unused tools

## 0.3.86
Affects: see .claude-plugin/releases/0.3.86.json.
Always your pick (item 100): the manager's reply check refuses lettered choices with no marked pick

## 0.3.85
Affects: see .claude-plugin/releases/0.3.85.json.
Renew by size: any crew chat over the size line renews; crew names from the profile (item 99)

## 0.3.84
Affects: see .claude-plugin/releases/0.3.84.json.
Quiet manager: silent end after a worker message, no news to the owner, no repeated reports (item 97)

## 0.3.83
Affects: see .claude-plugin/releases/0.3.83.json.
Idle report card and daily crew sweep (items 95, 96)

## 0.3.82
Affects: see .claude-plugin/releases/0.3.82.json.
Muster crew runs its checks live from the Muster folder; checks find the current manager (items 93, 94)

## 0.3.81
Affects: Builder, Designer, Manager.
Ship blocked: a worker whose push the app refuses for the owner's yes never asks him; it sends the manager a NEED and the manager asks in his own chat and runs ship.sh

## 0.3.80
Affects: Manager.
Letters are the question: two or more lettered choice lines count as the manager's question with or without a question mark

## 0.3.79
Affects: see .claude-plugin/releases/0.3.79.json.
Report check also accepts the app's send_message tool (item 65 follow-up)

## 0.3.78
Affects: Manager, Builder, Inspector, Designer.
Group check (item 79): the manager's stop refuses a started chat with no move_sessions and list_sessions read-back. Report to manager always (item 65): PASS/FAIL copies to the manager are allowed and a worker's report card needs a message to the manager

## 0.3.77
Affects: Manager.
Pictures first only for looks (item 88): the check reads only the sentences that end in a question mark and skips lettered choice lines, so layout or look in a list or choice no longer fires; a real look question still blocks

## 0.3.76
Affects: Manager, Builder.
Live checks: install-checks --live runs the checks and the other project's recorder from the Muster folder; ship moves the main folder to the new main

## 0.3.75
Affects: Manager, Builder.
Setup lettered: every question setup asks is lettered lines, never a choice card or buttons

## 0.3.74
Affects: Designer.
Tidy folder: muster-icon.png moves into brand/

## 0.3.73
Affects: Manager, Builder.
Answer his question: a reply to a question of his without a question mark passes; pictures-first fires only on on-screen look questions

## 0.3.72
Affects: Manager, Builder.
No repeat after a stop: every Stop-check block says the reply already reached the owner and must not be written again

## 0.3.71
Affects: Manager, Builder.
the other project's decide.py: his typed letter and a handover line are recorded; install-checks --profile <name> installs it

## 0.3.70
Affects: Manager.
No repeat: an open item, a waiting chat or a hold is said once and a worker's next message ends silent when unchanged; decide.py reads his typed letter

## 0.3.69
Affects: Manager, Builder, Designer, Inspector.
No locking card: questions to the owner are lettered lines with bold-italic letters he answers by typing; the manager's choice card is refused; a typed letter must be recorded

## 0.3.68
Affects: Manager.
Manager name: the rules check sees a the other project manager whose start note reads 'Job: You are Manager_Orchard_N' (Python and Rust copies, programs rebuilt)

## 0.3.67
Affects: manager.
Start title: a started chat's card title is its final name; the check refuses a Start prefix

## 0.3.66
Affects: manager, builder, designer, inspector.
Founder orders: a coded rule, the manager cannot refuse, argue with or reinterpret an order he typed

## 0.3.65
Affects: Manager.
No filler: a short routine reply to another chat's message is not bounced for wording (Python and Rust copies, programs rebuilt)

## 0.3.64
Affects: Manager, Builder, Designer, Inspector.
No hold above his word: manager page line; the manager's stop flags a hold that names no decision or item of his

## 0.3.63
Affects: Manager, Builder, Designer, Inspector.
Manager-wait: a worker may not end a turn waiting on the manager with nothing sent; the manager's stop names chats that wait on him

## 0.3.62
Affects: Builder, Designer, Inspector.
Queue check --list: say what to give when --worker is missing, with a self-test

## 0.3.61
Affects: Builder, Designer, Inspector.
Worker queue check reads the other project's line-style board and is installed there by install-checks.py

## 0.3.60
Affects: Builder, Designer, Inspector.
Worker queue check: a Stop hook refuses a worker's idle stop while open work is addressed to it

## 0.3.59
Affects: manager, builder, designer, inspector.
Show first: a question about how something looks needs the pictures shown in the same turn

## 0.3.58
Affects: Manager.
Idle-crew check: a Stop hook refuses a silent manager stop while an idle chat has an open item

## 0.3.57
Affects: manager, builder, designer, inspector.
Stop check fix: once per turn, plain answers pass, routed items handled, no-pick record

## 0.3.56
Affects: manager, builder, designer, inspector.
Note field: any record may carry one plain-text note, 400 characters, no key or password

## 0.3.55
Affects: manager, builder, designer, inspector.
Ready package: ship script wording, leak scan skips diff headers, directory edition checks every review rule, resubmit routine

## 0.3.54
Affects: manager, builder, designer, inspector.
Directory edition: Markdown, JSON and image only copy for the plugin directory review

## 0.3.53
Affects: manager, builder, designer, inspector.
Order action field

## 0.3.52
Affects: manager, builder, designer, inspector.
Helpers in each chat

## 0.3.51
Affects: Manager, Builder, Designer, Inspector.
weekly goal: the owner names one goal and when it is done; the manager records the set list and the parked work; off-list orders wait with his words, and he can change or drop it any time

## 0.3.50
Affects: Manager, Builder, Designer, Inspector.
lean rebuild: checks in Rust with ready-made programs for five systems, one page per worker, messages between chats as data records with set lists only

## 0.3.49
Affects: Manager, Builder, Designer, Inspector.
accented project names (D-011): manager names with accents are read, hooks read UTF-8 input, printing never fails on a console encoding, and the free test covers Pâtisserie

## 0.3.48
Affects: Manager, Builder, Designer, Inspector.
manager test: a chat is the manager only by its own name (Job, You are, I am), so workers that mention the manager are no longer held to the manager's reply rule

## 0.3.47
Affects: Manager, Builder, Designer, Inspector.
the other project guard: a worker's shell write into the other project's manager-only files is denied, as for Muster's files

## 0.3.46
Affects: Manager, Builder, Designer, Inspector.
the other project check gaps: social-only messages refused; the profile carries the other project's manager-only paths

## 0.3.45
Affects: Manager, Builder, Designer, Inspector.
message checks: a refused or pending send keeps its ID; a manager's direct answer to his typed question passes in the turn he started

## 0.3.44
Affects: Manager, Builder, Designer, Inspector.
the other project install fixes: board path from the folder holding .muster-checks; the plugin's hooks stand down where a project has its own copy

## 0.3.43
Affects: Manager, Builder, Designer, Inspector.
project profile for the coded checks (the other project): chat names, report shape, decide.py, board path, no second talk check

## 0.3.42
Affects: Manager, Builder.
Version number only (owner's list item 31, owner: "Bump to 0.3.42"): no other change from 0.3.41.

## 0.3.41
Affects: Manager, Builder.
Computer 2 in step (owner's list item 31, owner: "i need computer 2 to be informed of the protocol and to stay in step with our builders"): the second computer's join, run there, sets itself up from the shared files, takes the project's board, rules, protocol page, builders' log and workspace paths as options, can be dry-run, and writes nothing in the host's files; a protocol page and a builders' change log are kept with the crew files (ship.sh adds a line at each ship, the manager adds ready-but-not-live work), and the second computer reads both before every session.

## 0.3.40
Affects: Manager, Builder, Designer, Inspector (Claude Code and Cursor).
Crew chats open detached and filed in the project group as a required, checked step (D-026); every rule a script can check is enforced by code (D-027, owner: "code every rule"): chat messages, replies, recorded choices, who may write the shared files, the usage block, and shipping only with the inspector's PASS; a check script and plain page wording for the Cursor, Grok Bot and ChatGPT editions; projects without the plugin install the checks with scripts/install-checks.py.

## 0.3.39
Affects: Manager.
The start-the-crew text now says an inspector may work in the main folder or in its own copy; either works.

## 0.3.38
Affects: Manager, Builder, Inspector.
Four scaling changes (D-025): one inspector for every three builders, started and archived automatically; small checks run as a fresh checker inside the manager's chat while big pieces go to an inspector chat; a renewed chat gets its own new copy named for its role; finished board entries move to the archive by themselves. The owner picked all four after asking what to improve in Muster itself.

## 0.3.37
Affects: Designer.
Pointer glow: a deep purple spotlight follows the mouse or finger behind the cards, shown only after the first move (site and setup page)

## 0.3.36
Affects: Designer.
Remove the haze: no glow layer, solid header, no blur, full-colour divider dots (site and setup page)

## 0.3.35
Affects: Cursor users reading Muster Lite.
Cursor is no longer listed under Muster Lite: Lite's table now points Cursor users to the full-crew Cursor guide (the owner chose the full crew for Cursor).

## 0.3.34
Affects: Designer.
Install page: Cursor gets its own full-crew card and leaves the Muster Lite picker (untested)

## 0.3.33
Affects: Designer.
Cursor guide: second computer join steps; copy-block wrap in style.css (untested)

## 0.3.32
Affects: Manager, Builder, Designer, Inspector (a new section 9c in the core rules; applies only to projects with a second computer).
Two founder computers: the Cursor edition can join a project that already has muster/ as a second computer (setup.py --join) without writing in the host's files, with its own workspace, change log, git name and branches, and the two-computer rules in the core rules. The owner: "computer 2 is connected to the files themselves... i want it integrated."

## 0.3.31
Affects: Designer.
Cursor guide: plain-words page, Cursor column in the compatibility table, link on the install page (untested)

## 0.3.30
Affects: nobody; only Muster's own free test.
The free test no longer fails when it reads the published version just as a new one goes live: it reads it again and retries.

## 0.3.29
Affects: nobody on Claude Code; Cursor users only.
Muster for Cursor, full crew (untested in Cursor): cursor/setup.py builds the crew (manager, builder, designer, inspector) as separate Cursor agents in their own copies, with Muster's rules as Cursor rules, the same board and owner's list, and a manager Stop check. The owner: "computer 2 is on cursor and needs muster catered to it."

## 0.3.28
Affects: Manager, Builder, Designer, Inspector.
The talking rules are locked in: a short "How to talk to the owner" block at the top of the crew rules, put back by a hook after every summary, and a light check that flags once a crew reply with a bare file path or saved-version code. The owner: "its reverting back to claude style conversation and not locking in muster communication rules."

## 0.3.27
Affects: Manager, Builder, Designer, Inspector.
Four usage savers (D-023): no "noted" replies and the inspector's copies go to the board only; the inspector re-runs only changed tests plus one full run, one dark and one light picture; a hook reminds a chat to hand over and renew right after its conversation is summarized; passed site branches ship in one batch (ship.sh --with), jobs wait for the owner's notes, and read-only data is read directly. The owner picked all four.

## 0.3.26
Affects: Manager, Builder, Designer, Inspector.
A paused chat clears when it resumes (D-020): a worker closes its own "Paused: yes" entries as its first act after the owner types in it, and the board digest and Stop hook count a chat paused only while its last board entry says so; a worker that cannot write the main board leaves a .muster-paused file the hook reads. The owner (via the other project): "im tired of this happening. i dont know why its happening but get with muster manager an fix the hole".

## 0.3.25
Affects: Manager.
A manager never picks for the owner (D-022): decisions are written only by scripts/decide.py, which needs his recorded click or his own words naming the choice, and the Stop hook blocks a manager turn that says it is choosing or recording for him with no choice card answered. The owner: "the ill go ahead with it even though you didnt pick an option in a click box."

## 0.3.24
Affects: Manager.
A Stop hook in the plugin makes the manager's board check enforced, not remembered: it blocks the manager from stopping while a paused chat or an open NEED, STUCK or OWNER CALL sits on the board unnamed. The owner: "engine paused and i didnt get a queue with click box".

## 0.3.23
Affects: Manager, Builder, Designer, Inspector.
The manager tells the owner only a question, a yes he must give, "<worker> is waiting for you: type in <chat>", or that the crew is idle; each worker posts its own update as a short card in its own window (D-021). The owner: "i only need the manager to tell me what it needs from me."

## 0.3.22
Affects: Manager, Builder, Designer, Inspector.
Paused chats reach the owner (D-020): a paused worker writes its board report with "Paused: yes" and sends the owner a notification; the board digest prints OWNER QUESTIONS and names a paused chat as "waiting for you: type in <chat>"; the manager asks the owner the top one before ending any turn. The owner: "engine paused and i didnt get a queue with click box".

## 0.3.21
Affects: every builder and the designer (when they ship with scripts/ship.sh it now proves the NEW content is served, not only that the page answers: the published plugin.json version, and a changed line of the live page if the site changed, retrying until both match or about ten minutes pass).
Owner's words: "A. ...picks the next free version number, writes the release note, runs every check, uploads, waits for the site to rebuild and confirms it's live." (D-019)

## 0.3.20
Affects: the manager (starts Builder B only when two open pieces touch different files, and archives it automatically when its work has run out; the rule and the overlap test are in skill start-the-crew and the manager's checklist).
Owner's words: "D. Two builders when the work allows. Builder B is started only when two pieces touch different files, and stopped when the work runs out." (D-019)

## 0.3.19
Affects: every worker (a DONE or READY carries a seventh Usage line from scripts/usage.py; nothing is invented when a figure cannot be read); the manager (pauses the crew and tells the owner what is left when the week is at 90% or more); setup (one new question, with two buttons, to turn on the status line that saves usage).
Owner's words: "E. A usage meter. Each job reports roughly what it cost, and the crew pauses itself, saying what's left, before your weekly limit." (D-019)

## 0.3.18
Affects: the manager (records every choice the owner makes word for word under his list item with scripts/record-choice.py; reads the open "Report a snag" issues at a session's start with scripts/snags and turns each into a list item and an order).
Owner's words: "B. Your choices recorded automatically. When you click a button, your exact words and the option's text go straight onto your list." (D-019)

## 0.3.17
Affects: Builder, Designer.
One-command shipping: scripts/ship.sh takes main's version plus one, writes the release file and changelog, runs the checks, pushes without forcing and waits for the site

## 0.3.16
Affects: the inspector (reads one green free-test run instead of repeating the leak scan, plugin check and test-file check); every builder and the designer (their READY is judged on that run). The leak scan now looks at the branch's own history only.
Owner's words: "C. Checks moved onto GitHub's free test computers. The leak scan, the plugin check and the report checker run on every change, so the inspector reads one green result instead of repeating them." (D-019)

## 0.3.15
Affects: anyone doing a first run in the Claude desktop app (a one-page checklist on the site, linked from the install page, with a "Report a snag" button that opens a short GitHub form); the crew itself is unchanged.
Owner's words: "F. Your desktop run, made easy. A one-page checklist, plus a "report a snag" button that turns anything confusing into a fix." (D-019)

## 0.3.14
Affects: everyone using Muster Lite (every route on the install page now has the AI read Muster Lite from Muster's live GitHub page each time, so nothing is added to a project and it updates by itself; adding the file to a repository is a one-line option; the paste route stays for an AI that cannot open web addresses); everyone running setup (one new question, with two buttons, to keep Muster up to date by itself). No worker is affected.
Owner's words: "it should just read the active repository (users shouldnt have to set up their own repo unless they want to) and muster should automatically update for users when we update the github." (D-018)

## 0.3.13
Affects: anyone who installs or reads about the plugin (the plugin now carries the Muster logo in its manifest and the README shows it at the top); no worker is affected. The marketplace file has no icon field in Claude Code, so only the plugin carries it.
Owner's words: "make sure the plugin itself and the domain carry the logo image." (D-017)

## 0.3.12
Affects: every worker and the manager (a short "Usage first" rule at the top of muster/CLAUDE.md, pointed to by a line at the top of every agent definition; usage-habits and spend-diligence now overlap less).
Owner's words: "whatever you just did to be hyper vigilant with conserving my usage... that needs to be at the core of muster." (D-016)

## 0.3.11
Affects: everyone who visits the site or the setup page (the owner's redesign of the install page and the three guide pages, and the new Muster logo in the site's header, favicon, home-screen icon and share card, and in the setup page's header and favicon). The crew itself is unchanged.
Owner's words: "site update in and make sure the plugin itself and the domain carry the logo image." (D-017)

## 0.3.10
Affects: whoever pushes a site with SVG pictures (the leak scan now allows the standard SVG namespace, www.w3.org; nothing else changes).
Owner's words: "site update in and make sure the plugin itself and the domain carry the logo image." (D-017)

## 0.3.9
Affects: the manager (runs `scripts/muster-update.py` to bring a project's copied crew files up to a new version; gets one note per affected worker to pass on); every project already set up (its muster/ rule files can now be updated without touching its records). Each version now has a manifest in .claude-plugin/releases/ (changed files, affected roles, affected platforms, whether records change).
Also: the free test now plays a pretend order, READY and PASS on a scratch project (scripts/check-report.py) and runs the update on it; it fails if any of that breaks.
Owner's words: "see both, update, and get it live within our weekly usage limit." (D-015)

## 0.3.8
Affects: the manager (its definition is now a short "Manager checklist", 3.5 KB instead of 12 KB, read every turn; the full rules moved unchanged to skill manager-details, read only when needed; keeps muster/LOOK-BOOK.md); the designer and the design inspector (read muster/LOOK-BOOK.md for the owner's approved looks); setup (copies the look book into new projects).
Owner's words: "see both, update, and get it live within our weekly usage limit." (D-015)

## 0.3.7
Affects: people who use Muster in ChatGPT or Grok Bot (the guides and the Grok Bot profile now list the inspector's third answer, OWNER CALL); the Claude Code crew is unchanged.
Owner's words: "inspector gets a third answer, OWNER CALL, for taste questions" (D-015)

## 0.3.5
Affects: people who use Muster in ChatGPT or Grok Bot (new guide pages and a compatibility table, all marked untested; platform profile files in platforms/); the install page (one link line). The Claude Code crew itself is unchanged.
Owner's words: "all" (D-015), on the ChatGPT and Grok Bot editions.

## 0.3.7
Affects: the manager (a short "Manager checklist" at the top of its definition, linking to the unchanged details; keeps muster/LOOK-BOOK.md); the designer and the design inspector (read muster/LOOK-BOOK.md for the owner's approved looks); setup (copies the look book into new projects).
Owner's words: "see both, update, and get it live within our weekly usage limit." (D-015)

## 0.3.6
Affects: every worker (reports carry a short ID; a repeat is dropped; READY shows the exact test command with pass and fail counts; a builder names any new test file; a chat with no job in progress writes no handover); the inspector (a third answer, OWNER CALL); the manager (turns each OWNER CALL into a question; the board digest reads as Manager with no name and prints a "Waiting on:" line, and with --write-waiting keeps that one line at the top of BOARD.md).
Scripts: scripts/check-tests.py (test files on disk must be in muster/CHECKS.md), run in the free test.
Owner's words: "see both, update, and get it live within our weekly usage limit." (D-015)

## 0.3.4
Affects: the manager (rule notes bundled; board read on demand; never rewrites a worker's held branch); every worker
(woken only for an order, READY, PASS, FAIL, STUCK or NEED; board checked at start, before a session ends, and when
a report is on the board).
Owner's words: "Bundled rule notes, wake only when a worker must act, board check on demand, a version note naming who is affected, never rewrite a worker's held work." (D-013, wake list by D-014)

## 0.3.3
Affects: anyone running setup (Windows, Mac and Linux tested by a free GitHub test; Python found by its working name; missing git or Python installed by Claude).

## 0.3.2
Affects: new users (install and setup page wording).
