"""Infer W4 letters from a bounded deck beam and reweight the original bridge fit."""

from collections import defaultdict
from dataclasses import dataclass
from heapq import nlargest
from math import exp, log
from types import SimpleNamespace

import numpy as np

from ji1728_joint import STARTS, Ranker
from ms1705_moves import bridge_step, domain_masks, phase_prior, prefix_assignment
from rx1254_soft import sinkhorn
from s83_1739_work import replace

SETTINGS = dict(rounds=6, beam_width=8, paths_per_bridge=8, bridge_start=16,
                selected_move_mass=.85, move_alternates=2, supplied_swap_mass=1/64,
                hidden_skip_mass=1/8, soft_start_mass=.75,
                bigram_alpha=12, reader_cpu=2400, shuffle_count=3)
SPEC = STARTS[0]
AVOIDANCE = .03

# The original forward/backward arithmetic stays the same. A path's weight
# multiplies its expected counts and its contribution to the mean log loss.
weighted_bridge_step = replace(bridge_step, (
    ("groups, avoidance):", "groups, avoidance, path_mass):"),
    ("scale = 1 / np.maximum(weights, 1e-200)",
     "scale = path_mass / np.maximum(weights, 1e-200)"),
    ("float(-np.log(np.maximum(weights, 1e-200)).mean())",
     "float(-np.average(np.log(np.maximum(weights, 1e-200)), weights=path_mass))"),
))


@dataclass(frozen=True)
class State:
    deck: bytes
    previous: int
    score: float


def bigrams(corpora, alphabet):
    unigram = np.full(alphabet, .5)
    transitions = np.zeros((alphabet, alphabet))
    for corpus in corpora:
        chars = np.frombuffer(bytes(corpus), dtype=np.uint8).astype(np.int32)
        unigram += np.bincount(chars, minlength=alphabet)
        indices = chars[:-1] * alphabet + chars[1:]
        transitions += np.bincount(indices, minlength=alphabet**2).reshape(alphabet, alphabet)
    prior = unigram / unigram.sum()
    smooth = transitions + SETTINGS["bigram_alpha"] * prior
    return np.vstack((smooth / smooth.sum(axis=1, keepdims=True), prior))


def ordered_rows(selected, menus):
    count = SETTINGS["move_alternates"]
    return [tuple(dict.fromkeys((bytes(row), *map(bytes, candidates))))[:count + 1]
            for row, candidates in zip(selected, menus, strict=True)]


def move_options(rows, n):
    for candidates in rows:
        if len(candidates) == 1:
            yield [(bytes((old + 1) % n for old in candidates[0]), 0.)]
            continue
        mass = SETTINGS["selected_move_mass"]
        masses = [mass] + [(1 - mass) / (len(candidates) - 1)] * (len(candidates) - 1)
        yield [(bytes((old + 1) % n for old in row), log(weight))
               for row, weight in zip(candidates, masses, strict=True)]


def infer(packet, reset, rows, language, *, width=SETTINGS["beam_width"]):
    """Return letter mass at every time. Off-site glyphs give no letter mass."""
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    site_letters = {site: letter for letter, site in enumerate(sites)}
    options = list(move_options(rows, n))
    phase = bytes(range(1, n)) + b'\x00'
    result, repairs = [], 0
    for crib, observed in zip(packet["crib"], packet["ciphertext"], strict=True):
        beam = [State(bytes(reset), a, 0.)]
        weights = np.zeros((len(crib), a))
        for t, (known, glyph) in enumerate(zip(crib, observed, strict=True)):
            emissions = []
            best = beam[0].score
            for state in beam:
                slot = state.deck.index(glyph)
                letter = known if known is not None else site_letters.get(slot)
                if letter is None:
                    score = state.score + log(SETTINGS["hidden_skip_mass"])
                    emissions.append((state.deck, a, score, ((phase, 0.),)))
                else:
                    deck = state.deck
                    score = state.score + log(language[state.previous, letter])
                    if known is None:
                        weights[t, letter] += exp(score - best)
                    elif (site := sites[known]) != slot:
                        aligned = bytearray(deck)
                        aligned[site], aligned[slot] = aligned[slot], aligned[site]
                        deck = bytes(aligned)
                        score += log(SETTINGS["supplied_swap_mass"])
                        repairs += 1
                    emissions.append((deck, letter, score, options[letter]))
            if known is not None:
                weights[t, known] = 1.
            else:
                # A skip receives evidence mass but assigns it to no letter.
                denominator = sum(exp(score - best) for _, _, score, _ in emissions)
                weights[t] /= denominator
            children = {}
            for deck, previous, score, alternatives in emissions:
                for pull, move_score in alternatives:
                    child = bytes(deck[source] for source in pull)
                    key = child, previous
                    value = score + move_score
                    # A beam state can have several predecessor paths.
                    children[key] = float(np.logaddexp(children[key], value)) if key in children else value
            beam = [State(deck, previous, score) for (deck, previous), score in
                    nlargest(width, children.items(), key=lambda item: item[1])]
        result.append(weights)
    return result, repairs


def bridges(packet, weights, horizon):
    """Expand local label marginals into weighted paths for consecutive glyph sightings."""
    sites = packet["sites"]
    paths, mass = [], []
    for cipher, body in zip(packet["ciphertext"], weights, strict=True):
        seen = {}
        choices = [[(float(row[x]), int(x)) for x in np.flatnonzero(row)] for row in body]
        for end, glyph in enumerate(cipher):
            start = seen.get(glyph)
            seen[glyph] = end
            if start is None or end - start > horizon:
                continue
            assignments = [(1., ())]
            for position in range(start, end + 1):
                assignments = nlargest(SETTINGS["paths_per_bridge"],
                    ((p * w, letters + (letter,)) for p, letters in assignments
                      for w, letter in choices[position]), key=lambda item: item[0])
                if not assignments:
                    break
            for weight, letters in assignments:
                if weight == 0:
                    continue
                paths.append((np.asarray(letters[:-1]), sites[letters[0]], sites[letters[-1]],
                              np.asarray([sites[x] for x in letters[1:-1]])))
                mass.append(weight)
    groups = [defaultdict(list) for _ in range(horizon)]
    for i, (letters, _, _, _) in enumerate(paths):
        for depth, letter in enumerate(letters):
            groups[depth][int(letter)].append(i)
    return paths, [{letter: np.asarray(ids, dtype=np.intp) for letter, ids in group.items()}
                   for group in groups], np.asarray(mass)


def hard_weights(packet):
    a = packet["a"]
    return [np.array([np.eye(a)[x] if x is not None else np.zeros(a) for x in line])
            for line in packet["crib"]]


def matrices(rows, n):
    return np.eye(n)[(np.asarray(rows) + 1) % n]


def prefix_data(packet):
    cut = [row.index(None) if None in row else len(row) for row in packet["crib"]]
    return {"n": packet["n"]} | {
        field: [row[:end] for row, end in zip(packet[field], cut, strict=True)]
        for field in ("crib", "ciphertext")
    }


def freeze_masks(packet, root):
    import wr1784_rule as rule

    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    allowed = np.ones((a, n, n), dtype=bool)
    for letter, banned in enumerate(rule.bans(packet["crib"], packet["ciphertext"], a)):
        allowed[letter, [sites[y] for y in banned], sites[letter]] = False
    case = SimpleNamespace(n=n, a=a, readers=sites)
    qmask, pmask = domain_masks(case, root, np.ones((n, n), dtype=bool), allowed)
    return case, qmask, pmask


def fit(packet, baseline, root, menus, language, soft, *, use_inferred=True):
    """Keep the frozen proposal exactly on the fully supplied control."""
    hidden = sum(x is None for line in packet["crib"] for x in line)
    if not hidden:
        return baseline, [], [], None

    n, a = packet["n"], packet["a"]
    fixed = dict(packet["moves"])
    case, qmask, pmask = freeze_masks(packet, root)
    prefix = prefix_data(packet)
    rank = Ranker()
    current = baseline
    prior = phase_prior(n, SPEC["drift"])
    base_matrix = matrices(baseline["T"], n)
    soft_full = soft[:, :, (np.arange(n) - 1) % n]
    mix = SETTINGS["soft_start_mass"]
    probabilities = np.stack([sinkhorn(mix * matrix + (1 - mix) * hard + .01 * prior,
                                       mask, 24) if x not in fixed else hard
                              for x, (matrix, hard, mask) in enumerate(
                                  zip(soft_full, base_matrix, pmask, strict=True))])

    stats, candidates = [], []
    supplied_weights = hard_weights(packet)
    seen_weights = [w.copy() for w in supplied_weights]
    for step in range(SETTINGS["rounds"]):
        previous_menus = current.get("rankings", menus)
        options = ordered_rows(current["T"], previous_menus)
        weights, repairs = (infer(packet, current["q"], options, language)
                            if use_inferred else (supplied_weights, 0))
        for seen, observed in zip(seen_weights, weights, strict=True):
            np.maximum(seen, observed, out=seen)
        paths, groups, mass = bridges(packet, weights, SPEC["bridge"])
        for _ in range(SPEC["bridge_steps"]):
            counts, _ = weighted_bridge_step(n, probabilities, paths, groups, AVOIDANCE, mass)
            for x in range(a):
                if x not in fixed:
                    target = sinkhorn(counts[x] + prior, pmask[x], 24)
                    probabilities[x] = sinkhorn(.35 * probabilities[x] + .65 * target, pmask[x], 12)
        soft_rows = np.ascontiguousarray(probabilities[:, :, (np.arange(n) + 1) % n])
        ranked, menu_counts = rank.rows(case, soft_rows, limit=128)
        selected = [row[0] for row in ranked]
        q, hits = prefix_assignment(prefix, case.readers, selected, qmask)
        prefix_hits = int(hits)
        (_, loss) = weighted_bridge_step(n, probabilities, paths, groups, AVOIDANCE, mass)
        proposal = dict(q=q.tolist(), T=selected, rankings=ranked, menu_counts=menu_counts,
                        prefix_hits=prefix_hits, stats={"weighted_bridge_loss": loss})
        changed = [x for x in range(a) if selected[x] != current["T"][x]]
        stats.append(dict(round=step + 1, prefix_hits=prefix_hits, loss=loss, changed_rows=changed,
                          beam_supplied_swaps=repairs, bridge_paths=len(paths),
                          effective_bridge_mass=float(mass.sum()),
                          hidden_positive=int(sum(np.count_nonzero(w.sum(axis=1)) for w in weights)
                                              - (sum(map(len, packet["crib"])) - hidden))))
        candidates.append((proposal, soft_rows))
        current = proposal

    # Freeze the decision before inspecting any planted rows. Compare rounded
    # hits first, as in 1791. In a tie retain the earlier proposal.
    def key(index):
        return -candidates[index][0]["prefix_hits"], index

    chosen = min(range(len(candidates)), key=key)
    chosen_p = candidates[chosen][0]
    final_weights, _ = (infer(packet, chosen_p["q"],
                              ordered_rows(chosen_p["T"], chosen_p["rankings"]), language)
                        if use_inferred else (supplied_weights, 0))
    for seen, observed in zip(seen_weights, final_weights, strict=True):
        np.maximum(seen, observed, out=seen)
    return chosen_p, stats, (final_weights, seen_weights), (chosen + 1, candidates[chosen][1], candidates)
