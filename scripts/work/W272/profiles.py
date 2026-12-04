"""Index exact shared-reset equality profiles over the entire affine menu."""

import ctypes
from collections import Counter, defaultdict
from functools import lru_cache

from fixtures import ALPHABET, BULK, READERS, SIZE, menu, reencrypt
from engine import encode, flatten


@lru_cache(maxsize=1)
def native_profiles():
    profile = ctypes.CDLL(str(BULK / "profiles.so")).profiles
    profile.argtypes = [ctypes.c_char_p] * 3 + [ctypes.c_int] * 6
    profile.restype = None
    return profile


def profiles(rows, schedules, size, readers, route):
    panels, width = len(rows), len(rows[0])
    stride = panels * width
    assert 0 < stride < 255
    result = ctypes.create_string_buffer(stride * len(schedules))
    native_profiles()(flatten(rows), flatten(schedules), result, size, readers, panels, width, len(schedules), route)
    raw = result.raw
    return (raw[i:i + stride] for i in range(0, len(raw), stride))


def bank_profiles(bank, schedules, size, readers):
    indexes = []
    for route in (0, 1):
        by_profile = defaultdict(list)
        for member, opening in enumerate(bank):
            for i, pattern in enumerate(profiles(opening, schedules, size, readers, route)):
                by_profile[pattern].append(member * len(schedules) + i)
        indexes.append(dict(by_profile))
    return indexes


def match(opening, indexes, schedules, size, readers):
    first, previous = (profiles(opening, schedules, size, readers, route) for route in (0, 1))
    for a, b in zip(first, previous):
        hits = indexes[0].get(a, ())
        assert hits == indexes[1].get(b, ())
        yield hits


def wire_profile(wire, previous=False):
    seen, result = {}, []
    for cell, label in enumerate(flatten(wire)):
        result.append(seen.get(label, 255 if previous else cell))
        if previous or label not in seen:
            seen[label] = cell
    return bytes(result)


def translated_deck(text, wire, setting, size):
    """Complete the checked prefix bijection, then re-emit the physical target."""
    slots = [reencrypt(row, list(range(size)), setting) for row in text]
    by_slot, by_glyph = {}, {}
    for slot, glyph in zip(flatten(slots), flatten(wire)):
        assert by_slot.setdefault(slot, glyph) == glyph
        assert by_glyph.setdefault(glyph, slot) == slot
    unused = iter(sorted(set(range(size)) - by_glyph.keys()))
    deck = [by_slot[slot] if slot in by_slot else next(unused) for slot in range(size)]
    assert [reencrypt(row, deck, setting) for row in text] == wire
    return deck


def analyze(opening, truth, index, bank):
    settings = menu()
    count, setting_counts = Counter(), Counter()
    first_example = None
    for planted, matches in enumerate(match(opening, index, settings, SIZE, READERS)):
        hits = [divmod(value, len(settings)) for value in matches]
        members = {member for member, _ in hits}
        setting_counts[len(hits)] += 1
        count["planting_schedules"] += 1
        count["no_hit"] += not members
        count["sole_true"] += truth is not None and members == {truth}
        count["wrong_singleton"] += len(members) == 1 and truth not in members
        count["multiple_members"] += len(members) > 1
        count["same_bank_setting_unique"] += len(hits) == 1 and (truth, planted) in hits
        wrong = [(member, setting) for member, setting in hits if member != truth]
        if not wrong:
            continue
        count["any_wrong_member"] += 1
        wire = [reencrypt(row, list(range(SIZE)), settings[planted]) for row in opening]
        for member, setting in wrong:
            deck = translated_deck(bank[member], wire, settings[setting], SIZE)
            count["wrong_pairs_replayed"] += 1
            count["wrong_same_schedule_pairs"] += planted == setting
            if first_example is None:
                first_example = {"plant_schedule": planted, "bank_member": member,
                                 "bank_schedule": setting, "bank_deck": deck}
    return {"counts": count, "settings_per_plant": setting_counts, "first_wrong_example": first_example}


def encode_frozen_bank(record):
    return [encode(entry["opening"], ALPHABET) for entry in record["entries"]]
