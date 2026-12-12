"""Find a two-cell certificate for the wrong charts on bank-legal full wires."""
from continuation import labels
from edits import blocks
from evaluate import revealed
from tree import OUT, save, load, w, flatten, inverse, audit, replay, legal, pair_check, perf_counter
from model import read_trace


def witness(p,key,hit,edit):
    b = p['menu'][key['index']]
    alt = b.copy()
    a,j,c,d = hit['move']
    alt[a],alt[j] = alt[j],alt[a]
    alt[c],alt[d] = alt[d],alt[c]
    original = [[h]+[key['bank'][w.LETTERS.index(c)] for c in word]
                for h,word in zip(key['heads'],key['words'])]
    wires = [w.emit_trace(b,p['reset'],r) for r in original]
    assert [x[:26] for x in wires]==p['wires']
    rows = [read_trace(inverse(alt),inverse(p['reset']),wire) for wire in wires]
    replay(alt,p['reset'],wires,rows)
    assert all(legal(alt,rows,27)) and pair_check(rows,p['depths'])
    chars = labels(key['words'],edit)
    assert blocks(flatten(r[1:26] for r in rows))==blocks(flatten(x[:25] for x in chars))
    equivalent = blocks(flatten(r[1:] for r in rows))==blocks(flatten(chars))
    prev = []
    clash = None
    for t in range(max(map(len,chars))):
        for i,word in enumerate(chars):
            if t>=len(word):
                continue
            cell = i,t,word[t],rows[i][t+1]
            for other in prev:
                if (other[2]==cell[2])!=(other[3]==cell[3]):
                    clash = [other,cell]
                    break
            if clash:
                break
            prev.append(cell)
        if clash:
            break
    assert equivalent==(clash is None)
    return dict(rune=p['rune'],move=hit['move'],edit=edit,sites=len(set(flatten(rows))),
                conflict=clash,full=equivalent)


if __name__ == '__main__':
    t = perf_counter()
    records = [witness(p,key,h,e) for (p,_,key),r in zip(revealed(),load(OUT/'bank.json')['records'])
               for h in r['wrong'] for e in h['edits']]
    print(records)
    save(OUT/'witness.json',dict(records=records,seconds=perf_counter()-t))
