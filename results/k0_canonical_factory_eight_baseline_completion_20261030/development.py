"""Disjoint-ID full-route and adversarial pre-pilot instruments."""
import copy
import hashlib
import itertools
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
sys.dont_write_bytecode=True
import factory as F
import measurement as M
import pipeline as P
OWN=Path(__file__).resolve().parent

def primitive_tests(dest):
    # Standalone arithmetic oracle only: no producer import, source, key or
    # ciphertext generator executes in Node. These are explicit JS semantics.
    script=r'''
const seeds=[0,1,-1,2147483647,2147483648,4294967295,4294967296,4294967297,9007199254740991];
function r(seed){let x=seed>>>0;return function(){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return (z^(z>>>14))>>>0;};}
const words=seeds.map(seed=>{let f=r(seed);return {seed,words:Array.from({length:128},()=>f())};});
const pairs=[[-1,-1],[2147483647,2147483647],[2147483648,3],[4294967295,61],[0,4294967295]];
const tags=[[109000000,'key',16,3,430000000],[271000000,'source','TB3',430000004],[271000000,'core8',430000008]];
const crypto=require('crypto');
console.log(JSON.stringify({words,imul:pairs.map(([a,b])=>({a,b,v:Math.imul(a,b)})),tags:tags.map(x=>({json:JSON.stringify(x),seed:crypto.createHash('sha256').update(JSON.stringify(x)).digest().readUInt32LE(0)}))}));
'''
    (dest/'primitive_oracle.cjs').write_text(script)
    oracle=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1',str(dest/'primitive_oracle.cjs')],env=dict(os.environ,UV_THREADPOOL_SIZE='1'),timeout=30))
    P.save(dest/'primitive_oracle.json',oracle)
    for row in oracle['words']:
        r=F.RNG(row['seed']);assert [r.word() for _ in range(128)]==row['words']
        for n in (0,1,2,27,30,82,83,10**9,2**32):
            r=F.RNG(row['seed']);assert [r.below(n) for _ in range(128)]==[math.floor(w/4294967296*n) for w in row['words']]
    for z in oracle['imul']:
        u=(z['a']*z['b'])&0xffffffff;assert (u if u<2**31 else u-2**32)==z['v']
    for z in oracle['tags']:
        tags=json.loads(z['json']);assert F.jsbytes(tags).decode()==z['json'];assert F.tagged(*tags).state==z['seed']
    # Raw decoding/newline behavior; uppercase expansion and language alphabets.
    for ending in ('\n','\r\n'):
        raw=('\ufeffheader'+ending+'*** START OF THE PROJECT GUTENBERG EBOOK TEST ***'+ending+'ä Ö å ß é A\tB'+ending+'*** END OF THIS PROJECT GUTENBERG EBOOK TEST ***'+ending+'footer').encode()
        assert F.normalize(raw,'en')=='SS A B'
        assert F.normalize(raw,'fi')=='Ä Ö Å SS A B'
    assert F.normalize(b'A\rB\nC\r\nD','en')=='A B C D'
    assert F.normalize('e\u0301ä\u0308Ö Å','fi')=='E Ä Ö Å'
    # Ordered overlapping swaps: reversal differs, deterministic same plan agrees.
    pairs=[[0,1],[1,2],[2,3],[0,2],[3,4],[4,5],[0,5],[2,4]]
    U=F.pull(7,pairs);assert U==F.pull(7,pairs) and U!=F.pull(7,list(reversed(pairs)))
    a=F.pull(7,[[0,1]]);b=F.pull(7,[[1,2]])
    assert [a[x] for x in b]!=[b[x] for x in a]
    return dict(rng_words=9*128,below_cases=9*9*128,imul_cases=5,seed_json_cases=3,normalization_cases=6,ordered_swaps=True)

def physical_finite():
    # Fully independent gather and label-location machines, including active
    # guarded banks, overlapping/noncommuting pulls, reset and all bank letters.
    count=guards=0
    actions=[F.pull(5,[[0,1]]),F.pull(5,[[1,2]])]
    for deck in itertools.permutations(range(5)):
        k=dict(deck=list(deck),read=[0,2],actions=actions)
        for n in range(6):
            for w in itertools.product(range(2),repeat=n):
                a=F.deck_codec(k,w,with_trace=True);b=F.location_codec(k,w,with_trace=True)
                assert a['out']==b['out'] and a['guards']==b['guards']
                assert F.deck_codec(k,a['out'],True)['out']==list(w)
                assert F.location_codec(k,b['out'],True)['out']==list(w)
                assert a==F.deck_codec(k,w,with_trace=True)
                for x,y in zip(a['trace'],b['trace']):assert F.inverse(x['deck'])==y['locations']
                guards+=a['guards'];count+=1
    return dict(tiny_physical_cases=count,active_guard_cases=guards,reset=True,full_state_agreement=True)

def detector_brute(S):
    # Independently enumerate every maximal bijective window. Only development
    # data; this audits the SHARED detector without changing its selected law.
    cuts=[max([0]+[F.lcp(s,t) for t in S[:i]]) for i,s in enumerate(S)]
    found=[]
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            x,y=S[i],S[j]
            for off in range(1-len(x),len(y)):
                lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
                previous=-1
                for start in range(lo,hi):
                    f={};g={};end=start;ident=0
                    while end<hi:
                        a,b=x[end],y[end+off]
                        if a in f and f[a]!=b or b in g and g[b]!=a:break
                        f[a]=b;g[b]=a;ident+=a==b;end+=1
                    L=end-start
                    if end>previous and L>=24 and 4*ident<=L and L-len(f)>=3:
                        found.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=L,strength=L-len(f),distinct=len(f),literal_equalities=ident,arrows=sorted(map(list,f.items()))))
                    previous=max(previous,end)
    return found

def corruption_tests(dest,qs,ss,ids,books):
    rejected=[];faultdir=dest/'faults';faultdir.mkdir()
    def check(name,qq,tt):
        d=faultdir/name;d.mkdir();P.stream(d/'packets.jsonl',qq);P.stream(d/'scores.jsonl',tt)
        P.save(d/'REHASHED_SEAL.json',dict(products=P.inventory(d),note='Checksum valid for deliberately altered carrier'))
        try:P.validate(P.rows(d/'packets.jsonl'),P.rows(d/'scores.jsonl'),ids,books)
        except (P.Discrepancy,P.Incomplete,AssertionError,ValueError,KeyError) as e:
            status='INCOMPLETE' if isinstance(e,P.Incomplete) else 'DISCREPANCY'
            trace=e.trace if isinstance(e,P.Discrepancy) else str(e)
            P.save(d/'report.json',dict(status=status,detected=True,trace=trace))
            (d/'report.md').write_text(P.scientific_report(status,qq,tt,dict(status=status)))
            rejected.append(dict(fault=name,status=status));return
        raise AssertionError('fault accepted '+name)
    check('missing',copy.deepcopy(qs[:-1]),copy.deepcopy(ss[:-1]))
    check('duplicate',copy.deepcopy(qs)+[copy.deepcopy(qs[0])],copy.deepcopy(ss)+[copy.deepcopy(ss[0])])
    qq=copy.deepcopy(qs);tt=copy.deepcopy(ss);qq[0]['trial']=430001000;tt[0]['trial']=430001000;check('wrong_ID',qq,tt)
    qq=copy.deepcopy(qs);tt=copy.deepcopy(ss);qq[0],qq[1]=qq[1],qq[0];tt[0],tt[1]=tt[1],tt[0];check('wrong_order',qq,tt)
    qq=copy.deepcopy(qs);tt=copy.deepcopy(ss);q=qq[0]
    q['pt'][0][-1]=(q['pt'][0][-1]+1)%len(q['key']['read']);q['source_hash']=F.sha(q['pt']);q['base_source_hash']=q['source_hash']
    q['S']=[F.deck_codec(q['key'],p)['out'] for p in q['pt']];tt[0]=M.score(q);check('rehashed_source',qq,tt)
    qq=copy.deepcopy(qs);tt=copy.deepcopy(ss);q=qq[0];q['key']['favorites'][0],q['key']['favorites'][1]=q['key']['favorites'][1],q['key']['favorites'][0];q['key_hash']=F.sha(q['key']);check('rehashed_named_key',qq,tt)
    qq=copy.deepcopy(qs);tt=copy.deepcopy(ss);q=qq[0];q['S'][0][-1]=(q['S'][0][-1]+1)%83;tt[0]=M.score(q);check('rehashed_cipher',qq,tt)
    qq=copy.deepcopy(qs);tt=copy.deepcopy(ss);tt[0]['S2']+=1;tt[0]['E8']=sum(tt[0]['lag_counts'][:8])/tt[0]['S2'];check('rehashed_score',qq,tt)
    # Reporter/comparator must detect physical and ordering errors independently
    # of validation. No historical data is needed for the instrument.
    comparisons=[]
    for name in ('output','order'):
        qq=copy.deepcopy(qs)
        if name=='output':qq[0]['S'][0][-1]=(qq[0]['S'][0][-1]+1)%83
        else:qq[0],qq[1]=qq[1],qq[0]
        try:P.compare_rows(qq,ss,qs,ss,ids)
        except P.Discrepancy as e:
            comparison=dict(status='DISCREPANCY',trace=e.trace);comparisons.append(name)
            P.finish_comparison(faultdir/('rehashed_cipher' if name=='output' else 'wrong_order'),qq,ss,comparison)
        else:raise AssertionError('reporter missed '+name)
    return dict(corruptions_rejected=rejected,physical_reporter_injections=comparisons)

def floors_and_boundaries():
    # SHARED reducer instruments, including closure unknown and tri-state joint.
    base=dict(zip(M.G.NAMES,M.G.BASE));base.update(closure_status='EXACT',triangle_failures=0)
    assert M.G.reduce(base,M.G.BASE)[1] is True
    for name in M.G.NAMES:
        a=dict(base);a[name]-=1;assert M.G.reduce(a,M.G.BASE)[0][name] is False
        a=dict(base);a[name]+=1;assert M.G.reduce(a,M.G.BASE)[0][name] is True
    unknown=dict(base,closure_status='UNKNOWN');h,j=M.G.reduce(unknown,M.G.BASE);assert h['closures'] is None and j is None
    capped=dict(base,closure_status='AT_LEAST',closures=68);assert M.G.reduce(capped,M.G.BASE)[0]['closures'] is None
    capped['closures']=70;assert M.G.reduce(capped,M.G.BASE)[1] is True
    conflict=dict(base,triangle_failures=1);assert M.G.reduce(conflict,M.G.BASE)[1] is False
    # Explicit S2/E8 boundaries and undefined ratio from physical output arrays.
    out=[]
    for total,early in ((54,12),(55,12),(80,18),(81,19),(1000,227),(1000,228),(0,0)):
        c=[0]*64
        for k in range(early):c[k%8]+=1
        for k in range(total-early):c[8+k%24]+=1
        s2=sum(c[:32]);e8=sum(c[:8])/s2 if s2 else None
        out.append(dict(S2=s2,E8=e8,band=55<=s2<=80,low=e8 is not None and e8<=.227))
    assert [x['band'] for x in out[:4]]==[False,True,True,False]
    assert out[4]['low'] and not out[5]['low'] and out[6]['E8'] is None
    assert M.C.lag_count([[0,1],[0,2]])['E8'] is None
    return dict(floor_below_at_above=True,UNKNOWN_earns_no_pass=True,closure_saturation=70,triangle_conflict_veto=True,ratio_boundaries=out,shared_graph_selftest=M.G.run())

def main():
    P.clock('development before complete disjoint pipeline')
    name=sys.argv[1] if len(sys.argv)>1 else 'development'
    assert name in ('development','development_final')
    dest=OWN/'generated'/name;dest.mkdir(exist_ok=False)
    primitive=primitive_tests(dest);physical=physical_finite();bounds=floors_and_boundaries();books=F.Books()
    ids=list(range(430000000,430000009));t=time.monotonic()
    qs,ss,check=P.construct(dest/'route_a',ids,books,'development')
    cmp=P.compare_rows(qs,ss,qs,ss,ids);P.finish_comparison(dest/'route_a',qs,ss,cmp)
    zz,tt,_=P.construct(dest/'route_b',ids,F.Books(),'development')
    P.finish_comparison(dest/'route_b',zz,tt,P.compare_rows(zz,tt,qs,ss,ids))
    replay=P.deterministic_rebuild(dest/'route_a',dest/'route_b')
    faults=corruption_tests(dest,qs[:2],ss[:2],ids[:2],books)
    for q in qs[:2]:P.equal(detector_brute(q['S']),q['H'],'development brute detector')
    # Complete legal read banks: all A^2 symbol pairs, two forms and both decoders.
    paircases=0
    for q in qs:
        k=q['key'];F.legal(k)
        for a,b in itertools.product(range(len(k['read'])),repeat=2):
            z=F.deck_codec(k,[a,b]);w=F.location_codec(k,[a,b]);assert z['out']==w['out'] and z['guards']==w['guards']==0
            assert F.location_codec(k,z['out'],True)['out']==[a,b];paircases+=1
    audits=P.rows(dest/'route_a/factory_traces.jsonl')
    source_rejections=sum(a['source']['rejections']['opening_tree'] for a in audits)
    parent_rejections=sum(sum(n-1 for n in a['key_layers']['parent']['attempts']) for a in audits)
    core_rejections=sum(sum(n-1 for n in q['key']['core_attempts']) for q in qs)
    assert source_rejections>0 and parent_rejections>0 and core_rejections>0
    try:F.source(ids[0],books,max_attempts=0)
    except RuntimeError:pass
    else:raise AssertionError('source cap not exposed')
    assert max(len(f['children']) for f in F.forks())>=3
    for q in qs:assert F.tree(q['pt'])==F.tree(q['S'])==F.PREFIX
    # Prose for the cap branch is generated through the same report renderer.
    d=dest/'cap_incomplete';d.mkdir();P.finish_comparison(d,[],[],dict(status='INCOMPLETE',blocker='deliberate zero source-attempt budget instrument'))
    receipt=dict(status='PASS',development_ids=ids,complete_route_groups=9,empty_rebuild=replay,primitive=primitive,physical=physical,boundaries=bounds,faults=faults,full_read_bank_pair_cases=paircases,source_rejections=source_rejections,parent_rejections=parent_rejections,core_rejections=core_rejections,all_36_prefixes_groups=9,source_cap_INCOMPLETE_rehearsed=True,brute_detector_groups=2,elapsed_seconds=time.monotonic()-t)
    P.save(OWN/(name.upper()+'.json'),receipt)
    P.clock('development checkpoint: full factory/physical/serialized score/comparator/report and empty rebuild passed')
    print(json.dumps({k:receipt[k] for k in ('status','complete_route_groups','full_read_bank_pair_cases','source_rejections','parent_rejections','core_rejections','elapsed_seconds')}))
if __name__=='__main__':main()
