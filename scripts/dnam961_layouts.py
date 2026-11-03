"""Frozen eight-layout menu. Layouts change deck entries, never sites or actions."""
from dnam961_common import *

IDS = ['ROW_MAJOR','COL5_WORD','COL7_ASC','KEYCOL6','REVERSE6','BOUST6','PILE_DEAL','KEYWORD_FIRST']

def parameters(name):
    if name == 'KEYCOL6':
        return list(itertools.product(range(6),repeat=2))
    if name == 'PILE_DEAL':
        return [(p,) for p in (3,4,5,7)]
    if name == 'KEYWORD_FIRST':
        return [(a,b,d) for a,b in itertools.product(range(6),repeat=2) for d in (0,1)]
    return [()]

def base(word, m=1, o=0, N=83):
    return [(m*x+o)%N for c in sorted(range(6),key=lambda c:(word[c],c)) for x in range(c,N,6)]

def route(name, word, q=(), N=83):
    columns = sorted(range(6),key=lambda c:(word[c],c))
    if name == 'ROW_MAJOR':
        out = list(range(N))
    elif name == 'COL5_WORD':
        out = [x for c in sorted(range(5),key=lambda c:(word[c],c)) for x in range(c,N,5)]
    elif name == 'COL7_ASC':
        out = [x for c in range(7) for x in range(c,N,7)]
    elif name == 'KEYCOL6':
        # Two-symbol keyword from the six column marks, cyclically repeated.
        out = [x for c in sorted(range(6),key=lambda c:(q[c%2],c)) for x in range(c,N,6)]
    elif name == 'REVERSE6':
        out = [x for c in columns for x in range(c,N,6)][::-1]
    elif name == 'BOUST6':
        fill = []
        for row in range((N+5)//6):
            line = list(range(6*row,min(6*row+6,N)))
            fill.extend(line[::-1] if row%2 else line)
        out = [fill[x] for c in columns for x in range(c,N,6)]
    elif name == 'PILE_DEAL':
        # Deal cyclically, pushing each new card onto its pile, stack piles left-first.
        p = q[0]
        out = [x for c in range(p) for x in list(range(c,N,p))[::-1]]
    elif name == 'KEYWORD_FIRST':
        # Mix by two six-column marks, then the unused faces ascending/descending.
        prefix = [x for c in q[:2] for x in range(c,N,6)]
        tail = list(range(N))[::1 if q[2]==0 else -1]
        out = list(dict.fromkeys(prefix+tail))
    else:
        raise ValueError(name)
    assert sorted(out)==list(range(N))
    return out

def deck(name, word, q=(), m=1, o=0, N=83):
    return [(m*x+o)%N for x in route(name,word,q,N)]

def renaming(before, after):
    assert sorted(before)==sorted(after)==list(range(len(before)))
    h = [None]*len(before)
    for a,b in zip(before,after):
        h[a] = b
    return h

