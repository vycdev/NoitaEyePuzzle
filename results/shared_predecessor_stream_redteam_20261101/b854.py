"""B: rank arithmetic only; no A import, storage, or scientific helper."""
def encode(s,m,mutant='law'):
    m.body(s,'physical')
    rank={c:j for j,c in enumerate(s['names'])}
    n=s['N']; r=rank[s['p']]; lasts=[r,r]; output=[]; states=[]
    for voice,letter in s['word']:
        a=s['A'][voice]
        before=lasts[voice] if s['feedback']=='own' else r
        after=before+a if before%a==letter else letter
        if after>=n: after=letter
        if mutant=='minimum': after=letter
        if mutant=='shift' and voice==1: after=(after+1)%n
        r=after; lasts[voice]=after
        output.append(s['names'][after]); states.append([s['names'][r],*[s['names'][u] for u in lasts]])
    return {'out':output,'path':states,'final':[s['names'][r],*[s['names'][u] for u in lasts]]}

def inverse(s,out,m,fault=False):
    m.body(s,'inverse')
    result=[[],[]]
    for t,wire in enumerate(out):
        v=s['word'][t][0]
        # Index search is independent of A's full lookup tables.
        x=s['names'].index(wire)%s['A'][v]
        result[v].append((x+1)%s['A'][v] if fault and v==0 else x)
    return result

def replay(s,words,m):
    q=[iter(w) for w in words]
    ss={**s,'word':[[v,next(q[v])] for v,_ in s['word']]}
    return encode(ss,m.with_phase('replay'))
