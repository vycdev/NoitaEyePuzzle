"""Build fresh synthetic practice packets with the pinned 1668 source and shuffle law."""
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from random import Random
import re
import sys

from cl1466_engine import LayoutCase, load_case
from cr1413_common import opening, recipe
from cr1558_rules import direct_supports
from ds1484_packets import graph
from dt1568_prepare import CONTRACT, GEOMETRY, audit_root, make_context, source_corpus
from fm1577_common import encrypt
from h43_1607_packets import DOMAIN_FIELDS, shuffle_checks
from hp1668_sources import norm, normalized_body
from nj1606_common import CUTS_960, check_packet, mask, protected_positions, replay, shuffle
from sp1665_search import prefix_case
from px1695_runtime import (ASSETS, EVALUATOR, OUT, ROOT, TMP, WORK, awake, child, inputs,
                            pin, read, success, verify, write)

LANE1 = ROOT.with_name("NoitaEyePuzzle")

LABELS = ("pilot-en-new", "en0", "en1", "fi0", "fi1")
SEED = 1695000000
PREVIOUS = (
    "results/split43_1665_20261123/STAGE0.json",
    "results/split43_1665_20261123/FREEZE.json",
    "results/hidden43fi_1607_20261122/STAGE0.json",
    "results/decktext83_1568_20261121/STAGE0.json",
    "results/nextjob33_1606_20261122/INPUTS.json",
    "results/sealed37_1668_20261123/SOURCES.json",
    "results/sealed37_1668_20261123/PACKETS.json",
    "results/smoothseed37_1686_20261123/STAGE0.json",
    "results/smoothseed37_1686_20261123/SEALED_INPUTS.json",
    "results/anneal37_1680_20261123/STAGE0.json",
    "results/smoothseed43_1691_20261123/PILOT_SOURCES.json",
    "results/smoothseed43_1691_20261123/SEALED37_SOURCES.json",
    "results/smoothseed43_1691_20261123/STAGE0.json",
)
CATALOG = LANE1 / "generated/fg1605/sources"
LOCAL_BOOKS = ROOT / "generated/eg1279/books"


def public_english():
    from ro1475_sources import content, catalog, NO_TITLE
    import ro1475_sources as public

    # A deterministic local menu precedes the public catalogue fallback.
    for number in (74781, 74785, 74788, 74789, 74790, 74783, 74786, 74791, 74792, 74793):
        raw = LOCAL_BOOKS / f"PG{number}.txt"
        if not raw.exists():
            continue
        data = raw.read_text(encoding="utf-8-sig")
        start, end = (re.search(rf"^\*\*\*\s*{mark} OF [^\n]+", data, re.I | re.M)
                      for mark in ("START", "END"))
        if not start or not end or start.end() >= end.start():
            continue
        header = data[:start.start()]
        fields = {field.lower(): match[1].strip() for field in ("Title", "Author", "Language")
                  if (match := re.search(rf"^{field}:[ \t]*(.+)$", header, re.M | re.I))}
        if fields.get("language", "").lower() != "english" or not fields.get("title"):
            continue
        aliases = re.findall(r"^(?:Alternate title|Alternative title|Other title|Subtitle):[ \t]*(.+)$",
                             header, re.M | re.I)
        yield dict(id=f"PG:{number}", title=fields["title"], author=fields.get("author", ""),
                   aliases=aliases, language="en", raw=pin(raw),
                   edition_url=f"https://www.gutenberg.org/ebooks/{number}"), data[start.end():end.start()]

    public.WORK = WORK
    public.CATALOG = CATALOG / "GUTINDEX.ALL"
    candidates = sorted((row for row in catalog().values()
                         if 74000 <= row["id"] < 77500 and row["language"] == "english"
                         and len(norm(row["title"]).split()) >= 3 and not NO_TITLE.search(norm(row["title"]))
                         and not re.search(r"[0-9;]", row["title"])),
                        key=lambda row: sha256(f"1695:{row['id']}".encode()).digest())
    for row in candidates[:24]:
        try:
            work = content(row, "1695")
        except ValueError as exc:
            print(f"Public Gutenberg text {row['id']} unavailable: {exc}", flush=True)
            continue
        yield work | dict(language="en", aliases=[row["subtitle"]]), (ROOT / work["body"]["path"]).read_text()


def public_finnish():
    import gp1581_sources as catalogue

    public = catalogue.public
    public.WORK = WORK
    public.FI_ARCHIVE = CATALOG / "nlfcl-fi-vrt.zip"
    public.FI_MARKER = CATALOG / "nlfcl-fi-vrt.zip.md5"
    candidates = sorted((row for row, size in catalogue.finnish_records()
                         if row.get("lang") == "fin" and row.get("urn") and "," in row.get("author", "")
                         and size >= 170_000 and re.fullmatch(r"18\d\d|19[0-3]\d", row.get("year", ""))
                         and len(norm(public.national_title(row))) >= 10
                         and not public.NO_TITLE.search(norm(row["title"]))
                         and not re.search(r"runoelma|näytelma|näytö|komedia|ooppera|tragedia", row["title"], re.I)),
                        key=lambda row: sha256(f"1695:{row['urn']}".encode()).digest())
    for row in candidates:
        try:
            work = public.finnish_content(row, "1695")
        except ValueError as exc:
            print(f"Public Finnish edition {row['id']} unavailable: {exc}", flush=True)
            continue
        aliases = public.finnish_aliases(row, catalogue.defaultdict(set))["title"]
        yield work | dict(language="fi", aliases=aliases), (ROOT / work["body"]["path"]).read_text()


def prior_records():
    """Read only explicitly named synthetic source and packet receipts."""
    paths = [ROOT / name for name in PREVIOUS]
    pilot_sources = OUT / "PILOT_SOURCES.json"
    if pilot_sources.exists():
        paths.append(pilot_sources)
    records = []
    for path in paths:
        if path.exists():
            records.append((pin(path), path.read_text()))
    return records


def select_sources(labels, destination):
    records = prior_records()
    hashes = {digest for _, data in records for digest in re.findall(r"\b[0-9a-f]{64}\b", data)}
    texts = [(row["path"], " " + norm(re.sub(r"\\u([0-9a-fA-F]{4})",
                                             lambda match: chr(int(match[1], 16)), data)) + " ",
              data.casefold()) for row, data in records]
    rejected, works = [], {}
    for lang, factory in (("en", public_english), ("fi", public_finnish)):
        wanted = iter(label for label in labels if label.startswith(lang) or (lang, label) == ("en", "pilot-en-new"))
        label = next(wanted, None)
        if label is None:
            continue
        for work, body in factory():
            normal = normalized_body(body)
            if len(normal) < 25000:
                continue
            identity = work["id"].casefold()
            ids = [identity]
            if lang == "en":
                number = identity.split(":")[1]
                ids += [f"pg{number}", f"pg-{number}", f"ebooks/{number}"]
            bodies = {sha256(normal.encode()).hexdigest(), sha256(body.encode()).hexdigest(),
                      work["raw"]["sha256"]}
            titles = {norm(title) for title in (work["title"], *work["aliases"]) if len(norm(title)) >= 10}
            hits = [path for path, normalized, raw in texts
                    if any(item in raw for item in ids) or any(f" {title} " in normalized for title in titles)]
            duplicate = any(w["id"].casefold() == identity or w["normalized_body_sha256"] in bodies
                            or norm(w["title"]) in titles for w in works.values())
            if hits or bodies & hashes or duplicate:
                rejected.append(dict(id=work["id"], metadata_hits=hits, hash_hits=sorted(bodies & hashes),
                                     duplicate=duplicate))
                continue
            target = WORK / "sources" / f"{label}.txt"
            target.write_text(body, encoding="utf-8")
            works[label] = work | dict(body=pin(target), normalized_body_sha256=sha256(normal.encode()).hexdigest())
            label = next(wanted, None)
            if label is None:
                break
        if label is not None:
            raise ValueError(f"No eligible public {lang} edition for {label}")
    assert set(works) == set(labels)
    write(destination, dict(works=works, rejected=rejected, source_metadata=[row for row, _ in records]))


def source_and_packet(label, work, cards, geometry, branches):
    offset = LABELS.index(label) * 100
    seeds = {name: SEED + offset + j for j, name in enumerate(("text", "key", "branch", "shuffle"))}
    branch = Random(seeds["branch"]).randrange(len(branches))
    edits = branches[branch]
    removed = set(map(tuple, edits))
    keep = [pair for pair in direct_supports(geometry["S3"]["windows"]) if not removed.intersection(pair)]
    env = recipe()
    env["geometry"] = lambda: dict(geometry, S3=dict(geometry["S3"], edit_cells=edits,
                                                    retained_copy_equalities=keep))
    text, provenance = env["source"](source_corpus(dict(body=verify(work["body"]))), seeds["text"], "P")
    readers = [cards * x // 27 for x in range(27)]
    ring = make_context(readers)
    key, retries = ring["keygen"](seeds["key"], cards)
    key["plaintext"] = text
    cipher = ring["encrypt"](text, key, cards)
    assert cipher == encrypt(text, key["q"], key["T"], readers)
    assert opening(cipher, geometry["opening_pairs"], env["lcp"])
    assert all(x != y for body in cipher for x, y in zip(body, body[1:]))
    packet = asdict(LayoutCase(cards, 27, {}, {0: list(range(cards))}, cipher, text, "-", "-", readers))
    for field in ("names", "moves"):
        packet[field] = list(packet[field].items())
    check_packet(packet, cards)
    return packet, key, dict(seeds=seeds, branch=branch, rejected_row_draws=sum(retries) - len(retries)), provenance


def answer_path(tag):
    return EVALUATOR / f"{tag}.answer.json"


def make_input(label, work, cards, geometry, branches, end, matched):
    from cs1464_engine import prefix_packet

    tag = f"{cards}-{label}-960"
    packet, answer, draw, provenance = source_and_packet(label, work, cards, geometry, branches)
    protected = protected_positions()
    assert len(protected) == 185
    assert sum(CUTS_960) == 960 and all(0 < cut < len(body) for cut, body in
                                       zip(CUTS_960, packet["crib"], strict=True))
    plant = mask(packet, CUTS_960)
    physical = replay(plant, answer, "L1249")
    path, root = inputs(tag)
    assert not path.exists() and not answer_path(tag).exists(), tag
    write(path, plant)
    response = answer_path(tag)
    write(response, answer | dict(source=work["id"], provenance=provenance))
    response.chmod(0o600)

    case = load_case(path)
    case.lm = str(ASSETS / f"lm_{work['language']}.bin")
    case.source_model = str(ASSETS / f"S_{work['language']}.bin")
    prefix = TMP / f"{tag}.prefix.txt"
    export = TMP / f"{tag}.export.json"
    prefix_packet(case, prefix, 90)
    timing = child("nj1606_prepare.py", ("--export", ASSETS / "root_export", prefix, export),
                   f"export-{tag}", min(100, end - awake()))
    success(timing)
    raw = read(export)
    reduced = {k: raw[k] for k in DOMAIN_FIELDS}
    root_check = audit_root(reduced, prefix_case(case), answer)
    write(root, reduced)

    rows = {tag: dict(packet=pin(path), root=pin(root), source=work["id"], language=work["language"])}
    if matched:
        null, evidence = shuffle(plant, CUTS_960, protected, draw["seeds"]["shuffle"])
        changed = shuffle_checks(plant, null, CUTS_960, protected, evidence)
        null_path, null_root = inputs(f"{tag}-shuffle")
        write(null_path, null)
        check_packet(null, cards)
        assert graph(load_case(path).packet()) == graph(load_case(null_path).packet())
        null_root.hardlink_to(root)
        rows[f"{tag}-shuffle"] = dict(packet=pin(null_path), root=pin(null_root), language=work["language"],
                                      shuffle=dict(seed=draw["seeds"]["shuffle"], protected=len(protected),
                                                   changed=changed, messages=evidence))
    return rows, pin(response), dict(physical=physical, domains=root_check, draw=draw, export_timing=timing)


def build(cards, source_file, output, deadline, matched):
    sources = read(source_file)
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    rows, commitments, checks = {}, {}, {}
    for label, work in sources["works"].items():
        new, answer, check = make_input(label, work, cards, geometry, branches, deadline, matched)
        tag = f"{cards}-{label}-960"
        rows.update(new)
        commitments[tag], checks[tag] = answer, check
    write(output, dict(inputs=rows, answer_commitments=commitments, controls=checks, cards=cards,
                       supplied=960, cuts=CUTS_960, sources=pin(source_file)))


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "sources":
        destination, *labels = args
        select_sources(labels, Path(destination))
    elif mode == "build":
        cards, source, destination, end, matched = args
        build(int(cards), Path(source), Path(destination), float(end), matched == "yes")
    else:
        raise ValueError(mode)
