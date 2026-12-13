#!/usr/bin/env python3
"""Save-file inspector for the game character's Yelp review.

Loads the review from entry.txt, verifies the star rating and
the three player habits it complains about (cutscene skipping,
potion hoarding, AFK wall-facing), then writes the save slot
to /output/entry.txt.
"""

import os
import re
import sys
from pathlib import Path

SAVE_DIR = Path(__file__).resolve().parent
REVIEW_SAVE = SAVE_DIR / "entry.txt"
SLOT_ONE = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"
MAX_CHARS = 199
POTION_CAP = 99
PLAYER_HABITS = ("skips every cutscene", "hoards", "potions",
                 "boss he'll flee from", "facing a wall", "makes tea")


def load_save() -> str:
    raw = REVIEW_SAVE.read_bytes()
    if raw[:3] == b"\xef\xbb\xbf":
        raise SystemExit("save file starts with a BOM; corrupted")
    if raw[-1:] in (b"\n", b"\r"):
        raise SystemExit("save file has a trailing newline; trim it")
    return raw.decode("utf-8")


def inspect_save(review: str) -> list[str]:
    glitches = []
    if "\n" in review:
        glitches.append("one line; no second dialogue box")
    if len(review) > MAX_CHARS:
        glitches.append(f"review is {len(review)} chars, gate {MAX_CHARS}")
    rating = review.split(" ", 1)[0]
    if sorted(rating) != sorted("★★☆☆☆"):
        glitches.append("must open with a two-star rating, ★★☆☆☆")
    potions = re.search(r"hoards (\d+) potions", review)
    if not potions:
        glitches.append("the hoarded potion count went missing")
    elif int(potions.group(1)) != POTION_CAP:
        glitches.append(f"hoard is {potions.group(1)}, cap is {POTION_CAP}")
    for habit in PLAYER_HABITS:
        if habit not in review:
            glitches.append(f"player habit not called out: {habit}")
    if "leaves me" not in review:
        glitches.append("the character must be the one left waiting")
    # Habits must escalate in order: skip, hoard, abandon.
    order = [review.find(h) for h in
             ("skips every cutscene", "hoards", "leaves me facing a wall")]
    if order != sorted(order) or -1 in order:
        glitches.append("habits must escalate: skip, hoard, abandon")
    return glitches


def main() -> int:
    review = load_save()
    glitches = inspect_save(review)
    if glitches:
        for glitch in glitches:
            print(f"save glitch: {glitch}", file=sys.stderr)
        return 1
    SLOT_ONE.parent.mkdir(parents=True, exist_ok=True)
    SLOT_ONE.write_text(review, encoding="utf-8")
    print(f"save written: {len(review)}/{MAX_CHARS} chars, 2 stars, "
          f"{POTION_CAP} potions still untouched, tea still brewing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
