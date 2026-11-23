"""Draw a fresh two-language practice panel in a separate evaluator process."""

from hashlib import sha256
from pathlib import Path
import re
import shutil
import sys

from he1699_run import (OUT, ROOT, WORK, Job, answer_path, input_info, pin, read, required,
                        shuffle_pair, supervise, target, write)

LABELS = ("en0", "en1", "fi0", "fi1")
SEED = 1699000000
CATALOGUE = ROOT / "generated/fg1605/sources"


def choose():
    from collections import defaultdict

    import gp1581_sources as catalogue
    import ro1475_sources as public
    import ss1691_packets as draw
    from hp1668_sources import norm
    from lt1696_sources import records

    prior = records()
    extra = (ROOT / "results/letters899_37_1696_20261123/SEALED_SOURCES.json",
             ROOT / "results/wholetext57_1694_20261123/FREEZE.json")
    prior.extend((pin(path), path.read_text()) for path in extra if path.is_file())
    metadata = [(spec["path"], " " + norm(re.sub(r"\\u([0-9a-fA-F]{4})",
                                                lambda m: chr(int(m[1], 16)), text)) + " ", text.casefold())
                for spec, text in prior]
    rejected = []
    public.WORK = draw.WORK = WORK
    public.CATALOG = CATALOGUE / "GUTINDEX.ALL"
    public.FI_ARCHIVE = CATALOGUE / "nlfcl-fi-vrt.zip"
    public.FI_MARKER = CATALOGUE / "nlfcl-fi-vrt.zip.md5"
    draw.prior_records = lambda: prior

    def fresh(identity, titles, forbidden_titles):
        normalized = {norm(title) for title in titles if len(norm(title)) >= 10}
        ids = [identity.casefold()]
        if identity.startswith("PG:"):
            number = identity.split(":")[1]
            ids += [f"pg{number}", f"pg-{number}", f"ebooks/{number}"]
        hits = [path for path, text, raw in metadata
                if any(x in raw for x in ids) or any(f" {title} " in text for title in normalized)]
        overlaps = sorted(normalized & forbidden_titles)
        if hits or overlaps:
            rejected.append(dict(id=identity, metadata_hits=hits, concurrent_menu_titles=overlaps))
            return False
        return True

    def rank(value):
        return sha256(f"1699:{value}".encode()).digest()

    def english():
        rows = public.catalog().values()
        local = {74781, 74785, 74788, 74789, 74790, 74783, 74786, 74791, 74792, 74793}
        blocked = {norm(title) for row in rows if 74000 <= row["id"] < 77500 or row["id"] in local
                   for title in (row["title"], row["subtitle"]) if len(norm(title)) >= 10}
        candidates = [row for row in rows if 77500 <= row["id"] <= 79750
                      and row["language"] == "english" and len(norm(row["title"]).split()) >= 3
                      and not public.NO_TITLE.search(norm(row["title"]))
                      and not re.search(r"[0-9;]", row["title"])]
        for row in sorted(candidates, key=lambda row: rank(row["id"])):
            if not fresh(f"PG:{row['id']}", (row["title"], row["subtitle"]), blocked):
                continue
            try:
                work = public.content(row, "1699")
            except ValueError as error:
                print(f"Skipping unavailable public English edition {row['id']}: {error}", flush=True)
                continue
            yield work | dict(language="en", aliases=[row["subtitle"]]), (ROOT / work["body"]["path"]).read_text()

    def finnish():
        rows = [row for row, size in catalogue.finnish_records()
                if row.get("lang") == "fin" and row.get("urn") and "," in row.get("author", "")
                and size >= 170_000 and len(norm(public.national_title(row))) >= 10
                and not public.NO_TITLE.search(norm(row["title"]))
                and not re.search(r"runoelma|näytelma|näytelmä|näytö|komedia|ooppera|tragedia",
                                  row["title"], re.I)]
        aliases = {row["urn"]: public.finnish_aliases(row, defaultdict(set))["title"] for row in rows}
        blocked = {norm(title) for row in rows if re.fullmatch(r"18\d\d|19[0-3]\d", row.get("year", ""))
                   for title in aliases[row["urn"]] if len(norm(title)) >= 10}
        candidates = [row for row in rows if re.fullmatch(r"19[4-6]\d|17\d\d", row.get("year", ""))]
        for row in sorted(candidates, key=lambda row: rank(row["urn"])):
            titles = aliases[row["urn"]]
            if not fresh(row["urn"], titles, blocked):
                continue
            try:
                work = public.finnish_content(row, "1699")
            except ValueError as error:
                print(f"Skipping unavailable public Finnish edition {row['urn']}: {error}", flush=True)
                continue
            yield work | dict(language="fi", aliases=titles), (ROOT / work["body"]["path"]).read_text()

    draw.public_english, draw.public_finnish = english, finnish
    destination = OUT / "SEALED_SOURCES.json"
    draw.select_sources(LABELS, destination)
    write(destination, dict(read(destination), metadata_rejections_before_extraction=rejected,
                           concurrent_scope="Disjoint from the step 1695 edition and year menus by "
                                            "catalogue ID and normalized titles. Its outputs stayed unopened.",
                           catalogue=list(map(pin, (public.CATALOG, public.FI_ARCHIVE, public.FI_MARKER)))))
    return read(destination)["works"]


def generate():
    import ss1691_packets as draw
    from cl1466_engine import load_case
    from ds1484_packets import graph
    from dt1568_prepare import CONTRACT, GEOMETRY
    from nj1606_common import CUTS_960, check_packet, mask, protected_positions, replay

    works = choose()
    draw.SEED, draw.LABELS = SEED, LABELS
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    protected = protected_positions()
    answers, nulls, proofs = {}, {}, {}
    for label, work in works.items():
        tag = f"sealed-{label}-960"
        full, answer, draw_info, provenance = draw.source_and_packet(label, work, 43, geometry, branches)
        plant = mask(full, CUTS_960)
        proofs[tag] = dict(draw=draw_info, physical=replay(plant, answer, "L1249"))
        path, _ = target(tag)
        write(path, plant)
        answer_file = answer_path(tag)
        write(answer_file, dict(answer, source=work["id"], provenance=provenance))
        answer_file.chmod(0o600)
        answers[tag] = pin(answer_file)
        null_path, _ = target(tag + "-shuffle")
        null, evidence = shuffle_pair(plant, CUTS_960, protected, draw_info["seeds"]["shuffle"])
        assert evidence["status"] == "EXACT_1696_RECIPE"
        check_packet(null, 43)
        write(null_path, null)
        assert graph(load_case(path).packet()) == graph(load_case(null_path).packet())
        nulls[tag] = evidence
    write(WORK / "tmp" / "sealed-commitments.json", dict(answers=answers, shuffles=nulls, checks=proofs,
          languages={f"sealed-{label}-960": work["language"] for label, work in works.items()},
          source_receipt=pin(OUT / "SEALED_SOURCES.json"), geometry=pin(ROOT / GEOMETRY),
          contract=pin(ROOT / CONTRACT), seeds=SEED))


def build_panel(end):
    from ds1484_packets import graph
    from cl1466_engine import load_case
    from he1699_run import TMP, export_job
    from h43_1607_packets import DOMAIN_FIELDS
    from nj1606_common import CUTS_960

    timings = dict(supervise([Job("sealed-source-draw", 900, (),
                                  "he1699_sources.py")], end))
    required(timings["sealed-source-draw"])
    manifest = read(TMP / "sealed-commitments.json")
    inputs = {}
    for name, timing in supervise([export_job(tag, language) for tag, language
                                    in manifest["languages"].items()], end):
        required(timing)
        timings[name] = timing
        tag = name.removeprefix("export-")
        language = manifest["languages"][tag]
        path, root = target(tag)
        case = load_case(path)
        raw = read(TMP / f"{tag}.export.json")
        reduced = {k: raw[k] for k in DOMAIN_FIELDS}
        assert reduced["status"] == "ROOT_COMPLETE" and reduced["root_consistent"]
        states, _, _ = graph(case.packet())
        assert len(reduced["root_domains"]) == (states + case.a)*case.n
        write(root, reduced)
        shuffle = tag + "-shuffle"
        shutil.copyfile(root, target(shuffle)[1])
        inputs[tag], inputs[shuffle] = input_info(tag, language), input_info(shuffle, language)
    manifest.update(inputs=inputs, cards=43, supplied=960, cuts=CUTS_960, evaluator_access="after decision commit")
    write(OUT / "SEALED_INPUTS.json", manifest)
    return manifest, timings


if __name__ == "__main__":
    generate()
