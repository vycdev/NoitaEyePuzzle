"""Drive the pinned W4 practice generator with a local, open master."""
from collections import Counter
from pathlib import Path
import sys

import gp1581_pack as pack
from fm1577_common import LENGTHS, awake, legal, read, replay, write
from gp1581_runtime import pin, same_bytes
from ws1584_runtime import OUT, ROOT, WORK

SIZES = (29, 33, 37, 43, 57, 83)
LANGUAGES = ("EN", "FI")
DEVELOPMENT = ROOT / "generated/gp1581/development"
PRIOR = ROOT / "results/w4gatepack_1581_20261122"
MASTER = OUT / "OPEN_MASTER.hex"


def books():
    reservation = read(PRIOR / "SOURCE_RESERVATION.json")
    open_works = {label: reservation["books"][label] for label in ("ENdev", "FIdev")}
    assert [b["title"].casefold() for b in open_works.values()] == ["the moral pirates", "puhetaito"]
    for book in open_works.values():
        path = ROOT / book["body"]["path"]
        assert path.is_relative_to(ROOT / "generated/gp1581/sources")
        assert same_bytes(pin(path), book["body"])
    return open_works


def plant(n, language, source, geo, ladder, master, deadline):
    """Prepare untied solver inputs plus the open physical replay fixture."""
    label = f"WS1584/{language}dev"
    plain, holes, trace = source
    cipher, q, rows, readers, draws = pack.root_key(label, "floor", n, plain, geo, master, deadline)
    tag = f"W4-{n}-{language}"
    packet = pack.packet_payload(tag, "plant", cipher, geo, n, "floor", ladder)
    key = dict(q=q, T=rows, plaintext=plain, sites=readers)
    query = pack.materialize(packet, plain, readers)
    assert [n * x // 27 for x in range(27)] == readers and not packet["copy_ties"]
    assert list(map(len, cipher)) == list(LENGTHS)
    assert all(legal(row, x, readers, "W4", n) for x, row in enumerate(rows))
    assert replay(query, key, "W4") == 9 and pack.distinct_adjacent(cipher)
    assert packet["openings"] == geo["opening_pairs"] and len(packet["openings"]) == 36
    copies = pack.copy_checks(geo, holes, plain, cipher, q, rows)

    protected = {tuple(c) for edge in geo["S3"]["fixed_background"] for c in edge}
    effective = [[0 if t < cut else -1 for t in range(length)]
                 for length, cut in zip(LENGTHS, ladder["899"], strict=True)]
    null_cipher, shuffle = pack.SOURCE["matched_null"](
        cipher, effective, protected, pack.seed(master, tag, "suffix-shuffle"))
    null = pack.packet_payload(tag + "-shuffle", "shuffle", null_cipher, geo, n, "floor", ladder)
    assert null["openings"] == packet["openings"] and pack.distinct_adjacent(null_cipher)
    for b, (old, new) in enumerate(zip(cipher, null_cipher, strict=True)):
        assert Counter(old) == Counter(new) and old != new
        assert all(old[t] == new[t] for t, v in enumerate(effective[b])
                   if v >= 0 or (b, t) in protected)
    null_query = pack.materialize(null, plain, readers)
    assert null_query["crib"] == query["crib"]  # All text supplied on both trials.
    files = {f"{tag}.packet.json": packet, f"{tag}-shuffle.packet.json": null,
             f"{tag}.json": query, f"{tag}-shuffle.json": null_query,
             f"{tag}.key.json": dict(key, source_draw=trace, key_draw=draws)}
    checks = dict(messages=9, letters=sum(LENGTHS), opening_lengths=len(packet["openings"]),
                  adjacent_repeats=0, legal_rows=len(rows), computed_windows=len(packet["computable_windows"]),
                  null_computed_windows=len(null["computable_windows"]), shuffle=shuffle, **copies)
    return files, checks


def generate(output, deadline):
    from secrets import token_hex

    import ctypes
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    if not MASTER.exists():
        MASTER.write_text(token_hex(32) + "\n")
    geo, branches = pack.read_geometry()
    ladder = pack.masks()
    work = WORK / "plants"
    manifests = {}
    open_works = books()
    for pass_number in range(2):
        master = bytes.fromhex(MASTER.read_text())
        assert len(master) == 32
        sources = {lang: pack.root_text(f"WS1584/{lang}dev", open_works[f"{lang}dev"],
                                        geo, branches, master, deadline)
                   for lang in LANGUAGES}
        for n in SIZES[1:]:
            for lang in LANGUAGES:
                pack.require_time(deadline)
                tag = f"W4-{n}-{lang}"
                files, checks = plant(n, lang, sources[lang], geo, ladder, master, deadline)
                if pass_number == 0:
                    for name, value in files.items():
                        write(work / name, value)
                    manifests[tag] = dict(checks, files=[pin(work / name) for name in files])
                else:
                    for name, value in files.items():
                        rebuild = WORK / "tmp" / name
                        write(rebuild, value)
                        assert rebuild.read_bytes() == (work / name).read_bytes(), name
                        rebuild.unlink()
                    assert all(manifests[tag][name] == val for name, val in checks.items())
                    manifests[tag]["byte_identical_files"] = len(files)
    write(output, dict(status="PASS", master=pin(MASTER), sources={k: dict(title=v["title"], body=v["body"])
                                                                  for k, v in open_works.items()},
                       plants=manifests))


def paths(n, lang):
    """Return the plant query, key and matched shuffle query."""
    if n == 29:
        tag = f"W4-29-{lang}dev-floor"
        work = ROOT / "generated/gp1581/runs"
        return work / f"{tag}.input.json", DEVELOPMENT / f"{tag}.answer.json", work / f"{tag}-shuffle.input.json"
    tag = f"W4-{n}-{lang}"
    work = WORK / "plants"
    return work / f"{tag}.json", work / f"{tag}.key.json", work / f"{tag}-shuffle.json"


if __name__ == "__main__":
    output, start, cap = sys.argv[1:]
    generate(Path(output), float(start) + float(cap))
