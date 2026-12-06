#!/usr/bin/env bash
# One-command shipping, from a branch whose work the inspector passed.
# Usage: scripts/ship.sh "one-line note" [--roles Manager,Builder] [--platforms claude-code] [--with branch] [--dry-run] [--no-wait]
# It: fetches; rebases THIS branch only on main; takes main's version plus one; writes the release file and the
# CHANGELOG entry from your note; runs version-check, the leak scan and a push look. LOCAL FIRST (item 122): the passed, versioned
# release then lands at once in the owner's own Muster folder on this machine, never waiting on GitHub. Only after that does it
# publish: pushes this branch under a new name (never forced), waits for the free test (rerunning a job that never got a machine),
# pushes to main fast-forward only, waits for the test on main and the site's rebuild, and proves the new content is served.
# Publishing failures never hold back or undo the local folder; the next ship carries whatever is not yet pushed. Before that point it
# stops at the first failure and says why. It never force-pushes, never touches another branch, and never pushes anything in muster/.
# --with <branch> (repeatable): ship several passed branches as one release. Batch only branches that do not touch the same files.
# It refuses unless the crew board (muster/BOARD.md in the main folder, if the project has one) holds an entry headed "| PASS |" naming this exact saved version.
# The main folder (the checkout this branch's worktree belongs to) is fast-forwarded to the new release, never forced; if it
# cannot be (another branch, work of its own), it says "MAIN FOLDER NOT UPDATED" and why, and leaves the folder as it is.
# --dry-run: do everything on this computer, push nothing. --no-wait: push, but do not wait on GitHub (used by the test).
set -u
export MSYS2_ARG_CONV_EXCL='*'   # Git Bash on Windows must not rewrite 'origin/main:file' as a path list
note=""; roles=""; platforms="claude-code"; dry=0; wait=1; with=""
while [ $# -gt 0 ]; do case "$1" in
  --roles) roles=$2; shift 2;; --platforms) platforms=$2; shift 2;;
  --with) with="$with $2"; shift 2;; --dry-run) dry=1; shift;; --no-wait) wait=0; shift;;
  *) note=$1; shift;; esac; done
stop() { echo "SHIP STOPPED: $*"; exit 1; }
[ -n "$note" ] || stop "give a one-line note: scripts/ship.sh \"what changed\""
cd "$(git rev-parse --show-toplevel)" || stop "not in a git folder"
branch=$(git rev-parse --abbrev-ref HEAD)
[ "$branch" != main ] && [ "$branch" != HEAD ] || stop "run it from your own branch, not main"
[ -z "$(git status --porcelain --untracked-files=no)" ] || stop "uncommitted changes; save them first"
git fetch -q origin || stop "could not fetch origin"
orig=$(git rev-parse HEAD)
# item 122: the owner's own folder may already hold releases GitHub does not have yet (their publishing did not finish). This script
# marks the last release it landed there (refs/muster/landed); build on it, so this ship carries those releases. Other local work is never carried.
base=origin/main
landed=$(git rev-parse -q --verify refs/muster/landed 2>/dev/null)
if git rev-parse -q --verify refs/heads/main >/dev/null && ! git merge-base --is-ancestor main origin/main \
   && git merge-base --is-ancestor origin/main main && git merge-base --is-ancestor main HEAD; then
  # this branch is built on top of the owner's own folder, which is ahead of GitHub: its versions run ahead of GitHub's, so build on them
  base=main; echo "== this branch is built on the main folder, which holds $(git rev-list --count origin/main..main) commit(s) GitHub does not have yet; this ship carries them"
elif [ -n "$landed" ] && ! git merge-base --is-ancestor "$landed" origin/main && git merge-base --is-ancestor origin/main "$landed" \
   && git merge-base --is-ancestor "$landed" main 2>/dev/null; then
  base=$landed; echo "== the main folder holds $(git rev-list --count origin/main.."$landed") commit(s) of releases GitHub does not have yet; this ship carries them"
fi
# the inspector's PASS must be on the board for exactly this saved version (D-027): only checked where the project
# has a crew board; a project without one is not asked for it
mainroot=$(dirname "$(cd "$(git rev-parse --git-common-dir)" && pwd)")
if [ -f "$mainroot/muster/BOARD.md" ]; then
  for b in HEAD $with; do
    sha=$(git rev-parse --short=7 "$b" 2>/dev/null) || continue
    cat "$mainroot"/muster/BOARD*.md 2>/dev/null | awk -v s="$sha" '/^###/ {ok = ($0 ~ /\| PASS \|/)} ok && index($0, s) {found=1} END {exit !found}' \
      || stop "no inspector PASS on the board for $b ($sha); a branch ships only the exact saved version the inspector passed"
  done
fi
# a dry run leaves the branch exactly as it was, even if it stops early
[ $dry = 1 ] && trap 'git reset -q --hard "$orig" 2>/dev/null' EXIT
# item 104: when origin/main is already inside this branch (it merged main), there is nothing to rebase onto; a rebase would only fail
if ! git merge-base --is-ancestor $base HEAD; then
git rebase $base >/dev/null 2>&1 || { git rebase --abort >/dev/null 2>&1; stop "rebasing $branch on $base hit a conflict; fix it by hand and run again"; }
fi
# a batch: merge each other passed branch into this one, so one version, one free test and one live proof cover them all
for w in $with; do
  git rev-parse -q --verify "$w" >/dev/null || stop "--with $w: no such branch"
  git merge -q --no-edit "$w" >/dev/null 2>&1 || { git merge --abort >/dev/null 2>&1; stop "merging $w into $branch hit a conflict; ship them one after the other"; }
  echo "== batch: merged $w"
done
py=$(sh "$(dirname "$0")/find-python.sh") || stop "no working Python 3"
ver=$(git show $base:.claude-plugin/plugin.json | $py -c 'import json,sys;print(json.load(sys.stdin)["version"])')
new=$($py -c 'import sys;a=sys.argv[1].split(".");a[-1]=str(int(a[-1])+1);print(".".join(a))' "$ver")
have=$($py -c 'import json;print(json.load(open(".claude-plugin/plugin.json"))["version"])')
files=$(git diff --name-only $base HEAD | paste -sd, -)
keep=0
if [ -z "$files" ] && [ "$base" != origin/main ] && [ "$(git rev-parse HEAD)" = "$(git rev-parse $base)" ]; then
  # publish only: this branch IS the owner's folder, already versioned and landed there; GitHub just does not have it yet. No new version.
  new=$have; keep=1; files=$(git diff --name-only origin/main HEAD | paste -sd, -)
  [ -f ".claude-plugin/releases/$new.json" ] && grep -q "^## $new\$" CHANGELOG.md || stop "the main folder is at $new but it has no release file or changelog entry; nothing to publish"
  pub=$(git show origin/main:.claude-plugin/plugin.json | $py -c 'import json,sys;print(json.load(sys.stdin)["version"])')
  [ "$new" != "$pub" ] || [ -z "$(git diff --name-only origin/main HEAD)" ] || stop "the main folder has changes after $pub, which GitHub already holds, but the version is still $pub; a version commit is needed on top (raise plugin.json and marketplace.json, add the release file and changelog entry)"
  echo "== publish only: the main folder already holds $new; sending it to GitHub with the releases before it"
else
[ -n "$files" ] || stop "nothing differs from $base"
echo "== main is $ver; shipping $new ($files)"
if [ "$have" = "$new" ] && [ -f ".claude-plugin/releases/$new.json" ] && grep -q "^## $new\$" CHANGELOG.md; then keep=1; echo "== the branch already carries version $new, its release file and its changelog entry: keeping them"
elif [ "$have" != "$ver" ]; then stop "the branch says version $have; main is $ver, so it should be $ver (to be replaced) or $new (complete); fix by hand"; fi
fi
if [ $keep = 0 ]; then
$py - "$new" "$note" "$roles" "$platforms" "$files" <<'PY' || stop "could not write the release files"
import json, os, re, sys
os.makedirs(".claude-plugin/releases", exist_ok=True)
v, note, roles, plat, files = sys.argv[1:6]
for p in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
    t = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(re.sub(r'"version": "[0-9.]+"', '"version": "%s"' % v, t, count=1))
r = {"version": v, "changed_files": files.split(","), "affected_roles": [x for x in roles.split(",") if x],
     "affected_platforms": plat.split(","), "records_change": False, "note": note}
open(".claude-plugin/releases/%s.json" % v, "w", encoding="utf-8").write(json.dumps(r, indent=2) + "\n")
c = open("CHANGELOG.md", encoding="utf-8").read()
i = c.index("\n## ") + 1
entry = "## %s\nAffects: %s.\n%s\n\n" % (v, ", ".join(x for x in roles.split(",") if x) or "see .claude-plugin/releases/%s.json" % v, note)
open("CHANGELOG.md", "w", encoding="utf-8").write(c[:i] + entry + c[i:])
PY
# item 118: another plugin of the marketplace (a mod) whose files changed gets its own version raised by one, in its plugin.json and the marketplace file
$py - <<'PY' || stop "could not raise a mod's version"
import json, re, subprocess
mk = json.load(open(".claude-plugin/marketplace.json"))
for p in mk["plugins"]:
    src = p.get("source", "")
    if not src.startswith("./") or src.strip("./") == "":
        continue
    folder = src[2:].rstrip("/"); mf = folder + "/.claude-plugin/plugin.json"
    r = subprocess.run(["git", "show", "origin/main:" + mf], capture_output=True, text=True)
    old = json.loads(r.stdout)["version"] if r.returncode == 0 and r.stdout.strip() else None
    changed = subprocess.run(["git", "diff", "--name-only", "origin/main", "HEAD", "--", folder], capture_output=True, text=True).stdout.split()
    if not changed or old is None or p.get("version") != old:
        continue
    a = old.split("."); a[-1] = str(int(a[-1]) + 1); v = ".".join(a)
    for f, was in ((mf, old), (".claude-plugin/marketplace.json", None)):
        t = open(f, encoding="utf-8").read()
        if f == mf:
            t = t.replace('"version": "%s"' % old, '"version": "%s"' % v, 1)
        else:  # only this plugin's entry
            t = re.sub(r'("name": "%s",\s*"version": ")[0-9.]+(")' % re.escape(p["name"]), r"\g<1>%s\g<2>" % v, t, count=1)
        open(f, "w", encoding="utf-8").write(t)
    print("== %s changed; its version %s -> %s" % (p["name"], old, v))
PY
git add -A .claude-plugin CHANGELOG.md
[ -d mods ] && git add -A mods
git commit -q -m "Version $new: $note" || stop "could not save the version commit"
fi
bash scripts/version-check.sh || stop "version-check failed"
# strict-backdrop: the plugin check as CI runs it (only the known Backdrop and bin/ warnings are accepted); skipped where claude is not installed
if [ -f scripts/validate-strict.py ] && command -v claude >/dev/null 2>&1; then
  $py scripts/validate-strict.py . | tail -1 | grep -q '^VALIDATE OK' || { $py scripts/validate-strict.py . | tail -8; stop "claude plugin validate --strict failed on something other than the known warnings"; }
fi
bash scripts/scan-leaks.sh >/dev/null 2>&1 || { bash scripts/scan-leaks.sh 2>&1 | tail -5; stop "the leak scan failed"; }
n=$(git rev-list --count origin/main..HEAD)
echo "== the push carries $n commit(s):"; git log --format='  %h %s' origin/main..HEAD
crew=$(git log --format= --name-only origin/main..HEAD -- ':(top)muster/' | sort -u)
[ -z "$crew" ] || stop "the push would carry crew files (muster/): $crew"
# a changed line of a site page, so the live check can prove the new page (not the old one) is served
proof_file=""; proof_line=""
for f in $(git diff --name-only origin/main HEAD -- docs | grep '\.html$'); do
  l=$(git diff -U0 origin/main HEAD -- "$f" | grep '^+' | grep -v '^+++' | sed 's/^+//' | awk 'length($0)>=25 && length($0)<=200' | head -1)
  if [ -n "$l" ]; then proof_file=$f; proof_line=$l; break; fi
done
if [ $dry = 1 ]; then echo "SHIP DRY RUN OK: would push $new; nothing was pushed"; exit 0; fi
# ---- LOCAL FIRST: the owner's own folder gets the release now, before anything touches GitHub ----
# fast-forward only, never forced; if it cannot, say so plainly and leave it exactly as it is. A failure here never undoes or hides the ship.
sha=$(git rev-parse HEAD)
mainfolder() {
  # cd into it (not git -C): on Windows this script's paths are bash paths, which only bash itself understands
  if ! (cd "$mainroot" 2>/dev/null && [ "$(git rev-parse --is-inside-work-tree 2>/dev/null)" = true ]); then echo "== MAIN FOLDER NOT UPDATED: $mainroot is not a git folder; left as it is"; return; fi
  cur=$(cd "$mainroot" && git rev-parse --abbrev-ref HEAD 2>/dev/null)
  if [ "$cur" != main ]; then echo "== MAIN FOLDER NOT UPDATED: $mainroot is on '$cur', not main; left as it is (update it by hand)"; return; fi
  # a release may stop publishing a file this computer still needs (a project's private profile or recorder, now ignored): the merge would delete
  # it, so every file the release removes is held aside first and put back when the new .gitignore names it
  hold=$(mktemp -d)
  gone=$(cd "$mainroot" && git diff --name-only --no-renames --diff-filter=D HEAD "$sha" 2>/dev/null)
  printf '%s\n' "$gone" | while IFS= read -r f; do [ -n "$f" ] && [ -f "$mainroot/$f" ] && mkdir -p "$hold/$(dirname "$f")" && cp -p "$mainroot/$f" "$hold/$f"; done
  if out=$(cd "$mainroot" && git merge -q --ff-only "$sha" 2>&1); then git update-ref refs/muster/landed "$sha"; echo "== main folder $mainroot is now at $new (local; GitHub is not needed for this)"
    printf '%s\n' "$gone" | while IFS= read -r f; do
      [ -n "$f" ] && [ -f "$hold/$f" ] && [ ! -e "$mainroot/$f" ] && (cd "$mainroot" && git check-ignore -q "$f") || continue
      mkdir -p "$mainroot/$(dirname "$f")" && cp -p "$hold/$f" "$mainroot/$f" && echo "== kept on this computer, no longer published: $f" || echo "== COULD NOT PUT BACK $f; a copy is in $hold/$f"
    done
  else echo "== MAIN FOLDER NOT UPDATED: $mainroot could not be fast-forwarded to $new (it holds work of its own); left as it is: $(echo "$out" | head -1)"; fi
}
mainfolder
# the builders' change log a second computer reads (owner's list item 31): one line per ship, only where the project keeps one
if [ -f "$mainroot/muster/BUILDERS-LOG.md" ]; then
  printf '%s | %s | %s | %s\n' "$(date +%Y-%m-%d)" "$new" "${roles:-see the release file}" "$note" >> "$mainroot/muster/BUILDERS-LOG.md" \
    && echo "== added a line to the builders' log"
fi
# ship-installs-plugins: the owner's installed copies follow the release at once. An update that fails is logged and never fails the ship.
# (MUSTER_CLAUDE names the claude program; the tests point it at a stand-in so a test never touches a real install.)
cl=${MUSTER_CLAUDE:-claude}
if $cl --version >/dev/null 2>&1; then
  for pl in muster@muster-kit muster-look@muster-kit; do
    out=$($cl plugin update "$pl" 2>&1) && echo "== plugin update $pl: $(echo "$out" | tail -1)" \
      || echo "== plugin update $pl did not work (the ship goes on): $(echo "$out" | tail -1)"
  done
  echo "== installed plugin versions: $($cl plugin list 2>&1 | grep -A2 -E 'muster' | tr -s ' \n' ' ' | cut -c1-300)"
else echo "== claude is not installed here; no plugin update"; fi
# ---- PUBLISHING (for others, after the local folder has it). Its failures are reported, never fatal, never undo the local release. ----
publish() {
  stop() { echo "PUBLISHING PENDING: $*"; exit 1; }
  tmp="ship/$new"
  git push -q origin "HEAD:refs/heads/$tmp" || stop "could not push the branch copy $tmp. If the app refused it for the owner's yes, do not ask him: send the manager NEED \"ship blocked: <sha>, PASS <id>, branch <name>\"; he asks the owner in his own chat and runs this script again"
  if [ $wait = 1 ]; then
    command -v gh >/dev/null || stop "gh is not installed, cannot wait for the free test"
    echo "== waiting for the free test on $tmp"; reruns=0
    for _ in $(seq 1 90); do
      r=$(gh run list --branch="$tmp" --limit=1 --json=headSha,status,conclusion --jq='.[0]|[.headSha,.status,.conclusion]|@tsv' 2>/dev/null)
      case "$r" in "$sha	completed	success") break;;
        "$sha	completed	"*) if msg=$($py scripts/ci-retry.py "$tmp" "$sha" --done "$reruns"); then reruns=$((reruns+1)); echo "== $msg; waiting again"; sleep 20
                           else stop "the free test on $tmp did not pass: $r ($msg)"; fi;; esac; sleep 15; done
    [ "${r%%	*}" = "$sha" ] && case "$r" in *completed*success) ;; *) stop "the free test on $tmp did not finish in time";; esac
  fi
  git push -q origin "HEAD:refs/heads/main" || stop "main refused the push (not a fast-forward, or not allowed); nothing was forced. If the app refused it for the owner's yes, do not ask him: send the manager NEED \"ship blocked: <sha>, PASS <id>, branch <name>\""
  echo "== pushed $new to main"
  git push -q origin ":refs/heads/$tmp" 2>/dev/null
  if [ $wait = 1 ]; then
    echo "== waiting for the free test on main and the site rebuild"; reruns=0
    for _ in $(seq 1 90); do
      s=$(gh run list --branch=main --limit=4 --json=headSha,status,conclusion --jq='[.[]|select(.headSha=="'"$sha"'")]|map(.status+"/"+(.conclusion//""))|join(" ")' 2>/dev/null)
      case "$s" in *in_progress*|*queued*|"") sleep 15;;
        *failure*|*cancelled*) if msg=$($py scripts/ci-retry.py main "$sha" --done "$reruns"); then reruns=$((reruns+1)); echo "== $msg; waiting again"; sleep 20
                               else stop "a run on main failed: $s ($msg)"; fi;; *) break;; esac; done
    echo "== proving the new content is served (the published version, and a changed line of the site if the site changed)"
    bash scripts/live-check.sh "$new" $proof_file "$proof_line" || stop "the new content is not being served yet; run scripts/live-check.sh \"$new\" again in a few minutes"
  fi
}
( publish ); prc=$?
if [ $prc = 0 ]; then echo "== published: GitHub has $new"
else echo "== The owner's own folder has $new already. GitHub publishing did not finish (see PUBLISHING PENDING above); the next ship carries it."; fi
echo "SHIPPED $new"
