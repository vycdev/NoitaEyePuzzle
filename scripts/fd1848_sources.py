"""Draw and audit practice prose spans for the Noita fork test."""

from bisect import bisect_left
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import subprocess
from unittest.mock import patch

import cz1759_packets
from fd1847_setup import PACKET_PIN, history_audit
from fd1848_setup import BASE, GENERATED, ROOT, archive, book_for, check, digest, git, read, seed
from ls1748_data import alphabet, encode
from nj1775_model import bank

ATTEMPTS = 8192
WIDTH = 136
FORBIDDEN = re.compile(r"w4search_1846|ws1846_|errtol_1836|et1836_|private|answer|truth", re.I)
META = re.compile(r"(?:PROTOCOL|[A-Z0-9]+_PROTOCOL|SOURCE[A-Z_0-9]*|BOOKS[A-Z_0-9]*|"
                  r"CORPORA[A-Z_0-9]*|SEEDS[A-Z_0-9]*|FREEZE|ROSTER|MANIFEST|COMMITMENT)\.(?:json|md)")


def audit_metadata(specs):
    """Locate other editions and public seed records in the requested step range."""
    names = git("ls-tree", "-r", "--name-only", BASE, "--", "results").decode().splitlines()
    allowlist = []
    for name in names:
        parts = Path(name).parts
        if len(parts) != 3 or FORBIDDEN.search(name) or not META.fullmatch(parts[-1]):
            continue
        step = re.search(r"_(\d{4})_", parts[1])
        if step and 1774 <= int(step[1]) <= 1847:
            allowlist.append(name)
    ids = "|".join(str(book["id"]) for book in specs.values())
    titles = "|".join(re.escape(book["title"]) for book in specs.values())
    hashes = "|".join(book["normalized_sha256"] for book in specs.values())
    books = re.compile((rf'(?:(?:pg|/ebooks/|/epub/|/files/)|'
                        rf'"(?:book|id|gutenberg_id|book_id|pg)"\s*:\s*"?)'
                        rf'(?:{ids})(?![0-9])|{titles}|{hashes}').encode(), re.I)
    seed_tokens = re.compile(rb"(?<![a-zA-Z0-9])(?:[0-9]{10,78}|[a-fA-F0-9]{64})(?![a-zA-Z0-9])")
    hits, tokens = [], set()
    manifest = GENERATED / "fd1848_source_allowlist.txt"
    manifest.write_text("".join(f"{BASE}:{p}\n" for p in allowlist))
    with manifest.open("rb") as source, subprocess.Popen(
            ["git", "cat-file", "--batch"], cwd=ROOT, stdin=source, stdout=subprocess.PIPE) as proc:
        try:
            for name in allowlist:
                check()
                header = proc.stdout.readline().split()
                assert len(header) == 3 and header[1] == b"blob", (name, header)
                size = int(header[2])
                data = proc.stdout.read(size)
                assert len(data) == size and proc.stdout.read(1) == b"\n", name
                if books.search(data):
                    hits.append(name)
                tokens.update(token.lower() for token in seed_tokens.findall(data))
        finally:
            proc.stdout.close()
        assert proc.wait(timeout=10) == 0
    return tokens, dict(revision=BASE, paths=allowlist, paths_sha256=digest(allowlist),
                        edition_metadata_hits=hits, literal_candidate_seed_tokens=len(tokens),
                        excluded_directories=["errtol_1836", "et1836_*", "w4search_1846", "ws1846_*"])


def insert_span(ranges, lo, hi):
    ranges.insert(bisect_left(ranges, (lo, hi)), (lo, hi))


def coalesced(ranges):
    merged = []
    for lo, hi in sorted(ranges):
        if merged and lo < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
        else:
            merged.append((lo, hi))
    return merged


def overlaps(ranges, lo, hi):
    i = bisect_left(ranges, (lo, -1))
    return ((i > 0 and ranges[i-1][1] > lo)
            or (i < len(ranges) and ranges[i][0] < hi))


def bounds(corpus, offsets):
    start = len(corpus) // 4
    return [(start+value, start+value+WIDTH) for value in offsets]


def fragment_hashes(corpus, spans):
    fragments = [corpus[lo:hi] for lo, hi in spans]
    assert all(len(fragment) == WIDTH for fragment in fragments)
    return [sha256(fragment).hexdigest() for fragment in fragments]


class SourcePanel:
    def __init__(self, specs, bodies, model, prior=None):
        self.specs, self.model = specs, model
        self.corpora = {k: encode(body, alphabet(83)) for k, body in bodies.items()}
        seeds, hashes, locations, old_audit = history_audit(self.corpora)
        assert not old_audit["missing_optional_1774_rows"]
        _, dev, fresh = archive()
        self.seeds = set(seeds)
        self.hashes = {h.hex() for h in hashes}
        self.key_hashes = set()
        self.glyph_hashes = set()
        self.span_index = {book: coalesced(locations[book]) for book in self.corpora}
        self.receipts = []
        for row in (*dev["source_records"], *fresh["fresh_source_records"], *(prior or [])):
            self.add(row, previous=True)
        old_audit["receipt_rows"]["1847/development"] = len(dev["source_records"])
        old_audit["receipt_rows"]["1847/pilot"] = len(fresh["fresh_source_records"])
        self.literal_tokens, catalogue = audit_metadata(specs)
        self.audited = dict(history=old_audit, metadata=catalogue, blocked_seeds=len(self.seeds),
                            blocked_fragment_hashes=len(self.hashes),
                            provenance_1774=[read(path)["scores"] for path in PACKET_PIN.values()],
                            exact_fragment_width=WIDTH,
                            historical_merged_span_counts={k: len(v) for k, v in self.span_index.items()})

    def add(self, row, *, previous=False):
        number = row["book"]
        spans = bounds(self.corpora[number], row["offset"])
        fragments = fragment_hashes(self.corpora[number], spans)
        assert fragments == row["fragments"]
        if not previous:
            assert set(fragments).isdisjoint(self.hashes)
            assert set(row["seeds"].values()).isdisjoint(self.seeds)
        self.hashes.update(fragments)
        self.seeds.update(row["seeds"].values())
        self.key_hashes.update(row["key_sha256s"])
        self.glyph_hashes.update(row.get("glyph_sha256s", []))
        self.span_index[number] = coalesced([*self.span_index[number], *spans])

    def new_seed(self, value):
        return (value not in self.seeds
                and str(value).encode() not in self.literal_tokens
                and f"{value:064x}".encode() not in self.literal_tokens)

    def draw(self, cohort, lang, index):
        book = book_for(self.specs, lang, index)
        number = book["id"]
        corpus = self.corpora[number]
        tag = f"{cohort}/{lang}/{index}"
        seeds = {name: seed(f"{tag}/{name}") for name in ("readers", "key", "trailer")}
        assert all(self.new_seed(value) for value in seeds.values())
        past = self.span_index[number]
        rejected = Counter()
        # Keep the existing 1844/1845 source generator but reuse its encoded public book.
        with patch.object(cz1759_packets, "encode", return_value=corpus):
            for attempt in range(ATTEMPTS):
                check()
                source_seed = seed(f"{tag}/text/{attempt}")
                assert self.new_seed(source_seed)
                source, offsets = self.model.source(book, source_seed)
                spans = bounds(corpus, offsets)
                n_old = sum(overlaps(past, *span) for span in spans)
                n_inside = sum(lo < b and a < hi for (lo, hi), (a, b) in combinations(spans, 2))
                fragments = fragment_hashes(corpus, spans)
                if len(set(fragments)) != len(fragments) or not set(fragments).isdisjoint(self.hashes):
                    rejected["fragment_duplicate"] += 1
                    continue
                break
            else:
                raise RuntimeError(f"{tag} exhausted {ATTEMPTS} preregistered source proposals")
        seeds["text"] = source_seed
        provenance = dict(lang=lang, index=index, book=number, seeds=seeds, offset=offsets,
                          text_attempt=attempt, rejections=dict(rejected), fragments=fragments,
                          earlier_span_overlaps=n_old, within_packet_span_overlaps=n_inside,
                          source_sha256=digest(source), key_sha256s=[], glyph_sha256s=[])
        self.add(provenance)
        self.receipts.append(provenance)
        return source, bank("no-adjacent", seeds["readers"]), provenance

    def record_packet(self, row, meta):
        for key, seen in (("key_sha256", self.key_hashes), ("glyph_sha256", self.glyph_hashes)):
            value = meta[key]
            assert value not in seen, (row["lang"], row["index"], key)
            row[key+"s"].append(value)
            seen.add(value)
