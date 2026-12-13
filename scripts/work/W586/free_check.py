"""Re-enumerate necessary constraints by sets of start positions."""
from itertools import product,combinations


def variants(i,m,sep):
    text = ['IN THE POND','IN THE TREE','ON THE LEDGE','UNDER THE SUN'][i]
    if m[1]:
        text = text.replace('THE','#')
    text = str(i)+' '+('ONE ' if m[0] else '')+text
    fields = text.split()
    for gaps in product(('', '?') if sep else ('',),repeat=len(fields)-1):
        t = fields[0]+''.join(g+w for g,w in zip(gaps,fields[1:]))
        # In these phrases there are no triple runs.
        assert not any(a==b==c for a,b,c in zip(t,t[1:],t[2:]))
        yield ''.join(c.lower() if j and t[j-1]==c else c for j,c in enumerate(t))


def verify(p,sol,strict):
    cells = set()
    observations = []
    for r in sol:
        assert r.spelling in variants(int(r.spelling[0]),r.mode,True)
        assert r.start>=1 and r.glyphs==p[r.panel][r.start:r.stop]
        assert len(r.glyphs)==len(r.spelling)
        for j,(k,v) in enumerate(zip(r.spelling,r.glyphs)):
            cell = r.panel,r.start+j
            assert cell not in cells
            cells.add(cell)
            if k!='?':
                observations.append((k,v))
    for (a,x),(b,y) in combinations(observations,2):
        assert (x==y if a==b else not strict or x!=y)


def singles(p,t,strict):
    pairs = [(a,b) for a,b in combinations(range(len(t)),2) if '?' not in (t[a],t[b])]
    equal = [(a,b) for a,b in pairs if t[a]==t[b]]
    for j,x in enumerate(p):
        valid = range(1,len(x)-len(t)+1)
        for a,b in equal:
            valid = [s for s in valid if x[s+a]==x[s+b]]
        for s in valid:
            if strict and not all((x[s+a]==x[s+b])==(t[a]==t[b]) for a,b in pairs):
                continue
            yield j,s,s+len(t),[(c,x[s+i]) for i,c in enumerate(t) if c!='?']


def compatible(r,q,strict):
    j,a,b,t = r
    k,c,d,u = q
    if j==k and max(a,c)<min(b,d):
        return False
    # Compare same-token pairs first.
    for name,val in t:
        for name2,val2 in u:
            if name==name2 and val!=val2:
                return False
            if strict and val==val2 and name!=name2:
                return False
    return True


def clique(sets,strict):
    if not sets:
        return True
    lead,*tail = sorted(sets,key=len)
    for r in lead:
        reduced = []
        for others in tail:
            keep = [s for s in others if compatible(r,s,strict)]
            if not keep:
                break
            reduced.append(keep)
        else:
            if clique(reduced,strict):
                return True
    return False


def alternate(p,result):
    for test in result:
        modes = [test['mode']] if test['mode'] is not None else list(product([0,1],repeat=2))
        strict = test['strict']
        groups = [[x for m in modes for t in variants(i,m,test['sep']) for x in singles(p,t,strict)]
                  for i in range(4)]
        assert list(map(len,groups))==test['counts']
        for key in test['minimal']:
            assert not clique([groups[int(k)] for k in key],strict)
        for n in range(1,5):
            for sub in combinations('0123',n):
                assert (''.join(sub) in test['hits'])== (not any(set(k)<=set(sub) for k in test['minimal']))
