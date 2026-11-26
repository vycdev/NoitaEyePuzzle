"""Fresh, reproducible practice decks and power evaluation for local menus."""
from hashlib import sha256
import json
from random import Random

from fm1863_census import BANK, N, cpu, MENUS
from fm1863_pins import FRAME, LENGTHS, ROOT, OUT, age, record
from fm1863_sources import all_books
from fm1863_windows import cores_from, measure

from cz1759_model import physical_windows, prefix_lengths
from el1774_model import Practice, proposal
from fm1577_common import decrypt, encrypt
from nj1775_model import bank, separated


LANGUAGES = ("en", "fi")
CONTROL_LAWS = {"W4": "W4", "free": "C0nd"}
PER_CELL = 10
SOUND_PER_LANGUAGE = 5
MIN_HITS = 8
DRAW_CAP = 512
SEED_LABEL = "FORBIDMENU1863"


def seed(*parts):
    name = "/".join(map(str, (SEED_LABEL, *parts)))
    return int.from_bytes(sha256(name.encode()).digest()[:8], "big")


def double_count(cipher):
    return sum(a == b for body in cipher for a, b in zip(body, body[1:]))


def cipher_digest(cipher):
    return sha256(bytes(glyph for body in cipher for glyph in body)).hexdigest()


def load_framing():
    return json.loads((ROOT / FRAME).read_text())["framing"]


def context():
    specs, bodies, receipts = all_books()
    audited = json.loads((OUT / "SOURCES.json").read_text())["books"]
    assert [row["source"] for row in receipts] == [row["source"] for row in audited]
    frame = load_framing()
    return Practice(frame, bodies), specs, frame


def practice_text(generator, specs, lang, index, purpose):
    spec = specs[lang][index % 2]
    source_seed = seed(purpose, lang, index, "source")
    text, offsets = generator.source(spec, source_seed)
    assert list(map(len, text)) == LENGTHS
    return text, dict(book=spec["id"], source_seed=source_seed, draws=offsets)


def layout(purpose, lang, index):
    readers_seed = seed(purpose, lang, index, "readers")
    reset_seed = seed(purpose, lang, index, "reset")
    readers = bank("no-adjacent", readers_seed)
    assert len(readers) == BANK and separated(readers, N)
    reset = Random(reset_seed).sample(range(N), N)
    return readers, reset, dict(reader_seed=readers_seed, reset_seed=reset_seed)


def verify_accepted(cipher, text, readers, reset, moves, frame):
    assert decrypt(cipher, reset, moves, readers) == text
    assert list(map(len, cipher)) == LENGTHS
    assert prefix_lengths(cipher) == list(map(tuple, frame["opening_pairs"]))
    assert not physical_windows(dict(n=N, ciphertext=cipher),
                                dict(q=reset, T=moves, plaintext=text), frame["planted_windows"])


def control(law, lang, index, text, readers, reset, frame):
    for attempt in range(DRAW_CAP):
        age()
        key_seed = seed("power", lang, index, law, "rows", attempt)
        rng = Random(key_seed)
        moves = [proposal(CONTROL_LAWS[law], a, rng) for a in range(BANK)]
        assert all(sorted(move) == list(range(N)) for move in moves)
        if law == "W4":
            assert [sum(p != q for p, q in enumerate(move)) for move in moves] == [0] + [4] * 26
        cipher = encrypt(text, reset, moves, readers)
        assert decrypt(cipher, reset, moves, readers) == text
        if double_count(cipher):
            continue
        verify_accepted(cipher, text, readers, reset, moves, frame)
        return cipher, dict(attempts=attempt + 1, key_seed=key_seed, sha256=cipher_digest(cipher))
    raise RuntimeError(f"Zero-double draw cap reached for {law}/{lang}/{index}")


def true_menu(name, purpose, lang, index, text, readers, reset, frame):
    menu = MENUS[name]
    key_seed = seed(purpose, lang, index, name, "shapes")
    rng = Random(key_seed)
    shapes = [rng.randrange(len(menu.shapes)) for _ in range(BANK)]
    moves = [menu.pull(r, N, s) for r, s in zip(readers, shapes, strict=True)]
    cipher = encrypt(text, reset, moves, readers)
    verify_accepted(cipher, text, readers, reset, moves, frame)
    for body, emitted in zip(text, cipher, strict=True):
        deck = reset
        for letter, glyph in zip(body, emitted, strict=True):
            reader = readers[letter]
            assert deck[reader] == glyph
            deck = menu.physical(deck, reader, shapes[letter])
    return cipher, dict(attempts=1, key_seed=key_seed, sha256=cipher_digest(cipher),
                        doubles=double_count(cipher))


def brief(cipher, arm):
    result = measure(cipher, arm["length"], cores_from(arm["table"]))
    return {key: result[key] for key in ("raw_windows", "distinct_opening_windows",
                                         "raw_violations", "violating_windows")}


def presets(freeze):
    return {name: arm for name, arm in freeze["menus"].items() if arm["status"] == "FROZEN"}


def soundness(freeze):
    record("SOUND_START", raw_eye_reads=0)
    generator, books, frame = context()
    menus = presets(freeze)
    rows = {name: [] for name in menus}
    for lang in LANGUAGES:
        for index in range(SOUND_PER_LANGUAGE):
            text, source = practice_text(generator, books, lang, index, "sound")
            readers, reset, geometry = layout("sound", lang, index)
            for name, arm in menus.items():
                age()
                cipher, key = true_menu(name, "sound", lang, index, text, readers, reset, frame)
                grade = brief(cipher, arm)
                assert grade["raw_violations"] == 0, (name, lang, index, grade)
                rows[name].append(dict(lang=lang, index=index, **source, **geometry, **key, **grade))
    record("SOUND", status="PASS", by_menu=rows, roundtrips=sum(map(len, rows.values())),
           raw_windows=sum(r["raw_windows"] for rows in rows.values() for r in rows),
           wrong_windows=0, raw_eye_reads=0, cpu_seconds=cpu())


def power(freeze, freeze_revision):
    record("STAGE2_START", freeze_revision=freeze_revision, raw_eye_reads=0)
    menus = presets(freeze)
    generator, books, frame = context()
    rows = {name: {} for name in menus}
    shared_controls = []
    all_roundtrips = 0
    for lang in LANGUAGES:
        for index in range(PER_CELL):
            text, source = practice_text(generator, books, lang, index, "power")
            readers, reset, geometry = layout("power", lang, index)
            controls, shared_keys = {}, {}
            for law in CONTROL_LAWS:
                controls[law], shared_keys[law] = control(law, lang, index, text, readers, reset, frame)
                all_roundtrips += shared_keys[law]["attempts"]
            shared_controls.append(dict(lang=lang, index=index, **source, **geometry, **shared_keys))
            for name, arm in menus.items():
                age()
                cipher, key = true_menu(name, "power", lang, index, text, readers, reset, frame)
                all_roundtrips += 1
                results = {law: brief(data, arm) for law, data in controls.items()}
                grade = brief(cipher, arm)
                assert grade["raw_violations"] == 0, (name, lang, index, grade)
                rows[name][f"{lang}{index}"] = dict(lang=lang, index=index, **results,
                                                    true=dict(**key, **grade))
    summary = {}
    for name, members in rows.items():
        rejections = {
            law: {lang: sum(row[law]["violating_windows"] > 0 for row in members.values()
                            if row["lang"] == lang) for lang in LANGUAGES}
            for law in CONTROL_LAWS
        }
        powered = all(count >= MIN_HITS for group in rejections.values() for count in group.values())
        summary[name] = dict(**rejections, true_accepted=len(members), powered=powered)
        print(name, summary[name], flush=True)
    for name, arm in freeze["menus"].items():
        if name not in summary:
            summary[name] = dict(powered=False, status=arm["status"])
    record("STAGE2", status="COMPLETE", summary=summary, by_menu=rows, shared_controls=shared_controls,
           powered=[name for name, grade in summary.items() if grade["powered"]],
           unique_roundtrips=all_roundtrips, selected_roundtrips=40 + 20 * len(menus),
           true_menu_accepted=20 * len(menus), raw_eye_reads=0, cpu_seconds=cpu())
