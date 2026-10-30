"""Sequential action marginalization, native class aggregation, exact TC source.

For sampled B=(R,F,S), native weight for class t is the exact conditional
probability of all action recipes that decode ciphertext into t. This is a
Rao-Blackwell importance estimator: q(B)=p(B|first label in R), so p(B)/q(B)
is the common constant A/N, which cancels from the normalized class posterior.
No action mass is replaced by the maximum representative recipe's mass.
"""
import argparse,itertools,json,math,subprocess,time
from fractions import Fraction as Q
from common import ROOT,save,clock,digest,history,canon
from solver270 import native_input,parse_witness,legal,physical,aligned_distance

def ball_center(positive,a,radius):
    """Same exact ball rule as270; integer confusion counts avoid Python L*a! loops."""
    if len(positive)<8:
        values={x:sum(v for y,v in positive.items() if aligned_distance(x,y,a)<=radius) for x in positive}
        maximum=max(values.values());return min(x for x,v in values.items() if v==maximum)
    import numpy as np
    texts=list(sorted(positive));mat=np.asarray(texts,dtype=np.uint8);length=mat.shape[1]
    # Float64 dot products sum only0/1 products, at length<=548. Every count is
    # an exactly represented integer; posterior comparisons remain Fraction.
    indicators=[np.asarray(mat==j,dtype=np.float64) for j in range(a)]
    maximum=None;selected=None
    for first in range(0,len(texts),32):
        last=min(len(texts),first+32)
        confusion=[[indicators[j][first:last]@indicators[k].T for k in range(a)] for j in range(a)]
        matches=np.zeros((last-first,len(texts)))
        for perm in itertools.permutations(range(a)):
            candidate=sum(confusion[j][perm[j]] for j in range(a));np.maximum(matches,candidate,out=matches)
        for i,near in enumerate(length-matches<=radius):
            value=sum(positive[texts[j]] for j in np.flatnonzero(near))
            if maximum is None or value>maximum:maximum=value;selected=texts[first+i]
    return selected

def search(packet,stem,cap,seed,pilot=False):
    path=native_input(packet,stem);target=path.with_suffix('.tsv');start=time.monotonic()
    child=subprocess.run([str(ROOT/'generated/search349'),str(path),str(target),str(cap),str(seed),str(int(pilot))],capture_output=True,text=True,check=True,timeout=cap+30)
    stats=json.loads(child.stderr)
    if pilot:return stats,[parse_witness(line.split('\t'),packet['params']) for line in target.read_text().splitlines()]
    oracle=history();p=packet['params'];ct=packet['ciphertext'];classes={};verification_start=time.monotonic()
    for line in target.read_text().splitlines():
        hits,mass,mass2,coefficients,encoded,*fields=line.split('\t');key=parse_witness(fields,p)
        assert legal(key)
        pt=oracle.old.decode(key,ct)
        assert pt is not None and oracle.old.encode(key,pt)==ct and physical(key,pt)==ct
        flat=canon(x for row in pt for x in row)
        assert ''.join(map(str,flat))==encoded and flat not in classes
        estimate=Q(mass)/stats['draws'];classmass=estimate
        if p['n']==7:
            from prefix import coefficient
            classmass=sum(coefficient(7,int(state))*int(count) for state,count in (v.split(':') for v in coefficients.split(',')))*54/math.comb(7,3)
        classes[flat]=dict(key=key,hits=int(hits),mass=classmass,importance_mass=estimate,mass2=mass2)
    stats['representative_verification_seconds']=time.monotonic()-verification_start
    # Scoring starts only after EVERY representative has passed physical replay.
    from source_probability import probability
    from likelihood_signature import signature
    before=time.monotonic();weights={};importance_weights={};rows=[];cache={}
    cachepath=ROOT/f'generated/solver/sourcecache{packet["tag"]}.json'
    if cachepath.exists():cache={k:Q(v) for k,v in json.loads(cachepath.read_text()).items()}
    for text,c in sorted(classes.items()):
        bodies=oracle.split(text,p['lengths']);sig=repr(signature(bodies))
        if sig not in cache:cache[sig]=probability(p,bodies)
        source=cache[sig];weight=source*c['mass'];weights[text]=weight;importance_weights[text]=source*c['importance_mass']
        rows.append(dict(plaintext=text,source=str(source),class_mass=str(c['mass']),importance_conditional_class_mass=str(c['importance_mass']),weight=str(weight),hits=c['hits']))
    save(str(cachepath.relative_to(ROOT)),{k:str(v) for k,v in cache.items()})
    stats['source_scoring_seconds']=time.monotonic()-before;stats['source_signatures']=len(cache)
    positive={t:v for t,v in weights.items() if v>0};selected=None
    before=time.monotonic()
    if positive:
        radius=sum(p['lengths'])//50
        # Exact model symmetries can create equal-mass distinct classes. Finite
        # Monte Carlo noise must NOT be silently rounded into a tie.
        selected=ball_center(positive,p['a'],radius)
    stats['ball_selection_seconds']=time.monotonic()-before
    key=None;pt=None
    if selected is not None:
        key=classes[selected]['key'];raw=oracle.old.decode(key,ct);names={};order=[]
        for x in (x for row in raw for x in row):
            if x not in names:names[x]=len(names);order.append(x)
        order+=sorted(set(range(p['a']))-set(order))
        key={**key,'read':[key['read'][i] for i in order],'actions':[key['actions'][i] for i in order],'pairs':[key['pairs'][i] for i in order]}
        pt=oracle.split(selected,p['lengths']);assert physical(key,pt)==ct
    z=sum(positive.values());zi=sum(importance_weights.values())
    result=dict(tag=packet['tag'],N=p['n'],stats=stats,classes=rows,
        normalized_weights=[dict(plaintext=t,posterior=float(v/z)) for t,v in sorted(positive.items())],
        importance_normalized_weights=[dict(plaintext=t,posterior=float(v/zi)) for t,v in sorted(importance_weights.items()) if v],
        selected_text=pt,selected_key=key,accepted=selected is not None,exact_reencryption=selected is not None,
        seconds=time.monotonic()-start,all_class_representatives_independently_replayed=len(classes),candidate_sha256=digest(target))
    save(f'generated/solver/{stem}.output.json',result);return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('stem');ap.add_argument('--cap',type=float,default=120);ap.add_argument('--seed',type=int,default=289000000)
    args=ap.parse_args();packet=json.loads((ROOT/args.input).read_text());clock(args.stem+'_before')
    result=search(packet,args.stem,args.cap,args.seed)
    print(json.dumps({k:v for k,v in result.items() if k not in ('classes','normalized_weights','selected_text','selected_key')}),flush=True)
