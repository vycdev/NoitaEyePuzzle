"""Draw new synthetic practice plants and matched controls after the 24-cell gate."""
from hashlib import sha256
import secrets

from cp2001_data import (ARCHIVE, OUT, ROOT, WORK, canonical_key, checkpoint, controls,
                         encode, packet, persist, pin, read, subseed, verify, verify_key, write)

FRESH = ("EN1a", "EN2a", "FI1a", "FI2a", "EN1b", "EN2b", "FI1b", "FI2b")
FRESH_CONTROLS = ("EN1a", "FI1a")


def specification():
    archive = read(ARCHIVE / "FREEZE.json")
    return dict(book_pins=archive["fresh_books"], frame=archive["frame"], source_plan=archive["source_plan"],
                plants=FRESH, control_parents=FRESH_CONTROLS,
                sampler="Existing middle-half book source, opening tree P, separated bank, Separator16")


def seeds():
    path = OUT / "FRESH_SEEDS.json"
    if not path.exists():
        values = {tag: secrets.token_hex(16) for tag in FRESH}
        write(path, dict(**specification(), seeds=values, status="DRAWN_BEFORE_INPUTS"))
    return path


def generate(plan):
    from cz1759_model import prefix_lengths
    from cz1760_packets import practice_recipe
    from nj1775_run import parse_body
    from ra1941_model import A, N, key
    from ra1941_practice import tokens

    seed_file = read(OUT / "FRESH_SEEDS.json")
    assert all(seed_file[name] == plan["fresh_generator"][name] for name in
               ("book_pins", "frame", "source_plan"))
    spec = seed_file
    verify(spec["frame"])
    frame = read(ROOT / spec["frame"]["path"])["framing"]
    verify(spec["source_plan"])
    book_plan = read(ROOT / spec["source_plan"]["path"])["book_pins"]
    openings = [tuple(pair) for pair in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    corpora = {}
    for edition, book in spec["book_pins"].items():
        for source_root in (ROOT, ROOT.with_name("NoitaEyePuzzle")):
            source = source_root / book["path"]
            if source.is_file():
                verify(book, source)
                raw = source.read_bytes()
                break
        else:
            from urllib.request import urlopen

            with urlopen(book_plan[edition]["fetch_url"], timeout=30) as stream:
                raw = stream.read(book["bytes"] + 1)
            assert len(raw) == book["bytes"] and sha256(raw).hexdigest() == book["sha256"]
            source = WORK / "fresh" / "sources" / f"{edition}.txt"
            source.parent.mkdir(exist_ok=True, parents=True)
            source.write_bytes(raw)
        body = parse_body(raw.decode("utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == book_plan[edition]["normalized_sha256"]
        corpora[edition] = tokens(body[len(body) // 4:3 * len(body) // 4])

    seen = set()
    rows = {}
    base = WORK / "fresh"
    for tag, seed in spec["seeds"].items():
        plain, offsets = recipe["tree_source"](corpora[tag[:3]], subseed(seed, "source"), "P")
        q, move, sites = key("Separator16", subseed(seed, "bank"), subseed(seed, "move"))
        answer = dict(q=q, sites=sites, separator_row=move[-1], plaintext=plain)
        text = encode(answer, plain)
        assert list(map(len, text)) == frame["lengths"] and prefix_lengths(text) == prefix_lengths(plain) == openings
        p = packet(text, plain, N, A, 16, 24)
        assert verify_key(p, answer, plain) == plain
        canonical = canonical_key(p, answer)
        fingerprint = tuple(map(tuple, canonical["plaintext"]))
        assert fingerprint not in seen
        seen.add(fingerprint)
        rows[tag] = dict(**persist(base, tag, p, canonical), book=tag[:3], source_offsets=offsets)
        if tag in FRESH_CONTROLS:
            matched, trials = controls(p, answer, seed)
            for kind, control in matched.items():
                name = f"{tag}-{kind}"
                rows[name] = dict(**persist(base, name, control), kind=kind, parent=tag,
                                  shuffle_attempts=trials if kind == "shuffle" else None)
    checkpoint("FRESH_PACKETS", status="GENERATED", cases=rows, seeds=pin(OUT / "FRESH_SEEDS.json"))
    return rows
