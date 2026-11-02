"""Synthetic Eye-fact screen. Reads committed summary prose, never Eye arrays."""
from c1k1_keygate930_common import *
from c1k1_keygate930_encoder import encode,draw_key
from c1k1_keygate930_source import natural,Book,BOOKS

def pattern(a):
    seen={}
    return tuple(seen.setdefault(x,len(seen)) for x in a)

def summary(a):
    a=sorted(a)
    def q(p):
        z=(len(a)-1)*p;i=int(z)
        return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(z-i)
    return dict(min=a[0],q025=q(.025),median=q(.5),q975=q(.975),max=a[-1])

def flat(packet):
    def ioc(a):
        c=collections.Counter(a);n=len(a)
        return 83*sum(v*(v-1) for v in c.values())/(n*(n-1))
    a=flatten(packet);c=collections.Counter(a);n=len(a)
    return dict(labels=len(c),entropy=-sum(v/n*math.log2(v/n) for v in c.values()),
        pooled_normalized_ioc=ioc(a),body_normalized_ioc=[ioc(b) for b in packet],
        max_frequency=max(c.values())/n)

def screen_packet(i):
    source=natural(98,930010100+i)
    pt=source['plaintext'];rng=random.Random(930011100+i)
    bk=BOOKS[98];witnesses=[];seams=[]
    # Two post-opening repeated blocks; all 3+15=18 pairs have nonzero offsets.
    for group,starts in [([0,1,2],[45,48,51]),([3,4,5,6,7,8],[42,44,46,48,50,52])]:
        text,w=bk.choose(34,False,rng,())
        passage=[ABC.index(c) for c in text]
        for b,s in zip(group,starts):
            pt[b][s:s+34]=passage
            seams.append(dict(body=b,target_start=s,**w))
        for ix,b in enumerate(group):
            for jx in range(ix+1,len(group)):
                witnesses.append((b,starts[ix],group[jx],starts[jx],34))
    validate_framing(pt)
    return pt,witnesses,dict(base=source['windows'],overwritten_repeat_windows=seams)

def analyze(model,encoder,drawer):
    rows=[];allmetrics=collections.defaultdict(list);doubles=0;adjacent=0
    length_hits=collections.Counter();strong_hits=collections.Counter()
    for i in range(16):
        pt,witnesses,provenance=screen_packet(i)
        key=drawer(model,random.Random(930012100+100*(['C1','K1','M1','A3','C3'].index(model))+i))
        ct=encoder(model,key,pt);validate_framing(ct)
        d=sum(a==b for body in ct for a,b in zip(body,body[1:]));doubles+=d;adjacent+=1018
        metrics=flat(ct)
        for k in ['labels','entropy','pooled_normalized_ioc','max_frequency']:allmetrics[k].append(metrics[k])
        allmetrics['body_normalized_ioc'].extend(metrics['body_normalized_ioc'])
        counts=collections.Counter();strengths=collections.Counter();details=[]
        for b,s,c,t,n in witnesses:
            matches=[]
            for length in range(25,35):
                hits=[]
                for offset in range(35-length):
                    x=ct[b][s+offset:s+offset+length];y=ct[c][t+offset:t+offset+length]
                    if pattern(x)==pattern(y):
                        strength=length-len(set(x));literal=sum(u==v for u,v in zip(x,y))/length
                        hits.append(dict(within_passage_start=offset,strength=strength,literal_fraction=literal,
                            strong=strength>=3 and literal<=.25))
                if hits:counts[length]+=1;length_hits[length]+=1
                if any(h['strong'] for h in hits):strengths[length]+=1;strong_hits[length]+=1
                matches.extend(dict(length=length,**h) for h in hits)
            details.append(dict(body_pair=[b,c],starts=[s,t],nonzero_offset=t-s,
                equality_isomorph=bool(matches),strong_isomorph=any(h['strong'] for h in matches),matches=matches))
        differences=sorted({(b-a)%83 for body in ct for a,b in zip(body,body[1:])})
        if model=='C1':assert set(differences)<=set((key[-2]*d)%83 for d in range(1,28))
        rows.append(dict(index=i,key=key,plaintext_sha256=digest(pt),ciphertext_sha256=digest(ct),
            metrics=metrics,doubles=d,strong_pairs=sum(d['strong_isomorph'] for d in details),
            equality_pairs=sum(d['equality_isomorph'] for d in details),passages=details,
            consecutive_difference_support=len(differences),source_provenance=provenance))
    return dict(model=model,random_keys=16,characters=16432,adjacent_pairs=adjacent,
        adjacent_doubles=doubles,adjacent_double_rate=doubles/adjacent,
        adjacent_double_impossible=True,proof='C1 increments are1..27 mod83; W models skip the previous internal label; affine naming is bijective.',
        repeated_passage_pair_trials=288,equality_pair_hits=sum(r['equality_pairs'] for r in rows),
        strong_pair_hits=sum(r['strong_pairs'] for r in rows),
        pairs_with_some_window_by_length=dict(length_hits),strong_pairs_by_length=dict(strong_hits),
        flatness={k:summary(v) for k,v in allmetrics.items()},rows=rows)

def main():
    checkpoint('stage1_before_eye_fact_screen');started=time.monotonic()
    # Freeze interpretation before measuring the synthetic results.
    protocol=dict(seeds=dict(source=930010100,passage=930011100,key=930012100),
        keys_per_model=16,book=98,repeated_pairs_per_key=18,repeat_length=34,
        windows=list(range(25,35)),strong='equal equality patterns; length-distinct>=3; literal fraction<=.25',
        classification='Logical hard-fact contradictions exclude. A finite zero count alone is a prior-dependent warning, not proof of impossibility. Nonzero isomorph capability must have a legal witness.',
        zero_doubles_proof=True,eye_arrays_read=False,
        recorded_facts=dict(labels=83,letters=1027,no_adjacent_doubles=True,openings=OPEN,
            exact_pairwise_forks=36,late_isomorphs=18,late_lengths=[25,34],
            normalized_ioc_body_range=[.872,1.043],pooled_normalized_ioc=1.066,entropy=6.273),
        summary_sources=['REPORT.md:1348','notes/ISOMORPH_SELECTION_MATCHED_20261028.md:13-45'],
        qualification='No RESEARCH_STATE-named file was located by filename. The supplied facts and these committed summaries suffice; no raw input was consulted.')
    write(R/'SCREEN_PROTOCOL.json',protocol)
    rows=[analyze(model,encode,draw_key) for model in ['C1','K1']]
    write(G/'screen_details.json',dict(protocol=protocol,rows=rows))
    compact=[]
    for r in rows:
        r={k:v for k,v in r.items() if k!='rows'}
        r.update(label='SCREEN_SURVIVES',gate_eligible=True,
            inference='The hard no-double fact is proved. Frequency and repeated-passage rates are conditional on the frozen natural-source construction; no universal exclusion from16 keys.')
        compact.append(r)
    result=dict(protocol_sha256=sha(R/'SCREEN_PROTOCOL.json'),models=compact,
        detail_sha256=sha(G/'screen_details.json'),seconds=time.monotonic()-started,
        predictions={
            'C1':['One common affine slope makes every within-body consecutive difference belong to m*{1,...,27} mod83; at most27 of82 nonzero differences.',
                  'Reset bodies share exactly the declared opening tree. Common repeated plaintext synchronizes carry, then outputs differ by a fixed translation.'],
            'K1':['Zero adjacent doubles; all inverse unskipped/unrotated codes are0..80 with tag=x3+2*x4+x5 mod3.',
                  'Board differences evolve by a common invertible linear action under a common suffix; arbitrary distinct boards need not give a fixed label isomorph.']})
    write(R/'EYE_FACT_SCREEN.json',result)
    charge('stage1_synthetic_eye_fact_screen',result['seconds'])
    checkpoint('stage1_complete',seconds=result['seconds'],summaries=compact)

if __name__=='__main__':main()
