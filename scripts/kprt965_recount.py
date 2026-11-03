"""Independent compact recount; reads answers only after all formal seals exist.

This is a new evaluator, not a replacement for the missing frozen helpers.
It never executes an Eye runner or reads an Eye packet.
"""
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'results/kp_redteam_965_20261103';G=D/'generated'

def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def parse(path):
    lines=path.read_text().splitlines();cap,seed,nb=map(float,lines[0].split()[:3])
    labels=list(map(int,lines[1].split()));readers=list(map(int,lines[2].split()));maps=list(map(int,lines[3].split()))
    pt=[];ct=[]
    for i in range(int(nb)):
        n=int(lines[4+3*i]);p=list(map(int,lines[5+3*i].split()));c=list(map(int,lines[6+3*i].split()))
        assert len(p)==len(c)==n;pt.append(p);ct.append(c)
    return dict(cap=cap,seed=int(seed),labels=labels,readers=readers,maps=maps,pt=pt,cipher=ct)

def replay(key,pt):
    out=[]
    for row in pt:
        position=[0]*83
        for p,c in enumerate(key['D']):position[c]=p
        tape=[]
        for t,a in enumerate(row):
            j=(a+sum(row[max(0,t-3):t])+min(t,3))%27
            tape.append(position.index(key['read'][j]))
            position=[(p-1)%83 for p in position]
            if t>=3:
                transform={x:y for pair in key['swaps'][row[t-3]] for x,y in (pair,pair[::-1])}
                position=[transform.get(p,p) for p in position]
        out.append(tape)
    return out

def legal(k):
    r=k['read'];assert sorted(k['D'])==list(range(83)) and len(set(r))==27
    assert all((p+1)%83 not in r for p in r)
    assert sum((r[(j+1)%27]-r[j])%83 for j in range(27))==83
    X=sorted(r)[:14];Y=[p for p in range(83) if p not in r][:13]
    assert len(k['swaps'])==27
    for row in k['swaps']:
        assert len(row)==6 and len(set(sum(row,[])))==12
        assert all(x in X and y in X for x,y in row[:3])
        assert all(x in Y and y in Y for x,y in row[3:])
    return True

def geometry(packet,pt):
    rel=[]
    for h in packet['passages']:
        x=packet['cipher'][h['i']][h['start']:h['end']]
        y=packet['cipher'][h['j']][h['other_start']:h['other_end']]
        rel.append(all((x[i]==x[j])==(y[i]==y[j]) for i in range(len(x)) for j in range(i)))
        assert pt[h['i']][h['start']:h['end']]==pt[h['j']][h['other_start']:h['other_end']]
    forks=[]
    for i,j,f in packet['tree']:
        a,b=packet['cipher'][i],packet['cipher'][j]
        forks.append(a[:f]==b[:f] and a[f]!=b[f])
        assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
    assert sum(rel)==18 and sum(forks)==36
    return dict(relations=18,forks=36,characters=sum(map(len,pt)))

def answer_source(t):
    src=t.get('source',t)
    return src['pt']

def main():
    formal=['K_962plant0','K_962plant1','K_fresh0','K_fresh1']
    # Verify every output commitment before opening any answer, including the
    # newly completed case. Old absolute clone paths are used only as names.
    seals=sorted((G/'outputs').glob('*.SEAL.json'))
    assert all((G/'outputs'/f'{tag}.SEAL.json').exists() for tag in formal)
    rows=[]
    for sp in seals:
        seal=read(sp);tag=seal['tag'];op=G/'outputs'/f'{tag}.json'
        ip=G/'inputs'/f'{tag}.txt'
        assert pin(op)['sha256']==seal['output']['sha256']
        assert pin(ip)['sha256']==seal['input']['sha256']
        x=read(op);p=parse(ip)
        valid=False
        if x.get('key'):
            k=x['key'];legal(k);assert replay(k,p['pt'])==p['cipher'];valid=True
            for c,q in enumerate(p['labels']):
                if q>=0:assert k['D'][q]==c
            for j,q in enumerate(p['readers']):
                if q>=0:assert k['read'][j]==q
            for a,sw in enumerate(k['swaps']):
                mm=list(range(83))
                for u,v in sw:mm[u],mm[v]=mm[v],mm[u]
                for q,v in enumerate(mm):
                    if p['maps'][a*83+q]>=0:assert v==p['maps'][a*83+q]
        rows.append(dict(tag=tag,status=x['status'],seconds=x['seconds'],cap=p['cap'],nodes=x['nodes'],leaves=x['leaves'],
            origin_exhausted=x.get('origin_exhausted'),origin_distinct=x.get('origin_distinct'),
            exact_reencrypt=valid,key_returned=bool(x.get('key')),input=pin(ip),output=pin(op),seal=pin(sp)))
    # All seals are now checked. Evaluator answer access begins here.
    specs=[]
    for ident in ('962plant0','962plant1','fresh0','fresh1','pilot0','pilot1'):
        t=read(G/'answers'/f'{ident}.json');pt=answer_source(t)
        pp=G/'inputs'/f'{ident}_public.json'
        if not pp.exists():pp=G/'inputs'/f'{ident}.json'
        packet=read(pp);legal(t['key']);assert replay(t['key'],pt)==packet['cipher']
        specs.append(dict(id=ident,**geometry(packet,pt),input=pin(pp),answer=pin(G/'answers'/f'{ident}.json')))
    kp=[r for r in rows if r['tag'] in formal]
    assert len(kp)==4
    r1=[r for r in rows if r['tag'].startswith('R1_')]
    nulls=[r for r in rows if r['tag'].startswith('null_')]
    verdict='KP_INDEPENDENT_SOLVES' if all(r['exact_reencrypt'] for r in kp) else 'KP_WALL_CONFIRMED'
    if not all(r['exact_reencrypt'] for r in r1) or any(r['key_returned'] for r in nulls):verdict='FAILED_CONTROL'
    write(D/'KP_RESULTS.json',dict(label=verdict,solved=sum(r['exact_reencrypt'] for r in kp),total=4,rows=kp))
    write(D/'PILOT_RUNGS.json',dict(rows=[r for r in rows if 'pilot' in r['tag'] and not r['tag'].startswith('null_')],
          interpretation='Whole plaintext plus true actions solves in about one second; whole plaintext plus 75% labels, or plaintext alone, caps. This measures a search wall, not a family exclusion.'))
    write(D/'NULLS.json',dict(rows=nulls,accepted=sum(r['key_returned'] for r in nulls)))
    write(D/'SPEC_CHECK.json',dict(label='SPEC_AGREES',historical_962_bodies=18,historical_962_characters=2054,rows=specs,
          checker='new independent card-position replay, not the missing 965 encoder source'))
    write(D/'RECOUNT.json',dict(outputs=len(rows),witnesses=sum(r['key_returned'] for r in rows),rows=rows,all_seals_verified_before_answers=True))
    copies=[]
    for src,dst in [('pilot_v1.cpp','scripts/kprt965_pilot_v1.cpp'),('diagnostic_v2.cpp','scripts/kprt965_diagnostic_v2.cpp')]:
        a,b=pin(G/src),pin(ROOT/dst);assert a['sha256']==b['sha256'];copies.append(dict(generated=a,preserved=b))
    write(D/'SOURCE_PROVENANCE.json',dict(unchanged_copies=copies,frozen_binary=pin(G/'solver_final'),
          missing=['final solver source','common helper','encoder helper','source helper','run helper'],
          limitation='Only two older generated C++ snapshots survived. The frozen final binary is unchanged and used for K_fresh1. Exact final source bytes cannot be reconstructed under the summary-only log-access rule; the new evaluator is separately identified.'))
    write(D/'SHA_MANIFEST.json',[pin(p) for p in sorted(G.rglob('*')) if p.is_file()])
    print(verdict,len(rows),'sealed outputs',len(nulls),'null calls')

if __name__=='__main__':main()
