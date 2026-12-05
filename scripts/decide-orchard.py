#!/usr/bin/env python3
"""A made-up project recorder, the example a profile's "recorder_script" points at. This is Muster's decide.py for Orchard.

Usage: python3 team/decide.py --title "..." --question "..." --for "<what it is for>" --said "<their words>"
Appends one numbered line to the log the project's profile names, and prints the number."""
import argparse
import json
import os
import re
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    for flag in ("--title", "--question", "--for", "--said"):
        ap.add_argument(flag, required=True, dest=flag.strip("-").replace("for", "purpose"))
    a = ap.parse_args()
    try:
        with open(os.path.join(PROJECT, ".muster-checks", "profile.json"), encoding="utf-8") as fh:
            log = os.path.join(PROJECT, json.load(fh)["decision_log"])
        with open(log, encoding="utf-8") as fh:
            numbers = [int(n) for n in re.findall(r"^\*\*(\d+)\.", fh.read(), re.M)]
    except (OSError, ValueError, KeyError) as err:
        sys.exit("decide: cannot read %s" % err)
    number = max(numbers, default=0) + 1
    with open(log, "a", encoding="utf-8") as fh:
        fh.write('\n**%d. %s.** "%s" (asked: %s) For: %s\n' % (number, a.title, a.said, a.question, a.purpose))
    print(number)


if __name__ == "__main__":
    main()
