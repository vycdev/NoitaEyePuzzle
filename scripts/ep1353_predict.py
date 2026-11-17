"""Frozen plaintext occupancy predictor. No ciphertext or census input."""
from ep1353_common import *
import functools


@functools.lru_cache(None)
def options(n, law, bank):
    rows = [[] for _ in bank]
    rows[0] = [tuple(range(n))]
    for p in itertools.permutations(range(n)):
        good = is_l1249(p) if law == 'L1249' else (law == 'free' or support(p) <= int(law[1:]))
        if good:
            for x in range(1, len(bank)):
                if rowlegal(p, bank, x):
                    rows[x].append(p)
    assert rowlegal(tuple(range(n)), bank, 0)
    return rows


def influence(n, law, bank, text):
    """Backward reader paths; ignore final updates and unused row coordinates.

    Marginal images over legal rows give a safe universal dependency closure.
    Repeated uses of one row may make this closure conservative. Projection
    counts are exact for the closure, not a claim of exact output equivalence.
    This is derived from the update equation and candidate syntax alone.
    """
    opts = options(n, law, tuple(bank))
    images = [[{(p[r]+1) % n for p in opts[x]} for r in range(n)]
              for x in range(len(bank))]
    query = [set() for _ in bank]
    names = set()
    for message in text:
        for t, x in enumerate(message):
            sites = {bank[x]}
            for u in range(t-1, -1, -1):
                y = message[u]
                query[y].update(sites)
                sites = set().union(*(images[y][r] for r in sites))
            names.update(sites)
    projections = [1]
    for x in range(1, len(bank)):
        q = sorted(query[x])
        projections.append(len({tuple(p[r] for r in q) for p in opts[x]}))
    effective = math.perm(n, len(names)) * math.prod(projections)
    return dict(effective_keys=effective, effective_bits=math.log2(effective),
                reachable_name_sites=len(names), queried_move_sites=list(map(len, query)),
                projected_row_choices=projections,
                full_keys=math.factorial(n)*math.prod(map(len, opts)))


def predict(n, law, bank, language, crib):
    allowed = [t for t in language if all(k < 0 or k == v
               for row, mask in zip(t, crib) for v, k in zip(row, mask))]
    assert allowed
    # Two shared opening letters and distinct first sibling emissions, as1352.
    M = sum(map(len, allowed[0]))-2
    C = n*(n-1)**(M-2)*(n-2)
    counts = [influence(n, law, bank, t) for t in allowed]
    # Exclude one guaranteed planted TEXT, rather than requiring a unique key.
    # Uniform-source occupancy approximation; calibration must justify use.
    mu = (len(allowed)-1)/len(allowed)*sum(min(1., c['effective_keys']/C) for c in counts)
    return dict(predicted_pinned=mu < .5, accidental_alternative_texts=mu,
                log2_mu=math.log2(mu) if mu else None, language_choices=len(allowed),
                ciphertext_space=C, effective_counts=counts)


def freeze():
    clock('stage1_freeze_before')
    cells = [dict(n=n, a=a, lengths=lens, law=law)
             for n, a, lens in [(6,3,[5,8]), (6,4,[4,6]), (8,3,[6,10]),
                                (8,4,[5,9]), (9,3,[14,16])]
             for law in ('L1249', 'W4')]
    supplementary = [dict(n=5, a=3, lengths=[7,9], law=law) for law in ('W8','free')]
    obj = dict(version='ep1353-plaintext-occupancy-v1', seed=1353002001,
        primary_cells=cells, supplementary_cells=supplementary,
        known_fractions=[0,.5,.75,1], choices=8, readers='floor(n*j/a), supplied in tiny calibration',
        language='Eight fresh distinct uniform synthetic candidate message pairs; each has a shared two-letter opening and distinct sibling letters at position2. Not natural language; candidate membership is only a finite-source surrogate.',
        key='all initial namings; T0 identity; every legal row1..a-1; exact no-double constraint',
        effective_key_formula='K_eff(s)=(n)_{|D(s)|} product_{x=1..a-1}|{T_x restricted to Q_x(s): T_x legal}|. Backward emission paths through F_x(r)=(T_x(r)+1)%n derive D,Q from the move law and candidate lengths/syntax. Final updates have no paths, terminal-only rows contribute1. Universal marginal-image closure is conservative when row uses are correlated.',
        ciphertext_formula='C=n*(n-1)^(sum(lengths)-4)*(n-2), opening-deduplicated no-double sibling capacity, exactly1352',
        plaintext_formula='B=number of crib-compatible source texts; mu=(B-1)/B sum_s min(1,K_eff(s)/C); predict unique text iff mu<0.5. B=1 implies unique text conditional on a legal witness. This is an occupancy approximation, not an identifiability theorem.',
        unknown_reader_formula='Sum projected K_eff over legal ordered reader-bank rotation orbits (reader0=0, predecessor outside bank). At83 use the1352 exact reader-run weights, plus names, minus no further empirical correction. Free unanchored bank gauge contributes zero; T0 pinned here.',
        observed='exact number of distinct candidate plaintexts with >=1 legal key; count one text regardless of unobserved move/name completions',
        null='Independently shuffle suffixes after shared opening, preserving counts/no-doubles/distinct sibling emissions; if1000 attempts fail,1352 matched no-double resampling fallback. Require no singleton candidate plaintext at any rung, stronger than no unique readable natural text; toy strings do not establish natural readability.',
        scoring='Primary cell correct only if all four known-fraction predictions agree. Need>=9/10 primary cells, both supplementary cells correct, every heldout null non-singleton, independent second-enumerator subset exact, and all real29-card identifiability directions matched. Re-score1352 separately without gate credit.',
        directions29='Capped/noncertified searches are UNKNOWN, not negative identifiability labels. Record L1249 at50/75 as uncertified-null solver observations, not unique-text proofs. W8/free supplied-key or unused-row witnesses are not alternative-plaintext witnesses. No invented labels.',
        directions29_scoring='Compare against definitive plaintext-multiplicity witnesses if present; uncertified-null observations must stay UNKNOWN and must not be contradicted by claims of a certified readable null. Compatibility with a capped observation is not positive validation.',
        independent_subset=[0,1,2,11], call_cap_seconds=299, awake_cap_seconds=9000,
        stage3='Only on full calibration PASS; otherwise no83-card margins, thresholds or random-tie table and no EYE_FACTS edit.',
        code=[pin(ROOT/'scripts'/name) for name in ('ep1353_common.py','ep1353_predict.py',
              'ep1353_stage2.py','ep1353_census.cpp','ep1353_audit.cpp')])
    dump('FREEZE', obj)
    clock('stage1_freeze_checkpoint')


if __name__ == '__main__':
    freeze()
