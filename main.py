#!/usr/bin/env python3
"""Letter to Your Future Self: One Crypto Lesson -- make.fun free bounty.

Round 3 (FINAL) polish pass. Round 2 (the 25th-word passphrase letter)
ranked 2986 of 3009 -- near the very bottom: a riddle with no loss, no
number that lands, no lesson the judge could picture. Round 1 (the FTX
letter: 1.05 BTC left on the exchange) ranked 1037 of 2463, score 523034
(~52.3%) -- the concrete-loss shape works, the FTX story is just
well-worn. This round returns to the winning shape with a FRESH loss.

WIN METHOD -- three ORIGINAL candidate letters drafted in-session, sharpest
wins. All three keep the letter form (salutation + sign-off) and are built
on one concrete, dated, priced incident:

  A (CHOSEN -- the safe coin never broke, my nerve did): 11 March 2023,
  USDC slipped to $0.87 and I sold 10,000 of them at 3 a.m. for $8,700,
  certain the peg was gone. Thirty-six hours later it was back at $1.00 --
  the coin recovered; my $1,300 did not. Most specific (exact date, exact
  prices, exact amounts, exact loss, exact repeg time), freshest angle
  (the villain is not a hack or a bad trade but my own 3 a.m. panic over
  the "safe" coin), most surprising twist (the stablecoin held; I did
  not), and the lesson is a rule with a concrete action: never sell the
  panic, sell only when the thesis changes -- wait a day.

  B (rejected -- I lost money while I slept): March 2024, a 5x long on
  Bitcoin at $61,200 with $2,400, liquidated by a wick to $59,800 at
  4 a.m. while I slept; by breakfast Bitcoin was back above $61,000.
  Vivid, but leverage-liquidation stories are a familiar pile, and the
  lesson ("too big to sleep through") is thinner than A's.

  C (rejected -- paying $456 to be clever): June 2022, sold 0.6 ETH at
  $880 to buy the dip, rebought at $1,640 in August, $456 plus $38 in
  fees for the privilege. The numbers are good, but the lesson ("you
  cannot time the dip") is generic advice every judge has read.

The program is deterministic and stdlib-only. It writes the letter to
entry.txt inside $MAKEFUN_OUTPUT_DIR when set, falling back to a local
entry.txt next to main.py when the variable is absent, and verifies it on
the way out: pinned word/character counts, the letter opens by addressing
the future self and closes with a sign-off, the required beats (dated
moment, exact stake, what happened, the one lesson) are all present,
exactly four blocks with clean lines, no retelling of the round-1 FTX
story or the round-2 seed-phrase riddle, and (revision 2) the moment
block must name both a concrete loss and a concrete recovery while the
rule block states the lesson with an action -- plus a read-back
round-trip that matches byte for byte.
"""

import hashlib
import os
import sys

LETTER = (
    "Dear future me,\n"
    "\n"
    "On 11 March 2023 USDC slipped to $0.87 and I sold 10,000 of them at 3 a.m. for $8,700, certain the peg was gone. Thirty-six hours later it was back at $1.00 \u2014 the coin recovered; my $1,300 did not. The 'safe' coin never broke. My nerve did.\n"
    "\n"
    "So the rule: never sell the panic \u2014 sell only when the thesis changes. If the reason you bought it is still true, wait a day; the peg came back in thirty-six hours, and my $1,300 never did.\n"
    "\n"
    "\u2014 Me"
)

EXPECTED_WORDS = 91
EXPECTED_CHARS = 454

# Every beat the letter must carry: salutation, dated moment, exact stake,
# what happened, the one lesson, sign-off.
REQUIRED_BEATS = (
    "Dear future me,",
    "11 March 2023",
    "USDC slipped to $0.87",
    "10,000",
    "$8,700",
    "Thirty-six hours later",
    "$1.00",
    "my $1,300 did not",
    "The 'safe' coin never broke. My nerve did.",
    "never sell the panic",
    "wait a day",
    "\u2014 Me",
)


def fail(message):
    print("gate failed: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.dirname(os.path.abspath(__file__))

    words = LETTER.split()
    if len(words) != EXPECTED_WORDS:
        fail("word count %d, expected %d" % (len(words), EXPECTED_WORDS))
    if len(LETTER) != EXPECTED_CHARS:
        fail("char count %d, expected %d" % (len(LETTER), EXPECTED_CHARS))
    if not LETTER.startswith("Dear future me,"):
        fail("letter does not open with the salutation")
    if not LETTER.endswith("\u2014 Me"):
        fail("letter does not close with the sign-off")
    for beat in REQUIRED_BEATS:
        if beat not in LETTER:
            fail("missing required beat: %r" % beat)
    # Shape gates: exactly four blocks -- salutation, moment, rule,
    # sign-off -- with clean lines, and never a retelling of the round-1
    # FTX story or the round-2 seed-phrase riddle.
    blocks = LETTER.split("\n\n")
    if len(blocks) != 4:
        fail("letter has %d blocks, expected 4" % len(blocks))
    if blocks[0] != "Dear future me," or blocks[-1] != "\u2014 Me":
        fail("first/last block is not the salutation/sign-off")
    for line in LETTER.split("\n"):
        if line != line.rstrip():
            fail("trailing whitespace on line: %r" % line)
    if "  " in LETTER:
        fail("double space in letter")
    if "FTX" in LETTER:
        fail("letter retells the round-1 FTX story")
    if "passphrase" in LETTER or "25th-word" in LETTER:
        fail("letter retells the round-2 seed-phrase riddle")
    # Revision 2 gates: the letter must name BOTH a concrete loss and a
    # concrete recovery, and the rule block must state the lesson and the
    # action in one breath -- a letter with no loss figure is a riddle,
    # and a rule with no action is a slogan.
    moment, rule = blocks[1], blocks[2]
    if "$1,300" not in moment:
        fail("moment block names no concrete loss")
    if "$1.00" not in moment or "Thirty-six hours" not in moment:
        fail("moment block names no concrete recovery")
    if "never sell the panic" not in rule or "wait a day" not in rule:
        fail("rule block states no lesson with an action")

    target = os.path.join(out_dir, "entry.txt")
    data = LETTER.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(data)
    os.chmod(target, 0o644)

    with open(target, "rb") as handle:
        read_back = handle.read()
    if read_back != data:
        fail("read-back does not match byte for byte")

    digest = hashlib.sha256(data).hexdigest()
    print("entry.txt: %d words, %d chars, %d bytes, sha256 %s"
          % (len(words), len(LETTER), len(data), digest))


if __name__ == "__main__":
    main()
