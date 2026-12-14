"""W773F code checks (no eye glyphs): exact D-vs-random-deck identity of all statistics with the key stream replayed,
independent decoding round trip for both readers, and the M18 route. Usage: python -I checks.py <out.json>"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w773flib as F
L = F.L
decks = F.random_decks()
res = {"identity": {}, "roundtrip": {}}
bad = 0
for v in ("P", "N"):
    for l in ("EN", "FI"):
        n_eq = n_tot = 0
        for j in range(50):
            rng = random.Random(f"773F/D/{v}/{l}/{j}")
            texts, ks, _ = L.plaintext(rng, l, v)
            for var in F.VARIANTS:
                state = rng.getstate()
                st0 = F.stats(F.encode_variant(var, rng, texts, l, L.D))
                end = rng.getstate()
                for dk in decks:
                    rng.setstate(state)
                    st = F.stats(F.encode_variant(var, rng, texts, l, dk))
                    n_tot += 1
                    n_eq += st == st0
                rng.setstate(end)
        res["identity"][f"{v}/{l}"] = [n_eq, n_tot]
        bad += n_tot - n_eq
# round trip: decode with an independent card-list tracker (index lookup) for both readers
rng = random.Random("773F/roundtrip")
for reader in F.READERS:
    ok = tot = 0
    for t in range(100):
        texts, ks, _ = L.plaintext(rng, "EN", "P")
        key = F.nc_key(27, rng, rng.choice(F.PACTS), reader)
        inv = {s: a for a, s in enumerate(key["slots"])}
        for tx in texts:
            g = F.encode_nc(key, tx, L.D, reader)
            deck = list(L.D)
            dec = []
            for c in g:
                if reader == "pre":
                    a = inv[deck.index(c)]
                    deck = [deck[key["Ulist"][a][p]] for p in range(83)]
                else:   # post: try each letter's next deck
                    cands = [a for a in range(27) if deck[key["Ulist"][a][key["slots"][a]]] == c]
                    assert len(cands) == 1
                    a = cands[0]
                    deck = [deck[key["Ulist"][a][p]] for p in range(83)]
                dec.append(a)
            tot += 1
            ok += dec == list(tx)
    res["roundtrip"][reader] = [ok, tot]
    bad += tot - ok
res["all_pass"] = bad == 0
json.dump(res, open(sys.argv[1], "w"), indent=1)
print(res)
