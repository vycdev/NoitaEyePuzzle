"""Corpus provenance and smoothed word proposals for synthetic practice puzzles."""
from collections import Counter, defaultdict
from functools import lru_cache
import heapq
from itertools import islice
import math
import re
import unicodedata

from cr1391_common import BULK, RECEIPTS, ROOT, check, digest, load, save
from wc1390_run import LANE1

ABC = "abcdefghijklmnopqrstuvwxyz "
ALPHA = "abcdefghijklmnopqrstuvwxyz{"
WORD_DIR = "results/near_class_recovery_gate_20261025"
REPLICATION = "results/near_class_replication_20261025/SOURCES.json"
S_REGISTRY = "results/lmbest_1370_20261117/S_FREEZE.json"
DEV_REGISTRY = "results/midrung_1338_20261116/DEVELOPMENT_SOURCES.json"
BASE_REGISTRY = "results/tcladder_1283_20261110/SOURCES.json"
PRIOR_REGISTRY = "results/tctime_1298_20261111/SOURCES.json"
ROOTS = (ROOT, LANE1, ROOT.parent / "NoitaEyePuzzle-lane2")
NORMALIZE = re.compile("[^a-z]+")


def normalized(text):
    value = unicodedata.normalize("NFKD", text.casefold())
    return NORMALIZE.sub(" ", "".join(c for c in value if not unicodedata.combining(c))).strip()


def title_key(title):
    return normalized(title).replace(" ", "")


def identities(row):
    urls = [row.get("url", ""), *row.get("provider_links", [])]
    ids = {row["id"].casefold()}
    for url in urls:
        ids.update(f"pg:{i}" for i in re.findall(
            r"gutenberg\.org/(?:ebooks/|etext/|files/|cache/epub/)(\d+)", url, re.I))
    ids.update(f"pg:{i}" for i in row.get("PG_aliases", []))
    titles = {title_key(t) for t in [row["title"], *row.get("title_aliases", [])]}
    hashes = {row[key]["sha256"] for key in ("raw", "body", "normalized")
              if isinstance(row.get(key), dict) and "sha256" in row[key]}
    return ids, titles, hashes


def strip_book(text):
    start = re.search(r"^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n",
                      text, re.I | re.M)
    body = text[start.end():] if start else text
    return re.split(r"^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK", body,
                    maxsplit=1, flags=re.I | re.M)[0]


def pin_location(pin):
    for home in ROOTS:
        path = home / pin["path"]
        if path.is_file():
            try:
                return check(path, pin)
            except ValueError:
                continue
    raise FileNotFoundError(f"No exact public-work copy for {pin['path']}")


def corpus():
    sources = [REPLICATION, S_REGISTRY, DEV_REGISTRY, BASE_REGISTRY, PRIOR_REGISTRY,
               f"{WORD_DIR}/SOURCE_en.json", f"{WORD_DIR}/SOURCE_fi.json"]
    replication, char_model, dev, base, prior, en, fi = [load(ROOT / p) for p in sources]
    exclusion = list(dev["practice"])
    for reg in (base, prior):
        exclusion += [row for row in reg["books"] if row.get("role") == "plant"]
    forbidden = [set().union(*values) for values in zip(*map(identities, exclusion), strict=True)]
    candidates = [
        {"id": f"PG:{en['book']}", "title": "Pride and Prejudice", "language": "en",
         "url": en["url"], "raw": en["raw"]},
        *[{"id": f"PG:{book}", "title": title, "language": "fi", "url": url, "raw": raw}
          for book, title, url, raw in zip(fi["book"], fi["source_titles"], fi["urls"], fi["raw"], strict=True)],
        *[{"id": f"PG:{row['book']}", "title": title, "language": language,
           "url": row["url"], "raw": {key: row[key] for key in ("path", "bytes", "sha256")}}
          for language, title in (("en", "Great Expectations"), ("fi", "Seitsemän veljestä"))
          for row in (replication["corpora"][language],)],
        *[row for row in char_model["training"] if row["language"] == "en"],
        *[row for row in base["books"] if row["language"] == "fi" and row["role"] in ("train", "heldout")],
    ]
    texts = defaultdict(list)
    rows = []
    seen = [set(), set(), set()]
    for row in candidates:
        signature = identities(row)
        assert not any(a & b for a, b in zip(signature, forbidden, strict=True)), row["title"]
        assert not any(a & b for a, b in zip(signature, seen, strict=True)), row["title"]
        for known, added in zip(seen, signature, strict=True):
            known.update(added)
        pre_normalized = "body" if "body" in row else "normalized" if "normalized" in row else None
        path = pin_location(row[pre_normalized or "raw"])
        value = path.read_text(encoding="utf-8-sig")
        tokens = normalized(value if pre_normalized else strip_book(value)).split()
        assert len(tokens) > 1000, row["title"]
        texts[row["language"]].append(tokens)
        rows.append({"id": row["id"], "title": row["title"], "language": row["language"],
                     "url": row["url"], "tokens": len(tokens), "pin": digest(path),
                     "provider_ids_checked": sorted(signature[0]), "titles_checked": sorted(signature[1])})
    receipt = {
        "sources": [digest(ROOT / p) for p in sources], "works": rows,
        "excluded_development_works": sorted({(r["id"], r["title"]) for r in exclusion}),
        "development_lineage": {
            "en0/en1": "Two 1338 English practice sources carried through 1346, 1365, 1367, 1368 and 1378.",
            "fi0/fi1": "Two 1338 Finnish practice sources carried through the same chain.",
            "null_en0": "Matches the en0 practice source with a shuffled unknown suffix.",
        },
        "alias_check": "No overlap by registered provider IDs, visible numerical aliases, normalized title "
                       "aliases, or recorded body/raw hashes. Every selected file matches its source pin.",
        "normalization": "Strip Gutenberg wrappers from raw books; fold diacritics to a-z and split on "
                         "nonletters. Previously extracted public work bodies use their pinned form.",
    }
    counts = {language: WordModel.from_books(books) for language, books in texts.items()}
    receipt["counts"] = {language: {"tokens": model.total, "types": len(model.unigram),
                                  "bigram_types": sum(map(len, model.followers.values()))}
                         for language, model in counts.items()}
    return counts, receipt


class WordModel:
    def __init__(self, unigram, followers):
        self.unigram = unigram
        self.followers = followers
        self.total = sum(unigram.values())
        self.common = sorted(unigram, key=lambda word: (-unigram[word], word))
        self.vocabulary = sorted(unigram)

    @classmethod
    def from_books(cls, books):
        unigram, followers = Counter(), defaultdict(Counter)
        for words in books:
            unigram.update(words)
            for first, second in zip([""] + words, words):
                followers[first][second] += 1
        return cls(unigram, followers)

    def probability(self, previous, word):
        follow = self.followers.get(previous, {})
        return (follow.get(word, 0) + 10 * self.unigram[word] / self.total) / (10 + self.follow_total(previous))

    @lru_cache(maxsize=16384)
    def follow_total(self, previous):
        return sum(self.followers.get(previous, {}).values())

    @lru_cache(maxsize=8192)
    def following(self, previous, limit, max_length):
        observed = self.followers.get(previous, {})
        # Unobserved bigrams keep unigram order under interpolation.
        pooled = [word for word in observed if len(word) <= max_length]
        pooled.extend(islice((word for word in self.common
                               if word not in observed and len(word) <= max_length), limit))
        return heapq.nsmallest(limit, pooled,
                               key=lambda word: (-self.probability(previous, word), word))

    def suggest(self, prefix, limit, available, *, finish_only=False):
        parts = prefix.split()
        if not prefix or prefix[-1] == " ":
            previous = parts[-1] if parts else ""
            return [(word + " ", math.log(self.probability(previous, word)))
                    for word in self.following(previous, limit, available - 1)]
        partial = parts[-1]
        previous = parts[-2] if len(parts) > 1 else ""
        # Each possible current word is the head of a sorted stream of next words.
        # The first score term is constant within each stream.
        def continuations(word):
            remaining = word[len(partial):] + " "
            p = math.log(self.probability(previous, word))
            if finish_only:
                if len(remaining) <= available:
                    yield -p, remaining
                return
            for second in self.following(word, limit, available - len(remaining) - 1):
                yield -p - math.log(self.probability(word, second)), remaining + second + " "

        streams = [continuations(word) for word in self.vocabulary if word.startswith(partial)]
        return [(word, -negative_score)
                for negative_score, word in islice(heapq.merge(*streams), limit)]


def build():
    counts, receipt = corpus()
    for language, model in counts.items():
        save(BULK / f"words_{language}.json", {"unigram": model.unigram, "followers": model.followers})
    receipt["models"] = [digest(BULK / f"words_{la}.json") for la in ("en", "fi")]
    save(RECEIPTS / "WORD_SOURCES.json", receipt)
    return receipt


@lru_cache(maxsize=2)
def word_model(language):
    data = load(BULK / f"words_{language}.json")
    return WordModel(data["unigram"], data["followers"])
