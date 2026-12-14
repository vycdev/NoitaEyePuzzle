"""W677: chance that an alternative pick formula turns a truncation 8-of-9 near miss into 9-of-9.

For uniformly random start states (numpy default_rng(6771)), deal 9 cards backward (slots 82..74) under
truncation T and under each alternative X. Under the null, a target whose first 8 cards equal T's and whose
ninth card differs from T's has its ninth card uniform over the other 74 cards, so
P(X rescues) = E[ 1{X first 8 == T first 8} * 1{X ninth != T ninth} ] / 74, and for a menu of alternatives
P(some X rescues) = E[ #distinct such ninth cards ] / 74.

Usage: python -I w677_rescue.py OUTDIR [N]
"""
import json
import sys
import time

import numpy as np

sys.path.insert(0, ".")
from w677_menu import P, PICKS  # noqa: E402

A = 16807
ALTS = {
    "V02_T_nolla_double": (["Td"] * 9, [1] * 9),
    "V03_T_cuda_const": (["Tc"] * 9, [1] * 9),
    "V04_T_float32": (["Tf"] * 9, [1] * 9),
    "V05_R_exact": (["R"] * 9, [1] * 9),
    "V06_R_float32": (["Rf"] * 9, [1] * 9),
    "V07_floor_iu_Sattolo": (["S"] * 9, [1] * 9),
    "V08_1plus_floor_iu": (["S1"] * 9, [1] * 9),
    "V09_T_skip_before_ninth": (["T"] * 9, [1] * 8 + [2]),
    "V10_T_ninth_from_other_end": (["T"] * 8 + ["Trev"], [1] * 9),
}


def deal(s0, picks, nadv):
    n = s0.size
    deck = np.tile(np.arange(83, dtype=np.int8), (n, 1))
    rows = np.arange(n)
    s = s0.copy()
    tail = np.empty((n, 9), dtype=np.int8)
    for k in range(9):
        for _ in range(nadv[k]):
            s = (A * s) % P
        i = 82 - k
        j = PICKS[picks[k]](i, s)
        tail[:, k] = deck[rows, j]
        tmp = deck[rows, i].copy()
        deck[rows, i] = deck[rows, j]
        deck[rows, j] = tmp
    return tail


def main():
    out = sys.argv[1]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 4_000_000
    rng = np.random.default_rng(6771)
    chunk = 500_000
    t0 = time.time()
    acc = {k: 0 for k in ALTS}
    agree8 = {k: 0 for k in ALTS}
    union_cards = 0
    rounding_only = 0
    done = 0
    while done < N:
        n = min(chunk, N - done)
        s0 = rng.integers(1, P, size=n, dtype=np.int64)
        tT = deal(s0, ["T"] * 9, [1] * 9)
        ninth = []
        for name, (pk, na) in ALTS.items():
            tX = deal(s0, pk, na)
            same8 = np.all(tX[:, :8] == tT[:, :8], axis=1)
            resc = same8 & (tX[:, 8] != tT[:, 8])
            agree8[name] += int(same8.sum())
            acc[name] += int(resc.sum())
            ninth.append(np.where(resc, tX[:, 8].astype(np.int16), -1))
        nin = np.stack(ninth, axis=1)
        nin.sort(axis=1)
        distinct = (nin >= 0) & np.concatenate([np.ones((n, 1), bool), nin[:, 1:] != nin[:, :-1]], axis=1)
        union_cards += int(distinct.sum())
        done += n
    res = dict(N=N, rng="numpy default_rng(6771) integers(1, P)", seconds=round(time.time() - t0, 1),
               alternatives={k: dict(P_first8_cards_agree_with_T=agree8[k] / N,
                                     P_rescue=acc[k] / N / 74) for k in ALTS},
               P_rescue_any_of_all=union_cards / N / 74)
    res["P_rescue_rounding_only"] = res["alternatives"]["V05_R_exact"]["P_rescue"]
    with open(out + "/rescue.json", "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
