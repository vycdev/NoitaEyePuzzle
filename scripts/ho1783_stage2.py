"""Freeze and run the opened end-to-end bilingual practice pilot."""
from hashlib import sha256
import json
import re
import subprocess
import sys
from urllib.error import URLError
from urllib.request import urlopen
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, pin, read, verify, write
import ho1783_run as h
from nj1775_run import mirror, parse_body, tag_title

BOOKS = {
    "en": (766, "David Copperfield", "Charles Dickens", "English"),
    "fi": (13920, "Kevät ja takatalvi", "Juhani Aho", "Finnish"),
}
RECEIPTS = (
    "eyelike_1774/PROTOCOL", "noadj_1775/PROTOCOL", "layoutread_1776/PROTOCOL",
    "sealw4840_1777/STAGE0", "hiddenw4_1772/SEALED_PROTOCOL",
    "jointlayout_1778/FREEZE", "layoutv4w_1779/FREEZE", "layoutv4w_1779/PINS",
    "layoutw4_1780/BOOKS", "pairgap_1781/PROTOCOL", "divoff_1782/PROTOCOL",
)
TAGS = ("pilot-en", "pilot-fi", "pilot-en-letter-shuffle")
ORDER = (TAGS[2], TAGS[0], TAGS[1])
FREEZE = h.OUT / "FREEZE.json"


def seed(label):
    return int.from_bytes(sha256(f"HANDOFF_1783/{label}".encode()).digest()[:8], "big")


def book_records(value):
    if isinstance(value, list):
        for child in value:
            yield from book_records(child)
    if isinstance(value, dict):
        if "title" in value and ("id" in value or "gutenberg_id" in value):
            yield value
        else:
            for child in value.values():
                yield from book_records(child)


def sources():
    excluded = []
    receipts = []
    for item in RECEIPTS:
        folder, name = item.split("/")
        path = ROOT / f"results/{folder}_20261125/{name}.json"
        payload = h.git("show", f"{h.clock()['origin']}:{path.relative_to(ROOT)}")
        assert path.read_bytes() == payload
        excluded.extend(book_records(json.loads(payload)))
        receipts.append(pin(path))

    result = {}
    for label, (number, title, author, language) in BOOKS.items():
        path = h.WORK / "sources" / f"pg{number}.txt"
        catalogue = f"https://www.gutenberg.org/ebooks/{number}"
        failures = []
        urls = (mirror(number), f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                catalogue + ".txt.utf-8")
        for i, url in enumerate(urls):
            h.require_time(30)
            try:
                if i == 0 and path.exists():
                    data = path.read_bytes()
                else:
                    with urlopen(url, timeout=22) as stream:
                        data = stream.read(4_000_001)
                assert 1000 < len(data) <= 4_000_000
                raw = data.decode("utf-8-sig").replace("\r\n", "\n")
                header, body = parse_body(raw)
                assert len(body) >= 25_000
                metadata = header if header.strip() else raw[:8192]
                assert title.casefold() in metadata.casefold()
                field = re.search(r"^Language:\s*(\w+)", metadata, re.M | re.I)
                if field:
                    assert field[1].casefold() == language.casefold()
                    language_check = "Text header"
                else:
                    assert f"EBOOK {number} ***" in raw[:1024] and author.casefold() in metadata.casefold()
                    language_check = "Gutenberg catalog matched by ebook ID, title and author"
                path.write_bytes(data)
                break
            except (URLError, ValueError, AssertionError) as error:
                failures.append(f"{url}: {error!r}")
        else:
            raise OSError("; ".join(failures))
        book = dict(id=number, title=title, author=author, language=label, catalog=catalogue,
                    language_check=language_check,
                    raw=pin(path), fetch_url=url, normalized_sha256=sha256(body.encode()).hexdigest(),
                    normalized_chars=len(body))
        for old in excluded:
            old_id = old.get("id", old.get("gutenberg_id"))
            assert str(number) != str(old_id).split(":")[-1]
            assert tag_title(title) != tag_title(old["title"])
            source = old.get("raw", old.get("source", {}))
            if isinstance(source, dict):
                assert book["raw"]["sha256"] != source.get("sha256")
            for normalized in ("normalized_sha256", "space_fold_sha256"):
                assert book["normalized_sha256"] != old.get(normalized)
        result[label] = book
        excluded.append(book)
    return result, receipts


def publish(message, paths, deadline):
    args = [str(path.relative_to(ROOT)) for path in paths]
    assert not h.git("diff", "--cached", "--name-only")
    h.git("add", "--", *args)
    h.require_time()
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True, cwd=ROOT)
    h.git("diff", "--cached", "--check")
    h.git("commit", "-m", message)
    while awake() < deadline - 15:
        h.require_time()
        run = subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, capture_output=True,
                             text=True, timeout=max(1, min(90, deadline - awake() - 8)))
        if run.returncode == 0:
            return h.git("rev-parse", "HEAD").decode().strip()
        detail = run.stderr + run.stdout
        if not re.search(r"non-fast-forward|fetch first|rejected", detail, re.I):
            raise RuntimeError(detail)
        h.require_time()
        subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=ROOT, check=True,
                       timeout=max(1, min(90, deadline - awake() - 8)))
    raise TimeoutError("No time remained to publish the freeze")


def freeze(check, cuts, books, excluded):
    previous = read(h.OUT / "BUILDS.json")
    rule = dict(status="FROZEN_BEFORE_OPENED_DRAWS", cuts=cuts, stage1_finnish_prefix_layout=check,
                books=books, excluded=excluded, origin=h.clock()["origin"],
                layout_revision=h.LAYOUT_REV, layout_freeze=previous["layout_freeze"],
                reader_revision=h.READER_REV, reader_freeze=previous["reader_freeze"],
                local_code=[pin(ROOT / "scripts" / f"ho1783_{name}.py")
                            for name in ("run", "worker", "repair", "stage1", "stage2")],
                layout=dict(pick="Rank one, with unused sites completed by step 1778",
                            cases_receive_only_supplied_letters_and_matching_glyphs=True,
                            cpu_seconds=35),
                reader=dict(starts=19, cpu_seconds=1500, root_cpu_seconds=90,
                            root_policy="Stop on an unrestricted root contradiction",
                            source="Step 1779 with explicit sites; all work counts retained"),
                cases=TAGS, run_order=ORDER, seeds={tag: dict(
                    prose=seed(tag + "/prose"),
                    layout=[seed(f"{tag}/{i}/reader") for i in range(64)],
                    key=[seed(f"{tag}/{i}/key") for i in range(64)]) for tag in TAGS[:2]},
                null=dict(seed=seed(TAGS[2] + "/shuffle"),
                          rule="Shuffle letters within each English message. Keep ciphertext unchanged."),
                draw="First zero-double L1249 result from at most 64 complete layout/key draws.",
                grading="Exact forward, reverse and decoding replay under a legal key. Count used sites "
                        "up to one rotation. Record exact plaintext agreement and equivalence.",
                workers=1, stage_awake_seconds=4500, footprint_limit_bytes=5 << 30, disk_floor_bytes=6 << 30)
    write(FREEZE, rule)
    paths = [FREEZE, *(ROOT / spec["path"] for spec in rule["local_code"])]
    commit = publish("Freeze the 83-card layout-to-reader practice pipeline", paths, h.ACTIVE)
    assert h.git("show", f"{commit}:{FREEZE.relative_to(ROOT)}") == FREEZE.read_bytes()
    for spec in rule["local_code"]:
        verify(spec)
    h.checkpoint("FREEZE_PUSH", status="PUSHED_BEFORE_DRAW", freeze=pin(FREEZE), freeze_commit=commit)
    return rule, commit


def draw(rule):
    model = h.plants.source_practice(rule["books"])
    cases, receipts = {}, {}
    with patch.object(h.plants, "seed", seed):
        for tag, label in zip(TAGS[:2], ("en", "fi"), strict=True):
            packet, key, info = h.plants.draw(model, rule["books"][label], "L1249", "no-adjacent", tag)
            frozen = rule["seeds"][tag]
            i = info["attempts"] - 1
            assert (info["seed"], info["reader_seed"], info["key_seed"]) == (
                frozen["prose"], frozen["layout"][i], frozen["key"][i])
            cases[tag] = packet, key
            receipts[tag] = info
        en, _ = cases[TAGS[0]]
        cases[TAGS[2]] = h.plants.shuffled(en, TAGS[2]), None
        receipts[TAGS[2]] = dict(seed=rule["null"]["seed"])
    for tag, (packet, truth) in cases.items():
        source = h.WORK / "inputs" / f"{tag}.draw.json"
        write(source, packet)
        receipts[tag]["source"] = pin(source)
        if truth:
            answer = source.with_suffix(".truth.json")
            write(answer, truth)
            receipts[tag]["answer"] = pin(answer)
    h.checkpoint("PILOT_DRAWS", status="OPENED_AFTER_FREEZE_PUSH", cases=receipts)
    return cases


def pilot_case(tag, packet, truth, cuts):
    start = awake()
    layout, timing = h.layout_case(tag, packet, cuts)
    result = dict(layout=layout, layout_cpu_seconds=timing["cpu_seconds"], layout_timing=timing,
                  certified=False, exact_replay=False)
    if not layout or not layout["candidates"]:
        result.update(status=layout["status"] if layout else timing["status"], reader=None)
    else:
        bank = layout["candidates"][0]["sites"]
        if truth:
            grade = h.old_layout.layout_grade(packet, bank, packet["sites"])
            result["layout_grade"] = grade
            if cuts:
                prefix = {"crib": [row[:cut] for row, cut in zip(packet["crib"], cuts, strict=True)]}
                result["supplied_layout_grade"] = h.old_layout.layout_grade(prefix, bank, packet["sites"])
            rotated = h.plants.rotate_key(truth, grade["rotation"]) if grade["used_site_errors"] == 0 else None
        else:
            rotated = None
        reader_packet = packet | {"sites": bank}
        if cuts:
            reader_packet = h.mask(reader_packet, cuts)
        reader = h.run_reader(tag, reader_packet, rotated)
        if truth and reader["certified"] and "grade" not in reader:
            found = read(ROOT / reader["witness"]["path"])
            planted = h.plants.physical(packet, truth, "L1249")
            residuals = [[m, i, expected, actual] for m, (before, after) in enumerate(
                zip(truth["plaintext"], found["plaintext"], strict=True))
                for i, (expected, actual) in enumerate(zip(before, after, strict=True)) if expected != actual]
            correct = 1027 - len(residuals)
            reader["grade"] = dict(correct=correct, hidden_correct=correct - (sum(cuts) if cuts else 1027),
                                   qualifies=correct >= 1007, residuals=residuals, same_ciphertext=True,
                                   recovered=reader["replay"], planted=planted)
        result.update(reader=reader, status=reader["status"], certified=reader["certified"],
                      exact_replay=reader["certified"])
    result["cpu_seconds"] = result["layout_cpu_seconds"] + (result["reader"] or {}).get("cpu_seconds", 0)
    result["awake_seconds"] = awake() - start
    return result


def forecast(cases):
    en, fi, null = (cases.get(tag) for tag in TAGS)
    oracle = read(h.OUT / "STAGE0.json")["oracle"]
    proposals = [oracle["proposal_cpu_seconds"]]
    ratios = [1.0]
    for case in cases.values():
        if case.get("reader") and case["reader"]["starts"] == 19:
            proposals.append(case["reader"]["proposal_cpu_seconds"])
            ratios.append(case["awake_seconds"] / case["cpu_seconds"])
    budget = dict(two_worker_full_budget_seconds=2 * (35 + 90 + max(proposals) + 1500) * max(ratios),
                  full_budget_assumption="Two plants per worker at layout, root and reader caps, with the "
                                         "slowest observed complete proposal and observed contention ratio.")
    full = all(row and row["status"] not in {"AWAKE_LIMIT", "SESSION_LIMIT"} for row in (en, fi, null))
    if not full:
        return dict(status="BUDGET_ONLY", reason="At least one timed pilot case remained incomplete.", **budget)
    return dict(status="PROJECTED", two_workers=True,
                balanced_four_plant_wall_seconds=en["awake_seconds"] + fi["awake_seconds"],
                balanced_four_plant_two_control_wall_seconds=en["awake_seconds"] + fi["awake_seconds"]
                + null["awake_seconds"],
                assumptions="Each worker runs one English and one Finnish case, with one matched control "
                            "per worker in the six-case estimate. Uses measured single-worker time and "
                            "assumes comparable decks and no additional contention.", **budget)


def run():
    h.setup()
    assert read(h.OUT / "STAGE1.json")["status"] == "PASS"
    h.stage(2)
    check = read(h.OUT / "STAGE2_PREFIX_CHECK.json")
    if not check:
        packet, *_ = h.known_finnish()
        layout, timing = h.layout_case("fi-prefix-check", packet, h.CUTS)
        grade = (h.old_layout.layout_grade(packet, layout["candidates"][0]["sites"], packet["sites"])
                 if layout and layout["candidates"] else None)
        check = h.checkpoint("STAGE2_PREFIX_CHECK", status="PASS" if grade and grade["used_site_errors"] == 0
                             else "WHOLE_TEXT_FALLBACK", layout=layout, timing=timing, grade=grade)
    cuts = h.CUTS if check["status"] == "PASS" else None
    books, excluded = sources()
    rule, commit = freeze(check, cuts, books, excluded)
    cases = draw(rule)
    results = {}
    for tag in ORDER:
        if h.ACTIVE - awake() <= 12:
            break
        packet, truth = cases[tag]
        results[tag] = pilot_case(tag, packet, truth, cuts)
        h.checkpoint("PILOT_" + tag, **results[tag])
    projection = forecast(results)
    h.checkpoint("STAGE2", status="COMPLETE" if len(results) == len(cases) else "AWAKE_LIMIT",
                 freeze_commit=commit, supplied=sum(cuts) if cuts else 1027,
                 cases=results, projection=projection)


if __name__ == "__main__":
    run()
