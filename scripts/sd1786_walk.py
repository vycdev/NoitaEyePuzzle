"""Bridge sound prefix domains to the exact physical practice search."""
from itertools import chain

from sd1786_rule import ASSETS, allowed_mask, observations


def restricted(case, root, guess, free):
    from rr1702_solver import legal_row, restrict_root

    rows = guess["T"]
    assert all(x in free or legal_row(row, x, case.readers, case.n) for x, row in enumerate(rows))
    pulled = [[(old + 1) % case.n for old in row] for row in rows]
    return restrict_root(case, root, pulled, free)


def try_walk(case, root, guess, free, rule, cap):
    from ctypes import CDLL, c_double, c_int
    import numpy as np
    from fm1577_common import decrypt

    current, why = restricted(case, root, guess, free)
    if current is None:
        return None, "UNSAT", {"reason": why}
    assert (case.n, case.a, len(case.crib)) == (83, 27, 9)
    n, a = case.n, case.a
    masks = current["root_domains"][:(a + 1) * n]
    if rule == "old":
        excluded = frozenset(range(a))
        pairs = [excluded] * a, [frozenset()] * a
    else:
        pairs = observations(case.crib, case.ciphertext, a)
    for letter in free:
        for site, mask in enumerate(allowed_mask(n, letter, case.readers, pairs)):
            masks[letter*n+site] &= mask
    q_domains = masks[a*n:]
    stats = dict(reset_singleton_slots=sum(mask.bit_count() == 1 for mask in q_domains))
    if any(not mask for mask in masks):
        return None, "UNSAT", stats
    native = CDLL(str(ASSETS / "physical-walk.dylib")).sd1786_walk
    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    uints = np.ctypeslib.ndpointer(np.uint64, flags="C_CONTIGUOUS")
    native.argtypes = [ints, ints, ints, ints, ints, ints, ints, uints, c_double, ints, uints]
    native.restype = c_int
    output = np.empty((a+1, n), dtype=np.intc)
    counts = np.zeros(3, dtype=np.uint64)

    def ints_of(values):
        return np.asarray(list(values), dtype=np.intc)

    clock = max(.05, cap)
    state = native(ints_of(map(len, case.crib)), ints_of(chain.from_iterable(case.ciphertext)),
                   ints_of(-1 if x is None else x for x in chain.from_iterable(case.crib)),
                   ints_of(case.readers), np.ascontiguousarray(guess["T"], dtype=np.intc),
                   ints_of(x in free for x in range(a)), ints_of(guess["q"]),
                   np.asarray([(mask & ((1 << 64)-1), mask >> 64) for mask in masks], dtype=np.uint64),
                   clock, output, counts)
    stats.update(zip(("nodes", "rows_tested", "resets_tested"), map(int, counts), strict=True))
    if state == 1:
        q, *rows = output.tolist()
        text = decrypt(case.ciphertext, q, rows, case.readers)
        assert text is not None
        return dict(q=q, T=rows, plaintext=text), "LEGAL_KEY", stats
    return None, "ARM_CPU_CAP" if state == 0 else "UNSAT", stats


def adjacent_menu_forks(case, root, guess, menus, free, stop):
    """Find single saved-menu changes that survive exact prefix arc support."""
    from time import process_time
    from rr1702_solver import pull_rows, restrict_root

    pulled = pull_rows(case, guess["T"])
    n = case.n
    result = []
    for letter, menu in enumerate(menus):
        if process_time() >= stop:
            break
        if letter in free or letter in case.moves or len(menu) < 2:
            continue
        reduced, _ = restrict_root(case, root, pulled, free | {letter})
        if reduced is None:
            continue
        masks = reduced["root_domains"][letter*n:(letter+1)*n]
        for rank, row in enumerate(menu[1:], 2):
            if process_time() >= stop:
                break
            if all(mask & (1 << ((old + 1) % n)) for old, mask in zip(row, masks, strict=True)):
                changed = pulled.copy()
                changed[letter] = [(old + 1) % n for old in row]
                compatible, _ = restrict_root(case, root, changed, free)
                if compatible is not None:
                    result.append((rank, letter, row))
    return sorted(result)
