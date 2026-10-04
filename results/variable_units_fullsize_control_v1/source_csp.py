"""Synthetic bounded matcher for a global homophonic variable-string codebook.

Each numeric cipher label emits one shared nonempty target substring of length
1..max_unit_length. Segmentation and independent source offsets are unknown.
This file is synthetic-only and does not read any puzzle or saved-result input.
"""

class NodeCap(Exception):
    pass


def solve(bodies, source_texts, max_unit_length=3, node_cap=200000):
    if len(bodies) != len(source_texts) or not bodies:
        raise ValueError('one finite source string per body required')
    if not 1 <= max_unit_length <= 3 or node_cap < 1:
        raise ValueError('fixed bound 1..3 and positive node cap required')
    if any(not body or any(type(c) is not int or c < 0 for c in body) for body in bodies):
        raise ValueError('nonempty bodies of nonnegative integer labels required')
    if any(type(t) is not str for t in source_texts):
        raise ValueError('source strings must be text')
    key = {}
    nodes = 0

    def tick():
        nonlocal nodes
        if nodes >= node_cap:
            raise NodeCap
        nodes += 1

    def body_offsets(bi, key_snapshot):
        text = source_texts[bi]
        labels = bodies[bi]
        # Starts are exhaustive; target end is implicit in the variable unit lengths.
        for start in range(len(text) + 1):
            yield start

    def fit_body(bi, label_i, pos, next_body):
        tick()
        if label_i == len(bodies[bi]):
            return next_body(bi + 1)
        label = bodies[bi][label_i]
        text = source_texts[bi]
        if label in key:
            unit = key[label]
            if text.startswith(unit, pos):
                return fit_body(bi, label_i + 1, pos + len(unit), next_body)
            return None
        for width in range(1, max_unit_length + 1):
            end = pos + width
            if end > len(text):
                break
            key[label] = text[pos:end]
            found = fit_body(bi, label_i + 1, end, next_body)
            del key[label]
            if found is not None:
                return found
        return None

    def search_body(bi):
        tick()
        if bi == len(bodies):
            return dict(key)
        text = source_texts[bi]
        labels = bodies[bi]
        lo = sum(len(key[c]) if c in key else 1 for c in labels)
        hi = sum(len(key[c]) if c in key else max_unit_length for c in labels)
        for start in range(len(text) + 1):
            if not (lo <= len(text) - start):
                continue
            # For the current body's endpoint, permit every source offset, but
            # the body must finish at a real prefix boundary, not consume filler.
            def continuation(next_bi):
                return search_body(next_bi)
            found = fit_body(bi, 0, start, continuation)
            if found is not None:
                # The fit recursion may stop before arbitrary trailing source text;
                # require the chosen endpoint to be allowed by any source offset.
                return found
        return None

    try:
        found = search_body(0)
        status = 'MATCHED_FINITE_SOURCE' if found is not None else 'EXCLUDED_FINITE_SOURCE'
    except NodeCap:
        found = None
        status = 'UNKNOWN_NODE_CAP'
    return {'status': status, 'nodes': nodes, 'key': found,
            'max_unit_length': max_unit_length, 'node_cap': node_cap}


def verify(bodies, texts, record):
    if record['status'] != 'MATCHED_FINITE_SOURCE':
        if record['key'] is not None:
            raise ValueError('nonmatch must not return a key')
        return
    key = record['key']
    if not set(key) >= {c for body in bodies for c in body}:
        raise ValueError('key omits a used label')
    for body, text in zip(bodies, texts):
        encoded = ''.join(key[c] for c in body)
        if encoded not in text:
            raise ValueError('returned key fails literal source substring check')


def controls():
    # Shared unknown segmentation: 0=TH, 1=E, 2=RE is one planted witness.
    positive_bodies = [[0, 1, 0, 2, 1], [2, 0]]
    positive_text = 'xTHETHREExzRETHz'
    positive_texts = [positive_text, positive_text]
    positive = solve(positive_bodies, positive_texts, 3, 100000)
    if positive['status'] != 'MATCHED_FINITE_SOURCE':
        raise RuntimeError('variable-unit positive failed')
    verify(positive_bodies, positive_texts, positive)

    # Full bounded negative: no substring of ABCA is a square ww for |w|<=3.
    negative_bodies = [[0, 0]]
    negative_texts = ['ABCA']
    negative = solve(negative_bodies, negative_texts, 3, 100000)
    if negative['status'] != 'EXCLUDED_FINITE_SOURCE':
        raise RuntimeError('finite-source negative failed or unexpectedly capped')
    verify(negative_bodies, negative_texts, negative)

    capped = solve(positive_bodies, positive_texts, 3, 1)
    if capped['status'] != 'UNKNOWN_NODE_CAP':
        raise RuntimeError('cap must remain UNKNOWN')
    return {'status': 'PASS_SYNTHETIC_ONLY', 'puzzle_input_read': False,
            'positive': positive, 'negative': negative, 'cap_control': capped,
            'scope': 'bounded variable-string homophones, finite exact source windows, independent body offsets; no actual source or ciphertext test'}

if __name__ == '__main__':
    import json
    print(json.dumps(controls(), indent=2, sort_keys=True))

