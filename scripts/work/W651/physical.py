"""Reassemble the glyph stream from alternating physical rows without corpus.py."""
import json
from pathlib import Path


def reconstruct():
    docs = json.loads(Path('data/derived/messages.json').read_bytes())['messages']
    panels = []
    for name in 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split():
        d = docs[name]
        *rows,end = d['rendered_stream'].split('5')
        assert not end and len(rows)%2==0
        assert [list(map(int,s)) for s in rows]==d['rows']
        seq = []
        for u,v in zip(rows[::2],rows[1::2]):
            # Each up triangle consumes two upper digits and one lower.
            # The next consumes one upper and two lower in reverse.
            while u or v:
                assert len(u)>=2 and v
                seq.append(int(u[:2]+v[0],5))
                u,v = u[2:],v[1:]
                if u or v:
                    assert u and len(v)>=2
                    seq.append(int(v[1]+v[0]+u[0],5))
                    u,v = u[1:],v[2:]
        assert seq==d['values']
        panels.append(seq[1:])
    inventory = set().union(*panels)
    assert len(inventory)==83
    return [[sum(y<x for y in inventory) for x in p] for p in panels]
