from random import Random
from tree import TMP, OUT, w, save, digest, canonical, flatten, perf_counter


def generate(i, rune, text, lengths, trie, depths):
    p = 48200 + i
    rng = Random(w.seed(p, 0))
    words, offsets, tries = [], [], []
    for a, length in enumerate(lengths):
        d = max((depths[b, a] for b in range(a)), default=0)
        prefix = next((words[b][:d] for b in range(a) if depths[b,a] == d), '')
        for attempt in range(1, 10001):
            start = rng.randrange(len(text) - length + 1)
            word = prefix + text[start+d:start+length]
            if all(w.common_prefix(other, word) == depths[b,a] for b, other in enumerate(words)):
                break
        else:
            raise RuntimeError('source cap')
        words.append(word)
        offsets.append(start)
        tries.append(attempt)
    assert all(words[a][:t+1] == words[b][:t+1] for t in range(25)
               for a,b in trie[t].items())
    base, reset, bank, heads, readers = w.key_for(p)
    raw, _ = w.encrypt(base, reset, words, bank, heads, readers)
    packet = dict(rune=rune, reset=reset, wires=[x[:26] for x in raw],
                  classes=list(canonical(flatten(x[:25] for x in words))),
                  depths=[(*pair, d) for pair, d in depths.items()])
    rng = Random(w.seed(p, 3))
    menu = [base]
    while len(menu) < 1000:
        candidate = w.legal_base(rng, bank)
        if candidate != base:
            menu.append(candidate)
    Random(w.seed(p, 4)).shuffle(menu)
    packet['menu'] = menu
    answer = dict(index=menu.index(base), offsets=offsets, attempts=tries, bank=bank,
                  heads=readers, words=words)
    return packet, answer


if __name__ == '__main__':
    start = perf_counter()
    lengths, trie, depths, _ = w.load_inputs()
    runes = w.book_runes('XLVIII')[24:]
    assert len(runes) == 24
    packets, keys = zip(*(generate(i, rune, text, lengths, trie, depths)
                          for i,(rune,text) in enumerate(runes)))
    save(TMP/'packets.json', packets)
    save(TMP/'evaluator.json', keys)
    save(OUT/'inputs.json', {f.name:digest(f) for f in
        [w.BOOK, w.REGISTRATION, TMP/'packets.json', TMP/'evaluator.json']})
    print('plant',perf_counter()-start)
