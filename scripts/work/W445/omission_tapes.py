"""Generate fresh W445 tapes and mask controlled role occurrences without moving cells."""

import hashlib
import time

from exposure_tapes import CAPS
from make_tapes import BULK, NOTE, OPENING, TAGS, build, load, rng_for, store


SEED = "20261209:W445:omission"
PROFILES = ("clean", "train_one", "train_two", "test_all", "both")


def prior_roots():
    primary = load(BULK / "main_truth.json")["editions"]
    wide = load(BULK / "exposure_truth.json")["wide"]["editions"]
    return {
        edition: [[rune, start, start + body["used_words"]]
                  for cohort in (primary, wide) for packet in cohort[edition]
                  for (rune, start, _), body in zip(packet["roots"], packet["bodies"])]
        for edition in primary
    }


def role_schedules(plan, slots, arm, role):
    destinations = None
    if arm == "phase" and role == 1:
        shift = plan["shift"]
        destinations = dict(zip(slots, slots[shift:] + slots[:shift]))
    schedules = []
    tag_column = 2 + role
    for index, mark in enumerate(plan["marks"]):
        word = mark[0]
        if destinations is not None:
            word = destinations[word]
        schedules.append((word, index, mark[tag_column]))
    return sorted(schedules)


def replace(tape, naming, plan, slots, arm, pair_index, role, replacement):
    tag_key = plan["marks"][pair_index][2 + role]
    roles = [index for _, index, tag in role_schedules(plan, slots, arm, role) if tag == tag_key]
    assert pair_index in roles
    locations = [i for i, label in enumerate(tape) if label == naming[tag_key]]
    assert len(locations) == len(roles)
    changed = locations[roles.index(pair_index)]
    assert changed >= OPENING
    result = tape[:]
    result[changed] = replacement
    return result, changed


def source_slots(plan, words):
    cursor = 0
    slots = []
    for index, word in enumerate(words[:plan["used_words"]]):
        if cursor >= OPENING:
            slots.append(index)
        cursor += len(word)
    return slots


def choose_profiles(books, clean, data, seed=SEED):
    cohort = {}
    audit = {}
    for ticket, (edition, packet, arm) in data["lookup"].items():
        bundle = data["editions"][edition][packet]
        naming = bundle["naming"]
        ordinary = [naming[letter] for letter in sorted(naming) if letter not in TAGS]
        changes = {}
        for body, (plan, (rune, lo, hi), tape) in enumerate(zip(bundle["bodies"], bundle["roots"], clean[ticket])):
            if not plan["marks"]:
                continue
            draw = rng_for(seed, "omission", edition, packet, body)
            pair_index = draw.randrange(len(plan["marks"]))
            role = draw.randrange(2)
            replacement = draw.choice(ordinary)
            slots = source_slots(plan, books[edition][rune][lo:hi])
            result, coordinate = replace(tape, naming, plan, slots, arm, pair_index, role, replacement)
            changes[body] = (result, coordinate, pair_index, role, replacement)
        eligible_train = sorted(body for body in changes if body < 6)
        rng_for(seed, "order_damage", edition, packet).shuffle(eligible_train)
        eligible_test = [body for body in changes if body >= 6]
        damage = (
            [], eligible_train[:1], eligible_train[:2], eligible_test, eligible_train[:2] + eligible_test,
        )
        for profile, damaged_bodies in zip(PROFILES, damage):
            key = ticket, profile
            cohort[key] = [changes[body][0] if body in damaged_bodies else tape
                           for body, tape in enumerate(clean[ticket])]
            audit[key] = [[body, *changes[body][1:]] for body in damaged_bodies]
    return cohort, audit


def main():
    from make_tapes import load_words

    start = time.monotonic()
    note = NOTE.read_text().split("## Follow-up 4 —", 1)[1].split("\n## ", 1)[0].strip()
    assert SEED in note and "before drawing" in note
    base, truth = build(SEED, caps=tuple(2 * width for width in CAPS), reserved_extra=prior_roots(),
                        letters=273)
    books = {edition: load_words(edition)[0] for edition in truth["editions"]}
    profiles, audit = choose_profiles(books, base, truth)
    ordered = list(profiles)
    rng_for(SEED, "profiles").shuffle(ordered)
    tapes = {}
    lookup = {}
    damages = {}
    for index, key in enumerate(ordered):
        ticket = f"o{index:03d}"
        tapes[ticket] = profiles[key]
        lookup[ticket] = key
        damages[ticket] = audit[key]
    store(BULK / "omission_tapes.json", tapes)
    store(BULK / "omission_truth.json", {
        "base": truth, "lookup": lookup, "damage": damages,
        "protocol_sha256": hashlib.sha256(note.encode()).hexdigest(),
    })
    print(f"{len(tapes)} omission tickets, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
