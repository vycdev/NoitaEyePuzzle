"""Reserve new public prose editions and replay the frozen practice recipes."""

from hashlib import sha256
from pathlib import Path
import re
from unittest.mock import patch
from urllib.request import urlopen

import pf1937_inputs as provenance
from ra1941_books import PROSE_EXCLUDES
import rt1948_run as old
import sw1791_floor as public
from ft1578_runtime import free_disk, pin, read, verify
from rh1951_runtime import ROOT, WORK, git, receipt, remaining


CATALOGUE = ROOT / "results/sepeye_1944_20261127/generated/GUTINDEX.ALL"
INDEX_URL = "https://www.gutenberg.org/dirs/GUTINDEX.ALL"
LANGUAGES = ("English", "Finnish")
BOOK_ORDER = ("English", "English", "Finnish", "Finnish")
METADATA = re.compile(r"source|book|corpus|provenance|reserv|catalog|usage|"
                      r"panel_design|intake|reproduce|freeze|protocol|stage[0-4]", re.I)


def catalogue():
    audit = read(ROOT / "results/sepeye_1944_20261127/SOURCES.json")
    if CATALOGUE.is_file():
        verify(audit["catalogue"], CATALOGUE)
        return CATALOGUE, audit["catalogue_url"]
    path = WORK / "GUTINDEX.ALL"
    if not path.is_file():
        with urlopen(INDEX_URL, timeout=min(40, remaining())) as response:
            data = response.read(16_000_001)
        assert len(data) < 16_000_001
        path.write_bytes(data)
    return path, INDEX_URL


def candidates(index, used):
    by_language = {language: [] for language in LANGUAGES}
    for section in index.read_text(encoding="utf-8-sig").split("\n\n"):
        parts = section.strip().splitlines()
        if not parts or PROSE_EXCLUDES.search(section):
            continue
        match = re.fullmatch(r"(.+), by (.+?)\s{2,}(\d+)", parts[0])
        if not match:
            continue
        title, author, digits = match.groups()
        number = int(digits)
        explicit = re.search(r"\[Language:\s*([^\]]+)\]", section)
        language = explicit[1].strip() if explicit else "English"
        if (70000 <= number < 80000 and number not in used and language in by_language
                and 2 <= len(title.split()) and len(title) <= 100):
            by_language[language].append(dict(id=number, title=title, author=author,
                                               language=language,
                                               raw={"sha256": f"unfetched-raw-{number}"},
                                               normalized_sha256=f"unfetched-body-{number}"))
    for rows in by_language.values():
        rows.sort(key=lambda row: sha256(f"1951/public-prose/{row['id']}".encode()).digest())
    return by_language


def audit_paths(revision):
    paths = git("ls-tree", "-r", "--name-only", revision, "--", "notes", "scripts",
                "results", "data/reference_texts").decode().splitlines()
    forbidden = provenance.recipe.FORBIDDEN
    return sorted(path for path in paths
                  if not forbidden.search(path)
                  and Path(path).suffix in (".md", ".py", ".json", ".txt", ".tsv", ".csv")
                  and (not path.startswith("results/") or METADATA.search(Path(path).name)))


def source_audit(revision):
    index, url = catalogue()
    usage = ROOT / provenance.recipe.panel.USAGE_1083
    used = set(map(int, read(usage)["used_ids"]))
    menu = candidates(index, used)
    paths = audit_paths(revision)
    reservation = provenance.recipe.RESERVATION
    assert reservation in paths and "notes/RETURNTIES_20261127.md" in paths
    assert "results/returnties_1948_20261127/rt1948_PROTOCOL.json" in paths
    seen_authors, selected, rejected = set(), {}, {}
    (WORK / "tmp").mkdir(exist_ok=True)
    (WORK / "sources").mkdir(exist_ok=True)

    def compare(books):
        remaining()
        free_disk()
        return provenance.compare(revision, paths, {book["id"]: book for book in books}, ())

    batch_size = 48
    with patch.object(provenance, "folder", lambda _: WORK / "tmp"), patch.object(public, "WORK", WORK):
        for language, rows in menu.items():
            choices = []
            for start in range(0, len(rows), batch_size):
                batch = rows[start:start + batch_size]
                earlier = compare(batch)
                available = []
                for book in batch:
                    number = book["id"]
                    prior = sorted(set(earlier[number]) - {reservation})
                    if prior:
                        rejected[number] = prior
                        continue
                    if book["author"].casefold() in seen_authors:
                        continue
                    remaining()
                    try:
                        fetched = public.fetch_book((number, book["title"], book["author"], language))
                    except (OSError, ValueError, RuntimeError) as error:
                        rejected[number] = str(error)[:400]
                        continue
                    available.append(fetched)
                    seen_authors.add(book["author"].casefold())
                    if len(choices) + len(available) >= 6:
                        break
                if not available:
                    continue
                digests = compare(available)
                for book in available:
                    number = book["id"]
                    earlier_paths = sorted(set(digests[number]) - {reservation})
                    if earlier_paths:
                        rejected[number] = earlier_paths
                    else:
                        choices.append(dict(book, prior_identity_hits=digests[number]))
                if len(choices) >= 4:
                    break
            if len(choices) < 4:
                raise RuntimeError(f"Only {len(choices)} public {language} editions passed the provenance audit")
            selected[language] = choices[:4]
    recipes = {recipe: [selected[language][2 * index + slot]
                        for language, slot in zip(BOOK_ORDER, (0, 1, 0, 1), strict=True)]
               for index, recipe in enumerate(old.RECIPES)}
    assert len({book["normalized_sha256"] for books in recipes.values() for book in books}) == 8
    return dict(books=recipes, history_revision=revision, earlier_path_count=len(paths),
                path_manifest_sha256=sha256("\n".join(paths).encode()).hexdigest(),
                prior_usage=pin(usage), excluded_usage_ids=len(used), catalogue=pin(index), catalogue_url=url,
                identity_fields=["Gutenberg ID", "title", "raw SHA-256", "normalized SHA-256"],
                prior_catalogue_listing_permitted=reservation, excluded_matches=rejected,
                candidate_order="SHA-256 of 1951/public-prose/{id}, within language")


class FreshSources(old.Sources):
    """Change corpus editions only. Inherit the 1948 draw and replacement logic."""

    def __init__(self, books):
        registry = read(ROOT / old.FREEZE)
        self.frame, self.windows, geometry = old.framing()
        assert list(old.LAWS) == registry["laws"]
        assert self.frame["opening_pairs"] == registry["forks"]
        assert self.frame["planted_windows"] == registry["copy_windows"]
        assert geometry == registry["geometry"]
        self.p_books = dict(zip(old.BOOK_TAGS, books["1944-P"], strict=True))
        self.t_books = {book["id"]: book for book in books["1946-T"]}
        normalized = {str(book["id"]): named_body(book)
                      for book in (*self.p_books.values(), *self.t_books.values())}
        self.p = old.Practice(self.frame, normalized)
        with patch("rx1946_panels.read", lambda _: {"sources": list(self.t_books.values())}), \
                patch("rx1946_panels.BOOK_IDS", tuple(self.t_books)), \
                patch("rx1946_panels.books", lambda items: {str(book["id"]): normalized[str(book["id"])]
                                                            for book in items}):
            self.t = old.Panels()
        self.pairs = self.t.pairs
        self.related = {(i, j) for i, j, fork in self.pairs if fork >= 20}
        self.related.update((i, j) for i, _, j, _, _ in self.windows)
        self.replacement_pairs = {pair for pair in self.related if old.REPLACED in pair}
        assert len(self.related) == 9 and len(self.replacement_pairs) == 2
        self.corpora = {book: self.middle(body) for book, body in normalized.items()}
        self.deepest = max(fork for i, j, fork in self.pairs if old.REPLACED in (i, j))


def named_body(book):
    with patch.object(old, "WORK", WORK / "sources"):
        # Use the saved historical verifier for a byte-identical fetched source.
        path = ROOT / book["raw"]["path"]
        if not path.is_file():
            path.parent.mkdir(parents=True, exist_ok=True)
            with urlopen(book["fetch_url"], timeout=min(30, remaining())) as response:
                raw = response.read(book["raw"]["bytes"] + 1)
            old.assert_pin(book["raw"], raw)
            path.write_bytes(raw)
        return old.verified_book(book)
