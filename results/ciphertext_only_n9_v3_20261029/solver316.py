"""Input-only v3: four independent exact-DFS catalogues, raw-mass pooling."""
import argparse,json,time
from fractions import Fraction as Q
from common import ROOT,save,clock,digest,history,canon
from solver_single316 import search
from solver270 import parse_witness,legal,physical
from pool316 import pool

def recover_key(packet,selected,stems):
    encoded=''.join(map(str,selected));oracle=history();p=packet['params'];ct=packet['ciphertext']
    for stem in stems:
        path=ROOT/f'generated/solver/{stem}.tsv'
        for line in path.read_text().splitlines():
            fields=line.split('\t')
            if fields[4]!=encoded:continue
            key=parse_witness(fields[5:],p);raw=oracle.old.decode(key,ct)
            assert raw is not None and canon(x for b in raw for x in b)==selected
            names={};order=[]
            for x in (x for b in raw for x in b):
                if x not in names:names[x]=len(names);order.append(x)
            order+=sorted(set(range(p['a']))-set(order))
            key={**key,**{field:[key[field][j] for j in order] for field in ('read','actions','pairs')}}
            text=oracle.split(selected,p['lengths']);assert legal(key) and physical(key,text)==ct
            return key,text
    raise AssertionError('Pooled centre has no representative')

def solve(packet,stem,cap,seed):
    before=time.monotonic();results=[];stems=[]
    protocol=json.loads((ROOT/'V3_PROTOCOL.json').read_text());assert protocol['pooling_enabled']
    for rep in range(4):
        childstem=f'{stem}_r{rep}';clock(childstem+'_before')
        results.append(search(packet,childstem,cap,seed*10+rep));stems.append(childstem)
    p=packet['params'];rows,selected,stability=pool(results,p['a'],sum(p['lengths'])//50)
    key=None;text=None
    if selected is not None:key,text=recover_key(packet,selected,stems)
    z=sum(Q(r['weight']) for r in rows)
    stats=dict(draws=sum(r['stats']['draws'] for r in results),full_decode_hits=sum(r['stats']['full_decode_hits'] for r in results),classes=len(rows),best_decoded_prefix=max(r['stats']['best_decoded_prefix'] for r in results),replicates=[r['stats'] for r in results])
    result=dict(tag=packet['tag'],N=p['n'],stats=stats,classes=rows,selected_text=text,selected_key=key,accepted=selected is not None,exact_reencryption=selected is not None,
        normalized_weights=[dict(plaintext=r['plaintext'],posterior=float(Q(r['weight'])/z)) for r in rows if Q(r['weight'])],
        seconds=time.monotonic()-before,replicate_stems=stems,replicate_seals={s:digest(ROOT/f'generated/solver/{s}.output.json') for s in stems},stability=stability,pooling_enabled=True)
    save(f'generated/solver/{stem}.output.json',result)
    print(json.dumps(dict(tag=packet['tag'],seconds=result['seconds'],classes=len(rows),stability=stability)),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('stem');ap.add_argument('--cap',type=float,default=60);ap.add_argument('--seed',type=int,required=True);args=ap.parse_args()
    solve(json.loads((ROOT/args.input).read_text()),args.stem,args.cap,args.seed)
