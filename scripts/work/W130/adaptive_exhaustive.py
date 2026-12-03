"""Exhaust affine-output classes of five replies to certify eight-query recovery."""

from array import array
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from time import perf_counter

from adaptive import axis_atlas, make_branches, simple_value
from adaptive_error import candidates, sixth_query, value
from partial import cube_values
from screen import OUT, P


BULK_CELLS = ((3, 3), (4, 7), (5, 11), (6, 15), (3, 23), (4, 31), (5, 53), (6, 17))
FALLBACK_LIMIT = 10_000
TOTAL_SECONDS = 900
INVERSES = (0, *(pow(v, -1, P) for v in range(1, P)))
OMISSIONS = tuple(tuple(i for i in range(5) if i != omitted) for omitted in range(5))


def normalize(word):
    first = word[0]
    pivot = next((v for v in word[1:] if v != first), None)
    if pivot is None:
        return None, first, 0
    gain = INVERSES[(pivot - first) % P]
    return tuple((v - first) * gain % P for v in word), first, gain


def projection_profiles(prefix):
    return tuple(normalize(tuple(prefix[i] for i in positions)) for positions in OMISSIONS)


def normalized_prefixes():
    yield (0, 0, 0, 0, 0)
    for pivot in range(1, 5):
        for suffix in product(range(P), repeat=4 - pivot):
            yield (*((0,) * pivot), 1, *suffix)


def family_histograms(atlas, point):
    cubes = cube_values(P)
    exact = {}
    profile_tables = [{} for _ in OMISSIONS]
    total = 0
    for prefix, forms in make_branches(atlas):
        out = tuple(simple_value(form, *point, cubes) for form in forms)
        exact[prefix] = out
        total += len(forms)
        for table, (signature, base, gain) in zip(profile_tables, projection_profiles(prefix)):
            assert signature is not None
            counts = table.get(signature)
            if counts is None:
                counts = array('H', [0]) * P
                table[signature] = counts
            for z in out:
                counts[(z - base) * gain % P] += 1
    assert total == 585398
    return exact, tuple({key: (bins, max(bins)) for key, bins in profiles.items()} for profiles in profile_tables)


def statistics(prefix, exact, profiles):
    norm, base, inverse_gain = normalize(prefix)
    standardized = exact.get(norm, ())
    clean = tuple((base + z * INVERSES[inverse_gain]) % P for z in standardized)
    fitted = []
    for table, (signature, shift, gain) in zip(profiles, projection_profiles(prefix)):
        group = table.get(signature)
        if group is not None:
            bins, maximum = group
            fitted.append((bins, shift, gain, maximum))
    return clean, fitted


def projection_sum(reply, fitted):
    return sum(bins[(reply - shift) * gain % P] for bins, shift, gain, _ in fitted)


def check_histogram(point, exact, profiles, audits):
    for prefix, clean, used in audits:
        got_clean, fitted = statistics(prefix, exact, profiles)
        clean_counts = Counter(value(form, *point, P) for form in clean)
        used_counts = Counter(value(form, *point, P) for form in used)
        assert Counter(got_clean) == clean_counts
        assert {z: projection_sum(z, fitted) - 5 * clean_counts[z] for z in range(P)} == {
            z: used_counts[z] for z in range(P)
        }


def policy_status(prefix, exact, profiles):
    clean, fitted = statistics(prefix, exact, profiles)
    if not fitted:
        assert not clean
        return 'impossible'
    if len(set(clean)) < len(clean):
        return 'remaining'
    if any(projection_sum(reply, fitted) + len(clean) - 6 > 19 for reply in clean):
        return 'remaining'
    if sum(maximum for _, _, _, maximum in fitted) + len(clean) > 39:
        if any(projection_sum(reply, fitted) + len(clean) > 39 for reply in range(P) if reply not in clean):
            return 'remaining'
    return 'certified'


def main():
    start = perf_counter()
    original = json.loads((OUT / 'adaptive_error.json').read_text(encoding='utf-8'))
    audit_prefixes = [tuple(item['prefix']) for source in ('records', 'diagnostic') for item in original[source][:12]]
    audits = [(prefix, *candidates(prefix, P)) for prefix in audit_prefixes]
    atlas = axis_atlas()
    pending = list(normalized_prefixes())
    assert len(pending) == P**3 + P**2 + P + 2
    digest = sha256()
    bulk = []
    certified = impossible = 0
    for point in BULK_CELLS:
        if not pending or perf_counter() - start >= TOTAL_SECONDS:
            break
        exact, profiles = family_histograms(atlas, point)
        check_histogram(point, exact, profiles, audits)
        remaining = []
        counts = Counter()
        for i, prefix in enumerate(pending):
            if i % 1024 == 0 and perf_counter() - start >= TOTAL_SECONDS:
                remaining.extend(pending[i:])
                break
            result = policy_status(prefix, exact, profiles)
            counts[result] += 1
            if result == 'certified':
                digest.update(bytes((*prefix, *point)))
            elif result == 'impossible':
                digest.update(bytes((*prefix, 0, 0)))
            else:
                remaining.append(prefix)
        certified += counts['certified']
        impossible += counts['impossible']
        bulk.append({'cell': point, 'certified': counts['certified'], 'impossible': counts['impossible'],
                     'remaining': len(remaining)})
        pending = remaining
    fallback = Counter()
    unfinished = []
    for i, prefix in enumerate(pending):
        if i >= FALLBACK_LIMIT or perf_counter() - start >= TOTAL_SECONDS:
            unfinished.extend(pending[i:])
            break
        clean, used = candidates(prefix, P)
        assert clean or used
        cell = sixth_query(clean, used)
        if cell is None:
            fallback['unresolved'] += 1
            unfinished.append(prefix)
        else:
            fallback['certified'] += 1
            digest.update(bytes((*prefix, *cell)))
    certified += fallback['certified']
    assert certified + impossible + len(unfinished) == P**3 + P**2 + P + 2
    result = {'seconds': perf_counter() - start, 'bulk': bulk, 'fallback': dict(fallback),
              'certified': certified, 'impossible': impossible, 'unresolved': len(unfinished),
              'first_unresolved': unfinished[:16], 'digest_sha256': digest.hexdigest(),
              'independent_prefixes_per_bulk_cell': len(audits), 'universal_optimum_eight': not unfinished}
    (OUT / 'adaptive_exhaustive.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
