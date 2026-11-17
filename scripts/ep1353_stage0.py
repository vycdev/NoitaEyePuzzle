"""Exact row/gauge enumeration and frozen 1298 language-model evaluation."""
from ep1353_common import *
import collections
import unicodedata
import re


def counts():
    clock('stage0_counts_before')
    rows, checks, gauges, layout_counts = [], [], [], []
    for n in (5, 6, 7, 8, 9, 29, 43, 83):
        a = min(27, n // 3)
        bank = list(range(0, 3 * a, 3))
        layout_counts.append(dict(n=n, letters=a, initial_names=math.factorial(n),
            ordered_layouts=math.perm(n,a), narrow_layout_orbits=math.perm(n,a)//n,
            narrow_T0_no_double_layout_orbits=math.perm(n-2,a-1),
            free_layout_orbits=1, supplied_free_residual_gauge=math.factorial(n-a),
            narrow_positional_gauge=n, free_positional_gauge=math.factorial(n)))
        for law in LAWS:
            good = [accepted(n, law, bank, j) for j in range(a)]
            rows.append(dict(n=n, letters=a, readers='3j', law=law,
                             rows=rowcount(n, law), accepted_per_row=good[0],
                             accepted_bits=math.log2(good[0]),
                             acceptance=good[0] / rowcount(n, law)))
            assert len(set(good)) == 1
        if n > 9:
            continue
        got = {law: [0] * (a + 1) for law in LAWS}
        densebank = list(range(min(3, n - 2)))
        got_dense = {law: [0] * len(densebank) for law in LAWS}
        rotations = residual_free = all_perms = 0
        for p in itertools.permutations(range(n)):
            all_perms += 1
            rotations += all(p[(i + 1) % n] == (p[i] + 1) % n for i in range(n))
            residual_free += all(p[r] == r for r in bank)
            moved = support(p)
            laws = ['free']
            if moved <= 8:
                laws.append('W8')
            if moved <= 4:
                laws.append('W4')
            if is_l1249(p):
                laws.append('L1249')
            legal = [rowlegal(p, bank, j) for j in range(a)]
            dense_legal = [rowlegal(p, densebank, j) for j in range(len(densebank))]
            for law in laws:
                got[law][0] += 1
                for j, ok in enumerate(legal):
                    got[law][j + 1] += ok
                for j, ok in enumerate(dense_legal):
                    got_dense[law][j] += ok
        for law in LAWS:
            expected = [rowcount(n, law)] + [accepted(n, law, bank, j)
                                                     for j in range(a)]
            assert got[law] == expected, (n, law, got[law], expected)
            dense_expected = [accepted(n, law, densebank, j)
                              for j in range(len(densebank))]
            assert got_dense[law] == dense_expected
            checks.append(dict(n=n, law=law, enumerated=got[law],
                               formula=expected, dense_bank=densebank,
                               dense_enumerated=got_dense[law],
                               dense_formula=dense_expected, exact=True))
        assert rotations == n
        assert residual_free == math.factorial(n - a)
        # Enumerate all ordered reader banks, including dense/adjacent banks.
        layouts = list(itertools.permutations(range(n), a))
        orbits = {tuple((r - rs[0]) % n for r in rs) for rs in layouts}
        legal_layouts = [rs for rs in layouts if (rs[0] - 1) % n not in rs]
        legal_orbits = {tuple((r - rs[0]) % n for r in rs) for rs in legal_layouts}
        assert len(orbits) == math.perm(n, a) // n
        assert len(legal_orbits) == math.perm(n - 2, a - 1)
        # For free actions, every bank can be mapped to 0..a-1. The remaining
        # permutations are exactly S_(n-a); the reset bijection makes this
        # gauge action free even for exceptional move rows.
        free_representatives = set()
        for rs in layouts:
            h = [None] * n
            for i, r in enumerate(rs):
                h[r] = i
            for i, r in enumerate(k for k in range(n) if k not in rs):
                h[r] = a + i
            assert sorted(h) == list(range(n))
            free_representatives.add(tuple(h[r] for r in rs))
        assert len(free_representatives) == 1
        # Adjacent readers change narrow-law row counts. Weight all legal
        # layouts instead of charging a constant sparse-bank row count.
        # With reader0=0 and n-1 outside the bank, r circular reader runs
        # have binom(a-1,r-1)*binom(n-a-1,r-1) unlabeled placements.
        canonical = sorted(legal_orbits)
        run_histogram = collections.Counter()
        for rs in canonical:
            bankset = set(rs)
            runs = sum((v-1)%n not in bankset for v in rs)
            run_histogram[runs] += 1
        weighted = []
        for law in LAWS:
            got_weight = sum(math.prod(accepted(n,law,rs,j) for j in range(1,a))
                             for rs in canonical)
            m=rowcount(n,law);fixed=rowcount(n-1,law)
            edge=(m-fixed)//(n-1)
            outside=m-a*edge
            inside=m-fixed-(a-1)*edge
            expected_weight = math.factorial(a-1)*sum(
                choose(a-1,r-1)*choose(n-a-1,r-1)*
                inside**(a-r)*outside**(r-1)
                for r in range(1,min(a,n-a)+1))
            assert got_weight==expected_weight
            weighted.append(dict(law=law, enumerated_layout_row_products=got_weight,
                                  run_formula=expected_weight, exact=True))
        for r,count in run_histogram.items():
            assert count==math.factorial(a-1)*choose(a-1,r-1)*choose(n-a-1,r-1)
        gauges.append(dict(n=n, letters=a, names_enumerated=all_perms,
                           names_formula=math.factorial(n), narrow_group=rotations,
                           narrow_unknown_layouts=len(orbits),
                           narrow_unknown_layouts_T0_no_double=len(legal_orbits),
                           free_group=all_perms, free_supplied_reader_stabilizer=residual_free,
                           free_unknown_layouts=1, weighted_anchored_layouts=weighted,
                           reader_run_histogram=dict(run_histogram), exact=True))
        clock('stage0_finite_n_complete', n=n, permutations=all_perms)
    # The dense 29-card receipts use floor(n*j/27), NOT unwrapped 3j.
    dense = []
    for n in (29, 43):
        bank = [n * j // 27 for j in range(27)]
        for law in LAWS:
            good = [accepted(n, law, bank, j) for j in range(27)]
            dense.append(dict(n=n, letters=27, law=law, readers=bank,
                              rows=rowcount(n, law), accepted=good,
                              T0_identity_legal=rowlegal(tuple(range(n)), bank, 0)))
    csvwrite('ROW_COUNTS', rows)
    csvwrite('GAUGE_COUNTS', layout_counts)
    dump('COUNT_CHECKS', dict(status='PASS', finite=checks, dense_receipt_banks=dense))
    dump('GAUGE_CHECKS', dict(status='PASS', finite=gauges,
        formulas={
            'names': 'n!',
            'narrow_anchored_T0': 'centralizer of C=(0 1 ... n-1) is C_n; unknown ordered layouts (n)_a/n; T0 no-double reduces this to (n-2)_(a-1)',
            'supplied_narrow_readers': 'identity positional gauge (rotation fixing reader0)',
            'unanchored_free_actions': 'S_n; unknown bank contributes zero new bits after quotient; supplied-bank residual S_(n-a) must also be removed',
            'pinned_free_T0': 'if T0=identity is imposed, full S_n is broken to C_n, just as for narrow laws',
            'no_double_unknown_layout_weight': 'banks have different row-acceptance products; layout count alone cannot be multiplied by the sparse-3j row count',
            'exact_anchored_layout_row_sum': '(a-1)! * sum_r binom(a-1,r-1)*binom(n-a-1,r-1)*B_inside^(a-r)*B_outside^(r-1); B_outside=M-a*E, B_inside=M-F-(a-1)*E, E=(M-F)/(n-1), F=M(n-1); multiply by n! for initial names. This is an exact key count before observational equivalences, not a validated recovery prediction.',
        },
        proof='Pinned T0 induces C, so any universal positional gauge must commute with C. Rotations preserve support and cycle type. Free unanchored pull permutations admit every coordinate conjugation. The initial glyph bijection has no positional stabilizer.'))
    clock('stage0_counts_checkpoint')


def normalize(s):
    s = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return ' '.join(re.sub('[^a-z]+', ' ', s).split())


def language():
    clock('stage0_language_before')
    import numpy as np
    source_path = ROOT / 'results/tcladder_1283_20261110/v2/SOURCES.json'
    lm_path = ROOT / 'results/tcladder_1283_20261110/v2/LM.json'
    sources = json.loads(source_path.read_text())
    prior = json.loads(lm_path.read_text())
    abc = 'abcdefghijklmnopqrstuvwxyz '
    books, receipts = [], []
    for b in sources['books']:
        if b['role'] not in ('train', 'heldout'):
            continue
        src = ROOT / b['body']['path']
        if not src.exists():
            src = Path('/Users/vycdev/code/NoitaEyePuzzle') / b['body']['path']
        blob = src.read_bytes()
        assert hashlib.sha256(blob).hexdigest() == b['body']['sha256']
        dest = G / 'books' / (b['language'] + '_' + str(b['index']) + '.txt')
        dest.write_bytes(blob)
        books.append(dict(b, owned=pin(dest)))
    dump('LM_SOURCE_PINS', dict(books=books, original_source_metadata=pin(source_path),
                               original_model_metadata=pin(lm_path)))
    for lang in ('en', 'fi'):
        bs = [b for b in books if b['language'] == lang]
        texts = [normalize((ROOT / b['owned']['path']).read_text())
                 for b in bs if b['role'] == 'train']
        grams = []
        for order in range(1, 5):
            c = np.zeros(27 ** order, dtype=np.int64)
            for text in texts:
                seq = np.fromiter((abc.index(v) for v in text), np.int64)
                ix = np.zeros(len(seq) - order + 1, np.int64)
                for j in range(order):
                    ix = ix * 27 + seq[j:j + len(ix)]
                c += np.bincount(ix, minlength=len(c))
            grams.append(c.reshape((27,) * order))
        prob = (grams[0] + .1) / (grams[0].sum() + 2.7)
        tables = [np.log(prob)]
        for order in range(2, 5):
            prob = ((grams[order - 1] + 10 * np.expand_dims(prob, 0)) /
                    (grams[order - 1].sum(axis=-1, keepdims=True) + 10))
            tables.append(np.log(prob))
        native = G / ('lm_' + lang + '.bin')
        np.concatenate([x.ravel() for x in tables]).astype(np.float64).tofile(native)
        expected = next(m for m in prior['models'] if m['language'] == lang)
        assert pin(native)['sha256'] == expected['native_table']['sha256'], '1298_LM_MISMATCH'
        b = next(b for b in bs if b['role'] == 'heldout')
        held = normalize((ROOT / b['owned']['path']).read_text())
        seq = np.fromiter((abc.index(v) for v in held), np.int64)
        lp = tables[3][seq[:-3], seq[1:-2], seq[2:-1], seq[3:]]
        bpl = float(-lp.mean() / math.log(2))
        assert abs(bpl - expected['heldout_bits_per_letter']) < 1e-12
        lens = geometry()['lengths']
        width = sum(lens)
        # Nonoverlapping heldout blocks; these texts are never planted here.
        blocks = len(seq) // width
        costs = {f: [] for f in (0, .25, .5, .75)}
        independent_unigram = []
        for block in range(blocks):
            start = block * width
            for length in lens:
                row = seq[start:start + length]
                start += length
                values = []
                for i in range(length):
                    k = min(i + 1, 4)
                    values.append(-float(tables[k - 1][tuple(row[i - k + 1:i + 1])]) / math.log(2))
                independent_unigram.extend(-tables[0][row] / math.log(2))
                for frac in costs:
                    k = int(length * frac)
                    costs[frac].append((sum(values[k:]), length - k))
        measured = []
        for f, cells in costs.items():
            bits, unknown = map(sum, zip(*cells))
            measured.append(dict(known_fraction=f, suffix_bits=bits,
                                  unknown_letters=unknown, bits_per_unknown_letter=bits / unknown))
        # Isolate conditioning benefit using the exact same suffix, once with
        # its prefix and once with model context reset. A four-gram only uses
        # the last three prefix letters; no long-range conditional entropy is claimed.
        suffix_comparisons = []
        for frac in (.25, .5, .75):
            conditioned = reset = letters = 0
            for block in range(blocks):
                start = block * width
                for length in lens:
                    row = seq[start:start + length]
                    start += length
                    k0 = int(length * frac)
                    for i in range(k0, length):
                        k = min(i + 1, 4)
                        conditioned -= float(tables[k - 1][tuple(row[i - k + 1:i + 1])]) / math.log(2)
                        k = min(i - k0 + 1, 4)
                        reset -= float(tables[k - 1][tuple(row[i - k + 1:i + 1])]) / math.log(2)
                        letters += 1
            suffix_comparisons.append(dict(known_fraction=frac, letters=letters,
                with_prefix_bpl=conditioned / letters, suffix_reset_bpl=reset / letters,
                prefix_gain_bits_per_message=(reset - conditioned) / (9 * blocks)))
        receipts.append(dict(language=lang, heldout=b['id'], heldout_letters=len(seq),
                             heldout_was_never_used_as_plant_in_1283_or_this_task=True,
                             full_context_bpl=bpl, independent_unigram_bpl=float(np.mean(independent_unigram)),
                             unconditional_message_bpl=measured[0]['bits_per_unknown_letter'],
                             nonoverlapping_nine_message_blocks=blocks,
                             measurements=measured, same_suffix_conditioning=suffix_comparisons,
                             exact_1298_native_model=True, native=pin(native)))
        clock('stage0_language_checkpoint', language=lang, blocks=blocks)
    dump('LANGUAGE', dict(status='PASS', order=4, models=receipts,
                         limitation='Predictive cross-entropy under the solvers own finite-order model, not a proof of source entropy. Heldout role verified against pinned 1283 metadata; no whole-repository novelty claim.'))


if __name__ == '__main__':
    counts()
    language()
    clock('stage0_complete')
    dump('STAGE0', dict(status='PASS', checks='20 law/size exact row enumerations, per-reader no-double counts; five gauge/layout censuses; two exact native language models',
                       row_reader_convention='At 5-9/29/43/83 cards, sparse 3j uses min(27,floor(n/3)) letters. Dense A27 banks floor(n*j/27) at29/43 are separate receipt counts; 3j cannot be an unwrapped27-reader bank there.'))
