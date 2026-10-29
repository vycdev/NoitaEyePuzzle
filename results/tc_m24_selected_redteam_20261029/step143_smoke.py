import random
from step143_mechanics import N, construct_actions, encode, scatter_decode

rng = random.Random(143)
readers = list(range(27))
actions = construct_actions(readers, list(range(41)), rng)
assert all(sorted(a) == list(range(N)) for a in actions)
assert all(a[r] != readers[i] for i, a in enumerate(actions) for r in readers)
initial = list(range(N))
rng.shuffle(initial)
letters = [rng.randrange(len(readers)) for _ in range(1027)]
ct = encode(initial, readers, actions, letters)
assert all(x != y for x, y in zip(ct, ct[1:]))
assert scatter_decode(initial, readers, actions, ct) == letters
print('PASS: 27 actions; 729 universal reader checks; 1027 symbol roundtrip; 0 adjacent doubles')
