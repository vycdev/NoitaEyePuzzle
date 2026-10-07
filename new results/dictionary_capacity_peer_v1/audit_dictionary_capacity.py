from itertools import permutations

MENUS = {
    "M1": (("A", "B", "A"), ("B", "C")),
    "M2": (("A", "B"), ("C", "D")),
    "M3": (("A", "A", "A"), ("B", "B", "B")),
    "M4": (("A", "B", "C"), ("C", "B", "A")),
    "M5": (("A", "B", "C", "D"),),
}


def first_depths(bodies):
    out = {}
    for body in bodies:
        for d, label in enumerate(body, 1):
            out[label] = min(out.get(label, d), d)
    return out


def bound_condition(bodies, m, h):
    depths = first_depths(bodies)
    max_t = max(map(len, bodies))
    checks = []
    for t in range(1, max_t + 1):
        u = sum(d <= t for d in depths.values())
        checks.append((t, u, m >= u - h - t + 1))
    return all(ok for _, _, ok in checks), checks, depths


def brute_feasible(depths, m, h):
    caps = {label: m + h + d - 2 for label, d in depths.items()}
    max_index = max(caps.values())
    labels = tuple(sorted(depths))
    for indices in permutations(range(max_index + 1), len(labels)):
        mapping = dict(zip(labels, indices))
        if all(mapping[label] <= caps[label] for label in labels):
            return True, mapping
    return False, None


cases = 0
for menu_name, bodies in MENUS.items():
    depths = first_depths(bodies)
    for h in (0, 1):
        for m in range(1, 5):
            predicted, checks, _ = bound_condition(bodies, m, h)
            brute, assignment = brute_feasible(depths, m, h)
            ordered = sorted(depths, key=lambda x: (depths[x], x))
            earliest = {label: i for i, label in enumerate(ordered)}
            caps = {label: m + h + d - 2 for label, d in depths.items()}
            earliest_legal = all(earliest[label] <= caps[label] for label in earliest)
            assert predicted == brute, (menu_name, m, h, predicted, brute, checks)
            assert predicted == earliest_legal, (menu_name, m, h, predicted, earliest, caps)
            cases += 1

# Scope control: M2, m=1, h=0 fails under one shared mapping. Two independent
# per-body maps can both be legal because each body's A/B or C/D ranks are 0,1.
bodies = MENUS["M2"]
shared_ok, _, depths = bound_condition(bodies, 1, 0)
assert not shared_ok
per_body_ok = True
for body in bodies:
    local_depths = first_depths((body,))
    local_ok, _, _ = bound_condition((body,), 1, 0)
    per_body_ok &= local_ok
assert per_body_ok

print(f"PASS: {cases} exhaustive shared-map cases; 5 fixed menus x h=0/1 x m=1..4")
print("Each case compared the necessary U(t) inequality with all injective index assignments")
print("in 0..max(cap), and checked the earliest-depth mapping explicitly.")
print("Control: M2, m=1, h=0 fails shared-map condition but succeeds with independent per-body maps.")
