"""Exact membership tests for the public Eye copy-window partial maps."""
from collections import Counter
from functools import cache
import itertools
import math
import random

DIGITS = tuple((n // 25, n // 5 % 5, n % 5) for n in range(125))
BANK = tuple(range(83))
IDENTITY = tuple(range(125))
ORDERS = tuple(itertools.permutations(range(3)))
DIGIT_PERMS = tuple(itertools.permutations(range(5)))
UNITS = {m: tuple(a for a in range(1, m) if math.gcd(a, m) == 1) for m in (83, 125)}


def rank(digits):
    a, b, c = digits
    return 25 * a + 5 * b + c


def digit_map(order, perms):
    return tuple(rank(perms[i][v[j]] for i, j in enumerate(order)) for v in DIGITS)


def affine_map(rows, shift):
    return tuple(rank((sum(a * b for a, b in zip(row, v)) + t) % 5
                      for row, t in zip(rows, shift)) for v in DIGITS)


def modular_map(modulus, multiplier, shift):
    return tuple((multiplier * x + shift) % modulus for x in range(modulus))


def restricts_to_bank(permutation):
    return all(x < 83 for x in permutation[:83])


def partial_injection(arrows):
    return (len({a for a, _ in arrows}) == len(arrows) ==
            len({b for _, b in arrows}))


def translations(arrows):
    for order in ORDERS:
        offsets = (tuple((DIGITS[y][i] - DIGITS[x][j]) % 5 for i, j in enumerate(order))
                   for x, y in arrows)
        shift = next(offsets)
        if all(shift == offset for offset in offsets):
            yield digit_map(order, tuple(tuple((v + t) % 5 for v in range(5))
                                         for t in shift))


def permuted_digits(arrows):
    for order in ORDERS:
        forward = [[-1] * 5 for _ in range(3)]
        reverse = [[-1] * 5 for _ in range(3)]
        for x, y in arrows:
            for i, j in enumerate(order):
                a, b = DIGITS[x][j], DIGITS[y][i]
                if forward[i][a] not in (-1, b) or reverse[i][b] not in (-1, a):
                    break
                forward[i][a] = b
                reverse[i][b] = a
            else:
                continue
            break
        else:
            choices = [
                [p for p in DIGIT_PERMS if all(b == -1 or p[a] == b for a, b in enumerate(row))]
                for row in forward
            ]
            for perms in itertools.product(*choices):
                yield digit_map(order, perms)


def modular(arrows, modulus):
    x, y = arrows[0]
    candidates = UNITS[modulus]
    if modulus == 83 and len(arrows) > 1:
        x2, y2 = arrows[1]
        candidates = ((y2 - y) * pow((x2 - x) % modulus, -1, modulus) % modulus,)
    for multiplier in candidates:
        shift = (y - multiplier * x) % modulus
        if multiplier and all((multiplier * a + shift) % modulus == b for a, b in arrows[1:]):
            yield modular_map(modulus, multiplier, shift)


def subtract(left, factor, right):
    return tuple((x - factor * y) % 5 for x, y in zip(left, right))


def echelon_extend(basis, vector):
    for pivot, row in sorted(basis.items()):
        vector = subtract(vector, vector[pivot], row)
    for i, digit in enumerate(vector):
        if digit:
            basis[i] = tuple(v * pow(digit, -1, 5) % 5 for v in vector)
            return True
    return False


def affine(arrows):
    """Eliminate the equations on affine differences over F5, then extend the image basis."""
    x, y = (DIGITS[a] for a in arrows[0])
    rows = {}
    for left, right in arrows[1:]:
        u = subtract(DIGITS[left], 1, x)
        v = subtract(DIGITS[right], 1, y)
        for pivot, (row, image) in sorted(rows.items()):
            factor = u[pivot]
            u = subtract(u, factor, row)
            v = subtract(v, factor, image)
        for i, digit in enumerate(u):
            if digit:
                inv = pow(digit, -1, 5)
                rows[i] = (tuple(z * inv % 5 for z in u), tuple(z * inv % 5 for z in v))
                break
        else:
            if any(v):
                return
    image_basis = {}
    if not all(echelon_extend(image_basis, image) for _, image in rows.values()):
        return
    missing = tuple(sorted(set(range(3)) - rows.keys()))

    def extensions(index, basis):
        if index == len(missing):
            yield tuple(sorted(rows.items()))
            return
        pivot = missing[index]
        unit = tuple(int(i == pivot) for i in range(3))
        for v in DIGITS[1:]:
            enlarged = basis.copy()
            if echelon_extend(enlarged, v):
                rows[pivot] = unit, v
                yield from extensions(index + 1, enlarged)
                del rows[pivot]

    for extension in extensions(0, image_basis):
        permutation = []
        for d in DIGITS:
            u = subtract(d, 1, x)
            v = y
            for pivot, (row, image) in extension:
                factor = u[pivot]
                u = subtract(u, factor, row)
                v = subtract(v, -factor, image)
            assert not any(u)
            permutation.append(rank(v))
        yield tuple(permutation)


def digit_bank_stabilizer():
    profiles = [Counter(DIGITS[n][i] for n in BANK) for i in range(3)]
    for order in ORDERS:
        choices = [
            [p for p in DIGIT_PERMS
             if all(profiles[j][a] == profiles[i][p[a]] for a in range(5))]
            for i, j in enumerate(order)
        ]
        for perms in itertools.product(*choices):
            action = digit_map(order, perms)
            if restricts_to_bank(action):
                yield action


@cache
def digit_stabilizers():
    return tuple(digit_bank_stabilizer())


def affine_bank_candidates():
    """Every output-coordinate row must preserve its five population counts."""
    profiles = [Counter(DIGITS[n][i] for n in BANK) for i in range(3)]
    rows = [[] for _ in range(3)]
    for a, b, c in DIGITS[1:]:
        line = tuple((a * x + b * y + c * z) % 5 for x, y, z in DIGITS)
        counts = Counter(line[:83])
        for shift in range(5):
            shifted = Counter({(x + shift) % 5: count for x, count in counts.items()})
            for i, profile in enumerate(profiles):
                if shifted == profile:
                    rows[i].append(tuple((x + shift) % 5 for x in line))
    return rows


def bank_stabilizers():
    g1 = tuple(action for order in ORDERS for shifts in DIGITS
               if restricts_to_bank(action := digit_map(order, tuple(
                   tuple((v + t) % 5 for v in range(5)) for t in shifts))))
    g2 = digit_stabilizers()
    affine_rows = affine_bank_candidates()
    g3 = []
    for a, b, c in itertools.product(*affine_rows):
        action = tuple(25 * x + 5 * y + z for x, y, z in zip(a, b, c))
        # A singular affine map has image size at most 25.
        if restricts_to_bank(action) and len(set(action[:83])) == 83:
            assert len(set(action)) == 125
            g3.append(action)
    g4 = tuple(action for a in UNITS[125] for b in range(125)
               if restricts_to_bank(action := modular_map(125, a, b)))
    return {"G1": g1, "G2": g2, "G2S": g2, "G3": tuple(g3), "G4-125": g4}, [
        len(rows) for rows in affine_rows]


def completions(group, arrows):
    if not partial_injection(arrows):
        return
    if group == "G1":
        yield from translations(arrows)
    elif group == "G2":
        yield from permuted_digits(arrows)
    elif group == "G2S":
        yield from (p for p in digit_stabilizers() if all(p[x] == y for x, y in arrows))
    elif group == "G3":
        yield from affine(arrows)
    else:
        yield from modular(arrows, int(group.split("-")[1]))


def fits(group, arrows):
    return not arrows or next(completions(group, arrows), None) is not None


def random_action(group, rng, bank):
    if group == "G1":
        return digit_map(rng.choice(ORDERS), tuple(
            tuple((v + t) % 5 for v in range(5)) for t in rng.choice(DIGITS)))
    if group == "G2":
        return digit_map(rng.choice(ORDERS), tuple(rng.choice(DIGIT_PERMS) for _ in range(3)))
    if group == "G2S":
        return rng.choice(bank)
    if group == "G3":
        while True:
            action = affine_map(rng.choices(DIGITS, k=3), rng.choice(DIGITS))
            if len(set(action)) == 125:
                return action
    modulus = int(group.split("-")[1])
    return modular_map(modulus, rng.choice(UNITS[modulus]), rng.randrange(modulus))


def shape(arrows):
    forward = dict(arrows)
    incoming = set(forward.values())
    seen = set()
    paths = []
    cycles = []
    for start in sorted(forward.keys() - incoming):
        x, steps = start, 0
        while x in forward:
            seen.add(x)
            x = forward[x]
            steps += 1
        paths.append(steps)
    for start in sorted(forward.keys() - seen):
        if start in seen:
            continue
        x, steps = start, 0
        while x not in seen:
            seen.add(x)
            x = forward[x]
            steps += 1
        assert x == start
        cycles.append(steps)
    return {"cycle_lengths": sorted(cycles), "open_path_arrows": sorted(paths)}


def renamed(arrows, names):
    return tuple((names[a], names[b]) for a, b in arrows)


def compose(left, right):
    return tuple(left[x] for x in right)


def inverse(permutation):
    out = [0] * len(permutation)
    for i, j in enumerate(permutation):
        out[j] = i
    return tuple(out)


def validate(stabilizers):
    """Random controls plus every enumerated physical stabilizer and low-rank cases."""
    output = {}
    for i, group in enumerate((*stabilizers, "G4-83")):
        rng = random.Random(174000 + i)
        accepted = rejected = short = 0
        for n in range(200):
            p = random_action(group, rng, stabilizers.get(group))
            xs = rng.sample(range(len(p)), 20 + n % 11)
            arrows = tuple((x, p[x]) for x in xs)
            witness = next(completions(group, arrows), None)
            accepted += witness is not None and all(witness[x] == y for x, y in arrows)
            assert len(set(p)) == len(p)
            short += fits(group, arrows[:1 + n % 4])
            null = rng.sample(range(len(p)), len(xs))
            rejected += not fits(group, tuple(zip(xs, null)))
        physical = stabilizers.get(group, ())
        for action in physical:
            assert fits(group, tuple(enumerate(action[:83])))
        assert (accepted, rejected, short) == (200, 200, 200), (group, accepted, rejected, short)
        output[group] = dict(group_maps_fit=accepted, uniform_permutations_rejected=rejected,
                             short_group_maps_fit=short, physical_stabilizer_replay=len(physical))
    return output
