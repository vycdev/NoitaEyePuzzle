"""Audit provenance and round-trip all reader counts before the pilot freeze."""

from hashlib import sha256
from pathlib import Path
from random import Random
import json

from as1834_clock import OUT, ROOT, begin, checkpoint, git
from as1834_model import (FRAME, LAWS, N, corpora, cuts, frame, make_key, make_source,
                           measure, prefix_lengths, relabel, roundtrip, seed, size_entropy)
from as1834_sources import MANIFEST, books, read_books
from cz1759_model import physical_windows

EYE_INFO = ROOT / "results/framesum2_1833_20261126/PROTOCOL.json"
INPUTS = (FRAME, MANIFEST, EYE_INFO, ROOT / "results/headerin_1827_20261126/PROTOCOL.json",
          ROOT / "results/eyelike_1774_20261125/PROTOCOL.json",
          ROOT / "results/noadj_1775_20261125/PROTOCOL.json")
ARCHIVE_REVISIONS = {
    "scripts/el1774_model.py": "5002df50e91ee0f3aeb05e0bdb98ab706fc24eb1",
    "scripts/nj1775_model.py": "e0a7eebed538bd1c13012c13cb25808d6621ed48",
}
SUPPORT = ("scripts/nj1775_run.py", "scripts/cz1759_model.py", "scripts/cz1760_packets.py",
           "scripts/fm1577_common.py", "scripts/jp1746_model.py", "scripts/eg1279_generator.py")
LEDGER = ("notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json")
LEDGER_TERMS = ("alphabet size", "reader site count", "hidden alphabet", "reader count",
                "used letters", "number of letters", "vocabulary growth", "site-count-sensitive")


def pin(path):
    path = ROOT / path
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(raw), sha256=sha256(raw).hexdigest())


def eye_pin():
    recorded = json.loads(EYE_INFO.read_text())["input"]
    stage100 = json.loads(INPUTS[3].read_text())["input"]
    assert recorded == stage100
    rel = recorded["path"]
    entry = git("ls-files", "--stage", "--", rel)
    assert entry.split("\t")[1] == rel and entry.split()[2] == "0"
    blob = entry.split()[1]
    assert blob == git("rev-parse", f"HEAD:{rel}")
    return dict(**recorded, git_blob=blob, framing="Remove exactly c0. Keep cL, E2 cL=34.",
                pin_basis="Published SHA-256 and index/HEAD blob metadata",
                raw_reads=0)


def stage0():
    check = begin(0)
    baseline = git("rev-parse", "HEAD")
    ledger_hits = {}
    for filename in LEDGER:
        document = (ROOT / filename).read_text().lower().replace("-", " ")
        ledger_hits[filename] = {term: document.count(term.replace("-", " ")) for term in LEDGER_TERMS}
    source_pins = {str(spec["id"]): spec for specs in books().values() for spec in specs}
    sources, mappings = corpora(read_books(restore=True, check=check))
    cases = []
    controls = 0
    for size in range(18, 42):
        for law in LAWS:
            check()
            label = ("known-key", size, law)
            rng = Random(seed(*label, "fixture"))
            text, _ = make_source([rng.randrange(size) for _ in range(4000)], size,
                                  seed(*label, "text"))
            used, entropy = size_entropy(text)
            assert used == size and prefix_lengths(text) == frame()[1]
            key = make_key(size, law, label)
            cipher, doubles = roundtrip(text, key, law)
            assert prefix_lengths(cipher) == frame()[1]
            reset, rows, _ = key
            assert not physical_windows(dict(n=N, ciphertext=cipher),
                                        dict(q=reset, T=rows, plaintext=text), frame()[3])

            ranks = measure(cipher)
            null = measure(relabel(cipher, "/".join(map(str, label))))
            for feature in ("pooled", "local", "returns"):
                assert ranks[feature] == null[feature]
            controls += ranks["raw_pooled"] != null["raw_pooled"]
            cases.append(dict(reader_sites=size, law=law, used=used, entropy_bits=entropy,
                              glyphs=sum(map(len, cipher)), doubles=doubles, roundtrip=True))
    archive = []
    for path, commit in ARCHIVE_REVISIONS.items():
        blob = git("rev-parse", f"{commit}:{path}")
        assert blob == git("rev-parse", f"{baseline}:{path}") == git("hash-object", path)
        archive.append(dict(commit=commit, git_blob=blob, **pin(path)))
    check()
    checkpoint("STAGE0", "PASS", baseline=baseline, ledger=ledger_hits,
               ledger_disposition="Reviewed wording and related fixed-A27 bounds/practice screens. No prior powered used-count estimate.",
               upstream_generators=archive, inherited_inputs=[pin(path) for path in INPUTS],
               support=[pin(path) for path in SUPPORT], eye_csv=eye_pin(), books=source_pins,
               mapped_source_lengths={"/".join(map(str, key)): list(map(len, pools))
                                      for key, pools in sorted(sources.items())},
               mappings={f"{lang}/{size}": mapping for (lang, size), mapping in mappings.items()},
               last_forks=cuts()[0], dedup_cuts=cuts()[1], known_key_cases=cases,
               independent_physical_cells=sum(row["glyphs"] for row in cases),
               per_message_relabels=len(cases), changed_raw_pooled_curves=controls,
               raw_eye_reads=0)


if __name__ == "__main__":
    stage0()
