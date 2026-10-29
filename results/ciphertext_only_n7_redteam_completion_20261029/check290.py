"""Step 290 independent card-position replay and global alignment controls.
No historical program entry points are invoked; inputs are explicit.
"""
import itertools,json,hashlib,subprocess,time,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]

def clock(stage):
    start=json.loads((ROOT/'START.json').read_text())
    elapsed=time.monotonic()-start['start_monotonic_reconstructed']
    row={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_seconds':elapsed,'remaining_seconds':10800-elapsed}
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    if elapsed>=10800: raise RuntimeError('awake cap')
    return row

def legal(k):
    try:
        n,a,m=k['n'],k['a'],k['m']; sites=set(range(n)); bank=k['read']; region=k['F']; s=k['S']; deck=k['deck']
        if any(type(x) is not int for x in (n,a,m)):return False
        for vector in (bank,region,s,deck,*k['actions'],*(pair for group in k['pairs'] for pair in group)):
            if any(type(x) is not int for x in vector):return False
        if n<2 or a<1 or m<1 or len(bank)!=a or len(set(bank))!=a or not set(bank)<=sites:return False
        if len(region)!=n//2 or len(set(region))!=len(region) or not set(bank)<=set(region) or not set(region)<=sites:return False
        if len(s)!=n or set(s)!=sites or len(deck)!=n or set(deck)!=sites:return False
        if len(k['pairs'])!=a or len(k['actions'])!=a:return False
        for i in range(a):
            if len(k['pairs'][i])!=m:return False
            t=list(range(n))
            for pair in k['pairs'][i]:
                if len(pair)!=2:return False
                x,y=pair
                if x==y or x not in sites or y not in sites:return False
                t[x],t[y]=t[y],t[x]
            u=[s[x] for x in t]
            if k['actions'][i]!=u or bank[i] in [u[x] for x in bank]:return False
        return True
    except (TypeError,KeyError,IndexError):return False

def encode(k,bodies):
    if not legal(k):raise ValueError('illegal key')
    n=k['n']; inv=[]
    for u in k['actions']:
        inverse=[0]*n
        for dest,src in enumerate(u):inverse[src]=dest
        inv.append(inverse)
    out=[]
    for body in bodies:
        pos=[0]*n
        for site,label in enumerate(k['deck']):pos[label]=site
        row=[]
        for a in body:
            if a not in range(k['a']):raise ValueError('invalid letter')
            row.append(next(label for label,site in enumerate(pos) if site==k['read'][a]))
            pos=[inv[a][site] for site in pos]
        out.append(row)
    return out

def decode(k,ct):
    if not legal(k):raise ValueError('illegal key')
    n=k['n']; inverses=[]
    for u in k['actions']:
        inv=[0]*n
        for i,v in enumerate(u):inv[v]=i
        inverses.append(inv)
    out=[]
    for row in ct:
        pos=[0]*n
        for site,label in enumerate(k['deck']):pos[label]=site
        decoded=[]
        for c in row:
            if c not in range(n) or pos[c] not in k['read']:return None
            a=k['read'].index(pos[c]);decoded.append(a)
            pos=[inverses[a][site] for site in pos]
        out.append(decoded)
    return out

def align(truth,guess,a):
    if len(truth)!=len(guess) or any(len(x)!=len(y) for x,y in zip(truth,guess)):raise ValueError('shape')
    counts=[[0]*a for _ in range(a)]
    for x,y in zip(truth,guess):
        for i,j in zip(x,y):counts[i][j]+=1
    perm=min(itertools.permutations(range(a)),key=lambda p:(-sum(counts[p[j]][j] for j in range(a)),p))
    residual=[[i,j] for i,(x,y) in enumerate(zip(truth,guess)) for j,(v,w) in enumerate(zip(x,y)) if v!=perm[w]]
    return {'permutation_guess_to_truth':perm,'residual_coordinates':residual,'distance':len(residual),'contingency':counts}

def controls():
    n=4; a=2; sites=list(range(n)); words=list(itertools.product(range(a),repeat=4)); keys=0; checks=0; noncommuting=False
    for S in itertools.permutations(sites):
        for read in itertools.combinations(sites,a):
            choices=[]
            for r in read:
                opts=[]
                for x,y in itertools.combinations(sites,2):
                    u=list(S);u[x],u[y]=u[y],u[x]
                    if r not in [u[z] for z in read]:opts.append((u,[[x,y]]))
                choices.append(opts)
            for pair in itertools.product(*choices):
                k={'n':n,'a':a,'m':1,'S':list(S),'read':list(read),'F':list(read),'deck':sites,'actions':[x[0] for x in pair],'pairs':[x[1] for x in pair]}
                assert legal(k);keys+=1
                u,v=k['actions'];noncommuting |= [u[v[i]] for i in sites]!=[v[u[i]] for i in sites]
                for w in words:
                    deck=sites[:];ref=[]
                    for letter in w:
                        ref.append(deck[read[letter]]);deck=[deck[i] for i in k['actions'][letter]]
                    encoded=encode(k,[w]);assert encoded==[ref] and decode(k,encoded)==[list(w)]
                    checks+=1
                bad={**k,'actions':[sites,sites]}
                if bad['actions']!=k['actions']:assert not legal(bad)
    assert noncommuting
    truth=[[0,1,2],[0,1,2]];guess=[[1,2,0],[2,0,1]]
    assert align(truth,guess,3)['distance']==3
    return {'status':'PASS','keys':keys,'words':checks,'noncommuting':noncommuting,'global_alignment_control_distance':3}

if __name__=='__main__':
    clock('physical_controls_before');r=controls();r['checkpoint']=clock('physical_controls_after')
    (ROOT/'PHYSICAL_CONTROLS.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
