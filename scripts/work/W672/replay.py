"""Forward implementation. No calls to the decryption code."""
BASE = 234899046
ALL = tuple(range(83))


def draws(seed, skip=0):
    state = seed * pow(16807, skip, 2147483647) % 2147483647

    def next_index(size):
        nonlocal state
        hi, lo = divmod(state, 127773)
        state = 16807 * lo - 2836 * hi
        if state < 0:
            state += 2147483647
        whole, frac = divmod(state * (size - 1), 2147483647)
        return whole + int(frac >= 1073741824)
    return next_index


def shuffle(next_index, src):
    # Undo the shuffle on slot names, then scatter original cards.
    n = len(src)
    steps = [(k-1, next_index(k)) for k in range(n, 1, -1)]
    destinations = list(range(n))
    for i, j in reversed(steps):
        destinations[j], destinations[i] = destinations[i], destinations[j]
    return scatter(src, destinations)


def scatter(items, dest):
    result = [None] * len(items)
    for i, x in enumerate(items):
        result[dest[i]] = x
    assert None not in result
    return result


def moves(op, next_index):
    rows = []
    if op == "pos":
        for site in ALL:
            tail = shuffle(next_index, [a for a in ALL if a != site])
            rows.append([site] + tail)
    elif op == "site":
        rows.append(list(ALL))
        for site in shuffle(next_index, ALL[1:]):
            order = shuffle(next_index, ALL)
            rows.append([site] + [order[0] if a == site else a for a in order[1:]])
    else:
        assert op == "gak"
        order = [0] + shuffle(next_index, ALL[1:])
        for site in ALL:
            rows.append([site] + [0 if a == site else a for a in order[1:]])
    return [([q.index(i) for i in ALL]) for q in rows]


def encrypt(op, texts):
    rand = draws(BASE, 82)
    first = shuffle(draws(BASE), ALL)
    book = first[:]
    if op in ("gak", "pos", "site"):
        apply = moves(op, rand)
    wire = []
    counter = 0
    for m, message in enumerate(texts):
        tag = first[74+m]
        fresh = {"plus": BASE+tag, "minus": BASE-tag, "idx0": BASE+m, "idx1": BASE+m+1}
        if op in fresh:
            book = shuffle(draws(fresh[op]), ALL)
        if op in ("gak", "pos", "site"):
            book = first[:]
        line = []
        for j, v in enumerate(message):
            if op in ("gak", "pos", "site"):
                book = scatter(book, apply[(v+1) % 83])
                card = book[0]
            elif op == "swap":
                b = rand(83)
                book[b], book[counter] = book[counter], book[b]
                counter = (counter+1) % 83
                card = book[v]
            elif op == "shuffle":
                book = shuffle(rand, book)
                card = book[v]
            elif op in fresh or op == "P":
                card = book[v]
            elif op == "D":
                card = book.index(v)
            elif op in ("k-", "k+"):
                k = first[:74][j % 74]
                card = (v + k if op == "k-" else v - k) % 83
            else:
                assert op in ("p+", "p-", "u+", "u-")
                shift = -rand(83) if op.endswith("+") else rand(83)
                x = (v + shift) % 83
                card = first[x] if op.startswith("p") else x
            line.append(card)
        wire.append(line)
    return wire
