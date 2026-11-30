"""Freeze a corpus census and store its seeded distinct opening patterns."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from hashlib import sha256
from math import gcd
from random import Random
import sqlite3

from ctr2129_precheck import PREVIOUS
from ctr2129_protocol import (
    LANE1, ORDER_SEED, OUT, PATTERN_CAP, WORK, begin, check, checkpoint,
    measure, pin, read, verified, write,
)
from ctr2129_sources import LANGUAGES, load_books
from ctr2129_tree import DEPTH, assignment, catalog, pattern, toy_audit

BANK = WORK / "bank.sqlite"
BITS = {lang: 1 << i for i, lang in enumerate(LANGUAGES)}
MASK = {"primary": 1, "secondary": 2}


@dataclass
class Group:
    label: str
    language: str
    scope: str
    index: object
    positions: int
    literal: int
    by_head: dict | None = None

    def resolve(self, rank):
        row = assignment(self.index, rank)
        if self.by_head is None or len({u.book for u in row}) > 1:
            return row
        # The exact-prefix catalogue chose one representative per literal head.
        # Recover a cross-book witness if one exists for this literal assignment.
        for i, unit in enumerate(row):
            substitute = next((v for v in self.by_head[unit.head].values()
                               if v.book != unit.book), None)
            if substitute is not None:
                row[i] = substitute
                return row
        return None


def distinct(units):
    by_head = defaultdict(dict)
    for unit in units:
        by_head[unit.head].setdefault(unit.book, unit)
    return by_head


def compile_groups(tree, books, stop):
    groups = []
    eligibility = defaultdict(list)
    for book in books.values():
        check(stop)
        count = catalog(tree, book.units).count
        index = catalog(tree, [next(iter(v.values())) for v in distinct(book.units).values()])
        groups.append(Group(book.id, book.language, "primary", index, count, index.count))
        if count // 72 < 1000:
            eligibility[book.language].append(book.id)
    base = {group.label: group for group in groups}
    for language, ids in eligibility.items():
        if len(ids) < 2:
            continue
        all_units = [unit for book in ids for unit in books[book].units]
        positional = catalog(tree, all_units).count - sum(base[book].positions for book in ids)
        by_head = distinct(all_units)
        exclusive = defaultdict(list)
        for origins in by_head.values():
            if len(origins) == 1:
                only = next(iter(origins.values()))
                exclusive[only.book].append(only)
        index = catalog(tree, [next(iter(v.values())) for v in by_head.values()])
        literal = index.count - sum(catalog(tree, units).count for units in exclusive.values())
        assert positional >= literal >= 0
        groups.append(Group(f"pool-{language}", language, "secondary", index, positional,
                            literal, by_head))
    return groups, dict(eligibility)


def ordered_ranks(size, label):
    """A seeded, constant-memory permutation of the complete rank interval."""
    rng = Random(f"{ORDER_SEED}/{label}")
    if not size:
        return
    offset = rng.randrange(size)
    stride = rng.randrange(1, size + 1)
    while gcd(stride, size) != 1:
        stride = rng.randrange(1, size + 1)
    rank = offset
    for _ in range(size):
        yield rank
        rank = (rank + stride) % size


def specs(groups, eligibility):
    return [dict(label=g.label, language=g.language, scope=g.scope,
                 positional_assignments=g.positions, positional_nine_sets=g.positions // 72,
                 literal_assignments=g.literal, rank_space=g.index.count,
                 pooled_books=eligibility[g.language] if g.scope == "secondary" else None)
            for g in groups]


def id_for(key):
    return "CTR2129-" + sha256(key).hexdigest()


def serialize_source(row):
    return [dict(book=u.book, character_offset=u.offset, unit_types=u.kinds) for u in row]


def old_patterns():
    sampler = read(PREVIOUS / "SAMPLER.json")
    raw = read(verified(sampler["archive_arrays"], LANE1))
    return {b"".join(map(bytes, row["pattern"])) for row in raw}


def build_bank(groups, mode, stop):
    assert not BANK.exists()
    connection = sqlite3.connect(BANK)
    connection.execute("PRAGMA temp_store=MEMORY")
    connection.execute("PRAGMA cache_size=-32768")
    connection.execute("""CREATE TABLE bank (
        seq INTEGER PRIMARY KEY, pattern BLOB NOT NULL UNIQUE,
        source_index INTEGER NOT NULL, source_rank TEXT NOT NULL,
        languages INTEGER NOT NULL, primary_languages INTEGER NOT NULL,
        secondary_languages INTEGER NOT NULL)""")
    ancestor = old_patterns()
    pending = deque((i, ordered_ranks(g.index.count, g.label))
                    for i, g in enumerate(groups) if g.index.count)
    # Interleave the nonempty book and pool streams in a frozen seeded order.
    queue = list(pending)
    Random(f"{ORDER_SEED}/catalogues").shuffle(queue)
    pending = deque(queue)
    examined = Counter()
    dropped = Counter()
    overlap = 0
    total = 0
    draw_count = 0
    while pending and total < PATTERN_CAP:
        if draw_count % 10000 == 0:
            check(stop)
        source, ranks = pending.popleft()
        rank = next(ranks, None)
        if rank is None:
            continue
        pending.append((source, ranks))
        group = groups[source]
        draw_count += 1
        row = group.resolve(rank)
        if row is None:
            dropped[group.label] += 1
            continue
        examined[group.label] += 1
        heads = [u.head for u in row]
        key = pattern(heads) if mode == "joint-pattern" else b"".join(heads)
        flag = BITS[group.language]
        primary = flag if group.scope == "primary" else 0
        secondary = flag if group.scope == "secondary" else 0
        cur = connection.execute("""INSERT OR IGNORE INTO bank
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (total + 1, key, source, str(rank), flag, primary, secondary))
        if cur.rowcount:
            total += 1
            overlap += (key if mode == "joint-pattern" else pattern(heads)) in ancestor
        else:
            connection.execute("""UPDATE bank SET languages=languages|?,
                primary_languages=primary_languages|?, secondary_languages=secondary_languages|?
                WHERE pattern=?""", (flag, primary, secondary, key))
        if draw_count % 10000 == 0:
            connection.commit()
        if draw_count % 250000 == 0:
            checkpoint("HARVEST_PROGRESS", status="RUNNING", rank_visits=draw_count,
                       deduplicated=total, literal_assignments_examined=dict(examined))
    connection.commit()
    language_counts = {lang: dict(assigned_sets_by_scope={}, assigned_rows_by_scope={},
                                  patterns_by_scope={}) for lang in LANGUAGES}
    for lang, counts in language_counts.items():
        flag = BITS[lang]
        for scope in MASK:
            positional = sum(g.positions for g in groups if g.language == lang and g.scope == scope)
            assert positional % 72 == 0
            counts["assigned_sets_by_scope"][scope] = positional // 72
            counts["assigned_rows_by_scope"][scope] = positional
            col = f"{scope}_languages"
            counts["patterns_by_scope"][scope] = connection.execute(
                f"SELECT count(*) FROM bank WHERE ({col} & ?) != 0", (flag,)).fetchone()[0]
        counts["patterns"] = connection.execute(
            "SELECT count(*) FROM bank WHERE (languages & ?) != 0", (flag,)).fetchone()[0]
        counts["sets"] = sum(counts["assigned_sets_by_scope"].values())
    connection.close()
    return dict(deduplicated=total, language_counts=language_counts,
                rank_visits=draw_count, literal_candidates_examined=dict(examined),
                mono_book_ranks_excluded=dict(dropped),
                unresolved_literal_candidates=sum(g.literal - examined[g.label] for g in groups),
                archived_bank_pattern_overlap=overlap)


def harvest(stop=None):
    if stop is None:
        stop = begin("STAGE1")
    started = measure()
    prior = read(OUT / "STAGE0.json")
    assert prior["status"] == "PASS"
    geometry = read(OUT / "TREE.json")
    tree = geometry["tree"]
    toy = toy_audit(tree, geometry["opening_pairs"])
    write(OUT / "TRIE_TOYS.json", toy)
    books, manifest, excluded = load_books(stop)
    groups, eligibility = compile_groups(tree, books, stop)
    census = specs(groups, eligibility)
    print([(c["label"], c["positional_assignments"], c["literal_assignments"])
           for c in census], flush=True)
    write(OUT / "SOURCES.json", dict(books=manifest, exclusions=excluded, planned_languages=LANGUAGES,
                                     language_pool_eligibility=eligibility, census=census))
    result = build_bank(groups, prior["deduplication"], stop)
    checkpoint("HARVEST", status="COMPLETE" if result["unresolved_literal_candidates"] == 0 else "CAPPED",
               controller_cpu_s=measure()-started, order_seed=ORDER_SEED, pattern_cap=PATTERN_CAP,
               deduplication=prior["deduplication"], bank=pin(BANK), **result)
    return books, groups


def row_records(connection, start, stop):
    return connection.execute(
        """SELECT seq, pattern, source_index, source_rank, languages, primary_languages,
        secondary_languages FROM bank WHERE seq BETWEEN ? AND ? ORDER BY seq""",
        (start, stop)).fetchall()


def source_for(groups, record):
    number, key, source, rank, languages, primary, secondary = record
    group = groups[source]
    witness = group.resolve(int(rank))
    return dict(sequence=number, id=id_for(key), language=group.language,
                scope=group.scope, catalogue=group.label, catalogue_rank=int(rank),
                languages=[name for name in LANGUAGES if BITS[name] & languages],
                primary_languages=[name for name in LANGUAGES if BITS[name] & primary],
                secondary_languages=[name for name in LANGUAGES if BITS[name] & secondary],
                units=serialize_source(witness)), [unit.head for unit in witness]


if __name__ == "__main__":
    from ctr2129_protocol import environment

    environment()
    harvest()
