"""Ciphertext-only prior discovery plus exact likelihood on discovered classes.

No evaluator or saved posterior is read. Unique discovered factorized witnesses
contribute their exact prior mass (not their repeated Monte Carlo hit count).
At N7 F=read and m=1, the full nonuniform TC mass has a rational formula.
"""
import argparse,collections,itertools,json,math,subprocess,time
from fractions import Fraction as F
from common import ROOT,REPO,save,clock,digest,canon,history

def aligned_distance(x,y,a):
    return min(sum(v!=perm[w] for v,w in zip(x,y)) for perm in itertools.permutations(range(a)))

def parse_witness(fields,p):
    n,a,m=p['n'],p['a'],p['m'];s,read,region=map(lambda x:list(map(int,x.split(','))),fields[:3])
    pairs=[list(map(int,x.split(','))) for x in fields[3:]];actions=[]
    for ps in pairs:
        u=s.copy()
        for j in range(m):x,y=ps[2*j:2*j+2];u[x],u[y]=u[y],u[x]
        actions.append(u)
    return dict(n=n,a=a,m=m,S=s,read=read,F=region,pairs=[[ps[j:j+2] for j in range(0,2*m,2)] for ps in pairs],actions=actions,deck=list(range(n)))

def legal(key):
    n,a,m=key['n'],key['a'],key['m'];sites=list(range(n))
    if sorted(key['S'])!=sites or sorted(key['deck'])!=sites or len(set(key['read']))!=a:return False
    if len(key['F'])!=n//2 or not set(key['read'])<=set(key['F']):return False
    for j,(u,ps) in enumerate(zip(key['actions'],key['pairs'])):
        v=key['S'].copy()
        if len(ps)!=m:return False
        for x,y in ps:
            if x==y or not(0<=x<n and 0<=y<n):return False
            v[x],v[y]=v[y],v[x]
        if v!=u or key['read'][j] in [u[r] for r in key['read']]:return False
    return True

def physical(key,text):
    """Independent scatter of card positions, emit then inverse update."""
    if not legal(key):return None
    n=key['n'];initial=[0]*n
    for site,card in enumerate(key['deck']):initial[card]=site
    inverses=[]
    for u in key['actions']:
        inv=[0]*n
        for site,src in enumerate(u):inv[src]=site
        inverses.append(inv)
    out=[]
    for row in text:
        pos=initial.copy();ct=[]
        for letter in row:
            ct.append(pos.index(key['read'][letter]));pos=[inverses[letter][site] for site in pos]
        out.append(ct)
    return out

def keymass7(key):
    assert key['n']==7 and key['a']==3 and key['m']==1
    # Exact formula independently replayed by197 against sampler coefficient sums.
    oracle=history();from prefix import coefficient
    inside=set(key['read']);inv=[key['S'].index(x) for x in range(7)]
    k=sum(inv[x] not in inside for x in key['read']);nf=ng=0
    for letter,ps in enumerate(key['pairs']):
        if inv[key['read'][letter]] in inside:continue
        x,y=ps[0];nf+=x in inside and y in inside;ng+=x not in inside and y not in inside
    return coefficient(7,k*100+nf*10+ng)*54/math.comb(7,3)

def native_input(packet,stem):
    p=packet['params'];ct=packet['ciphertext'];path=ROOT/f'generated/solver/{stem}.native'
    path.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in ct)+'\n')
    return path

def search(packet,stem,cap,seed,pilot=False):
    path=native_input(packet,stem);target=path.with_suffix('.tsv');start=time.monotonic()
    child=subprocess.run([str(ROOT/'generated/profile289'),str(path),str(target),str(cap),str(seed),str(int(pilot))],capture_output=True,text=True,check=True,timeout=cap+30)
    stats=json.loads(child.stderr)
    if pilot:return stats,[parse_witness(line.split('\t'),packet['params']) for line in target.read_text().splitlines()]
    oracle=history();p=packet['params'];ct=packet['ciphertext'];classes=collections.defaultdict(lambda:dict(keymass=F(0),hits=0,keys=[]));all_witnesses=0
    verification_start=time.monotonic()
    for line in target.read_text().splitlines():
        count,encoded,*fields=line.split('\t');key=parse_witness(fields,p);assert legal(key)
        pt=oracle.old.decode(key,ct);assert pt is not None and oracle.old.encode(key,pt)==ct and physical(key,pt)==ct
        flat=canon(x for row in pt for x in row);assert ''.join(map(str,flat))==encoded
        c=classes[flat];c['hits']+=int(count);c['keys'].append(key);all_witnesses+=1
        if p['n']==7:c['keymass']+=keymass7(key)
    stats["verification_seconds"]=time.monotonic()-verification_start
    scoring_start=time.monotonic()
    weights={};rows=[]
    from source_probability import probability
    for text,c in sorted(classes.items()):
        source=probability(p,oracle.split(text,p['lengths']))
        # Scaling keeps empirical prior frequencies: exact class-key sums unknown.
        mass=c['keymass'] if p['n']==7 else F(c['hits'],max(1,stats['draws']))
        weights[text]=source*mass
        rows.append(dict(plaintext=text,source=str(source),discovered_key_mass=str(mass),weight=str(source*mass),hits=c['hits'],witnesses=len(c['keys'])))
    stats["scoring_seconds"]=time.monotonic()-scoring_start
    positive={t:v for t,v in weights.items() if v>0};selected=None
    if positive:
        # Legal positive-source98% ball center, discovery posterior only.
        radius=sum(p['lengths'])//50
        values={x:sum(v for y,v in positive.items() if aligned_distance(x,y,p['a'])<=radius) for x in positive}
        maximum=max(values.values());selected=min(x for x,v in values.items() if v==maximum)
    key=None;pt=None
    if selected is not None:
        key=classes[selected]['keys'][0];raw=oracle.old.decode(key,ct)
        names={};order=[]
        for x in (x for row in raw for x in row):
            if x not in names:names[x]=len(names);order.append(x)
        order+=sorted(set(range(p['a']))-set(order))
        key={**key,'read':[key['read'][i] for i in order],'actions':[key['actions'][i] for i in order],'pairs':[key['pairs'][i] for i in order]}
        pt=oracle.split(selected,p['lengths']);assert physical(key,pt)==ct
    result=dict(tag=packet['tag'],N=p['n'],stats=stats,classes=rows,selected_text=pt,selected_key=key,
        accepted=selected is not None,exact_reencryption=selected is not None,seconds=time.monotonic()-start,
        all_witnesses_independently_replayed=all_witnesses,candidate_sha256=digest(target))
    save(f'generated/solver/{stem}.output.json',result)
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('stem');ap.add_argument('--cap',type=float,default=60);ap.add_argument('--seed',type=int,default=270000000)
    args=ap.parse_args();packet=json.loads((ROOT/args.input).read_text());clock(args.stem+'_before')
    result=search(packet,args.stem,args.cap,args.seed);print(json.dumps({k:v for k,v in result.items() if k not in ('classes','selected_text','selected_key')}),flush=True)
