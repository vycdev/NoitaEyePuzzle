"""Rebuild the published move laws and draw matched, opened puzzle controls."""

from collections import Counter
from hashlib import sha256
from random import Random
import subprocess

from cz1759_model import physical_windows, prefix_lengths, signature_hits
from el1774_model import Practice, proposal
from fm1577_common import decrypt, encrypt
from nj1775_model import bank, separated
from ra1941_model import key as separator_key
from se1944_runtime import (
    FRAME_PATH, GEOMETRY_PATH, LAWS, LENGTHS, LOWFLOOR, N, OLD_SEPARATOR, OUT,
    PRACTICE_PER_LAW, ROOT, TRIM, TRIM_PATH, WORK, checkpoint, git, pin, read,
    seed, tick, write,
)
from se1944_sources import bodies, selected_sources

SEPARATOR_REV = "3811b102d"
GENERATOR = WORK / "se1944_separator"
PRACTICE = WORK / "practice.json"
DETECTOR = ROOT / "scripts/cz1759_model.py"


def coordinate_pairs(windows, trim=TRIM):
    return sorted({(i, s + k, j, t + k) for i, s, j, t, width in windows
                   for k in range(trim, width - trim)})


def counts(windows):
    raw, trimmed = [coordinate_pairs(windows, t) for t in (0, TRIM)]
    return dict(windows=len(windows), raw_pairs=len(raw), trimmed_pairs=len(trimmed),
                raw_cells=len({cell for i, s, j, t in raw for cell in ((i, s), (j, t))}),
                trimmed_cells=len({cell for i, s, j, t in trimmed
                                   for cell in ((i, s), (j, t))}))


def framing():
    frame = read(FRAME_PATH)["framing"]
    archived = read(GEOMETRY_PATH)["eye"]
    windows = sorted(map(tuple, archived["windows"]))
    assert windows == sorted(map(tuple, frame["planted_windows"]))
    expected = dict(windows=18, raw_pairs=365, trimmed_pairs=269,
                    raw_cells=363, trimmed_cells=283)
    assert counts(windows) == expected
    assert all(s >= 0 and t >= 0 and s + width <= LENGTHS[i] and t + width <= LENGTHS[j]
               for i, s, j, t, width in windows)
    assert read(TRIM_PATH)["trim"] == TRIM
    frozen = next(spec for spec in read(LOWFLOOR)["code"]
                  if spec["path"] == str(DETECTOR.relative_to(ROOT)))
    assert pin(DETECTOR) == frozen
    return frame, windows, expected


def build_generator(end):
    paths = [ROOT / "scripts/ra1941_model.py", ROOT / "scripts/ra1941_sim.cpp", OLD_SEPARATOR]
    for path in paths:
        assert path.read_bytes() == git("show", f"{SEPARATOR_REV}:{path.relative_to(ROOT)}")
    python_rebuild = [ROOT / f"scripts/{name}.py"
                      for name in ("ra1941_model", "el1774_model", "nj1775_model")]
    for path in python_rebuild:
        compile(path.read_bytes(), str(path), "exec")
    subprocess.run(["clang++", "-std=c++20", "-O3", str(paths[1]), "-o", str(GENERATOR)],
                   cwd=ROOT, check=True, timeout=min(90, end - tick(end)))
    return dict(separator_commit=git("rev-parse", SEPARATOR_REV).decode().strip(),
                source_pins=[pin(path) for path in dict.fromkeys([*paths, *python_rebuild])],
                binary=pin(GENERATOR))


def law_key(law, bank_seed, move_seed):
    if law.startswith("Separator"):
        reset, rows, readers = separator_key(law, bank_seed, move_seed)
        moved = [sum(p != image for p, image in enumerate(row)) for row in rows]
        assert moved == [0] * 26 + [int(law.removeprefix("Separator"))]
    else:
        readers = bank("no-adjacent", bank_seed)
        rng = Random(move_seed)
        reset = rng.sample(range(N), N)
        rows = [proposal(law, letter, rng) for letter in range(27)]
        moved = [sum(p != image for p, image in enumerate(row)) for row in rows]
        assert moved[0] == 0
        assert set(moved[1:]) <= {0, 3, 4} if law == "L1249" else set(moved[1:]) == {4}
    assert separated(readers, N)
    return reset, rows, readers


def known_native(audits, end):
    wire = [str(sum(len(text) for _, text, _, _ in audits))]
    expected = []
    for _, text, cipher, (reset, rows, readers) in audits:
        wire.extend(" ".join(map(str, row)) for plain in text
                    for row in (readers, reset, *rows, [len(plain)], plain))
        expected.extend(cipher)
    native = subprocess.run([str(GENERATOR), "audit"], input="\n".join(wire) + "\n", text=True,
                            capture_output=True, check=True, cwd=ROOT,
                            timeout=min(90, end - tick(end)))
    actual = [list(map(int, row.split())) for row in native.stdout.splitlines()]
    assert actual == expected
    return {law: dict(messages=len(cipher), glyphs=sum(map(len, cipher)),
                      python_encrypt_decrypt_reencrypt=True, native_encrypt_matches=True)
            for law, _, cipher, _ in audits}


def digest(data):
    import json
    return sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def draw_specs(books):
    for index in range(PRACTICE_PER_LAW):
        # Every book contributes five pilot and five held-back source draws.
        book_tag = ("EN1", "EN2", "FI1", "FI2")[index % 4]
        for law in LAWS:
            label = f"{law}-{index:02d}"
            yield dict(label=label, law=law, index=index, book=book_tag,
                       book_id=books[book_tag]["id"], half="pilot" if index < 20 else "confirm",
                       source_seed=seed(f"text/{index}"), bank_seed=seed(f"bank/{index}"),
                       move_seed=seed(f"moves/{label}"))


def generate(end, books, specs=None):
    frame, planned, expected = framing()
    inherited = Practice(frame, bodies(books))
    audits, panels, sources = [], [], {}
    for spec in draw_specs(books) if specs is None else specs:
        tick(end)
        label, law, index = (spec[k] for k in ("label", "law", "index"))
        if index not in sources:
            text, offsets = inherited.source({"id": spec["book_id"]}, spec["source_seed"])
            sources[index] = text, offsets
        text, offsets = sources[index]
        reset, rows, readers = key = law_key(law, spec["bank_seed"], spec["move_seed"])
        cipher = encrypt(text, reset, rows, readers)
        deciphered = decrypt(cipher, reset, rows, readers)
        assert deciphered == text and encrypt(deciphered, reset, rows, readers) == cipher
        assert tuple(map(len, cipher)) == LENGTHS
        assert prefix_lengths(cipher) == list(map(tuple, frame["opening_pairs"]))
        assert not physical_windows(dict(n=N, ciphertext=cipher),
                                    dict(q=reset, T=rows, plaintext=text), planned)
        if index == 0:
            audits.append((law, text, cipher, key))
        windows = signature_hits(cipher)
        raw, trimmed = [coordinate_pairs(windows, t) for t in (0, TRIM)]
        errors = [sum(text[i][s] != text[j][t] for i, s, j, t in pairs)
                  for pairs in (raw, trimmed)]
        doubles = sum(a == b for body in cipher for a, b in zip(body, body[1:]))
        panels.append(dict(spec, ciphertext=cipher, windows=windows, counts=counts(windows),
                           doubles=doubles, wrong_raw=errors[0], wrong_trimmed=errors[1],
                           cipher_sha256=digest(cipher), text_sha256=digest(text),
                           source_offsets=offsets))
    assert len(panels) == len(LAWS) * PRACTICE_PER_LAW
    return panels, audits, expected


def intake(end):
    rebuilt = build_generator(end)
    books = selected_sources(end)
    panels, audits, expected = generate(end, books)
    native = known_native(audits, end)
    write(PRACTICE, panels)
    stats = {}
    for law in LAWS:
        group = [p for p in panels if p["law"] == law]
        stats[law] = dict(
            decks=len(group), glyphs=sum(sum(map(len, p["ciphertext"])) for p in group),
            detected_windows_range=[min(p["counts"]["windows"] for p in group),
                                    max(p["counts"]["windows"] for p in group)],
            trimmed_pairs_range=[min(p["counts"]["trimmed_pairs"] for p in group),
                                 max(p["counts"]["trimmed_pairs"] for p in group)],
            wrong_raw=sum(p["wrong_raw"] for p in group),
            wrong_trimmed=sum(p["wrong_trimmed"] for p in group),
            no_double_decks=Counter(p["doubles"] == 0 for p in group)[True])
    tick(end)
    return checkpoint("STAGE0", status="PASS", rebuilt=rebuilt, known_key_checks=native,
                      archived_geometry=expected, detector=pin(DETECTOR), trim=pin(TRIM_PATH),
                      frame=pin(FRAME_PATH), archived_coordinates=pin(GEOMETRY_PATH),
                      eye_raw_glyph_reads=0, practice_untracked=pin(PRACTICE), donors=stats,
                      deck_seeds=[{k: p[k] for k in ("label", "source_seed", "bank_seed", "move_seed")}
                                  for p in panels])
