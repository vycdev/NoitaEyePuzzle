import sys,json,time,hashlib
from pathlib import Path
from independent473 import *
from controller473 import run,dump,digest
R=Path(__file__).resolve().parent; G=R/'generated'; START=1009270.950455208
ARMS=['own_base','own_sym','reference_base','reference_sym']
def generate(folder,specs):
    for seed,n,a in specs:
        p,k=make(seed,n,a); dump(folder/'solver'/f'{seed}.json',p); dump(folder/'evaluator'/f'{seed}.json',{'deck':k[0],'actions':k[1]})
    dump(folder/'INPUT_SEAL.json',{str(seed):digest(folder/'solver'/f'{seed}.json') for seed,_,_ in specs})
def campaign(folder,specs,pilot=False):
    for i,(seed,n,a) in enumerate(specs):
        arms=ARMS if i%2==0 else list(reversed(ARMS))
        for arm in arms:
            output=folder/'outputs'/f'{seed}_{arm}.json'; control=folder/'evaluator'/f'{seed}.json' if pilot and i==1 else None
            result=run(folder/'solver'/f'{seed}.json',arm,output,control)
            print(seed,arm,result['status'],round(result['end_to_end_s'],3),flush=True)
    outputs=sorted((folder/'outputs').glob('*.json')); dump(folder/'OUTPUT_SEAL.json',{p.name:digest(p) for p in outputs})
    # Answers are opened only after all search outputs have been sealed.
    audit=[]
    for f in outputs:
        o=json.loads(f.read_text()); seed=int(f.name.split('_')[0]); p=json.loads((folder/'solver'/f'{seed}.json').read_text()); answer=json.loads((folder/'evaluator'/f'{seed}.json').read_text()); row={'seed':seed,'arm':o['arm'],'status':o['status'],'seconds':o['end_to_end_s'],'unseen':unseen(p),'symmetry_clauses':o.get('symmetry_clauses'),'variables':o.get('variables'),'clauses':o.get('clauses')}
        if o['status']=='SAT':
            k=(tuple(o['key']['deck']),tuple(map(tuple,o['key']['actions']))); planted=(tuple(answer['deck']),tuple(map(tuple,answer['actions']))); row.update(valid=physical(p,k)==p['cipher'],exact_key=k==planted,canonical_key=(canonical(k[0],unseen(p)),k[1])==(canonical(planted[0],unseen(p)),planted[1]))
            assert row['valid']; assert not o['arm'].endswith('sym') or k[0]==canonical(k[0],unseen(p))
        audit.append(row)
    dump(folder/'AUDIT.json',audit); return audit
if __name__=='__main__':
    mode=sys.argv[1]; folder=G/mode
    if mode=='pilot': specs=[(473010003,8,3),(473010004,20,6),(473010005,20,6)]
    else: specs=[(473100000+i,20,6) for i in range(4)]
    generate(folder,specs); rows=campaign(folder,specs,mode=='pilot')
    if mode=='pilot':
        free=[r for r in rows if r['seed']==473010005]; supplied=[r for r in rows if r['seed']==473010004]
        forecast=time.monotonic()-START+2*4*sum(r['seconds'] for r in free)+1200+600+1200
        gate=all(r['status']=='SAT' and r.get('valid') for r in supplied) and all(next(r for r in free if r['arm']==arm)['status']=='SAT' for arm in ['own_base','own_sym']) and all(r['status']!='ERROR' for r in rows) and forecast<10800
        dump(R/'PILOT.json',{'rows':rows,'forecast_s':forecast,'gate_pass':gate,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
        print('gate',gate,'forecast',forecast,flush=True)
    else: dump(R/'MAIN.json',{'rows':rows,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
