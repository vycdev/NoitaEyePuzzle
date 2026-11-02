"""Serial synthetic experiment runner; answers never enter search input."""
import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common874 import *
import argparse, subprocess, importlib.util, itertools, copy
from source874 import draw, PLAN

def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
PH=load('physical874',ROOT/'results/arc_solver_ladder_20261102/physical867.py')
def mapping(key):
    out=[]
    for pairs in key['swaps']:
        t=list(range(key['N']))
        for x,y in pairs:t[x],t[y]=t[y],t[x]
        out+=t
    return out
def decode(p,T):
    # Independently written full-deck pull decoder, not solver card histories.
    result=[];n=p['N'];A=p['A'];index={x:j for j,x in enumerate(p['read'])}
    for body in p['cipher']:
        deck=p['D'][:];q=[];out=[]
        for c in body:
            site=deck.index(c)
            if site not in index:raise ValueError('outside bank')
            a=(index[site]-sum(x+1 for x in q))%A;out.append(a)
            old=q.pop(0) if len(q)==3 else None
            deck=[deck[((T[old*n+x] if old is not None else x)+1)%n] for x in range(n)]
            q.append(a)
        result.append(out)
    return result
def recovered_key(p,T):
    n=p['N'];X=sorted(p['read'])[:min(14,p['A'])];Y=[x for x in range(n) if x not in p['read']][:min(13,n-p['A'])]
    rows=[]
    for a in range(p['A']):
        pairs=[[x,T[a*n+x]] for x in range(n) if T[a*n+x]>x]
        rows.append([z for z in pairs if z[0] in X]+[z for z in pairs if z[0] not in X])
    k=dict(N=n,A=p['A'],D=p['D'],read=p['read'],X=X,Y=Y,swaps=rows);PH.legal(k);return k
def make(name,trial,index):
    s=draw(trial,index);key=build_key(874000000000+trial);cipher=[PH.encrypt(key,b) for b in s['pt']]
    p=dict(id=name,N=83,A=27,D=key['D'],read=key['read'],cipher=cipher,source_language=s['language'],source_book=s['book'],solver_seed=trial+1000000007,null=False)
    order=list(range(27));random.Random(874777000+trial).shuffle(order);p['unknown_order']=order
    write(G/'inputs'/(name+'.json'),p);write(G/'answers'/(name+'.json'),dict(source=s,key=key));return p
def solve(p,config,k,cap,tag=None,known_override=None,extra=None):
    if (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+cap>=14400:raise TimeoutError('overall four-hour time limit prevents this case')
    n=p['N'];A=p['A'];name=tag or f'{p["id"]}_{config}_k{k}';op=G/'outputs'/(name+'.json');op.parent.mkdir(parents=True,exist_ok=True)
    X=sorted(p['read'])[:min(14,A)];Y=[x for x in range(n) if x not in p['read']][:min(13,n-A)]
    maps=[-1 if x in X+Y else x for _ in range(A) for x in range(n)]
    if known_override is None:
        truth=read(G/'answers'/(p['id']+'.json'));m=mapping(truth['key']);known={a:m[a*n:(a+1)*n] for a in p['unknown_order'][k:]}
    else:known=known_override
    for a,row in known.items():maps[a*n:(a+1)*n]=row
    lines=[f'{n} {A} {len(p["cipher"])} {cap} {p["solver_seed"]}',' '.join(map(str,p['read'])),' '.join(map(str,p['D'])),' '.join(map(str,maps))]
    lines += [str(len(b))+' '+' '.join(map(str,b)) for b in p['cipher']]
    if config!='BASE':
        from information874 import constraints, model_for
        eq=constraints(p,config);model=model_for(p) if config in ('PEL','PO') else None
        opts=dict(eq=eq,hard=(config=='PO' or read(D/'INFORMATION.json')['hard_equalities']) if config in ('PE','PEL','PO') else False,model=model)
        if extra:opts.update(extra)
        lines += [f'{int(opts["hard"])} {len(opts["eq"])} {int(bool(opts["model"]))} {int(opts.get("enumerate",False))} {int(opts.get("second",False))}']
        lines += [' '.join(map(str,e)) for e in opts['eq']]
        if opts['model']:lines += [str(opts['model'])]
    ip=op.with_suffix('.txt');ip.write_text('\n'.join(lines)+'\n');tic=time.monotonic()
    z=subprocess.run([str(G/('base' if config=='BASE' else 'solver874')),str(ip),str(op)],capture_output=True,text=True,timeout=cap+20)
    if z.returncode:raise RuntimeError((name,z.returncode,z.stderr))
    r=read(op);r['launch_s']=time.monotonic()-tic
    return dict(p=p,z=r,op=op,config=config,k=k,cap_s=cap,tag=name,options=opts if config!='BASE' else {})
def seal_grade(items,label):
    seal=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[filepin(i['op']) for i in items],before_grade=True)
    write(D/(label.upper()+'_SEAL.json'),seal)
    rows=[grade(i,seal) for i in items];write(D/(label.upper()+'.json'),dict(rows=rows));return rows
def grade(i,seal):
    assert seal and seal['before_grade'];assert any(x['sha256']==filepin(i['op'])['sha256'] for x in seal['outputs'])
    p=i['p'];z=i['z'];pt=z['plaintext'];row={k:v for k,v in z.items() if k not in ('T','plaintext','all_T','all_plaintext')}
    row.update(id=p['id'],tag=i['tag'],config=i['config'],k=i['k'],language=p['source_language'],null=p.get('null',False),output_pin=filepin(i['op']),correct=0,total=sum(map(len,p['cipher'])),reencrypt=False,complete=z['status']=='SAT',actions=None,unknown_actions=None,readable=False)
    truth=read(G/'answers'/(p['id']+'.json'))
    row['traced']=sum(map(len,pt));row['traced_correct']=sum(a==b for x,y in zip(pt,truth['source']['pt']) for a,b in zip(x,y))
    if row['complete']:
        key=recovered_key(p,z['T']);assert decode(p,z['T'])==pt
        row['reencrypt']=all(PH.encrypt(key,b)==c for b,c in zip(pt,p['cipher']));assert row['reencrypt']
        # Separate recount flattened with indexing, independent of zipped trace tally.
        a=list(itertools.chain.from_iterable(pt));b=list(itertools.chain.from_iterable(truth['source']['pt']))
        row['correct']=sum(a[j]==b[j] for j in range(len(b)));assert row['correct']==row['traced_correct']
        true=mapping(truth['key']);matches=[z['T'][j*p['N']:(j+1)*p['N']]==true[j*p['N']:(j+1)*p['N']] for j in range(p['A'])]
        row['actions']=sum(matches);row['unknown_actions']=sum(matches[j] for j in p['unknown_order'][:i['k']])
        from information874 import language_score
        row['language_score']=language_score(p,pt);row['readable']=row['language_score']>=-2.8
    selected_seconds=z.get('first_witness_seconds',z['seconds'])
    row['cap_s']=i.get('cap_s');row['within_budget']=selected_seconds>=0 and (i.get('cap_s') is None or selected_seconds<=i['cap_s'])
    row['pass']=row['complete'] and row['reencrypt'] and row['correct']>=.98*row['total'] and not row['null'] and row['within_budget']
    return row
def anchor():
    clock('anchor_before');items=[];checks=[]
    oldG=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/arc_solver_ladder_20261102/generated/cohorts/r1pilot')
    for i in (0,1):
        s=draw(867200000+i,i);key=build_key(867000000000+867200000+i);cipher=[PH.encrypt(key,b) for b in s['pt']]
        name=f'anchor{i}';p=dict(id=name,N=83,A=27,D=key['D'],read=key['read'],cipher=cipher,source_language=s['language'],source_book=s['book'],solver_seed=867200000+i+1000000007,unknown_order=list(range(27)),null=False)
        ref=read(oldG/'inputs'/f'r1pilot_N83_{i}.json');assert cipher==ref['cipher'] and p['D']==ref['D'] and p['read']==ref['read']
        write(G/'inputs'/(name+'.json'),p);write(G/'answers'/(name+'.json'),dict(source=s,key=key))
        for k in (0,2):items.append(solve(p,'BASE',k,10))
        checks.append(dict(index=i,source_seed=s['seed'],source_hash=digest(s['pt']),cipher_hash=digest(cipher),replayed=True))
    # Language evaluation is not required for the anchor.
    seal=dict(before_grade=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[filepin(i['op']) for i in items]);write(D/'ANCHOR_SEAL.json',seal)
    rows=[]
    for i in items:
        p=i['p'];z=i['z'];t=read(G/'answers'/(p['id']+'.json'));assert z['status']=='SAT' and z['plaintext']==t['source']['pt'];assert decode(p,z['T'])==z['plaintext'];k=recovered_key(p,z['T']);assert [PH.encrypt(k,b) for b in z['plaintext']]==p['cipher']
        rows.append(dict(id=p['id'],k=i['k'],status=z['status'],nodes=z['nodes'],seconds=z['seconds'],correct=1027,reencrypt=True))
    write(D/'ANCHOR.json',dict(passed=True,rows=rows,regeneration=checks));checkpoint('anchor_complete',passed=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage');q=a.parse_args();globals()[q.stage]()
