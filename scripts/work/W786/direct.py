"""Independent enumeration using literal pool permutations and explicit H entries."""
import itertools
from collections import defaultdict, Counter

THREE = range(3)
PERMS = list(itertools.permutations(THREE))


def observations(ys, j, sig, pool, mode, d=None, late=0, restrict=None):
    """From panels directly. Return H-entry -> observations of (rank, permutation)."""
    seen = defaultdict(set)
    n = len(pool)
    for p, row in enumerate(ys):
        for t in range(j+1+late, len(row)):
            if restrict is not None and 9*t+p not in restrict:
                continue
            r = row[t]
            a, b = row[t-j-1], row[t-j]  # reverse key order consistently
            if mode == 'group':
                if d is None and (r == n or a == n or b == n):
                    continue
                a = pool[d if a == n else a]
                b = pool[d if b == n else b]
            seen[a, b].add((r, sig[t]))
    # A singleton H entry can always be filled after the tags.
    return {k: v for k, v in seen.items() if len(v) > 1}


def books(seen, pool, d, stats):
    """Enumerate possible orders separately per pool. Each supplies a partial H.
    Test their simultaneous extension by intersecting H domains and splitting pools."""
    n = len(pool)
    rows = [[r for r, x in enumerate(pool) if x == i] for i in range(n//3)]
    choices = [PERMS]*len(rows)
    if d is None:
        rows.append([n])
        choices.append([(i,) for i in THREE])
    byrank = defaultdict(list)
    for key, obs in seen.items():
        for r, s in obs:
            byrank[d if r == n and d is not None else r].append((key, s))
    tables = []
    for ranks, orders in zip(rows, choices):
        options = []
        for order in orders:
            H = {}
            valid = True
            for r, tag in zip(ranks, order):
                for key, s in byrank[r]:
                    h = s.index(tag)
                    if H.setdefault(key, h) != h:
                        valid = False
                        break
                if not valid:
                    break
            if valid:
                options.append((order, H))
        if not options:
            return None
        tables.append(options)

    def visit(tables):
        stats['branches'] += 1
        while True:
            domain = {}
            for options in tables:
                union = {}
                for _, H in options:
                    for key, h in H.items():
                        union[key] = union.get(key, 0) | (1 << h)
                for key, allowed in union.items():
                    mask = domain.get(key, 7) & allowed
                    if not mask:
                        return None
                    domain[key] = mask
            new = []
            changed = False
            for options in tables:
                left = [(order, H) for order, H in options
                        if all(domain[key] & (1 << h) for key, h in H.items())]
                if not left:
                    return None
                changed |= len(left) < len(options)
                new.append(left)
            tables = new
            if not changed:
                break
        # Identical local H maps differ only on unconstrained tags.
        todo = [i for i, opts in enumerate(tables) if len(opts) > 1
                and any(opt[1] != opts[0][1] for opt in opts)]
        if not todo:
            T = [-1]*(n+1)
            for ranks, opts in zip(rows, tables):
                for r, tag in zip(ranks, opts[0][0]):
                    T[r] = tag
            if d is not None:
                T[-1] = T[d]
            return tuple(T)
        i = min(todo, key=lambda a: (len(tables[a]), -len(tables[a][0][1])))
        for option in tables[i]:
            ans = visit(tables[:i]+[[option]]+tables[i+1:])
            if ans is not None:
                return ans
        return None

    return visit(tables)


def balanced(seen, n, stats):
    """Start with any H entry and try each value. It determines every incident tag,
    hence all touching H entries. Pack the resulting assignments into tag capacities."""
    incident = defaultdict(list)
    for key, obs in seen.items():
        for r, s in obs:
            incident[r].append((key, s))
    left = set(seen)
    blocks = []
    while left:
        start = min(left)
        choices = []
        for value in THREE:
            H, T = {start: value}, {}
            todo = [start]
            good = True
            while todo and good:
                key = todo.pop()
                for r, perm in seen[key]:
                    u = perm[H[key]]
                    if T.setdefault(r, u) != u:
                        good = False
                        break
                    for k, s in incident[r]:
                        if k not in H:
                            H[k] = s.index(u)
                            todo.append(k)
                        elif s[H[k]] != u:
                            good = False
                            break
            if good:
                left.difference_update(H)
                choices.append((T, Counter(T.values())))
        if not choices:
            return None
        blocks.append(choices)
    blocks.sort(key=lambda rows: -len(rows[0][0]))
    free = sorted(set(range(n+1)) - incident.keys())
    failed = set()

    def pack(i, room):
        if (i, room) in failed:
            return None
        stats['branches'] += 1
        if i == len(blocks):
            return dict(zip(free, [u for u in THREE for _ in range(room[u])]))
        for assignment, used in blocks[i]:
            rem = tuple(room[c]-used[c] for c in THREE)
            if min(rem) >= 0:
                tail = pack(i+1, rem)
                if tail is not None:
                    tail.update(assignment)
                    return tail
        failed.add((i, room))
        return None

    for extra in THREE:
        ans = pack(0, tuple(n//3 + (c == extra) for c in THREE))
        if ans is not None:
            return tuple(ans[r] for r in range(n+1))
    return None


def solve(ys, j, sig, pool, mode, d=None, late=0, restrict=None):
    seen = observations(ys, j, sig, pool, mode, d, late, restrict)
    stats = {'branches': 0}
    if mode == 'balanced':
        ans = balanced(seen, len(pool), stats)
    else:
        ans = books(seen, pool, d, stats)
    return ans, stats
