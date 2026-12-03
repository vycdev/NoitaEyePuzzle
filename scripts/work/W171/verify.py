"""Replay a primitive merge certificate from observation coordinates."""

def original_link(rows, by_signature, scope, omit, prefix, literal, left, right, origin):
    p, i = left
    q, j = right
    signature, offset = origin
    if not signature:
        return (prefix and p != q and i == j == offset and i > 0
                and rows[p][1:i + 1] == rows[q][1:j + 1])
    if signature == "literal_section":
        return (literal and p != q and i == j == offset and any(
            0 <= start < min(len(rows[p]), len(rows[q])) - 1
            and rows[p][start:start + 2] == rows[q][start:start + 2]
            for start in (i - 1, i)
        ))
    pattern = by_signature[signature]
    return (left != omit and right != omit and offset in pattern.core
            and (scope == "all" or signature[offset] != ".")
            and (p, i - offset) in pattern.starts and (q, j - offset) in pattern.starts)


def verify_eye_links(rows, patterns, scope, omit, prefix, routes, *, literal=False):
    by_signature = {pattern.signature: pattern for pattern in patterns}
    verified = set()
    for route in routes:
        chain = tuple(map(tuple, route["cells"]))
        assert len(chain) >= 2
        assert len(route["origins"]) == len(chain) - 1
        for (left, right), origin in zip(zip(chain, chain[1:]), route["origins"]):
            assert original_link(rows, by_signature, scope, omit, prefix, literal,
                                 left, right, origin)
        verified.add(tuple(sorted((chain[0], chain[-1]))))
    return verified


def replay_certificate(rows, proof, operation_links):
    class_of = {}
    merges = 0

    def decode(ref):
        panel, observed, position, sign = ref
        assert 0 <= panel < len(rows)
        assert 0 <= position <= observed <= len(rows[panel]) and observed > 0
        assert sign in (1, -1)
        earlier = ("top",) if position == observed else ("site", panel, observed, position + 1)
        later = (("site", panel, observed, position) if position
                 else ("card", rows[panel][observed - 1]))
        if sign == -1:
            earlier, later = later, earlier
        return earlier, later, (panel, position), sign

    for left, right in proof["merges"]:
        source_a, target_a, label_a, sign_a = decode(left)
        source_b, target_b, label_b, sign_b = decode(right)
        assert sign_a == sign_b
        if label_a != label_b:
            assert label_a[1] and label_b[1], "resets only match within one body"
            assert tuple(sorted((label_a, label_b))) in operation_links
        assert class_of.get(source_a, source_a) == class_of.get(source_b, source_b)
        first = class_of.get(target_a, target_a)
        second = class_of.get(target_b, target_b)
        assert first != second
        class_of = {node: first if label == second else label for node, label in class_of.items()}
        class_of[first] = class_of[second] = first
        merges += 1

    a, b = proof["cards"]
    assert a != b and ("card", a) in class_of and ("card", b) in class_of
    assert class_of["card", a] == class_of["card", b]
    return merges
