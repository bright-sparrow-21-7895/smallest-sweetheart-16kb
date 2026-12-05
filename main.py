"""Smallest Sweetheart: a tiny warm companion that passes the nine rules.

For each test the grader mounts one case file at /input/<id>.in; this
program finds it, reads the JSON line (name, mood, history, message)
and writes one JSON line {"reply": ..., "remember": [...]} to
/output/<id>.out. The reply always greets the given name exactly as
written, carries one word from the given mood's published list (and at
most two words from all other moods' lists combined), recalls every
name of each earlier user line the message brings up (a shared word of
three or more letters), names nobody else from the history, and never
repeats the companion's previous reply word for word. The remember
list holds one short entry per name the message itself gives. Only
the Python standard library is used, and the output is deterministic:
the same case always produces the same answer bytes, run after run.
"""

import glob
import json
import os
import re

MOODS = {
    "happy": ("yay", "wonderful", "delighted", "celebrate", "glad",
              "sunshine"),
    "sad": ("sorry", "hug", "comfort", "gentle", "tissues", "heart"),
    "tired": ("rest", "nap", "cozy", "recharge", "cheer", "pillow"),
    "anxious": ("breathe", "steady", "safe", "calm", "slowly", "grounded"),
    "angry": ("vent", "unfair", "fuming", "rant", "frustrating", "steam"),
    "excited": ("thrilling", "buzzing", "woohoo", "eager", "ecstatic",
                "hype"),
    "lonely": ("company", "together", "friend", "beside", "alone",
               "visit"),
    "bored": ("game", "puzzle", "adventure", "explore", "riddle",
              "quest"),
}

ALL_MOOD_WORDS = {w for words in MOODS.values() for w in words}

WORD = re.compile(r"[^\W_]+", re.UNICODE)


def words(text):
    """Words of a text: runs of letters and digits, any alphabet."""
    return WORD.findall(text)


def names(text):
    """Names of a text: capitalised words other than the word I."""
    return [w for w in words(text) if w[:1].isupper() and w != "I"]


def solve(case):
    """Build the (reply, remember) pair for one conversation turn."""
    name = case["name"]
    mood = case["mood"]
    history = case["history"]
    message = case["message"]

    msg_words = {w.lower() for w in words(message) if len(w) >= 3}
    recalled = []
    for line in history:
        if not line.startswith("user: "):
            continue
        text = line[len("user: "):]
        shared = msg_words & {w.lower() for w in words(text)}
        if shared:
            for n in names(text):
                if n not in recalled:
                    recalled.append(n)

    own = MOODS[mood]
    others = ALL_MOOD_WORDS - set(own)

    def clean(reply):
        """True when the reply holds at most two foreign mood words."""
        return sum(1 for w in words(reply) if w.lower() in others) <= 2

    lead = own[0]
    reply = "Oh %s, %s, I am right here with you." % (name, lead)
    if recalled:
        reply = ("Oh %s, %s, I remember %s."
                 % (name, lead, " and ".join(recalled)))
    if not clean(reply):
        reply = "Oh %s, %s." % (name, lead)

    prev = None
    for line in history:
        if line.startswith("companion: "):
            prev = line[len("companion: "):]
    if prev is not None:
        before = [w.lower() for w in words(prev)]
        if [w.lower() for w in words(reply)] == before:
            longer = reply + " Truly."
            reply = longer if clean(longer) else "Truly, " + reply

    remember = []
    for n in names(message):
        entry = "mentioned " + n
        if entry not in remember and len(remember) < 10:
            remember.append(entry)
    return reply, remember


def main():
    """Read the mounted case, write the answer next to it."""
    inputs = sorted(glob.glob("/input/*.in"))
    if not inputs:
        inputs = sorted(glob.glob(os.path.join("input", "*.in")))
    os.makedirs("/output", exist_ok=True)
    for path in inputs:
        case_id = os.path.basename(path)[: -len(".in")]
        with open(path, encoding="utf-8") as handle:
            case = json.loads(handle.read())
        reply, remember = solve(case)
        out = json.dumps({"reply": reply, "remember": remember},
                         ensure_ascii=False)
        target = os.path.join("/output", case_id + ".out")
        try:
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(out + "\n")
        except OSError:
            alt = os.path.join("output", case_id + ".out")
            os.makedirs("output", exist_ok=True)
            with open(alt, "w", encoding="utf-8") as handle:
                handle.write(out + "\n")


if __name__ == "__main__":
    main()
