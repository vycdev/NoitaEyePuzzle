"""Draw fresh practice messages from the pinned public prose sources."""
from collections import Counter
from random import Random
import re
import unicodedata

from cr1413_common import opening, recipe
from cr1558_rules import direct_supports
from fm1577_common import LENGTHS, ROOT, draw_row, encrypt, read, replay, write
from fm1577_plants import shuffled
from lf1458_family import family
from sc1409_replay_io import pin
from wr1580_pins import WORK

ARCHIVE = ROOT / "results/decktext83_1568_20261121/STAGE0.json"
CONTRACT = ROOT / "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
CASES = ("en0", "fi0", "en1", "fi1")
SEEDS = {case: dict(text=1580100+i, branch=1580200+i, layout=1580300+i, key=1580400+i)
         for i, case in enumerate(CASES)}
SHUFFLE_SEED = 1580500


def cuts(numerator, denominator):
    portions = [divmod(n*numerator, denominator) for n in LENGTHS]
    whole = [count for count, _ in portions]
    order = sorted(range(len(whole)), key=lambda i: (-portions[i][1], i))
    spare = round(sum(LENGTHS)*numerator/denominator) - sum(whole)
    for i in order[:spare]:
        whole[i] += 1
    return tuple(whole)


PARTIAL_CUTS = cuts(15, 16)
SHUFFLE_CUTS = cuts(7, 8)


def layouts():
    return family(29, 27)


def source_body(lang, spec):
    path = WORK / "sources" / f"{lang}.txt"
    assert all(pin(path)[field] == spec[field] for field in ("bytes", "sha256"))
    body = unicodedata.normalize("NFKD", path.read_text().lower())
    body = "".join(c for c in body if not unicodedata.combining(c))
    body = re.sub("[^a-z]+", " ", body).strip()
    return [26 if c == " " else ord(c)-97 for c in body]


def free_windows(size, occupied):
    """Use disjoint 136-character windows outside all booked source spans."""
    m = max(LENGTHS)
    pos = 0
    windows = []
    for start in sorted(occupied) + [size]:
        windows.extend(range(pos, start-m+1, m))
        pos = max(pos, start+m)
    return windows


def tree_from_windows(env, corpus, seed, windows):
    """The 1568 P opening tree with fresh windows sampled without replacement."""
    rng = Random(seed)
    draws = []

    def fresh():
        off = windows.pop(rng.randrange(len(windows)))
        draws.append(off)
        return corpus[off:off+max(LENGTHS)]

    rows = [fresh()] * len(LENGTHS)
    for depth, children in env["NODES"]:
        parent = rows[children[0][0]][:]
        used = set()
        for child in children:
            row = parent[:depth] + fresh()[depth:]
            if row[depth] in used:
                row[depth] = rng.choice([x for x in range(27) if x not in used])
            used.add(row[depth])
            for body in child:
                rows[body] = row
    text = [row[:length] for row, length in zip(rows, LENGTHS, strict=True)]
    assert opening(text, env["PAIRS"], env["lcp"])
    return text, draws


def relpin(path):
    return pin(path.relative_to(ROOT))


def generate():
    history = read(ARCHIVE)
    bodies = {lang: source_body(lang, book["body"]) for lang, book in history["books"].items()}
    used = {lang: {off for label, old in history["plants"].items() if label.endswith("-"+lang)
                   for off in old["provenance"]["prose_draw_offsets"]}
            for lang in bodies}
    windows = {lang: free_windows(len(corpus), used[lang]) for lang, corpus in bodies.items()}
    choices = [layout for layout in layouts() if layout["id"] != "floor-00"]
    assert len(choices) == 81 and all(len(set(row["readers"])) == 27 for row in choices)
    geometry = recipe()["geometry"]()
    historical_s3 = geometry["S3"]
    branches = read(CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940 and tuple(geometry["lengths"]) == LENGTHS
    packets, grades = {}, {}
    for case in CASES:
        lang, seeds = case[:2], SEEDS[case]
        env = recipe()
        edits = Random(seeds["branch"]).choice(branches)
        edited = set(map(tuple, edits))
        preserved = [pair for pair in direct_supports(historical_s3["windows"])
                     if not edited.intersection(pair)]
        s3 = historical_s3 | dict(edit_cells=edits, retained_copy_equalities=preserved)
        env["geometry"] = lambda: geometry | {"S3": s3}
        env["tree_source"] = lambda c, s, model: tree_from_windows(env, c, s, windows[lang])
        text, provenance = env["source"](bodies[lang], seeds["text"], "P")
        assert all(abs(off-old) >= max(LENGTHS)
                   for off in provenance["prose_draw_offsets"] for old in used[lang])
        used[lang].update(provenance["prose_draw_offsets"])
        layout = Random(seeds["layout"]).choice(choices)
        rng = Random(seeds["key"])
        q = rng.sample(range(29), 29)
        rows = [draw_row(rng, 29, "W4") for _ in range(27)]
        cipher = encrypt(text, q, rows, layout["readers"])
        assert opening(cipher, geometry["opening_pairs"], env["lcp"])
        packet = dict(n=29, a=27, names=[], moves=[], ciphertext=cipher, crib=text,
                      lm="-", source_model="-")
        key = dict(q=q, T=rows, plaintext=text, layout=layout["id"], readers=layout["readers"])
        assert replay(packet | {"sites": layout["readers"]}, key, "W4") == 9
        packs = WORK / "inputs" / f"{case}.json"
        answer = WORK / "answers" / f"{case}.json"
        write(packs, packet)
        write(answer, key)
        if case == "en0":
            write(WORK / "inputs/pilot_layout.json", {"layout": layout["id"]})
        packets[case] = packet
        grades[case] = dict(seeds=seeds, source=provenance, packet=relpin(packs),
                            answer=relpin(answer), roundtrip_messages=9, characters=1027)

    parent = packets["en0"]
    openings = tuple(max(depth for x, y, depth in geometry["opening_pairs"] if i in (x, y))
                     for i in range(len(LENGTHS)))
    assert all(c < s for c, s in zip(openings, SHUFFLE_CUTS, strict=True))
    shuffled_cipher = shuffled(parent["ciphertext"], SHUFFLE_CUTS, SHUFFLE_SEED)
    assert all(Counter(x) == Counter(y) and x != y
               for x, y in zip(shuffled_cipher, parent["ciphertext"], strict=True))
    null_path = WORK / "inputs/null.json"
    write(null_path, parent | {"ciphertext": shuffled_cipher})
    split_path = WORK / "inputs/split.json"
    write(split_path, dict(known_prefix=list(PARTIAL_CUTS),
                           hidden_suffix=[n-cut for n, cut in zip(LENGTHS, PARTIAL_CUTS, strict=True)]))
    return dict(cases=grades, split=relpin(split_path), null=dict(packet=relpin(null_path),
                seed=SHUFFLE_SEED, parent="en0", cuts=SHUFFLE_CUTS,
                changed=sum(a != b for row, alt in zip(parent["ciphertext"], shuffled_cipher, strict=True)
                            for a, b in zip(row, alt, strict=True))))
