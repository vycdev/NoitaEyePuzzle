"""Verify the archived Finnish practice packet and audit fresh Finnish editions."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import re
from resource import RUSAGE_CHILDREN, getrusage
from subprocess import PIPE, Popen
from tempfile import TemporaryFile
from time import process_time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from ml1870_data import OUT as ARCHIVE, draw, git_bytes, practice
from ml1870_run import READER_FREEZE, READER_REVISION
from rc1879_moves import key_grade
from se1731_panel import confirm_pushed, git
import sw1791_floor

OUT = ROOT / "results/finpanel_1885_20261127"
WORK = OUT / "generated"
CASES = ("P", "S1", "S2", "S3", "S4")
ORDER = CASES + ("shuffle",)
FIRST_UTC = "2026-11-27T00:39:47+00:00"
LIMIT = 12600
SUPPLY = 600
CANDIDATES = (
    (50946, "Erämaan kansaa", "Juho Koskimaa"),
    (43798, "Haaksirikkoiset", "Kyösti Wilkuna"),
    (48660, "Kirkonlämmittäjä", "Arvi Järventaus"),
    (57209, "Tähtien alla", "Maila Talvio"),
    (74752, "Suurten metsien salasta", "Simo Eronen"),
    (74311, "Jälleennäkeminen", "Juho Hoikkanen"),
    (71809, "Viimeinen matka", "Konrad Lehtimäki"),
    (75611, "Helin kesä", "Eva Hirn"),
    (73327, "Häviävää Helsinkiä", "Toivo Tarvas"),
    (41494, "Aikakausien vaihteessa", "Kyösti Wilkuna"),
    (58742, "Esko Virtalan esittämiä kertomuksia", "Edvin Calamnius"),
    (26141, "Iltapuhteeksi 1", "Santeri Ivalo"),
    (78667, "Tuomas Vitikka", "Eino Leino"),
    (73935, "Piimälasku ja kokkelpiimee", "Kaarlo Hemmo"),
    (52688, "Martva I", "Maiju Lassila"),
    (52294, "Harhama III", "Maiju Lassila"),
    (76230, "Ooperin Epo", "Viktor Ahlqvist"),
    (79289, "Sirkus ja pyhimys", "Joel Lehtonen"),
    (74760, "Aurelia", "Hilda Huntuvuori"),
    (14161, "Koskenlaskijan morsian", "Väinö Kataja"),
    (54890, "Nuoren miehen kädestä", "Ilmari Kianto"),
    (53469, "Leeni", "Hilda Tihlä"),
    (79301, "Sorron lapset", "Joel Lehtonen"),
    (79199, "Syylliset ja syyttömät", "Lauri Haarla"),
    (79167, "Yösalo", "Jalmari Hahl"),
)
SOURCE_METADATA = re.compile(
    r"source|book|corpus|protocol|freeze|frozen|reservation|allowlist|manifest|precheck|"
    r"stage[01]|intake|inputs|language|register|reproduce|audit", re.I
)
CATALOGUE_1083 = "results/starprop_1083_20261105/RESERVATIONS1083.json"
USAGE_1083 = "results/starprop_1083_20261105/SOURCE_USAGE1083.json"


def receipt(tag):
    return OUT / f"fp1885_{tag}.json"


def start():
    OUT.mkdir(parents=True, exist_ok=True)
    if not receipt("start").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(FIRST_UTC)).total_seconds()
        write(receipt("start"), dict(start_utc=FIRST_UTC, start_awake=awake() - elapsed,
                                    clock="CLOCK_UPTIME_RAW", hard_awake_seconds=LIMIT))


def remaining():
    return read(receipt("start"))["start_awake"] + LIMIT - awake()


def checkpoint(tag, **details):
    row = dict(utc=utc(), awake_seconds=round(LIMIT - remaining(), 3),
               remaining_awake_seconds=round(remaining(), 3), **details)
    write(receipt(tag), row)
    print(tag, details.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(tag):
    if remaining() <= 180:
        raise TimeoutError("Awake reserve reached")
    checkpoint(f"{tag}_start", status="RUNNING", free_bytes=free_disk())


def canonical(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def ledger_check():
    ledger, research = ROOT / "notes/IDEAS.md", ROOT / "data/research-map.json"
    nearby = []
    exact = []
    for path in (ledger, research):
        text = path.read_text()
        for marker in re.finditer(r"(?i)\b(?:L1249|5abe84da8)\b", text):
            window = text[max(0, marker.start() - 460):marker.end() + 460]
            if all(re.search(pattern, window, re.I) for pattern in
                   (r"finnish|\bFI[01]\b", r"\b600\b", r"sealed|fresh")):
                nearby.append([str(path.relative_to(ROOT)), text.count("\n", 0, marker.start()) + 1])
        exact.extend(line for line in text.splitlines()
                     if re.search(r"finpanel_1885|finpanel-1885|FINPANEL_20261127", line))
    return dict(ledger=pin(ledger), research_map=pin(research), candidate_locations=nearby,
                matching_panel_rows=exact,
                comparison="1870 L1249 had a fresh bilingual stage closed; 1879/1880 reused "
                           "the opened practice cases; 1024 was a different relation cipher.",
                pending_handoffs={step: f"Already folded in step 1882: step {step}"
                                  for step in (1881, 1883)
                                  if f"Folded in step 1882 · notes/pending/step{step}_IDEAS_ROWS.md"
                                  in ledger.read_text()})


def precheck():
    archive = read(ARCHIVE / "FREEZE.json")
    assert confirm_pushed(READER_FREEZE) == archive["reader"] == READER_REVISION
    code = {item["path"]: item for item in archive["code"] + archive["generators"]}
    for item in read(READER_FREEZE)["code"] + read(READER_FREEZE)["inherited_code"]:
        assert code.get(item["path"], item) == item
        code[item["path"]] = item
    for item in read(ARCHIVE / "STAGE0.json")["generators"]:
        code.setdefault(item["path"], item)
    history = [read(ARCHIVE / "PILOT_INPUTS_600.json"), read(ARCHIVE / "SOURCES.json")]
    controls, sources = history
    fi = controls["cases"]["fi0"]
    source = sources["sources"]["fi0"]
    packet, answer, details = draw(practice({"fi0": source}), source,
                                   controls["seeds"]["fi0"], SUPPLY)
    for value, spec in [(packet, fi["packet"]), (answer, fi["answer"])]:
        encoded = canonical(value)
        assert len(encoded) == spec["bytes"] and sha256(encoded).hexdigest() == spec["sha256"]
        assert (ROOT / spec["path"]).read_bytes() == encoded
    grade = key_grade(packet, answer, answer)
    assert grade["status"] == "exact key" and grade["replay"] == details["replay"]
    assert grade["replay"]["messages"] == 9 and grade["correct_letters"] == 1027
    assets = {item["path"]: item for item in archive["assets"]}
    evidence = [ARCHIVE / name for name in ("FREEZE.json", "SOURCES.json", "PILOT_INPUTS_600.json")]
    evidence += [
        ROOT / "results/recall_1879_20261126/rc1879_freeze.json",
        ROOT / "results/recall_1879_20261126/rc1879_stage1.json",
        ROOT / "results/jointrel_1880_20261126/jr1880_freeze1.json",
        ROOT / "results/jointrel_1880_20261126/jr1880_stage1_fi0.json",
    ]
    return dict(fi0_seed=controls["seeds"]["fi0"], packet=fi["packet"], known_key=fi["answer"],
                round_trip=grade, freeze_commit=confirm_pushed(ARCHIVE / "FREEZE.json"),
                code=[verify(item) for item in code.values()],
                assets=[verify(item) for item in assets.values()],
                evidence=[pin(path) for path in evidence], reader_freeze=pin(READER_FREEZE),
                framing=verify(archive["framing"]), baseline=verify(archive["baseline"]))


def source_paths(revision):
    paths = git_bytes("ls-tree", "-r", "--name-only", revision, "--",
                      "notes/", "scripts/", "results/", "data/reference_texts/").decode().splitlines()
    return [path for path in paths if not re.search(r"(^|/)(scratch|raw|truth|evaluator|generated)(/|$)|private",
                                                   path, re.I)
            and (path.startswith(("notes/", "scripts/")) or
                 (SOURCE_METADATA.search(path.rsplit("/", 1)[-1])
                  and path.endswith((".md", ".json", ".txt", ".py", ".tsv", ".csv"))))]


def matches_by_book(revision, paths, books, sources=None):
    matches = {number: [] for number, *_ in books}
    if not books:
        return matches
    terms = {}
    for number, title, _ in books:
        title_pattern = re.escape(title.casefold()).replace(r"\ ", r"\s+")
        forms = [rf"(?:\bpg[\s_-]*|/(?:ebooks|epub|files)/){number}(?!\d)",
                 rf"/{number}/{number}(?:-|\.)",
                 rf'"(?:id|ebook|book|book_id|gutenberg_id|work)"\s*:\s*"?{number}(?!\d)',
                 rf"\(\s*{number}\s*,\s*['\"]"]
        digests = ()
        if sources is not None:
            source = sources[number]
            digests = (source["raw"]["sha256"], source["normalized_sha256"])
        terms[number] = (title.casefold(), re.compile(title_pattern), re.compile("|".join(forms)), digests)
    with TemporaryFile(dir=WORK) as requests:
        requests.write("".join(f"{revision}:{path}\n" for path in paths).encode())
        requests.seek(0)
        with Popen(["git", "-c", "pack.threads=1", "cat-file", "--batch"],
                   cwd=ROOT, stdin=requests, stdout=PIPE) as blobs:
            try:
                for path in paths:
                    _, kind, size = blobs.stdout.readline().split()
                    assert kind == b"blob"
                    data = blobs.stdout.read(int(size)).decode("utf-8", errors="replace").casefold()
                    assert blobs.stdout.read(1) == b"\n"
                    for number, (title, title_query, id_query, digests) in terms.items():
                        if (title in data or (title.split()[0] in data and title_query.search(data))
                                or (str(number) in data and id_query.search(data))
                                or any(digest in data for digest in digests)):
                            matches[number].append(path)
            except BaseException:
                blobs.terminate()
                raise
            assert blobs.wait() == 0
    return matches


def audit():
    git("fetch", "origin", "main")
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    paths = source_paths(revision)
    scan = WORK / "fp1885_source_id_scan.json"
    cached = read(scan)
    if cached and {int(n) for n in cached["matches"]} == {
            number for number, *_ in CANDIDATES}:
        initial = {int(number): hits for number, hits in cached["matches"].items()}
        if cached["revision"] != revision:
            changed = set(git_bytes("diff", "--no-renames", "--name-only",
                                    cached["revision"], revision).decode().splitlines())
            delta = matches_by_book(revision, [path for path in paths if path in changed], CANDIDATES)
            initial = {number: [path for path in hits if path not in changed] + delta[number]
                       for number, hits in initial.items()}
    else:
        initial = matches_by_book(revision, paths, CANDIDATES)
    write(scan, dict(revision=revision, matches=initial))
    # Step 1083's 3,030 Finnish catalogue reservations precede all plants.
    # Its separate use ledger records actual allocated books, even prefetched ones.
    catalogue = json.loads(git_bytes("show", f"{revision}:{CATALOGUE_1083}"))
    usage = json.loads(git_bytes("show", f"{revision}:{USAGE_1083}"))
    reserved_only = set(catalogue["finnish_reserved_ids"]) - set(usage["used_ids"])

    def usage_matches(hits):
        return {number: [path for path in locations
                         if path != CATALOGUE_1083 or number not in reserved_only]
                for number, locations in hits.items()}

    prior_use = usage_matches(initial)
    print("Source ID/title scan:", len(paths), "records,",
          [number for number, *_ in CANDIDATES if not prior_use[number]], "candidate editions", flush=True)
    (WORK / "sources").mkdir(parents=True, exist_ok=True)
    fetched, unavailable = {}, {}
    with patch.object(sw1791_floor, "WORK", WORK):
        for number, title, author in CANDIDATES:
            if prior_use[number]:
                continue
            if remaining() <= 180:
                raise TimeoutError("Awake reserve reached during public-source audit")
            try:
                fetched[number] = sw1791_floor.fetch_book((number, title, author, "Finnish"))
                print("Fetched Finnish edition", number, flush=True)
            except OSError as error:
                unavailable[number] = str(error)
            if len(fetched) == len(CASES) + 1:
                break
    examined = [candidate for candidate in CANDIDATES if candidate[0] in fetched]
    pinned_matches = matches_by_book(revision, paths, examined, fetched)
    confirmed_use = usage_matches(pinned_matches)
    eligible = [number for number, *_ in examined if not confirmed_use[number]]
    assert len(eligible) >= len(CASES), (pinned_matches, unavailable)
    selected = dict(zip(CASES, (fetched[number] for number in eligible[:len(CASES)]), strict=True))
    assert len({book["normalized_sha256"] for book in selected.values()}) == len(CASES)
    return checkpoint("sources", status="FIVE_UNUSED_EDITIONS", revision=revision,
                      compared_paths=len(paths), selected=selected, unavailable=unavailable,
                      initial_matches=initial, fetched_matches=pinned_matches,
                      selected_actual_use_matches={number: confirmed_use[number]
                                                   for number in eligible[:len(CASES)]},
                      reservation_check=dict(catalogue=pin(ROOT / CATALOGUE_1083),
                                             use_ledger=pin(ROOT / USAGE_1083),
                                             finnish_reservations=len(catalogue["finnish_reserved_ids"]),
                                             allocated_books=len(usage["used_ids"]),
                                             reserved_only=[n for n in eligible if n in reserved_only]),
                      fields=["edition ID", "title", "raw SHA-256", "normalized SHA-256"],
                      scope="Tracked research notes, code and source/protocol metadata from earlier steps; "
                            "no private, truth, evaluator or raw directories. Unrecorded use is unobservable.")


def stage0():
    start()
    begin("stage0")
    ledger = ledger_check()
    if ledger["matching_panel_rows"]:
        return checkpoint("stage0", status="ALREADY_RAN", ledger=ledger)
    verified = precheck()
    sources = audit()
    usage = getrusage(RUSAGE_CHILDREN)
    return checkpoint("stage0", status="PASS", ledger=ledger, verified=verified,
                      source_audit=pin(receipt("sources")),
                      selected_editions=[book["id"] for book in sources["selected"].values()],
                      measured_cpu_seconds=round(process_time() + usage.ru_utime + usage.ru_stime, 6))


if __name__ == "__main__":
    from ft1578_runtime import environment

    environment(WORK / "fp1885_tmp")
    stage0()
