P = 2**31 - 1
A = 16807
SEED = 234899046

def deck_from(seed, mode):
    """mode 'round': j=(i*s+p//2)//p ; mode 'trunc': j=((i+1)*s)//p. Descending i=82..1, one step before each draw."""
    s = seed
    d = list(range(83))
    for i in range(82, 0, -1):
        s = A * s % P
        if mode == 'round':
            j = (i * s + P // 2) // P
        else:
            j = ((i + 1) * s) // P
        d[i], d[j] = d[j], d[i]
    return d, s

if __name__ == '__main__':
    dr, sr = deck_from(SEED, 'round')
    dt, st = deck_from(SEED, 'trunc')
    print('round tail', dr[74:], 'state', sr)
    print('trunc tail', dt[74:], 'state', st)
    print('round D[:74]', dr[:74])
    print('agree positions', sum(a == b for a, b in zip(dr, dt)))
    print('W2 chain under round', dr[54], dr[69], dr[46], dr[32], dr[26])
    print('W2 chain under trunc', dt[54], dt[69], dt[46], dt[32], dt[26])
