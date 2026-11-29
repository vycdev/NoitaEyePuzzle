"""Frozen sw2075-v1 site ranking, with the repair arm dispatched by the caller."""

from dataclasses import dataclass
from hashlib import sha256

from br2061_grade import literal
from dr2012_model import LENGTHS, N, make_key, replay


def seed(*parts):
    label = "/".join(map(str, ("step-2075/2026-11-29/sw2075-v1", *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "little")


def site_set(move):
    assert sorted(move) == list(range(N))
    return [s for s in range(N) if move[s] != (s - 1) % N]


@dataclass
class Trial:
    site: int
    cap: float
    arm: str
    deck: list


def wire(packet, label, trial, end, top):
    assert list(map(len, packet["glyphs"])) == LENGTHS
    assert sorted(trial.deck) == list(range(N)) and trial.site in site_set(packet["move"])
    parts = [[2, 1, seed(label, trial.site, trial.arm, "reader"), trial.cap, end],
             trial.deck, *([len(body), *body] for body in packet["glyphs"]),
             [trial.site, 0], packet["move"], [trial.arm, top]]
    return "\n".join(" ".join(map(str, part)) for part in parts) + "\n"


def verify_zero(packet, site, deck):
    value, bank, paths = literal(packet["glyphs"], deck, packet["move"], site)
    assert value == 0 and all(p in bank for path in paths for p in path)
    unnamed = [[bank.index(p) for p in path] for path in paths]
    assert replay(make_key(deck, 1, bank, packet["move"]), unnamed, packet["glyphs"]) == LENGTHS


def search(packet, cap, slice_s, top_k):
    """Yield independent native trials and rank using only their public outputs."""
    sites = site_set(packet["move"])
    assert set(packet) <= {"glyphs", "move", "deck", "site"}
    reserve = 5.0
    jobs, spent, result = [], 0.0, None
    if "site" in packet:
        trial = Trial(packet["site"], cap - reserve, "K", packet["deck"])
        job, deck = yield trial
        jobs.append(job)
        if job["score"] == 0:
            verify_zero(packet, trial.site, deck)
        return bundle(jobs, [], job, sites)
    assert slice_s * len(sites) + reserve < cap
    reached = {}
    for site in sites:
        job, deck = yield Trial(site, slice_s, "A", packet["deck"])
        jobs.append(job)
        reached[site] = job, deck
        spent += job["cpu_s"]
        if job["score"] == 0:
            verify_zero(packet, site, deck)
    ranked = sorted(sites, key=lambda s: (reached[s][0]["score"], s))
    for position, site in enumerate(ranked[:top_k]):
        job, deck = reached[site]
        if result is None or job["score"] < result["score"]:
            result = job
        if job["score"] == 0:
            break
        allowance = (cap - spent - reserve) / (top_k - position)
        assert allowance > 0
        job, updated = yield Trial(site, allowance, "K", deck)
        jobs.append(job)
        spent += job["cpu_s"]
        if job["score"] < result["score"]:
            result = job
        if job["score"] == 0:
            verify_zero(packet, site, updated)
            break
    return bundle(jobs, ranked, result, sites)


def bundle(jobs, rank, selected, sites):
    return dict(rank=rank, selected=selected, jobs=jobs, legal_count=len(sites),
                zero_sites=sorted({r["site"] for r in jobs if r["score"] == 0}),
                cpu_s=round(sum(r["cpu_s"] for r in jobs), 6))


def recognize(output):
    first, final, deck, *_ = output.read_text().splitlines()
    assert first.startswith("basin ") and final.startswith("final ") and deck.startswith("deck ")
    _, score, depth, capped = final.split()
    score, depth, capped = map(int, (score, depth, capped))
    deck = list(map(int, deck.split()[1:]))
    assert sorted(deck) == list(range(N)) and score >= 0
    return dict(score=score, depth=depth, capped=bool(capped)), deck
