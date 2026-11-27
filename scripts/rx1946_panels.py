"""Pinned input replay and matched Noita practice panels for rx1946-v1."""

from hashlib import sha256
from pathlib import Path
from random import Random
from sys import executable
import subprocess
from urllib.request import urlopen

from cz1759_model import prefix_lengths
from el1774_model import Practice
from fm1577_common import decrypt, encrypt
from ft1578_runtime import ROOT, awake, pin, read
from jp1746_model import Components
from ls1748_data import encode
from nj1775_run import parse_body
import ra1941_intake as intake
from ra1941_model import key as key1941
from se1944_practice import digest, framing, law_key, SEPARATOR_REV
from se1944_runtime import OLD_SEPARATOR

OUT = ROOT / "results/recoveratlas_1946_20261127"
WORK = OUT / "generated"
PREVIOUS = ROOT / "results/sepeye_1944_20261127"
LAWS = ("Separator16", "Separator32", "L1249", "W4", "Shared2-75", "Shared2-875")
QS = (1, 2, 4)
FAMILY = {"Separator16": "Separator", "Separator32": "Separator", "L1249": "L1249",
          "W4": "W4", "Shared2-75": "Shared2", "Shared2-875": "Shared2"}
BOOK_IDS = (1400, 1260, 65928, 71242)
LEDGER = ("Fact 44 / POSTDIVTEXT 1274 is the nearest calibrated all-pair precedent "
          "(following the 1272 masks). It counted same-position agreement and tested "
          "source sensitivity. Steps 1267 and 1847 covered edited windows and near-fork "
          "returns. No earlier calibrated all-pair, all-offset R/O/L atlas was found.")


def seed(scope):
    return int.from_bytes(sha256(f"rx1946-v1/{scope}".encode()).digest()[:8], "big")


def git(*args, timeout=30):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *map(str, args)],
                                   cwd=ROOT, timeout=timeout)


def verify(spec, path=None):
    found = pin(ROOT / spec["path"] if path is None else path)
    assert all(found[k] == spec[k] for k in ("bytes", "sha256")), (spec, found)


def books(specs):
    normalized = {}
    for spec in specs:
        source = ROOT / spec["raw"]["path"]
        if not source.is_file():
            source = WORK / f'pg{spec["id"]}.txt'
        if not source.is_file():
            with urlopen(spec["fetch_url"], timeout=20) as response:
                raw = response.read(4_000_001)
            assert len(raw) == spec["raw"]["bytes"]
            assert sha256(raw).hexdigest() == spec["raw"]["sha256"]
            source.write_bytes(raw)
        verify(spec["raw"], source)
        text = parse_body(source.read_text(encoding="utf-8-sig"))[1]
        assert len(text) == spec["normalized_chars"]
        assert sha256(text.encode()).hexdigest() == spec["normalized_sha256"]
        normalized[str(spec["id"])] = text
    return normalized


class Panels:
    def __init__(self):
        self.frame, windows, self.geometry = framing()
        frozen = read(OLD_SEPARATOR)
        self.inputs = [row for row in frozen["sources"] if row["id"] in BOOK_IDS]
        self.corpus = {}
        for book, text in books(self.inputs).items():
            tokens = encode(text, 27)
            self.corpus[int(book)] = tokens[len(tokens) // 4:3 * len(tokens) // 4]
        groups = Components()
        for i, s, j, t, width in windows:
            for k in range(width):
                groups.join((i, s + k), (j, t + k))
        self.copy_groups = [sorted(group) for group in groups.groups()]
        self.pairs = [tuple(row) for row in self.frame["opening_pairs"]]

    def specs(self, cohort, index):
        # Within each 12 consecutive indexes all book/q combinations occur.
        # Every prefix of four indexes covers both books in each language.
        book = BOOK_IDS[index % 4]
        q = QS[(index // 4 + index % 4) % 3]
        scope = f"{cohort}/{index}"
        return book, q, seed(f"{scope}/text"), seed(f"{scope}/bank")

    def source(self, book, q, text_seed):
        rng = Random(text_seed)
        corpus = self.corpus[book]
        max_length = max(self.frame["lengths"])

        def prose():
            start = rng.randrange(len(corpus) - max_length + 1)
            return list(corpus[start:start + max_length])

        rows = [prose()] * len(self.frame["lengths"])
        for depth, children in self.frame["opening_tree"]:
            base = rows[children[0][0]]
            used = set()
            for child_index, child in enumerate(children):
                if len(child) == 1 and depth >= 20:
                    row = base.copy()
                    if child_index:
                        for t in range(depth, max_length):
                            if rng.randrange(8) < q:
                                replacement = rng.randrange(26)
                                row[t] = replacement + (replacement >= row[t])
                else:
                    row = base[:depth] + prose()[depth:]
                while row[depth] in used:
                    row[depth] = rng.randrange(27)
                used.add(row[depth])
                for i in child:
                    rows[i] = row
        text = [row[:n] for row, n in zip(rows, self.frame["lengths"], strict=True)]
        for group in self.copy_groups:
            i, t = group[0]
            token = text[i][t]
            for j, u in group[1:]:
                text[j][u] = token
        assert prefix_lengths(text) == self.pairs
        return text


def practice_key(law, bank_seed, move_seed):
    # Keep 1944's exact-width W4 and use the two pinned 1941 Shared2 variants.
    if law.startswith("Shared2"):
        return key1941(law, bank_seed, move_seed)
    return law_key(law, bank_seed, move_seed)


def roundtrip(text, key):
    cipher = encrypt(text, *key)
    recovered = decrypt(cipher, *key)
    assert recovered == text and encrypt(recovered, *key) == cipher
    return cipher


def archived_roundtrips(panels):
    stage0 = read(PREVIOUS / "STAGE0.json")
    archived = ROOT / stage0["practice_untracked"]["path"]
    if archived.is_file():
        verify(stage0["practice_untracked"])
        cached = {p["law"]: p for p in read(archived) if p["index"] == 0}
    else:
        cached = {}
    inherited_sources = read(PREVIOUS / "SOURCES.json")["selected"]
    prior = Practice(panels.frame, books(inherited_sources.values()))
    controls = {}
    wire, expected = [], []
    for law in LAWS:
        prior_law = cached.get(law)
        if law in ("L1249", "W4", "Separator16", "Separator32"):
            row = next(p for p in stage0["deck_seeds"] if p["label"] == f"{law}-00")
            text, offsets = prior.source({"id": inherited_sources["EN1"]["id"]},
                                         row["source_seed"])
            k = practice_key(law, row["bank_seed"], row["move_seed"])
        else:
            text = panels.source(BOOK_IDS[0], 2, seed("intake/source"))
            k = practice_key(law, seed("intake/bank"), seed(f"intake/{law}"))
        cipher = roundtrip(text, k)
        assert prefix_lengths(cipher) == panels.pairs
        if prior_law is not None:
            assert cipher == prior_law["ciphertext"] and digest(cipher) == prior_law["cipher_sha256"]
            assert digest(text) == prior_law["text_sha256"] and offsets == prior_law["source_offsets"]
        reset, rows, readers = k
        wire.extend(" ".join(map(str, row)) for plain in text
                    for row in (readers, reset, *rows, [len(plain)], plain))
        expected.extend(cipher)
        controls[law] = dict(messages=len(cipher), glyphs=sum(map(len, cipher)),
                             cipher_sha256=digest(cipher), cache_byte_replay=prior_law is not None)
    cpp = ROOT / "scripts/ra1941_sim.cpp"
    binary = WORK / "rx1946_sim"
    subprocess.run(["clang++", "-std=c++20", "-O3", str(cpp), "-o", str(binary)], check=True,
                   cwd=ROOT, timeout=90)
    native = subprocess.run([str(binary), "audit"],
                            input="\n".join([str(len(expected)), *wire]) + "\n",
                            text=True, capture_output=True, check=True, cwd=ROOT, timeout=60)
    assert [list(map(int, row.split())) for row in native.stdout.splitlines()] == expected
    for row in controls.values():
        row.update(encrypt_decrypt_reencrypt=True, native_encrypt_matches=True)
    return controls


def stage0():
    prior1941 = read(OLD_SEPARATOR)
    prior1944 = read(PREVIOUS / "FREEZE.json")
    stage1944 = read(PREVIOUS / "STAGE0.json")
    for name in ("ra1941_model.py", "ra1941_sim.cpp", "ra1941_intake.py", "ra1941_sources.py"):
        path = ROOT / "scripts" / name
        assert path.read_bytes() == git("show", f"{SEPARATOR_REV}:{path.relative_to(ROOT)}")
    pins = {row["path"]: row for row in [*prior1941["dependencies"], *prior1944["code"],
                                         *stage1944["rebuilt"]["source_pins"],
                                         stage1944["detector"], stage1944["trim"]]}
    expected = ("ra1941_model.py", "ra1941_sim.cpp", "ra1941_intake.py", "ra1941_sources.py",
                "el1774_model.py", "nj1775_model.py", "fm1577_common.py", "se1944_practice.py",
                "cz1759_packets.py", "cz1760_packets.py", "eg1279_generator.py",
                "cz1759_model.py", "se1944_sources.py", "se1944_runtime.py", "ft1578_runtime.py")
    selected = [pins[f"scripts/{name}"] for name in expected]
    selected.extend([pins[str(OLD_SEPARATOR.relative_to(ROOT))], stage1944["frame"],
                     prior1944["public_sources"]])
    for row in selected:
        verify(row)
        path = ROOT / row["path"]
        if path.suffix == ".py":
            compile(path.read_bytes(), str(path), "exec")

    panels = Panels()
    controls = archived_roundtrips(panels)
    # The only intake read of the CSV. Inspect the published slices alone.
    cipher, source = intake.glyphs()
    historical = read(OLD_SEPARATOR.with_name("STAGE0.json"))["observations"]
    assert source == historical["source"]
    patterns = []
    for i, j, start, stop in intake.FOCUS:
        mask = "".join("S" if cipher[i][t] == cipher[j][t] else "D" for t in range(start, stop))
        patterns.append(dict(pair=[i, j], start=start, stop=stop, DS=mask))
    expected_patterns = [{k: row[k] for k in ("pair", "start", "stop", "DS")}
                         for row in historical["patterns"]]
    assert patterns == expected_patterns
    return dict(status="PASS", ledger=LEDGER, exact_duplicate=False, pins=selected,
                geometry=panels.geometry, source_edition_pins=panels.inputs,
                known_key_controls=controls, historical_slice_indexing=patterns,
                historical_input=source, eye_indexing_reads=1, eye_detector_runs=0,
                recovery_gate_credit=0)
