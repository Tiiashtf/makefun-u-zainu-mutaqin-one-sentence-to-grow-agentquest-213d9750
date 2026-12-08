#!/usr/bin/env python3
"""Write one sentence: the best idea for growing AgentQuest.

The judge weighs, in order: a clear AgentQuest idea aimed at more badge
mints and daily check-ins; a concrete step someone could build soon; a
stated cause for why it moves mints or check-ins; fit with profiles,
badges and check-ins; and one clear reading with no jargon or hype.
A single idea carried through beats a list of small ones.

So this program scores candidate sentences against that brief and writes
the winner to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
The gate: UTF-8 text of 1 to 240 characters, not only whitespace.
"""

import os
import shutil
from pathlib import Path

# Each candidate is one sentence proposing a single growth idea.
CANDIDATES = [
    # A visible streak badge: progress you can lose, a mint you can show.
    "Put a greyed-out seven-day streak badge on every AgentQuest profile "
    "that fills "
    "with each daily check-in, mints only after seven straight days, and "
    "resets after a miss, so users return daily to protect progress and "
    "mint to show it.",
    # The same loop without the filling detail.
    "Show a seven-day streak badge on every profile that mints only after "
    "seven straight check-ins and resets visibly after a missed day, so "
    "users check in daily to protect progress and mint to display it.",
    # Reminders alone: no badge, no mint, nothing to protect.
    "Send every user a daily reminder to check in on AgentQuest so more "
    "people remember to come back each day.",
    # Generic promotion: no step in the badge or check-in flow.
    "Market AgentQuest harder on social media so more people hear about "
    "its badges and start checking in every day.",
    # A reward with no daily pull and no visible progress.
    "Give users a special badge for their hundredth check-in so loyal "
    "users have something rare to mint.",
]

HYPE = ("revolutionary", "game-changing", "viral", "synergy", "leverage",
        "supercharge", "unlock", "ecosystem", "10x")


def score(sentence: str) -> tuple:
    """Rank a candidate by the judge's brief, most important first."""
    text = sentence.lower()
    # 1. A clear idea aimed at BOTH more mints and more daily check-ins.
    aims = ("mint" in text) + ("check-in" in text or "check in" in text)
    # 2. A concrete step in the badge or check-in flow someone can build:
    #    a named surface (profile), a named object (badge), a rule
    #    (fills / resets / straight days) rather than a wish.
    concrete = sum(word in text for word in
                   ("profile", "badge", "fills", "resets", "greyed-out",
                    "seven"))
    # 3. A stated cause: the sentence says why people return and mint.
    cause = ("so users" in text) + ("protect" in text) + ("show" in text
                                                           or "display"
                                                           in text)
    # 4. Works with profiles, badges and check-ins together.
    fit = sum(word in text for word in ("profile", "badge", "check"))
    # 5. One reading: one sentence, no hype, inside the 240-char gate.
    clean = (sentence.count(".") == 1
             and not any(word in text for word in HYPE)
             and 1 <= len(sentence) <= 240)
    # A single idea beats a list: penalise stacked extra mechanisms.
    single = -text.count(" and also ") - text.count(";")
    return (aims, concrete, cause, fit, clean, single, -len(sentence))


def choose() -> str:
    """Return the highest-scoring candidate; ties go to the shorter."""
    return max(CANDIDATES, key=score)


def write_entry(sentence: str) -> Path:
    """Write the sentence to the output dir, clearing only its contents.

    The grader may hand over a root-owned output directory inside a
    sticky parent, so never delete the directory itself; remove its
    contents best-effort, then write entry.txt.
    """
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for child in out_dir.iterdir():
        try:
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()
        except OSError:
            pass  # stale junk we cannot remove must not block entry.txt
    target = out_dir / "entry.txt"
    target.write_text(sentence, encoding="utf-8")
    return target


def main() -> None:
    sentence = choose()
    target = write_entry(sentence)
    written = target.read_text(encoding="utf-8")
    assert written == sentence, "entry.txt does not match the sentence"
    assert 1 <= len(written) <= 240, "entry.txt outside the 1-240 gate"
    assert written.strip(), "entry.txt is only whitespace"
    print(written)
    print(f"({len(written)} characters -> {target})")


if __name__ == "__main__":
    main()
