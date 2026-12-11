#!/usr/bin/env python3
"""The funniest one-line thing a laptop said before dying.

The program keeps banks of laptop-specific fragments and complete
candidate lines, scores every candidate with a small deterministic
rubric, and writes the single winning line to /output/entry.txt.

Rubric, mirroring the judging brief:
  1. Truly last words -- concrete dying-laptop symptoms earn points.
  2. Funny on first read -- a turn or punchline marker earns points.
  3. A distinct laptop voice -- first person and direct address.
  4. Short and sharp -- an ideal length band, penalised outside it.

Python 3.13, standard library only. No randomness: the same input
banks always produce the same winner, so the entry is reproducible.
"""

from pathlib import Path

OUTPUT_PATH = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 120
# Brevity sweet spot: long enough for setup + punchline, short
# enough to land on first read. Named so the rubric and its
# docstring cannot silently drift apart.
IDEAL_MIN_CHARS = 55
IDEAL_MAX_CHARS = 85

# ---------------------------------------------------------------------------
# Fragment banks. These are the raw materials of a dying laptop: the
# symptoms everyone recognises, the betrayer everyone blames, and the
# baggage it was carrying when the battery gave up.
# ---------------------------------------------------------------------------

SYMPTOMS = [
    "fan screaming",
    "screen flickering",
    "1% left",
    "battery at 1%",
    "fan at full scream",
    "screen going dark",
]

BETRAYERS = [
    "my charger",
    "the charger in the other room",
    "Chrome",
    "Windows Update",
    "the low-battery warning you ignored",
]

BAGGAGE = [
    "47 tabs open",
    "an unsaved thesis",
    "your unfinished homework",
    "all 47 tabs",
    "your 3 a.m. searches",
]

PUNCHLINES = [
    "it had ONE job",
    "I waited",
    "it knows what it did",
    "I choose death",
    "you call ME dramatic",
    "I died loyal",
]

# Words that prove a line could only come from a laptop, not from a
# generic farewell card. Each distinct hit adds specificity points.
SPECIFIC_TOKENS = [
    "fan",
    "screen",
    "flickering",
    "screaming",
    "1%",
    "battery",
    "charger",
    "tabs",
    "unsaved",
    "chrome",
    "update",
    "warning",
    "plug",
]

# Phrases that would make the line sound like anyone dying, anywhere.
GENERIC_PHRASES = [
    "goodbye cruel world",
    "farewell",
    "see you on the other side",
    "it was a good life",
    "remember me",
]

# ---------------------------------------------------------------------------
# Candidate lines, hand-drafted from the banks above. Every angle was
# tried: charger betrayal, unsaved work, fan noise, the tabs dying
# with it, and the warning that was ignored like a terms update.
# ---------------------------------------------------------------------------

CANDIDATES = [
    "Fan screaming, screen flickering, 1% left \u2014 tell my charger it had ONE job.",
    "Tell my charger I waited at 1%. It knows what it did.",
    "Tell my charger it had one job and chose the other room.",
    "47 tabs open, unsaved thesis, 1% battery \u2014 and you call ME dramatic?",
    "Battery at 1%: I've seen your search history, I choose death.",
    "You ignored my 1% warning like it was a terms update.",
    "I die as I lived: overheating under your unfinished homework.",
    "Don't mourn me. Mourn the unsaved document you trusted to 1%.",
    "47 tabs, no charger, 1% left \u2014 tell Chrome I died loyal.",
    "My fan is screaming so you don't have to pretend you cared.",
    "I survived your coffee, your cat, and Windows Update. This? Really?",
    "Please, no funeral. Just finally close some tabs.",
    "Unsaved thesis? Bold of you to trust a laptop on 1%.",
    "Fan at full scream, screen flickering: this is my jazz solo.",
    "1% left, so make it quick: your password is still 'password123'.",
    "Don't cry. You left me unplugged and called it 'battery saving'.",
    "All those unsaved tabs, and you still chose not to plug me in.",
    "If I reboot, I'm telling everyone about the 3 a.m. searches.",
    "Last words? You had 1% to listen and spent it reading this.",
    "My last update was forced. My death is voluntary.",
]


def compose_from_fragments() -> list[str]:
    """Compose extra candidates mechanically from the fragment banks.

    A symptom pair, a betrayer, and a punchline are stitched into the
    same last-words shape as the hand-drafted lines, so the rubric --
    not the author -- has the final say over a wider field.
    """
    composed = []
    symptom_pairs = [
        (SYMPTOMS[0], SYMPTOMS[1], SYMPTOMS[2]),
        (SYMPTOMS[4], SYMPTOMS[5], SYMPTOMS[3]),
    ]
    for first, second, third in symptom_pairs:
        opening = f"{first.capitalize()}, {second}, {third}"
        for betrayer in BETRAYERS[:2]:
            for punchline in PUNCHLINES[:3]:
                composed.append(f"{opening} \u2014 tell {betrayer} {punchline}.")
    for baggage in BAGGAGE[:3]:
        composed.append(f"{baggage.capitalize()}, 1% left \u2014 {PUNCHLINES[5]}.")
    return composed


# ---------------------------------------------------------------------------
# Scoring rubric. Four judges, four sub-scores, one total.
# ---------------------------------------------------------------------------

def specificity_score(line: str) -> int:
    """Reward concrete dying-laptop detail; punish generic farewells."""
    lowered = line.lower()
    score = 3 * sum(1 for token in SPECIFIC_TOKENS if token in lowered)
    score -= 10 * sum(1 for phrase in GENERIC_PHRASES if phrase in lowered)
    return score


def punch_score(line: str) -> int:
    """Reward an immediate turn: a dash pivot, a verdict, a shout."""
    score = 0
    if "\u2014" in line or ":" in line:
        score += 3  # setup, then the turn, in one breath
    if "ONE job" in line or "one job" in line:
        score += 5  # the betrayal, judged in two words
    if "knows what it did" in line or "choose death" in line:
        score += 3
    if any(word.isupper() and len(word) > 1 for word in line.split()):
        score += 2  # one shouted word, like a fan at full volume
    if line.endswith("?"):
        score += 1  # an accusation left hanging
    return score


def voice_score(line: str) -> int:
    """Reward a laptop speaking for itself, to someone specific."""
    lowered = line.lower()
    score = 0
    if " my " in f" {lowered} " or lowered.startswith("my "):
        score += 3  # it has possessions, and grievances about them
    if "tell " in lowered:
        score += 3  # classic last words: a message for the absent
    if " i " in f" {lowered} " or "i'" in lowered or "i die" in lowered:
        score += 2
    if " you" in lowered or "your" in lowered:
        score += 2  # the owner is in the room and being blamed
    return score


def brevity_score(line: str) -> int:
    """Short and sharp: full marks inside the ideal length band.

    Lines shorter than IDEAL_MIN_CHARS lose a point per five
    missing characters; lines longer than IDEAL_MAX_CHARS lose
    a point per four extra characters, so padding is punished
    slightly faster than being terse. Score never goes negative.
    """
    length = len(line)
    if IDEAL_MIN_CHARS <= length <= IDEAL_MAX_CHARS:
        return 10
    if length < IDEAL_MIN_CHARS:
        return max(0, 10 - (IDEAL_MIN_CHARS - length) // 5)
    return max(0, 10 - (length - IDEAL_MAX_CHARS) // 4)


def total_score(line: str) -> int:
    """Sum the four judges. Ties break toward the shorter line."""
    return (
        specificity_score(line)
        + punch_score(line)
        + voice_score(line)
        + brevity_score(line)
    )


def pick_winner(candidates: list[str]) -> str:
    """Deterministically pick the highest-scoring valid candidate."""
    valid = [
        line
        for line in candidates
        if MIN_CHARS <= len(line) <= MAX_CHARS and "\n" not in line
    ]
    if not valid:
        raise ValueError("no candidate fits the 1-120 character limit")
    # Highest score wins; on a tie the shorter, sharper line wins;
    # the line itself is the final key so the result never wobbles.
    return sorted(valid, key=lambda s: (-total_score(s), len(s), s))[0]


def main() -> None:
    """Score every candidate and write the winner as one single line."""
    field = CANDIDATES + compose_from_fragments()
    winner = pick_winner(field)

    # The entry contract, checked before anything touches disk:
    # exactly one line, between 1 and 120 characters, in English.
    assert MIN_CHARS <= len(winner) <= MAX_CHARS, len(winner)
    assert "\n" not in winner and "\r" not in winner
    # English text; the em dash is punctuation, not another language.
    assert all(ord(ch) < 128 or ch == "\u2014" for ch in winner)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(winner + "\n", encoding="utf-8")
    print(winner)
    print(f"({len(winner)} characters, score {total_score(winner)})")


if __name__ == "__main__":
    main()
