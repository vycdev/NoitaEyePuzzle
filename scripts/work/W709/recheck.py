"""W709 re-encryption checks and the book-feedback rejoin invariant. Writes recheck.json."""
import json
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from w709lib import WORK, NB, all_settings, load_wires, decks, encode, decode, draw_round, Setting

wires = load_wires()
DK = decks()
res = dict(panels=0, prefix_reencrypt_exact=0, diverge_at_first_failure=0, witness_full_reencrypt=0)


def encode_with_ords(st, letters, ords):
    """Forward encryption using the observed copy ordinals instead of the selector (witness replay)."""
    prev, v, out = st.initial_prev(), 0, []
    for t, (x, q) in enumerate(zip(letters, ords)):
        L = [c for c in st.B if c != prev]
        shift = (st.k[t % len(st.k)] + v) % NB
        copies = [i for i in range(NB) if st.book[(i + shift) % NB] == x]
        i = copies[q]
        out.append(L[i])
        v = st.alpha.index(x) if st.fb == "rank" else (i + shift) % NB
        prev = L[i]
    return out


for st in all_settings():
    for w in wires:
        g = w[st.start:]
        letters, ords, counts, first, vs = decode(st, g)
        res["panels"] += 1
        first = len(g) if first is None else first
        e = encode(st, letters)
        assert e[:first] == g[:first]
        res["prefix_reencrypt_exact"] += 1
        if first < len(g):
            assert e[first] != g[first]
            res["diverge_at_first_failure"] += 1
        wit = encode_with_ords(st, letters, ords)
        assert w[:st.start] + wit == w          # full raw message incl. c0 and (for c3) the 66, 5 framing
        res["witness_full_reencrypt"] += 1

# Book-feedback invariant: with v_{t+1} = (i_t + k_t + v_t) mod 82, the E1-W1 difference of v changes only by
# i_E - i_W; over the shared run c38..c49 (equal glyph and equal previous glyph) it is constant. Decoders merge in
# the run iff sum_{t=25..37} (i_E(t) - i_W(t)) = 0 mod 82, whatever the keyword, book or selector.
e1, w1 = wires[0], wires[1]
inv = {}
for name, B in DK.items():
    pos = {c: j for j, c in enumerate(B)}
    def idx(w, t):
        return pos[w[t]] - (pos[w[t - 1]] < pos[w[t]])
    diffs = [(idx(e1, t) - idx(w1, t)) for t in range(25, 38)]
    total = sum(diffs) % NB
    run_equal = all(idx(e1, t) == idx(w1, t) for t in range(38, 50))
    inv[name] = dict(sum_mod82=total, per_position=diffs, run_index_equal=run_equal)
    # cross-check on random keys/books via the full decoder: v-difference constant over c38..c49 and equal to total
    import random
    rng = random.Random(709)
    for trial in range(200):
        word = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖ") for _ in range(rng.randint(1, 30)))
        lang = rng.randint(0, 1)
        st = Setting(name, None, rng.choice((1, 3)), lang, rng.choice(("group", "layers", "cycle")), word, "book", "key")
        alpha = st.alpha
        # random book over the alphabet (every letter at least once)
        book = list(alpha) + [rng.choice(alpha) for _ in range(NB - len(alpha))]
        rng.shuffle(book)
        st.book = "".join(book)
        vE = decode(st, e1[st.start:])[4]
        vW = decode(st, w1[st.start:])[4]
        ds = {(vE[t - st.start] - vW[t - st.start]) % NB for t in range(38, 51) if t - st.start < len(vE)}
        assert ds == {total}, (name, trial, ds, total)
    inv[name]["random_key_book_trials_agree"] = 200
res["book_feedback_invariant"] = inv
(WORK / "recheck.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
