"""Audit only the sealed best keys. No search or fallback selection."""
from bisect import bisect_left


def verify(gate,wire,alphabet,heads,locs,digits,out,replay):
    assert not out.get('cap') and out['cpu'] <= 180
    assert out['searched']==out['shortlisted']==1856
    # Reconstruct the reading from physical coordinates, with no JSON values.
    panels = [[sum(cells[k]*w for k,w in zip(group,(25,5,1)))
               for group in groups] for cells,groups in zip(digits,locs)]
    assert [r[0] for r in panels] == heads
    support = sorted(set().union(*(row[1:] for row in panels)))
    assert support == alphabet and len(support)==83
    observed = [[bisect_left(support,v) for v in row[1:]] for row in panels]
    assert observed == wire and tuple(map(len,observed)) == gate.audit.LENS
    assert all(row[0]==66 for row in observed)
    shifts = []
    for row in observed:
        unclocked = []
        for tick in range(1,len(row)):
            chart = list(range(83))
            chart.remove(row[tick-1])
            chart = chart[(17*tick)%82:] + chart[:(17*tick)%82]
            unclocked.append(chart.index(row[tick]))
        shifts.append(unclocked)
    assert shifts == gate.running.ranks(wire)
    assert out['winners'] == sorted(out['winners']) and out['winners']
    texts, checks = set(), []
    for key in out['winners']:
        a,b,h = key
        assert 1<=a<=8 and 1<=b<=8 and 0<=h<29
        # The adjugate is the inverse since det=1. Compare to sequential undo.
        text = gate.audit.invert(observed,key)
        assert text == [[h]+gate.running.restore(s,(a,b)) for s in shifts]
        texts.add(tuple(map(bytes,text)))
        scores = {lang:gate.audit.score(text,table) for lang,table in replay.items()}
        assert max(scores.values()) == out['best']
        lang = 'EN' if scores['EN']==out['best'] else 'FI'
        if out['offer'] and key==out['winners'][0]:
            assert out['offer']==dict(text=text,key=key,scores=scores,language=lang)
        regenerated = gate.audit.forward(text,key)
        assert regenerated == observed == gate.running.emit(text,key)
        for row,rawhead,groups,cells in zip(regenerated,heads,locs,digits):
            raw = [rawhead]+[support[v] for v in row]
            assert len(raw)==len(groups)
            rebuilt = {}
            for v,group in zip(raw,groups):
                for cell in reversed(group):
                    v,d = divmod(v,5)
                    rebuilt[cell] = d
                assert v==0
            assert rebuilt == cells
        checks.append(dict(key=key,scores=scores,language=lang,
                           text_sha256=gate.digest(gate.dumps(text))))
    assert len(texts)==out['distinct'] and (out['offer'] is None)==(len(texts)>1)
    return dict(checks=checks,distinct=len(texts),ranks=sum(map(len,wire)),
                pairs=sum(len(s)//2 for s in shifts),singletons=sum(len(s)%2 for s in shifts),
                physical_cells_including_frame=sum(map(len,digits)),
                internal66=sum(row[1:].count(66) for row in wire))
