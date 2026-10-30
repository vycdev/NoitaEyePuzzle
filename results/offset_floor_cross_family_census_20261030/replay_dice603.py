"""Separately written encoder: explicit output labels and position pulls."""
def codec(k,seq,decode=False,start=None):
    # The only group operation here initializes a supplied starting state.
    starts=k['initial'] if start is None else start
    deck=[]
    for j,g in enumerate(k['voices']):deck.extend(k['D'][g['offset']+p] for p in g['mul'][starts[j]])
    reads=k['read_global'];out=[]
    for value in seq:
        bank=[deck[p] for p in reads]
        assert len(set(bank))==k['A']
        if decode:a=bank.index(value);out.append(a)
        else:a=value;out.append(bank[a])
        deck=[deck[p] for p in k['actions'][a]]
    return out
def verify(q):
    if q['id']=='K0':
        from replay_k0603 import verify as inherited
        return inherited(q)
    k=q['key'];count=0
    for p,s in zip(q['pt'],q['S']):
        assert codec(k,p)==s and codec(k,s,True)==p
        count+=len(s)
    return count
