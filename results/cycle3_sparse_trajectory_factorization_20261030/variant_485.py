"""The single pre-proved support-selector circuit. No source or key prior."""


def add_selectors(var, exactly, clauses, legal_lists, n):
    for a, rows in enumerate(legal_lists):
        for role in range(3):
            exactly([var('s', a, role, q) for q in range(n + 1)])
        for j, action in enumerate(rows):
            moved = [q for q in range(n) if action[q] != q]
            if moved:
                u = min(moved)
                support = (u, action[u], action[action[u]])
            else:
                support = (n, n, n)
            for role, q in enumerate(support):
                clauses.append([-var('a', a, j), var('s', a, role, q)])


def transition(var, clauses, previous, following, a, ident, n):
    hit = [var('h', *ident, role) for role in range(3)]
    for q in range(n):
        clauses.append([-previous[(q + 1) % n]] +
                       [var('s', a, role, q) for role in range(3)] +
                       [following[q]])
    for role in range(3):
        for q in range(n):
            selector = var('s', a, role, q)
            source = previous[(q + 1) % n]
            clauses.append([-selector, -source, hit[role]])
            clauses.append([-selector, source, -hit[role]])
        clauses.append([-var('s', a, role, n), -hit[role]])
    # T: U -> V -> W -> U; face transport uses T inverse after shift -1.
    for source_role, target_role in ((0, 2), (1, 0), (2, 1)):
        for q in range(n):
            clauses.append([-hit[source_role], -var('s', a, target_role, q),
                            following[q]])
