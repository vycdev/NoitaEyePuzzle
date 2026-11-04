"""Independent physical-card encrypter from marathon61/62/63 equations.

No adapter code, action tables, or production encoder is imported here.
The key names the initial site of each public glyph in the engine chart.
"""
def encrypt(model, word, naming, plaintext):
    assert sorted(naming) == list(range(83))
    u, v = word[:2]
    if model.startswith('M61_'):
        readers = [2 * ((a + v) % 30) for a in range(30)]
    else:
        alphabet = []
        for a in ([u, v] + list(range(30)) if model == 'M62_K1' else range(30)):
            if a not in alphabet:
                alphabet.append(a)
        readers = [alphabet.index(a) + 1 for a in range(30)]
    physical = dict(zip([83*a//30 for a in range(30)], readers))
    remaining = iter(sorted(set(range(83)) - set(readers)))
    for site in range(83):
        if site not in physical:
            physical[site] = next(remaining)
    initial = [physical[p] for p in naming]
    moves = []
    bank = list(range(0, 60, 2))
    other = [p for p in range(83) if p not in bank]
    for a in range(30):
        b = (a + v) % 30
        if not model.startswith('M61_'):
            move = [(p - readers[a]) % 83 for p in range(83)]
        elif b == 0:
            move = [(p - 1) % 83 for p in range(83)]
        elif model == 'M61_A1':
            sign = 1 if b % 2 == 0 else -1
            shift = 2 * ((b + u) % 15) + (1 if sign == 1 else 53)
            move = [(sign * (p - shift)) % 83 for p in range(83)]
        else:
            # The marathon rotates each rank list, then advances one site.
            inverse_rotation = {}
            for group, shift in [(bank, b + u), (other, 3 * b + u)]:
                for i, p in enumerate(group):
                    inverse_rotation[p] = group[(i - shift) % len(group)]
            move = [(inverse_rotation[p] - 1) % 83 for p in range(83)]
        assert sorted(move) == list(range(83))
        moves.append(move)
    ciphertext = []
    for text in plaintext:
        positions = initial[:]
        output = []
        for a in text:
            output.append(positions.index(readers[a]))
            positions = [moves[a][p] for p in positions]
        ciphertext.append(output)
    return ciphertext

def replay(model, word, naming, plaintext, ciphertext):
    assert encrypt(model, word, naming, plaintext) == ciphertext
    return sum(map(len, plaintext))
