"""Rank legal puzzle texts on the portions that vary, with matched null references."""

from dataclasses import dataclass
import gzip
from pathlib import Path

import numpy as np

ALPHABET = 27
ORDERS = (3, 4, 5)
ALPHA = 12.0


def train(corpora, destination):
    """Store sparse integer n-gram counts as a deterministic gzip stream."""
    chunks = []
    for order in range(1, max(ORDERS) + 1):
        counts = np.zeros(ALPHABET ** order, dtype=np.uint32)
        for corpus in corpora:
            letters = np.frombuffer(corpus, dtype=np.uint8)
            codes = np.zeros(len(letters) - order + 1, dtype=np.int32)
            for offset in range(order):
                codes *= ALPHABET
                codes += letters[offset:offset + len(codes)]
            tags, additions = np.unique(codes, return_counts=True)
            counts[tags] += additions.astype(np.uint32)
        observed = np.flatnonzero(counts).astype("<u4")
        deltas = np.diff(observed, prepend=np.uint32(0)).astype("<u4")
        size = np.array([len(observed)], dtype="<u4")
        chunks.extend((size.tobytes(), deltas.tobytes(), counts[observed].astype("<u4").tobytes()))
    Path(destination).write_bytes(gzip.compress(b"".join(chunks), compresslevel=9, mtime=0))


def load_model(path):
    """Load interpolated conditional log2 probabilities for the scoring orders."""
    data = np.frombuffer(gzip.decompress(Path(path).read_bytes()), dtype="<u4")
    cursor = 0
    tables = {}
    for order in range(1, max(ORDERS) + 1):
        size = int(data[cursor])
        cursor += 1
        tags = np.cumsum(data[cursor:cursor + size], dtype=np.uint32)
        cursor += size
        counts = np.zeros(ALPHABET ** order, dtype=np.float64)
        counts[tags] = data[cursor:cursor + size]
        cursor += size
        if order == 1:
            probabilities = (counts + 0.5) / (counts.sum() + ALPHABET * 0.5)
        else:
            prior = (ALPHA * probabilities).reshape(1, -1)
            blocks = counts.reshape(ALPHABET, -1) + prior
            # Each contiguous block of 27 values shares a prefix.
            normalizer = counts.reshape(-1, ALPHABET).sum(axis=1) + ALPHA
            probabilities = (blocks.reshape(-1, ALPHABET) / normalizer[:, None]).ravel()
        if order in ORDERS:
            tables[order] = np.log2(probabilities)
    if cursor != len(data):
        raise ValueError("Unexpected model data after final order")
    return tables


@dataclass(frozen=True)
class Profile:
    candidates: int
    variable_letters: int
    scored_letters: int
    best: float | None
    median: float | None
    q95: float | None
    lift: float | None
    lead: float | None
    winner: int | None
    ties: int

    def evidence(self):
        return {k: v for k, v in vars(self).items() if k != "winner"}


def profiles(model, bodies, crib, count):
    """Score distinct readings in input order.

    Each body is a uint8 matrix with one row per text, or one shared row
    when that body is identical across the pool. Crib entries are fixed
    integers or None. Re-encryption belongs to the pool producer.
    """
    layouts = []
    variable_letters = 0
    for body, supplied in zip(bodies, crib, strict=True):
        if body.shape not in {(1, len(supplied)), (count, len(supplied))}:
            raise ValueError("Candidate matrices and supplied letters have different shapes")
        if not count:
            continue
        known = np.array([x is not None for x in supplied])
        wanted = np.array([x for x in supplied if x is not None], dtype=np.uint8)
        if np.any(body > ALPHABET - 1) or np.any(body[:, known] != wanted):
            raise ValueError("Candidate violates the supplied letters or alphabet")
        if body.shape[0] == 1:
            continue
        variable = np.flatnonzero(np.any(body != body[0], axis=0))
        if len(variable):
            layouts.append((body, known, variable))
            variable_letters += len(variable)

    out = {}
    for order, table in model.items():
        total = np.zeros(count, dtype=np.float64)
        scored = 0
        for body, known, variable in layouts:
            affected = np.zeros(body.shape[1], dtype=bool)
            for offset in range(order):
                positions = variable + offset
                affected[positions[positions < len(affected)]] = True
            for position in np.flatnonzero(affected & ~known):
                first = position - order + 1
                if first < 0:
                    # Initial emissions lack the full context for this table.
                    continue
                codes = np.zeros(count, dtype=np.int32)
                for column in range(first, position + 1):
                    codes *= ALPHABET
                    codes += body[:, column]
                total += table[codes]
                scored += 1
        if count < 2 or not scored:
            out[order] = Profile(count, variable_letters, scored, None, None, None, None, None, None, 0)
            continue
        scores = total / scored
        best = float(scores.max())
        winners = np.flatnonzero(scores == best)
        median, q95 = map(float, np.quantile(scores, (0.5, 0.95)))
        second = float(np.partition(scores, -2)[-2])
        out[order] = Profile(count, variable_letters, scored, best, median, q95,
                             best - q95, best - second,
                             int(winners[0]) if len(winners) == 1 else None, len(winners))
    return out


def decide(profile, null_profiles, rule):
    """Return at most one candidate index and an explicit reason."""
    reference = [ref["best"] for ref in null_profiles if ref["best"] is not None]
    if len(reference) < rule["min_nulls"]:
        return None, "insufficient matched null evidence"
    if profile.best is None or profile.variable_letters < rule["min_variable"]:
        return None, "insufficient variation"
    if profile.winner is None:
        return None, "tied top score"
    if profile.best <= max(reference) + rule["null_margin"]:
        return None, "top score within matched null envelope"
    if profile.lift < rule["min_lift"]:
        return None, "top score too close to pool upper tail"
    if profile.lead < rule["min_lead"]:
        return None, "top two candidates too close"
    return profile.winner, "above matched nulls and own pool"


def select_pool(pool, supplied, model, null_profiles, rule):
    """Select one legal reading or abstain from an iterable of nine-body texts.

    Duplicate texts collapse to one candidate. The caller keeps the legal
    witness for each text and independently re-encrypts the selected one.
    """
    distinct = sorted(set(tuple(bytes(body) for body in text) for text in pool))
    lengths = tuple(map(len, supplied))
    if any(tuple(map(len, text)) != lengths for text in distinct):
        raise ValueError("Candidate and supplied letters have different body lengths")
    bodies = [np.frombuffer(b"".join(text[b] for text in distinct), dtype=np.uint8).reshape(
        len(distinct), size) for b, size in enumerate(lengths)]
    profile = profiles({rule["order"]: model[rule["order"]]}, bodies, supplied, len(distinct))[rule["order"]]
    index, reason = decide(profile, null_profiles, rule)
    return (distinct[index] if index is not None else None), profile.evidence(), reason
