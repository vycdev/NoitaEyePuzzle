"""Draw Separator16 practice sheets with the frozen step 1966 source recipe."""
from collections import Counter
from hashlib import sha256
import json
from random import Random
import shutil

from cd1917_intake import encode
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, pin, read, verify
from jc1962_fresh import subseed
from jl1966_cases import pattern
from nj1775_model import bank
from nj1775_run import parse_body
from nj2009_clauses import obeys_n
from nj2009_intake import FRESH, LANE1, doubles
from nj2009_runtime import WORK
from ra1941_model import A, N, derangement, key
from ra1941_practice import shuffle_match, supply_positions, tokens
from sj1999_cases import get_book

SPACE = A - 1
IDENTITY = list(range(N))
ATTEMPTS = 1024
BOOK_SOURCES = {
    "mc": ROOT / "results/noadj_1775_20261125/PROTOCOL.json",
    "dev": ROOT / "results/eyelike_1774_20261125/PROTOCOL.json",
    "fresh": FRESH / "FREEZE.json",
}


def book_plan():
    sources = {}
    directory = WORK / "books"
    directory.mkdir(exist_ok=True)
    for phase, protocol in BOOK_SOURCES.items():
        for tag, original in read(protocol)["books"].items():
            spec = original["raw"]
            path = directory / f"pg{original['id']}.txt"
            if not path.exists():
                for root in (ROOT, LANE1):
                    archived = root / spec["path"]
                    if archived.exists():
                        verify(spec, archived)
                        shutil.copyfile(archived, path)
                        break
                else:
                    get_book(path, original["fetch_url"])
            verify(spec, path)
            encoding = original.get("encoding", "utf-8-sig")
            body = parse_body(path.read_text(encoding=encoding))[1]
            assert sha256(body.encode()).hexdigest() == original["normalized_sha256"]
            eid = f"{phase}-{tag.upper()}"
            sources[eid] = original | {"raw": pin(path), "encoding": encoding}
    assert len({b["id"] for b in sources.values()}) == len(sources)
    return sources


def prepared(plan, phase):
    frame = read(ROOT / verify(plan["frame"])["path"])["framing"]
    lengths, opening = frame["lengths"], list(map(tuple, frame["opening_pairs"]))
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    corpora = {}
    for tag, book in plan["books"].items():
        if not tag.startswith(phase + "-"):
            continue
        path = ROOT / verify(book["raw"])["path"]
        prose = parse_body(path.read_text(encoding=book["encoding"]))[1]
        assert sha256(prose.encode()).hexdigest() == book["normalized_sha256"]
        corpora[tag] = tokens(prose[len(prose) // 4:3 * len(prose) // 4])
    return lengths, opening, recipe["tree_source"], corpora


def draw_move(rng):
    return derangement(rng, rng.sample(range(N), 16))


def conditional_move(sites, rng, first):
    move = first
    for attempt in range(1, ATTEMPTS + 1):
        if obeys_n(sites, move):
            return move, attempt
        move = draw_move(rng)
    raise RuntimeError("N move sampler ran out of attempts")


def separator(sites, reset, move, plain):
    return encode(sites, reset, [IDENTITY] * SPACE + [move], plain)


def make_packet(glyphs, plain, depth):
    crib, _ = pattern([line[:depth] for line in plain], SPACE)
    return dict(n=N, reader_count=A, width=16, ciphertext=glyphs, pattern=crib)


def validate(glyphs, plain, lengths, opening, sites, reset, rows):
    assert list(map(len, glyphs)) == lengths
    assert prefix_lengths(glyphs) == prefix_lengths(plain) == opening
    assert not any(doubles(glyphs))
    assert decrypt(glyphs, reset, rows, sites) == plain


def synthetic_draws(plan, phase):
    lengths, opening, source, corpora = prepared(plan, phase)
    depth = 30 if phase == "dev" else 24
    packets, answers, records = {}, {}, {}
    for tag, spec in plan["draws"][phase].items():
        seed = spec["seed"]
        plain, offsets = source(corpora[spec["book"]], subseed(seed, "source"), "P")
        assert all(plain != a["plaintext"] for a in answers.values())
        sites = bank("no-adjacent", subseed(seed, "bank"))
        rng = Random(subseed(seed, "move"))
        reset = rng.sample(range(N), N)
        move, attempts = conditional_move(sites, rng, draw_move(rng))
        glyphs = separator(sites, reset, move, plain)
        validate(glyphs, plain, lengths, opening, sites, reset, [IDENTITY] * SPACE + [move])
        answers[tag] = dict(q=reset, sites=sites, separator_row=move, plaintext=plain)
        packets[tag] = make_packet(glyphs, plain, depth)
        answer_hash = sha256(json.dumps(answers[tag], sort_keys=True).encode()).hexdigest()
        records[tag] = dict(book=spec["book"], source_offsets=offsets, move_attempts=attempts,
                            answer_sha256=answer_hash, zero_doubles=True)
        if not spec.get("controls"):
            continue
        for i in range(1, ATTEMPTS + 1):
            _, rows, w4_sites = key("W4", subseed(seed, "bank"), subseed(seed, f"W4/{i}"))
            assert w4_sites == sites
            w4 = encode(sites, reset, rows, plain)
            if not any(doubles(w4)):
                break
        else:
            raise RuntimeError(f"No zero-double W4 control for {tag}")
        validate(w4, plain, lengths, opening, sites, reset, rows)
        records[tag]["w4_attempts"] = i
        shuffle, attempts = shuffle_match(glyphs, supply_positions(glyphs)[:120], opening,
                                          subseed(seed, "shuffle"))
        assert not any(doubles(shuffle))
        assert all(Counter(a) == Counter(b) for a, b in zip(glyphs, shuffle, strict=True))
        records[tag]["shuffle_attempts_by_message"] = attempts
        packets[tag + "-W4"] = make_packet(w4, plain, depth)
        packets[tag + "-shuffle"] = make_packet(shuffle, plain, depth)
    return packets, answers, records
