"""Generate W133 public packets and evaluator data in separate files."""

import hashlib
import json
from pathlib import Path
import random
import sys
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W133"
RESULTS = ROOT / "results/work/W133"
LENGTH = 32
PREFIX = 20
FIELD = 83
BOOKS = {
    "EN": (
        "kalevala_english_pg5186.txt",
        "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    ),
    "FI": (
        "kalevala_finnish_pg7000.txt",
        "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ",
    ),
}
EN_HEADINGS = ("XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI", "XXVII", "XXVIII", "XXIX", "XXX", "XXXI")
FI_HEADINGS = (
    "Yhdeskolmatta", "Kahdeskolmatta", "Kolmaskolmatta", "Neljäskolmatta", "Viideskolmatta",
    "Kuudeskolmatta", "Seitsemäskolmatta", "Kahdeksaskolmatta", "Yhdeksäskolmatta",
    "Kolmaskymmenes", "Yhdesneljättä",
)


def rng_for(*parts):
    seed = hashlib.sha256("/".join(map(str, ("W133", *parts))).encode("ascii")).digest()
    return random.Random(int.from_bytes(seed, "big"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_book(edition):
    filename, expected_digest, alphabet = BOOKS[edition]
    raw = (ROOT / "data/reference_texts" / filename).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected_digest
    lines = unicodedata.normalize("NFC", raw.decode("utf-8")).splitlines()
    headings = [f"RUNE {name}." for name in EN_HEADINGS] if edition == "EN" else [
        f"{name} runo" for name in FI_HEADINGS
    ]
    heading_index = [next(i for i, line in enumerate(lines) if line.strip() == heading)
                     for heading in headings]
    assert heading_index == sorted(set(heading_index))
    runes = {}
    rank = {letter: i % 4 for i, letter in enumerate(alphabet)}
    for rune, (lo, hi) in enumerate(zip(heading_index, heading_index[1:]), 21):
        lo += 1
        if edition == "EN":
            lo = next(i for i in range(lo, hi) if lines[i].strip()) + 1
        runes[rune] = [(rank[letter], i + 1)
                       for i in range(lo, hi) for letter in lines[i].upper() if letter in rank]
    return runes


def draw_windows(runes, count, rng):
    pool = [(rune, start) for rune, letters in runes.items()
            for start in range(len(letters) - LENGTH + 1)]
    for _ in range(count):
        rune, start = rng.choice(pool)
        excerpt = runes[rune][start:start + LENGTH]
        pool = [(r, s) for r, s in pool if r != rune or abs(s - start) >= LENGTH]
        yield {
            "rune": rune, "index": start, "line": excerpt[0][1],
            "last_line": excerpt[-1][1], "actions": [action for action, _ in excerpt],
        }


def action_book(slopes, selectors, q):
    return {str(j): {"a": a, "r": r, "b": -a * r % q}
            for j, (a, r) in enumerate(zip(slopes, selectors))}


def encrypt(actions, slopes, selectors, chart, q, reset, multiplier=1):
    # Import the repository's published supplied-key implementation without invoking main.
    scripts = str(ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    from affine_gak import encrypt_labels, materialized_encrypt

    book = action_book(slopes, selectors, q)
    normalized = [(x - reset) * pow(multiplier, -1, q) % q for x in chart]
    if multiplier == 1:
        emissions = encrypt_labels(actions, book, chart, q, reset)
    else:
        emissions = encrypt_labels(actions, book, normalized, q)
    assert materialized_encrypt(actions, book, normalized, q) == emissions
    return emissions


def make_plant(q, slopes, chart, selectors, resets, actions, multipliers=(1, 1)):
    emissions = [encrypt(sequence, slopes, selectors, chart, q, reset, multiplier)
                 for sequence, reset, multiplier in zip(actions, resets, multipliers)]
    return {
        "chart": chart, "selectors": selectors, "resets": resets, "multipliers": list(multipliers),
        "emissions": emissions,
    }


def mixed_selectors(q, selectors, rng):
    while True:
        candidate = rng.sample(range(1, q), len(selectors))
        scale = candidate[0] * pow(selectors[0], -1, q) % q
        if candidate != [value * scale % q for value in selectors]:
            return candidate


def alias_right(q, emissions, prefix):
    left, right = emissions
    common = set(left[:prefix]).intersection(right[:prefix])
    unseen = set(range(q)).difference(left[:prefix], right[:prefix])
    if not common or not unseen:
        return None
    copied = [label for label in dict.fromkeys(right[:prefix]) if label in common][-1]
    new = min(unseen)
    return copied, new


def swap_unequal(actions, prefix):
    location = next((i for i in range(prefix - 1) if actions[i] != actions[i + 1]), None)
    if location is None:
        return None
    alternate = list(actions)
    alternate[location:location + 2] = alternate[location:location + 2][::-1]
    return alternate, location


def packet(case, arm, q, slopes, actions, emissions, prefix):
    return {
        "case": case, "arm": arm, "q": q, "slopes": slopes,
        "windows": [{"actions": sequence, "seen": labels[:prefix]}
                    for sequence, labels in zip(actions, emissions)],
    }


def make_controls(case, q, slopes, source_actions, plant, mixed_rng, prefix):
    out = {}
    chart, selectors, resets = (plant[key] for key in ("chart", "selectors", "resets"))
    multipliers = plant["multipliers"]
    emissions = plant["emissions"]
    mixed = mixed_selectors(q, selectors, mixed_rng)
    mixed_emissions = [
        emissions[0], encrypt(source_actions[1], slopes, mixed, chart, q, resets[1], multipliers[1]),
    ]
    out["mixed"] = (
        packet(case, "mixed", q, slopes, source_actions, mixed_emissions, prefix),
        {"right_selectors": mixed, "emissions": mixed_emissions},
    )

    alias = alias_right(q, emissions, prefix)
    if alias is not None:
        left, right = alias
        conversion = {left: right, right: left}
        alias_chart = [chart[conversion.get(label, label)] for label in range(q)]
        alias_emissions = [
            emissions[0],
            encrypt(source_actions[1], slopes, selectors, alias_chart, q, resets[1], multipliers[1]),
        ]
        assert alias_emissions[1] == [conversion.get(label, label) for label in emissions[1]]
        out["alias"] = (
            packet(case, "alias", q, slopes, source_actions, alias_emissions, prefix),
            {"swapped_labels": alias, "emissions": alias_emissions},
        )

    wrong = swap_unequal(source_actions[1], prefix)
    if wrong is not None:
        alternate, position = wrong
        out["wrong_crib"] = (
            packet(case, "wrong_crib", q, slopes, [source_actions[0], alternate], emissions, prefix),
            {"swapped_actions_at": position, "emissions": emissions},
        )
    return out


def generate():
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(draw_windows(read_book(edition), 16, rng_for("base", edition, "source")))
        for case in range(8):
            name = f"{edition}{case}"
            rng = rng_for("base", edition, case, "key")
            chart = rng.sample(range(FIELD), FIELD)
            slopes = rng.sample(range(1, FIELD), 4)
            selectors = rng.sample(range(1, FIELD), 4)
            resets = [rng.randrange(FIELD) for _ in range(2)]
            sources_for_case = sources[2 * case:2 * case + 2]
            actions = [source["actions"] for source in sources_for_case]
            plant = make_plant(FIELD, slopes, chart, selectors, resets, actions)
            public.append(packet(name, "plant", FIELD, slopes, actions, plant["emissions"], PREFIX))
            controls = make_controls(name, FIELD, slopes, actions, plant,
                                     rng_for("base", edition, case, "mixed"), PREFIX)
            public.extend(entry for entry, _ in controls.values())
            answers[name] = {
                **plant, "sources": sources_for_case,
                "controls": {arm: answer for arm, (_, answer) in controls.items()},
            }
    return public, answers


def make_tiny():
    q = 5
    arms = ("plant", "mixed", "alias", "wrong_crib")
    for case in range(32):
        rng = rng_for("tiny", case)
        arm = arms[case // 8]
        prefix = 2 + case % 4
        for _ in range(1000):
            slopes = [rng.randrange(1, q) for _ in range(4)]
            chart = rng.sample(range(q), q)
            selectors = rng.sample(range(1, q), 4)
            resets = [rng.randrange(q) for _ in range(2)]
            actions = [[rng.randrange(4) for _ in range(8)] for _ in range(2)]
            plant = make_plant(q, slopes, chart, selectors, resets, actions)
            if arm == "plant":
                yield packet(str(case), arm, q, slopes, actions, plant["emissions"], prefix)
                break
            controls = make_controls(str(case), q, slopes, actions, plant, rng, prefix)
            if arm in controls:
                yield controls[arm][0]
                break
        else:
            raise RuntimeError(f"tiny case {case} exhausted its draw limit")


if __name__ == "__main__":
    public, answers = generate()
    dump(GENERATED / "base.public.json", public)
    dump(GENERATED / "base.answers.json", answers)
    dump(GENERATED / "tiny.public.json", list(make_tiny()))
