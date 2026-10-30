"""Input-only paired search; frozen source/Fraction pooling and witness rules.

An exact post-search support filter is used for both arms to avoid paying for
zero source terms in Python. It changes neither native v4 search nor its
catalogue, and retains zero rows with exact source weight zero in the output.
"""
import json,subprocess,time,shutil
from fractions import Fraction as Q
import common463 as c
c.install()
c.history()
from controls463 import native_input
from solver270 import parse_witness,legal,physical
from pool349 import pool
from solver349 import recover_key
from likelihood_signature import signature
from source_probability import probability

def native(packet,stem,version,cap,seed):
    path=native_input(packet,c.ROOT/f'generated/solver/{stem}.native')
    target=path.with_suffix('.tsv');before=time.monotonic()
    cmd=[str(c.ROOT/f'generated/search_{version}'),str(path),str(target),str(cap),str(seed),'0']
    r=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=cap+120)
    stats=json.loads(r.stderr)
    c.save(f'generated/solver/{stem}.native.json',dict(command=cmd,stats=stats,wall_seconds=time.monotonic()-before,sha256=c.digest(target)))
    flags=path.with_suffix('.support.tsv')
    subprocess.run([str(c.ROOT/'generated/filter463'),str(path),str(target),str(flags)],capture_output=True,text=True,check=True,timeout=120)
    support={s:bool(int(v)) for s,v in (line.split('\t') for line in flags.read_text().splitlines())}
    return path,target,stats,support

def score(packet,stem,stats,support):
    before=time.monotonic();p=packet['params'];ct=packet['ciphertext'];oracle=c.history()
    target=c.ROOT/f'generated/solver/{stem}.tsv';rows=[];cache={};keys={};verification=0
    cachepath=c.ROOT/f'generated/solver/sourcecache{packet["tag"]}.json'
    if cachepath.exists():cache={k:Q(v) for k,v in json.loads(cachepath.read_text()).items()}
    for line in target.read_text().splitlines():
        hits,mass,mass2,coefficients,encoded,*fields=line.split('\t')
        t=time.monotonic();key=parse_witness(fields,p)
        assert legal(key)
        raw=oracle.old.decode(key,ct)
        assert raw is not None and physical(key,raw)==ct and oracle.old.encode(key,raw)==ct
        text=c.canon(x for b in raw for x in b)
        assert ''.join(map(str,text))==encoded
        keys[text]=key;verification+=time.monotonic()-t
        source=Q(0)
        if support[encoded]:
            bodies=oracle.split(text,p['lengths']);sig=repr(signature(bodies))
            if sig not in cache:cache[sig]=probability(p,bodies)
            source=cache[sig];assert source>0,'support filter false positive'
        estimate=Q(mass)/stats['draws']
        rows.append(dict(plaintext=text,source=str(source),class_mass=str(estimate),importance_conditional_class_mass=str(estimate),weight=str(source*estimate),hits=int(hits)))
    c.save(str(cachepath.relative_to(c.ROOT)),{k:str(v) for k,v in cache.items()})
    weights={tuple(r['plaintext']):Q(r['weight']) for r in rows if Q(r['weight'])}
    from solver_single349 import ball_center
    selected=ball_center(weights,p['a'],sum(p['lengths'])//50) if weights else None
    key=text=None
    if selected is not None:
        key=keys[selected];raw=oracle.old.decode(key,ct);names={};order=[]
        for x in (x for b in raw for x in b):
            if x not in names:names[x]=len(names);order.append(x)
        order+=sorted(set(range(p['a']))-set(order))
        key={**key,**{field:[key[field][j] for j in order] for field in ('read','actions','pairs')}}
        text=oracle.split(selected,p['lengths']);assert legal(key) and physical(key,text)==ct
    stats={**stats,**dict(postprocessing_seconds=time.monotonic()-before,representative_verification_seconds=verification,positive_source_classes=len(weights),physical_classes=len(rows),source_signatures=len(cache))}
    result=dict(tag=packet['tag'],N=p['n'],stats=stats,classes=rows,selected_text=text,selected_key=key,accepted=selected is not None,exact_reencryption=selected is not None,seconds=stats['seconds']+stats['postprocessing_seconds'])
    c.save(f'generated/solver/{stem}.output.json',result)
    return result

def search(packet,stem,version,cap,seed):
    _,_,stats,support=native(packet,stem,version,cap,seed)
    return score(packet,stem,stats,support)

def solve(packet,stem,version,cap,seed):
    start=time.monotonic();results=[];stems=[];history=[]
    protocol=json.loads((c.ROOT/'PROTOCOL.json').read_text())
    for rep in range(protocol['max_seeds']):
        ss=f'{stem}_r{rep}';c.clock(ss+'_before')
        result=search(packet,ss,version,cap,seed*10+rep);results.append(result);stems.append(ss)
        if len(results)<protocol['min_seeds']:continue
        p=packet['params']
        # Zero rows have no posterior or bootstrap contribution and are never
        # eligible centres. Their complete native catalogue remains on disk.
        positive_results=[{**r,'classes':[v for v in r['classes'] if Q(v['weight'])]} for r in results]
        rows,selected,stability=pool(positive_results,p['a'],sum(p['lengths'])//50)
        history.append(dict(seeds=len(results),**stability))
        if stability['stable']:break
    key=text=None
    if selected is not None:key,text=recover_key(packet,selected,stems)
    out=dict(tag=packet['tag'],N=packet['params']['n'],classes=rows,selected_text=text,selected_key=key,accepted=selected is not None,exact_reencryption=selected is not None,stats=dict(draws=sum(r['stats']['draws'] for r in results),classes=len(rows)),seconds=time.monotonic()-start,replicate_stems=stems,replicate_seals={s:c.digest(c.ROOT/f'generated/solver/{s}.output.json') for s in stems},stability=stability,stopping_history=history)
    c.save(f'generated/solver/{stem}.output.json',out)
    return out

if __name__=='__main__':
    import argparse,os
    ap=argparse.ArgumentParser();ap.add_argument('tag',type=int);ap.add_argument('stem');ap.add_argument('version');ap.add_argument('--cap',type=float,default=60);ap.add_argument('--seed',type=int,required=True);args=ap.parse_args()
    try:os.nice(5)
    except PermissionError:pass
    packet=json.loads((c.ROOT/f'generated/solver/packet{args.tag}.input.json').read_text())
    solve(packet,args.stem,args.version,args.cap,args.seed)
