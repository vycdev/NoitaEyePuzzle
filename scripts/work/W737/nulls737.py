"""W737 descriptive null (h=1): relabel the 83 symbols of all nine panels by one random permutation (66 and 5 fixed,
c0 kept), keeping openings, splits, rejoins and no-doubles; record card-level savings bounds. Random(737)."""
import json
import random
import sys
import w737lib  # noqa: F401  (puts scripts/work/W711 on the path in the repository layout)
from w711lib import decks, load_eyes, events
from w737lib import Setting, event_states


def relabel(rows, rng):
    others = [c for c in range(83) if c not in (66, 5)]
    perm = others[:]
    rng.shuffle(perm)
    mp = dict(zip(others, perm))
    mp[66], mp[5] = 66, 5
    return [[r[0]] + [mp[c] for c in r[1:]] for r in rows]


def main(reps):
    dk = decks()
    rows = load_eyes()
    rng = random.Random(737)
    out = []
    for rep in range(reps):
        rr = relabel(rows, rng)
        for deck in ("D9", "D82", "D83"):
            B, s0 = dk[deck]
            for frame in ("c1", "c3"):
                evp = events(rr, B, frame)
                st = event_states(s0, 1, max(len(e) for e in evp) + 1)
                S = Setting(evp, st)
                rec = {"rep": rep, "deck": deck, "frame": frame}
                for mode in ("rel", "B"):
                    dom = S.card_level(mode)
                    sb, nc = S.savings_bound(dom)
                    rec[mode] = [round(sb, 3), nc]
                out.append(rec)
                print(json.dumps(rec), flush=True)
    json.dump(out, open("nulls_h1.json", "w"), indent=0)


if __name__ == "__main__":
    main(int(sys.argv[1]))
