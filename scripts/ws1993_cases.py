"""Build practice decks from the four pinned step-1966 public books."""
from collections import Counter
from hashlib import sha256
from random import Random

from cd1917_intake import encode
from cm1959_run import wrong_prefix
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, pin, read, verify, write
from jc1962_fresh import subseed
from jl1966_cases import pattern
from nj1775_run import parse_body
from nj1775_model import bank
from ra1941_model import A, N, derangement, key
from ra1941_practice import adjacent_count, shuffle_match, supply_positions, tokens


def prepared_source(plan):
    frame = read(ROOT / plan["frame"]["path"])["framing"]
    openings = [tuple(pair) for pair in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    specs = read(ROOT / plan["source_plan"]["path"])["book_pins"]
    corpora = {}
    for edition, book in plan["books"].items():
        verify(book)
        body = parse_body((ROOT / book["path"]).read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == specs[edition]["normalized_sha256"]
        corpora[edition] = tokens(body[len(body) // 4:3 * len(body) // 4])
    return frame["lengths"], openings, recipe, corpora


def separator_key(bank_seed, move_seed, m):
    # Keep the existing reset and bank samplers and replay the exact m=16 RNG path.
    sites = bank("no-adjacent", bank_seed)
    rng = Random(move_seed)
    q = rng.sample(range(N), N)
    move = derangement(rng, rng.sample(range(N), m))
    rows = [list(range(N))] * (A - 1) + [move]
    if m == 16:
        assert (q, rows, sites) == key("Separator16", bank_seed, move_seed)
    return q, rows, sites


def generate(plan, draws, directory, k, *, use_controls=True):
    lengths, opening, recipe, corpora = prepared_source(plan)
    evaluator = directory / "evaluator"
    evaluator.mkdir(parents=True, exist_ok=True)
    packet_paths, records, drafts = {}, {}, {}
    low, high = plan["support_bounds"]
    for tag, draw in draws.items():
        spec = draw["edition"]
        seed = draw["seed"]
        sub = {label: subseed(seed, label) for label in ("source", "bank", "move", "size", "W4", "shuffle")}
        m = draw["m"] if "m" in draw else Random(sub["size"]).randint(low, high)
        plain, offsets = recipe["tree_source"](corpora[spec], sub["source"], "P")
        q, rows, sites = separator_key(sub["bank"], sub["move"], m)
        glyphs = encode(sites, q, rows, plain)
        assert list(map(len, glyphs)) == lengths and all(len(line) >= k for line in plain)
        assert prefix_lengths(plain) == prefix_lengths(glyphs) == opening
        assert decrypt(glyphs, q, rows, sites) == plain
        assert all(plain != d["plaintext"] for d in drafts.values())
        answer = evaluator / f"{tag}-answer.json"
        write(answer, dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain))
        prefixes, _ = pattern([line[:k] for line in plain], A - 1)
        drafts[tag] = dict(plaintext=plain, q=q, sites=sites, glyphs=glyphs, prefixes=prefixes,
                           subseeds=sub, answer=pin(answer), m=m, offsets=offsets)

    def packet(name, glyphs, crib, width):
        folder = directory / "solver" / f"case-{len(packet_paths):02d}"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "input.json"
        write(path, dict(n=N, width=width, reader_count=A, ciphertext=glyphs, pattern=crib))
        packet_paths[name] = path

    for tag, draft in drafts.items():
        draw = draws[tag]
        glyphs, prefixes, plain = (draft[name] for name in ("glyphs", "prefixes", "plaintext"))
        packet(tag, glyphs, prefixes, [low, high])
        controls = []
        more = {}
        if draw.get("fixed_comparison"):
            assert draft["m"] == 16
            packet(f"{tag}-fixed", glyphs, prefixes, 16)
        if use_controls and draw.get("controls"):
            _, w4_rows, sites = key("W4", draft["subseeds"]["bank"], draft["subseeds"]["W4"])
            assert sites == draft["sites"]
            w4 = encode(sites, draft["q"], w4_rows, plain)
            assert decrypt(w4, draft["q"], w4_rows, sites) == plain and prefix_lengths(w4) == opening
            pairs = supply_positions(glyphs)[:120]
            shuffled, attempts = shuffle_match(glyphs, pairs, opening, draft["subseeds"]["shuffle"])
            assert all(Counter(a) == Counter(b) and adjacent_count(a) == adjacent_count(b)
                       for a, b in zip(glyphs, shuffled, strict=True))
            more["shuffle_attempts"] = attempts
            controls.extend((("W4", w4, prefixes), ("shuffle", shuffled, prefixes)))
            if "wrong_crib_donor" in draw:
                donor = drafts[draw["wrong_crib_donor"]]["plaintext"]
                wrong = [wrong_prefix(line, other, k, A - 1)
                         for line, other in zip(plain, donor, strict=True)]
                wrong, _ = pattern(wrong, A - 1)
                assert prefixes != wrong and all((x == A - 1) == (y == A - 1)
                           for a, b in zip(prefixes, wrong, strict=True) for x, y in zip(a, b, strict=True))
                controls.append(("wrong-crib", glyphs, wrong))
        for kind, text, crib in controls:
            packet(f"{tag}-{kind}", text, crib, [low, high])
        records[tag] = dict(m=draft["m"], source_offsets=draft["offsets"],
                            answer=draft["answer"], edition=draw["edition"],
                            adjacent_equal_glyph_pairs=sum(map(adjacent_count, glyphs)), **more)
    return packet_paths, evaluator, records
