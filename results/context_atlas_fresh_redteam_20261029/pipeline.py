"""Synthetic packet construction, measurement and strict export."""
import json,math,statistics
from atlas import Atlas,Stream,permute
from measure import direct,stream
from structure import detect,counters
LENGTHS=[98,102,117,101,136,123,118,119,113]
def fixed_codec(k,seq,decode=False):
    deck=k['deck'][:];out=[]
    for x in seq:
        if decode:
            found=[a for a,r in enumerate(k['read']) if deck[r]==x]
            if len(found)!=1:raise ValueError('invalid fixed decode')
            a=found[0]
        else:a=x
        out.append(a if decode else deck[k['read'][a]])
        u=k['actions'][a]
        if sorted(u)!=list(range(len(deck))):raise ValueError('corrupt action')
        deck=[deck[x] for x in u]
    return out

def construct(base,model,control):
    if not all(x in base for x in ('key','pt','trial','book','language')):raise ValueError('missing input')
    old=base['key'];A=len(old['read']); pi=permute(A,Stream(225000000,'null',base['trial']))
    if model=='TB3':
        k=dict(old);k['id']='TB3'
        if control:k['read']=[old['read'][x] for x in pi];k['actions']=[old['actions'][x] for x in pi]
        S=[fixed_codec(k,s) for s in base['pt']]
        assert all(fixed_codec(k,c,True)==s for c,s in zip(S,base['pt']))
    else:
        k={'id':model,'trial':base['trial'],'deck':old['deck'],'read':old['read']}
        if control:k['pi']=pi
        e=Atlas(k);S=[]
        for s in base['pt']:
            c,_,_=e.gather(s); assert e.scatter(s)==c and e.scatter(c,True)==s;S.append(c)
    if [len(s) for s in S]!=LENGTHS or any(x==y for s in S for x,y in zip(s,s[1:])):raise ValueError('length/double')
    return {'model':model,'control':control,'trial':base['trial'],'language':base['language'],'book':base['book'],'pt':base['pt'],'S':S,'key':k}

def score(q):
    S=q['S'];d=direct(S);s=stream(S)
    if any(d[k]!=v for k,v in s.items()):raise ValueError('inconsistent scalar counts')
    H=detect(S);v=counters(S,H)
    return {'model':q['model'],'control':q['control'],'trial':q['trial'],'language':q['language'],'book':q['book'],'scalars':d,'structure':v,'H':H}

def finalize(rows,expected):
    if len(rows)!=expected or not rows:raise ValueError('missing rows')
    keys=[(r['trial'],r['model'],r['control']) for r in rows]
    if len(set(keys))!=expected:raise ValueError('duplicate rows')
    for r in rows:
        z=r['scalars'];v=r['structure'];H=r['H']
        if z['den']<=0 or not 0<=z['early']<=z['S2'] or z['E8']!=(z['early']/z['S2'] if z['S2'] else None):raise ValueError('corrupt count')
        if v['values']['passages']!=len(H):raise ValueError('corrupt structure count')
    return json.dumps(rows,separators=(',',':'),allow_nan=False)
