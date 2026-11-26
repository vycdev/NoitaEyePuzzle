"""Provenance and nonoverlapping public text spans for step 1860."""

from collections import defaultdict
import json
from pathlib import Path
from random import Random
import re
import subprocess

from cf1856_setup import normalized
from cf1859_sources import SOURCE_METADATA, source_pattern
from fi1860_setup import BASE, ROOT, WORK, checkpoint, cpu, digest, git, pin, read, receipt, save, tick

PREVIOUS = Path("results/countfield2_1859_20261126")
RESERVED = re.compile(r"185[13578]|186[0-9]|"
                      r"peel6|sitesw4|w6prefix|prefix6|pl1851|sw1853|pf1855|pr1857", re.I)
PROTECTED = re.compile(r"(?:^|/)(?:scratch|raw|truth|generated)(?:/|$)|"
                       r"private|answer|sealed|vault|lockbox|ground.?truth", re.I)
INVENTORY = "results/resync_mask_997_20261104/SOURCE_INVENTORY997.json"
ALL_LETTERS = " ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
SPAN = 160


def prior_books():
    authorities = {name: read(PREVIOUS / f"cf1859_{name}.json")
                   for name in ("source_audit", "sources", "reference", "pilot")}
    source = authorities["sources"]["books"]
    topology = {book["id"]: (lang, book) for lang, roles in source.items()
                for book in roles["topology"]}
    original_audit = authorities["source_audit"]
    natural_ids = {book["id"] for roles in source.values() for book in roles["natural"]}
    assert len(topology) == 4 and topology.keys().isdisjoint(natural_ids)
    assert all(set(original_audit["hits"][str(number)]) <= {INVENTORY} for number in topology)
    return topology, natural_ids, authorities


def source_audit():
    start = cpu()
    checkpoint("stage1_source_audit_start")
    topology, _, _ = prior_books()
    names = git("ls-tree", "-r", "--name-only", BASE, "--", "notes", "scripts", "data",
                "results", "AGENTS.md", "README.md").decode().splitlines()
    allowed, reserved_count = [], 0
    for path in names:
        if PROTECTED.search(path):
            continue
        name = Path(path)
        eligible = (
            path in ("AGENTS.md", "README.md")
            or (path.startswith("notes/") and name.suffix == ".md")
            or (path.startswith("scripts/") and name.suffix in (".py", ".cpp", ".js", ".md", ".c"))
            or (path.startswith("data/") and name.suffix in (".json", ".md"))
            or (path.startswith("results/") and SOURCE_METADATA.fullmatch(name.name))
        )
        if eligible and RESERVED.search(path):
            reserved_count += 1
        elif eligible:
            allowed.append(path)
    manifest = WORK / "fi1860_audit_allowlist.txt"
    manifest.write_text("".join(f"{BASE}:{path}\n" for path in allowed))
    patterns = {number: (max(re.findall(r"\w+", spec["title"].lower()), key=len),
                         source_pattern(number, spec["title"]))
                for number, (_, spec) in topology.items()}
    hits = defaultdict(list)
    with manifest.open("rb") as inputs, subprocess.Popen(
        ["git", "-c", "pack.threads=1", "cat-file", "--batch"],
        cwd=ROOT, stdin=inputs, stdout=subprocess.PIPE,
    ) as child:
        assert child.stdout is not None
        try:
            for path in allowed:
                tick()
                header = child.stdout.readline().split()
                assert len(header) == 3 and header[1] == b"blob", (path, header)
                data = child.stdout.read(int(header[2]))
                assert len(data) == int(header[2]) and child.stdout.read(1) == b"\n"
                content = data.decode("utf-8", errors="replace").lower()
                for number, (word, pattern) in patterns.items():
                    if (str(number) in content or word in content) and pattern.search(content):
                        hits[number].append(path)
        finally:
            child.stdout.close()
        assert child.wait(timeout=10) == 0
    save("source_audit", dict(preflight_reserved_code_blobs=["scripts/p61851_checks.py",
                             "scripts/p61851_run.py", "scripts/p61851_solver.py"],
                             preflight_exposure="Text-matched for source mentions; no matching source, "
                                                "no packet, answer, key or other lane asset opened. "
                                                "Excluded in this replay before any pilot.", base=BASE, allowed_paths=len(allowed), excluded_reserved_paths=reserved_count,
                             allowlist=pin(manifest), hits=dict(hits),
                             scope="Exact tracked allowlist of prior ledger, reports, code and provenance "
                                   "at the step starting revision, filtered before reading blobs."))
    checkpoint("stage1_source_audit_complete", cpu_seconds=round(cpu() - start, 4),
               paths=len(allowed), hits=dict(hits))


def source_inventory():
    start = cpu()
    checkpoint("stage1_source_spans_start")
    topology, natural_ids, authority = prior_books()
    audit = receipt("source_audit")
    # The editions were candidates in 997 and used by 1859; other mentions
    # would need to be reconciled with its exact normalized spans.
    known = {INVENTORY, *(str(PREVIOUS / f"cf1859_{name}.json")
                          for name in ("sources", "source_audit", "reference", "pilot")),
             "scripts/cf1859_sources.py"}
    assert all(set(paths) <= known for paths in audit["hits"].values()), audit["hits"]
    previous_packets = [*authority["reference"]["files"], authority["pilot"]["packets"]]
    draws = defaultdict(dict)
    for record in previous_packets:
        assert pin(record["path"]) == record
        with (ROOT / record["path"]).open() as stream:
            for line in stream:
                row = json.loads(line)
                number = row["book"]
                if row.get("source_draws"):
                    assert number in topology
                    for offset, sha in row["source_draws"]:
                        assert offset not in draws[number] or draws[number][offset] == sha
                        draws[number][offset] = sha
                else:
                    assert number in natural_ids
    books = {}
    for number, (lang, spec) in topology.items():
        path = ROOT / spec["raw"]["path"]
        assert pin(path) == spec["raw"]
        source = normalized(path.read_bytes())
        assert digest(source.encode()) == spec["normalized_sha256"]
        old_draws = draws[number]
        assert old_draws
        for offset, sha in old_draws.items():
            assert len(source) // 4 <= offset < 3 * len(source) // 4
            assert digest(source[offset:offset + SPAN].encode()) == sha
        low, high = len(source) // 20, len(source) // 4
        assert high <= min(old_draws) and high - low > SPAN * 100
        books[number] = dict(spec, language=lang, span=[low, high],
                             prior_draw_count=len(old_draws),
                             prior_start_min=min(old_draws), prior_start_max=max(old_draws))
    save("sources", dict(books=books, old_packet_pins=previous_packets,
                         selector="Fixed disjoint 160-character normalized blocks wholly between 5% "
                                  "and 25% of each edition, starting at the floor 5% position. "
                                  "Draw without replacement per edition and never repeat a block hash.",
                         prior_fragment_count=sum(map(len, draws.values())),
                         prior_1859_natural_uses_selected_editions=False,
                         duplicate_extent="Same edition character intervals and exact 160-character "
                                          "fragment hashes of the recorded 1859 reference and pilot."))
    checkpoint("stage1_source_spans_complete", cpu_seconds=round(cpu() - start, 4),
               books=len(books), prior_draws=sum(map(len, draws.values())))


class Passages:
    def __init__(self, seed):
        specs = receipt("sources")
        self.used = set()
        for record in specs["old_packet_pins"]:
            with (ROOT / record["path"]).open() as stream:
                for line in stream:
                    self.used.update(sha for _, sha in json.loads(line).get("source_draws", ()))
        self.books = {}
        self.starts = {}
        self.choices = defaultdict(list)
        for number, book in specs["books"].items():
            path = ROOT / book["raw"]["path"]
            if not path.is_file():
                # Restoring an absent public cached edition writes only to this step's scratch.
                path = WORK / f"fi1860_pg{number}.txt"
            raw = path.read_bytes()
            assert len(raw) == book["raw"]["bytes"] and digest(raw) == book["raw"]["sha256"]
            self.books[number] = normalized(raw)
            low, high = book["span"]
            starts = list(range(low, high - SPAN + 1, SPAN))
            Random(seed(f"book/{number}")).shuffle(starts)
            self.starts[number] = starts
            self.choices[book["language"]].append(number)

    def fragment(self, number, draws):
        while self.starts[number]:
            offset = self.starts[number].pop()
            text = self.books[number][offset:offset + SPAN]
            sha = digest(text.encode())
            if sha in self.used:
                continue
            self.used.add(sha)
            draws.append([offset, sha])
            return [ALL_LETTERS.index(letter) for letter in text.upper()]
        raise RuntimeError(f"Exhausted disjoint public spans for Gutenberg {number}")


if __name__ == "__main__":
    source_audit()
    source_inventory()
