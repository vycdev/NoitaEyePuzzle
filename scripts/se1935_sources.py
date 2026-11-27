"""Reserve seven public English editions before drawing the step 1935 decks."""

import hashlib
import re
import subprocess
from tempfile import TemporaryFile
from unittest.mock import patch

import ctw1873_practice as geometry
import sj1902_intake as precedent
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, write
from se1731_panel import git

OUT = ROOT / "results/sealen600_1935_20261127"
WORK = ROOT / "generated/sealen600_1935"
LABELS = ("R1", "R2", "R3", "P1", "P2", "P3", "P4")
RULE = (
    "Use the pinned public GUTINDEX.ALL. Take default-English or explicitly English editions "
    "from 60000 through 79999, excluding audio and periodicals. Order by ascending "
    "SHA-256 of 'Noita/1935/book/<edition>'. Exclude any candidate whose edition "
    "number occurs as a standalone integer or with a pg prefix in allowlisted committed provenance on origin/main. "
    "Fetch in that order using the 1873 validation rule, then exclude committed title or raw/normalized "
    "SHA-256 matches and duplicate normalized books. First seven eligible editions fill R1–R3, P1–P4."
)
CATALOG = WORK / "tmp/GUTINDEX.ALL"


def numbered_entries(catalogue):
    entry = re.compile(r"^([^\n]+?) {2,}(\d{5})[ \t]*\n((?:[ \t]+[^\n]+\n)*)", re.M)
    books = {}
    for title, number, info in entry.findall(catalogue):
        number = int(number)
        language = re.search(r"\[Language:\s*([^\]]+)\]", info, re.I)
        if not 60000 <= number <= 79999 or (language and language[1].casefold() != "english"):
            continue
        if re.search(r"audio|periodical|\b(?:vol\.|issue|magazine)\b", title + info, re.I):
            continue
        books[number] = title.split(", by ", 1)[0].strip()
    return sorted(books.items(), key=lambda pair: hashlib.sha256(
        f"Noita/1935/book/{pair[0]}".encode()).digest())


def paths_at(revision):
    names = git("ls-tree", "-r", "--name-only", revision, "--",
                "notes", "scripts", "results", "data/reference_texts").stdout.decode().splitlines()
    extra = re.compile(r"candidate|bibliograph|selection|provenance|catalog|declaration|retention", re.I)
    return [path for path in names if not precedent.FORBIDDEN.search(path)
            and not re.search(r"sealff600_1934|sf1934_", path)
            and path.endswith((".md", ".py", ".json", ".jsonl", ".tsv", ".csv", ".txt"))
            and (not path.startswith("results/") or path.count("/") == 2
                 and (precedent.METADATA.search(path.rsplit("/", 1)[-1])
                      or extra.search(path.rsplit("/", 1)[-1])))]


def matches(revision, paths, keys, deadline, *, extract):
    """Scan only the public provenance allowlist, without opening working-tree artifacts."""
    hits = {key: [] for key in keys.values()}
    with TemporaryFile(dir=WORK / "tmp") as request:
        request.write("".join(f"{revision}:{path}\n" for path in paths).encode())
        request.seek(0)
        with subprocess.Popen(["git", "-c", "pack.threads=1", "cat-file", "--batch"],
                              cwd=ROOT, stdin=request, stdout=subprocess.PIPE) as git_batch:
            try:
                for index, path in enumerate(paths):
                    if index % 256 == 0 and awake() >= deadline:
                        raise TimeoutError("Intake deadline during public provenance audit")
                    _, kind, size = git_batch.stdout.readline().split()
                    assert kind == b"blob", path
                    payload = git_batch.stdout.read(int(size))
                    assert git_batch.stdout.read(1) == b"\n", path
                    for match in extract(payload):
                        if (key := keys.get(match)) is not None:
                            hits[key].append(path)
            except BaseException:
                git_batch.terminate()
                raise
            assert git_batch.wait() == 0
    return hits


def reserve():
    environment(WORK / "tmp")
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    deadline = read(OUT / "START.json")["awake_origin"] + 1500
    write(OUT / "SOURCE_RULE.json", dict(utc=utc(), revision=revision, rule=RULE, labels=LABELS,
                                         catalogue=pin(CATALOG)))
    catalogue = CATALOG.read_text(encoding="utf-8-sig")
    candidates = numbered_entries(catalogue)
    paths = paths_at(revision)
    exclusions, accepted = {}, {}
    (WORK / "sources").mkdir(exist_ok=True)
    numeric = re.compile(rb"(?:\bpg(?=[67])|(?<![A-Za-z0-9_])(?<![0-9]\.))([67][0-9]{4})(?![A-Za-z0-9_]|\.[0-9])", re.I)
    id_keys = {str(n).encode(): n for n, _ in candidates}
    used = matches(revision, paths, id_keys, deadline, extract=lambda data: set(numeric.findall(data)))
    print("Audited edition IDs", len(paths), "records", sum(bool(rows) for rows in used.values()), "hits", flush=True)
    with patch.object(geometry, "WORK", WORK):
        for offset in range(0, len(candidates), 128):
            batch = candidates[offset:offset + 128]
            eligible = iter(batch)
            while True:
                possible = {}
                for number, title in eligible:
                    if awake() >= deadline:
                        raise TimeoutError("Intake deadline during public book selection")
                    if used[number]:
                        exclusions[number] = dict(id_hits=len(used[number]), examples=used[number][:3])
                        continue
                    try:
                        book, _ = geometry.public_book(number, title, "en", catalogue)
                    except ValueError as error:
                        exclusions[number] = dict(unavailable=str(error))
                        continue
                    possible[number] = book
                    if len(possible) == len(LABELS) - len(accepted) + 3:
                        break
                if not possible:
                    break
                keys = {}
                for book in possible.values():
                    for value in (book["title"], book["raw"]["sha256"], book["normalized_sha256"]):
                        keys[value.casefold().encode()] = book["id"]
                def extract(data):
                    folded = data.lower()
                    return {token for token in keys if token in folded}

                other = matches(revision, paths, keys, deadline, extract=extract)
                for number, book in possible.items():
                    if other[number]:
                        exclusions[number] = dict(title_or_digest_hits=len(other[number]),
                                                  examples=other[number][:3])
                    elif book["normalized_sha256"] in {b["normalized_sha256"] for b in accepted.values()}:
                        exclusions[number] = dict(duplicate_normalized_source=True)
                    else:
                        accepted[LABELS[len(accepted)]] = book
                        if len(accepted) == len(LABELS):
                            write(OUT / "SOURCES.json", dict(
                                utc=utc(), status="RESERVED", revision=revision,
                                paths_examined=len(paths), path_digest=hashlib.sha256(
                                    "\n".join(paths).encode()).hexdigest(), selected=accepted,
                                exclusions=exclusions, selection_rule=pin(OUT / "SOURCE_RULE.json"),
                                scope="Committed public provenance; unrecorded source uses cannot be checked."))
                            print("Reserved", {tag: b["id"] for tag, b in accepted.items()}, flush=True)
                            return
    raise RuntimeError("Fewer than seven fresh English editions in the pinned catalogue")


if __name__ == "__main__":
    reserve()
