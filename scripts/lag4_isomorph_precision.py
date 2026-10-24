"""Bounded Tier 1 transition-conditioned lag and truth-labelled isomorph audit.

No unknown-key fitting. All long stages run with an outer subprocess timeout and
this UTC guard. Target stages require completed public controls. Bulk natural
texts, given keys, samples and hit labels remain ignored with a compact manifest.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import statistics
import time

from class_xgak import make_key, encode as class_encode, decode as class_decode

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/lag4_isomorph_precision_20261024'
GEN = OUT / 'generated'
DEADLINE = datetime(2026, 10, 24, 11, 39, 49, tzinfo=timezone.utc)
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [98,102,117,101,136,123,118,119,113]
TAIL_LENGTHS = [n-49 for n in LENGTHS]
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
SEED = 20261024083949
FAMILIES = ['class_shuffle','sparse_deck','finite_memory_gap','move_to_front']
SOURCE = 'data/reference_texts/kalevala_english_pg5186.txt'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PIN = '45d064942f6b1bf13dffb3529cac3fc0f2d3ff2f'
PACKET = [('east4',68,102,'west4',71,105),('east4',68,98,'east5',69,99),
          ('east5',66,99,'west4',68,101),('east3',86,109,'west1',55,78)]


def stamp():
    return datetime.now(timezone.utc).isoformat()


def guard():
    if datetime.now(timezone.utc) >= DEADLINE:
        raise RuntimeError('Hard wall-clock deadline reached; no restart')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, indent=2, ensure_ascii=True)+'\n', encoding='utf8')


def load(name):
    return json.loads((OUT/name).read_bytes())


def lag4(seqs):
    return sum(sum(a==b for a,b in zip(x,x[4:])) for x in seqs)


def summary(values):
    v=sorted(values)
    return dict(n=len(v),mean=statistics.mean(v),sd=statistics.pstdev(v),
                minimum=v[0],q05=v[int(.05*(len(v)-1))],median=statistics.median(v),
                q95=v[int(.95*(len(v)-1))],maximum=v[-1])


class EulerSampler:
    """Uniform labelled Euler trails using Wilson rooted last-exit trees.

    Each edge occurrence has an explicit ID. Directed Wilson chooses a uniform
    rooted edge-arborescence here: every tree has identical product of outgoing
    transition denominators. Put each non-root tree edge last and uniformly order
    all other outgoing edges. Last-exit enumeration gives every labelled trail
    once with the same probability. Each vertex-string trail represents exactly
    product(m_uv!) labelled trails, so forgetting IDs is also uniform. Independent
    draws need no burn-in or mixing claim. The original trail proves reachability.
    """
    def __init__(self, seq):
        self.seq=tuple(seq); self.start=seq[0];self.root=seq[-1]
        self.adj=defaultdict(list)
        for i,(u,v) in enumerate(zip(seq,seq[1:])):
            self.adj[u].append((v,i))
        self.vertices=sorted(set(seq));self.bigrams=Counter(zip(seq,seq[1:]))
        self.edges=len(seq)-1

    def draw(self,rng,verify=True):
        tree={};done={self.root};steps=0
        for initial in self.vertices:
            if initial in done:continue
            path=[];where={};v=initial
            while v not in done:
                steps+=1
                if steps>200000:
                    raise RuntimeError('Wilson walk step cap; sample not returned')
                if v in where:
                    path=path[:where[v]]
                    where={w:j for j,w in enumerate(path)}
                where[v]=len(path);path.append(v)
                edge=rng.choice(self.adj[v]);tree[v]=edge;v=edge[0]
            done.update(path)
        orders={}
        for v,edges in self.adj.items():
            remain=edges[:]
            if v!=self.root:
                last=tree[v];remain.remove(last);rng.shuffle(remain)
                orders[v]=[last]+remain  # pop from the right; tree edge LAST
            else:
                rng.shuffle(remain);orders[v]=remain
        result=[self.start];v=self.start
        while orders.get(v):
            v=orders[v].pop()[0];result.append(v)
        assert len(result)==self.edges+1 and result[-1]==self.root
        if verify:
            assert Counter(zip(result,result[1:]))==self.bigrams
            assert Counter(result)==Counter(self.seq)
        return result


def conditional(seqs,draws,seed,keep=False):
    samplers=[EulerSampler(x) for x in seqs];rng=random.Random(seed)
    scores=[];unique=set();hamming=[];per_unique=[set() for _ in seqs]
    denominator=sum(max(0,len(x)-2) for x in seqs)
    samples=[]
    for t in range(draws):
        if t%100==0:guard()
        ys=[s.draw(rng) for s in samplers]
        scores.append(lag4(ys))
        if t<2000:
            unique.add(tuple(tuple(y) for y in ys))
            hamming.append(sum(sum(a!=b for a,b in zip(x[1:-1],y[1:-1])) for x,y in zip(seqs,ys))/denominator)
            for j,y in enumerate(ys):per_unique[j].add(tuple(y))
        if keep:samples.append(ys)
    observed=lag4(seqs);ge=sum(v>=observed for v in scores);le=sum(v<=observed for v in scores)
    upper=(ge+1)/(draws+1);two=min(1,2*min(upper,(le+1)/(draws+1)))
    d=dict(draws=draws,observed=observed,comparisons=sum(len(s)-4 for s in seqs),
           null=summary(scores),tail_ge=ge,tail_le=le,upper_add_one=upper,
           upper_bonferroni20=min(1,20*upper),two_sided_bonferroni20=min(1,20*two),
           histogram=sorted(Counter(scores).items()),
           diversity=dict(assessed=min(draws,2000),distinct_packets=len(unique),
                          per_segment_distinct=[len(x) for x in per_unique],
                          hamming=summary(hamming)))
    d['diversity']['pass']=(len(unique)>=.9*min(draws,2000) and statistics.median(hamming)>=.25 and statistics.pstdev(scores)>0)
    return (d,samples) if keep else d


def upstream():
    source=(GEN/'sources/diagscan.py').read_text('utf8')
    tree=ast.parse(source)
    allowed={'windows','scan','dedup_classes','pois_sf','dedup_recurrence'}
    # No upstream loader, CLI, writes or embedded data are executed.
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in allowed]
    env={'math':math}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned_diagscan_AST','exec'),env)
    return env


def fast_scan(S,minev=3,skip_identical=True):
    """Sliding-window implementation of the source's exact selection menu."""
    names=list(S);result=[]
    for ni,a in enumerate(names):
        x=S[a]
        for b in names[ni+1:]:
            y=S[b]
            for o in range(-len(x)+1,len(y)):
                lo=max(0,-o);hi=min(len(x),len(y)-o)
                mapping=[-1]*83;reverse=[-1]*83;counts=[0]*83
                e=lo;last_end=-1;distinct=0;ident=0
                for s in range(lo,hi):
                    while e<hi:
                        u,v=x[e],y[e+o]
                        if (mapping[u]!=-1 and mapping[u]!=v) or (reverse[v]!=-1 and reverse[v]!=u):break
                        if counts[u]==0:
                            mapping[u]=v;reverse[v]=u;distinct+=1
                        counts[u]+=1;ident+=u==v;e+=1
                    ev=e-s-distinct
                    if e>last_end:
                        if ev>=minev and (not skip_identical or ident<(e-s)//2):
                            result.append((a,s,e,b,s+o,e+o,ev,ident))
                        last_end=e
                    u,v=x[s],y[s+o];counts[u]-=1;ident-=u==v
                    if counts[u]==0:
                        mapping[u]=-1;reverse[v]=-1;distinct-=1
    return result


def normalize(s):
    return ' '.join(''.join(c if c in ALPHABET else ' ' for c in s.upper()).split())


OPENERS=[
 'THE OLD SAILOR WATCHED A FISH NEAR THE SHORE. ',
 'THE OLD SAILOR WATCHED AN EAGLE ABOVE THE BOAT. ',
 'THE OLD SAILOR WATCHED AT NIGHT BESIDE THE FIRE. ',
 'THIS AFTERNOON THE CHILDREN WALKED HOME. ',
 'THIS IS ANOTHER STORY ABOUT A LONG JOURNEY. ',
 'THIS BRIGHT MORNING BROUGHT CLEAR SKIES. ',
 'THIS IS A TALE OF A FARMER WHO LIVED BY THE LAKE. ',
 'THIS IS A TALE OF A MERCHANT WHO CROSSED THE SEA. ',
 'THIS IS A TALE OF A SAILOR WHO FOUND THE ISLAND. ',
]


def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))


def encode(family,key,pt):
    if family=='class_shuffle':return class_encode(key,pt)
    d=key['deck'][:];out=[];memory=[0,0,0];previous=0
    for a in pt:
        if family=='sparse_deck':
            p=key['read'][a];d[82],d[p]=d[p],d[82]
            d=[d[q] for q in key['base']];out.append(d[82])
        elif family=='move_to_front':
            p=82-key['rank'][a];c=d.pop(p);d.insert(0,c);out.append(c)
        else:
            q=(a+sum(memory)+key['offset'])%82
            c=(previous+1+q)%83;out.append(c);previous=c;memory=(memory+[a])[-3:]
    return out


def decode(family,key,ct):
    if family=='class_shuffle':return class_decode(key,ct)
    d=key['deck'][:];out=[];memory=[0,0,0];previous=0
    for c in ct:
        if family=='sparse_deck':
            matches=[a for a,p in enumerate(key['read']) if d[p]==c]
            assert len(matches)==1;a=matches[0];p=key['read'][a]
            d[82],d[p]=d[p],d[82];d=[d[q] for q in key['base']]
        elif family=='move_to_front':
            p=d.index(c);rank=82-p;assert 0<=rank<27
            a=key['rank'].index(rank);d.pop(p);d.insert(0,c)
        else:
            q=(c-previous-1)%83;assert q<82
            a=(q-sum(memory)-key['offset'])%82;assert a<27
            previous=c;memory=(memory+[a])[-3:]
        out.append(a)
    return out


def key_for(family,seed):
    rng=random.Random(seed)
    if family=='class_shuffle':
        # Fixed public 9/9/9 partition, independent of the target.
        classes=[i//9 for i in range(27)]
        return make_key(83,classes,seed)
    key={'deck':rng.sample(range(83),83)}
    if family=='sparse_deck':
        key.update(read=rng.sample(range(82),27),base=rng.sample(range(82),82)+[82])
    elif family=='move_to_front':key['rank']=rng.sample(range(27),27)
    else:key['offset']=rng.randrange(82)
    return key


def add_markers(S):
    """Nine distinct opaque metadata labels, each unequal to the common c1."""
    first=next(iter(S.values()))[0]
    assert all(x[0]==first for x in S.values())
    return {n:[j+(j>=first)]+ct for j,(n,ct) in enumerate(S.items())}


def prepare():
    guard();raw=(ROOT/SOURCE).read_bytes();words=normalize(raw.decode('utf8')).split()
    rng=random.Random(SEED);lo=len(words)//10;hi=9*len(words)//10-200
    def excerpt():
        i=rng.randrange(lo,hi);return ' '.join(words[i:i+100])
    def phrase():
        w=excerpt().split();s=w[0];i=1
        while len(s)<34:s+=' '+w[i];i+=1
        assert len(s)<=55
        return s
    packets=[];profiles=json.loads((ROOT/'results/divergence_text_hunt_20261023/PROFILES.json').read_bytes())
    for regime in ['repeat','unrelated']:
        for trial in range(32):
            texts={n:normalize(op)+' '+excerpt() for n,op in zip(NAMES,OPENERS)}
            truth=[]
            if regime=='repeat':
                for group in [('east4','west4','east5'),('east3','west1')]:
                    shared=phrase();positions={}
                    for n in group:
                        start=len(normalize(OPENERS[NAMES.index(n)]))+1
                        texts[n]=texts[n][:start]+shared+' '+excerpt();positions[n]=start+1
                    for a,b in itertools.combinations(group,2):
                        truth.append(dict(a=a,b=b,start_a=positions[a],start_b=positions[b],length=len(shared),phrase=shared))
            texts={n:s[:LENGTHS[NAMES.index(n)]] for n,s in texts.items()}
            for row in profiles['pairs']:
                assert lcp(texts[row['a']],texts[row['b']])==row['common_prefix']
            for t in truth:
                assert texts[t['a']][t['start_a']-1:t['start_a']-1+t['length']]==t['phrase']
                assert texts[t['b']][t['start_b']-1:t['start_b']-1+t['length']]==t['phrase']
            packets.append(dict(id=f'{regime}_{trial:02d}',regime=regime,trial=trial,texts=texts,truth=truth))
    # Every key and text packet is materialized before any new target comparison.
    keys={f:[key_for(f,SEED+1000000*FAMILIES.index(f)+1000+i) for i in range(len(packets))] for f in FAMILIES}
    save('generated/PUBLIC_INPUTS.json',dict(packets=packets,keys=keys))
    save('PREPARE.json',dict(created_utc=stamp(),corpus=dict(path=SOURCE,bytes=len(raw),sha256=sha(raw)),
         packets=len(packets),per_regime=32,families=FAMILIES,body_lengths=LENGTHS,
         exact_common_prefix_checks=36*len(packets),truth_phrase_pairs=sum(len(p['truth']) for p in packets),
         public_inputs_sha256=sha((GEN/'PUBLIC_INPUTS.json').read_bytes()),
         detector=dict(pin=PIN,sha256=sha((GEN/'sources/diagscan.py').read_bytes())),
         no_target_values_read=True))


def exact_trails(seq):
    edges=Counter(zip(seq,seq[1:]));result=[]
    def rec(path):
        if len(path)==len(seq):
            if path[-1]==seq[-1]:result.append(tuple(path))
            return
        for (u,v),n in list(edges.items()):
            if u==path[-1] and n:
                edges[u,v]-=1;rec(path+[v]);edges[u,v]+=1
    rec([seq[0]]);return set(result)


def tree_enumeration(seq):
    sampler=EulerSampler(seq);vertices=[v for v in sampler.vertices if v!=sampler.root]
    result=Counter();trees=0
    for choices in itertools.product(*(sampler.adj[v] for v in vertices)):
        tree=dict(zip(vertices,choices));valid=True
        for initial in vertices:
            seen=set();v=initial
            while v!=sampler.root and v not in seen:seen.add(v);v=tree[v][0]
            if v!=sampler.root:valid=False;break
        if not valid:continue
        trees+=1;poss=[];order_vertices=list(sampler.adj)
        for v in order_vertices:
            es=sampler.adj[v][:]
            if v!=sampler.root:es.remove(tree[v])
            poss.append([list(p)+([tree[v]] if v!=sampler.root else []) for p in itertools.permutations(es)])
        for orders in itertools.product(*poss):
            data={v:es[:] for v,es in zip(order_vertices,orders)};path=[seq[0]];v=seq[0]
            while data.get(v):v=data[v].pop(0)[0];path.append(v)
            assert len(path)==len(seq);result[tuple(path)]+=1
    return trees,result


def unit_controls():
    guard();rng=random.Random(SEED+1);tiny=[]
    for seq in [[0,1,0,2,0,1,2,1],[0,1,0,2,1,2,0],[0,1,2,0,2,1,0],[0,1,2,3]]:
        possible=exact_trails(seq);trees,counts=tree_enumeration(seq)
        assert set(counts)==possible and len(set(counts.values()))==1
        sampler=EulerSampler(seq);observed=Counter(tuple(sampler.draw(rng)) for _ in range(12000))
        tv=sum(abs(observed[x]/12000-1/len(possible)) for x in possible)/2
        assert tv<.06
        tiny.append(dict(source=seq,distinct_trails=len(possible),trees=trees,equal_enumeration_weight=next(iter(counts.values())),monte_carlo_draws=12000,total_variation=tv))
    env=upstream();diags=0
    for trial in range(200):
        S={str(i):[rng.randrange(4 if trial<150 else 83) for _ in range(rng.randrange(3,24))] for i in range(3)}
        for skip in (False,True):
            assert fast_scan(S,1,skip)==env['scan'](S,minev=1,skip_identical=skip);diags+=1
    data=load('generated/PUBLIC_INPUTS.json');full=0;roundtrips=0;legalpairs=0
    for family in FAMILIES:
        key=data['keys'][family][0]
        for a,b in itertools.product(range(27),repeat=2):
            ct=encode(family,key,[a,b]);assert ct[0]!=ct[1];assert decode(family,key,ct)==[a,b];legalpairs+=1
        for i in (0,32):
            packet=data['packets'][i];S={}
            for j,n in enumerate(NAMES):
                pt=[ALPHABET.index(c) for c in packet['texts'][n]]
                ct=encode(family,data['keys'][family][i],pt)
                assert decode(family,data['keys'][family][i],ct)==pt
                assert all(a!=b for a,b in zip(ct,ct[1:]));roundtrips+=1;S[n]=ct
            S=add_markers(S)
            assert fast_scan(S,3,True)==env['scan'](S,minev=3);full+=1
    save('UNIT_CONTROLS.json',dict(created_utc=stamp(),tiny_euler=tiny,detector_random_comparisons=diags,
         full_packet_source_parity=full,encoder_roundtrips=roundtrips,universal_two_letter_checks=legalpairs,
         original_key_gate_credit=0,status='PASS'))


def source_packet(kind,rng):
    transitions={v:rng.sample([w for w in range(83) if w!=v],8) for v in range(83)}
    q={'lag4_015':.015,'lag4_040':.04,'lag4_100':.10}.get(kind,0)
    result=[]
    for length in TAIL_LENGTHS:
        seq=[rng.randrange(83)]
        for t in range(1,length):
            if kind=='ordinary_sparse':v=rng.choice(transitions[seq[-1]])
            elif t>=4 and rng.random()<q and seq[t-4]!=seq[-1]:v=seq[t-4]
            else:
                v=rng.randrange(82);v+=v>=seq[-1]
            seq.append(v)
        result.append(seq)
    return result


def power(kind):
    assert load('UNIT_CONTROLS.json')['status']=='PASS';rows=[]
    kinds=['ordinary_uniform','ordinary_sparse','lag4_015','lag4_040','lag4_100']
    for trial in range(40):
        guard();seed=SEED+10000000+kinds.index(kind)*100000+trial
        packet=source_packet(kind,random.Random(seed))
        r=conditional(packet,1999,seed+50000);r['trial']=trial;rows.append(r)
    save(f'generated/POWER_{kind}.json',rows)
    save(f'POWER_{kind}.json',dict(source=kind,packets=len(rows),draws_per_packet=1999,
         nominal_upper_rejections=sum(r['upper_add_one']<=.05 for r in rows),
         bonferroni20_two_sided_rejections=sum(r['two_sided_bonferroni20']<=.05 for r in rows),
         diversity_pass=sum(r['diversity']['pass'] for r in rows),observed=summary([r['observed'] for r in rows]),
         mean_null_variance=statistics.mean(r['null']['sd']**2 for r in rows),
         median_hamming=statistics.median(r['diversity']['hamming']['median'] for r in rows),created_utc=stamp()))


def repeat_sites(seq):
    counts=Counter(seq)
    return [i for i,v in enumerate(seq) if counts[v]>1]


def enclosing_words(s,start,end):
    lo=s.rfind(' ',0,start)+1;hi=s.find(' ',end)
    if hi<0:hi=len(s)
    return s[lo:hi]


def label_hit(hit,packet,S):
    a,s,e,b,t,u,ev,ident=hit
    # c0 is metadata; printable caret only for transparent truth labelling.
    left='^'+packet['texts'][a];right='^'+packet['texts'][b]
    x,y=left[s:e],right[t:u];sites=repeat_sites(S[a][s:e]);first,last=sites[0],sites[-1]+1
    eq=[v==w for v,w in zip(x,y)];core=eq[first:last]
    return dict(a=a,start_a=s,end_a=e,b=b,start_b=t,end_b=u,evidence=ev,identical_labels=ident,
                left=x,right=y,left_words=enclosing_words(left,s,e),right_words=enclosing_words(right,t,u),
                exact_whole=all(eq),exact_core=all(core),core_span=[first,last],
                equal_repeat_positions=sum(eq[i] for i in sites),repeat_positions=len(sites),
                equal_singleton_positions=sum(eq[i] for i in range(len(eq)) if i not in sites),singleton_positions=len(eq)-len(sites),
                equal_endpoints=sum(eq[:first])+sum(eq[last:]),endpoint_positions=first+len(eq)-last)


def phrase_detected(truth,hits,complete=False):
    a,b,sa,sb,L=truth['a'],truth['b'],truth['start_a'],truth['start_b'],truth['length']
    for h in hits:
        x,s,e,y,t,u=h[:6]
        if (x,y)==(b,a):x,s,e,y,t,u=y,t,u,x,s,e
        if (x,y)!=(a,b) or t-s!=sb-sa:continue
        overlap=max(0,min(e,sa+L)-max(s,sa))
        if overlap>=(L if complete else 12):return True
    return False


def aggregate_rows(rows):
    keys=['hits','whole_true','core_true','repeat_equal','repeat_positions','singleton_equal','singleton_positions',
          'endpoint_equal','endpoint_positions','truth_pairs','recalled_pairs','complete_recalled_pairs','unfiltered_recalled_pairs']
    totals={k:sum(r[k] for r in rows) for k in keys}
    for label,num,den in [('whole_precision','whole_true','hits'),('core_precision','core_true','hits'),
                          ('repeat_site_precision','repeat_equal','repeat_positions'),('endpoint_precision','endpoint_equal','endpoint_positions'),
                          ('recall','recalled_pairs','truth_pairs'),('complete_recall','complete_recalled_pairs','truth_pairs'),
                          ('unfiltered_recall','unfiltered_recalled_pairs','truth_pairs')]:
        totals[label]=totals[num]/totals[den] if totals[den] else None
    # Packet-level cluster bootstrap retains dependence among overlapping hits.
    rng=random.Random(SEED+99)
    for label,num,den in [('whole_precision','whole_true','hits'),('core_precision','core_true','hits'),('recall','recalled_pairs','truth_pairs')]:
        estimates=[]
        for _ in range(1000):
            rs=[rng.choice(rows) for _ in rows];d=sum(r[den] for r in rs)
            if d:estimates.append(sum(r[num] for r in rs)/d)
        if estimates:
            estimates.sort();totals[label+'_bootstrap95']=[estimates[int(.025*len(estimates))],estimates[min(len(estimates)-1,int(.975*len(estimates)))]]
    return totals


def precision(family):
    assert load('UNIT_CONTROLS.json')['status']=='PASS';data=load('generated/PUBLIC_INPUTS.json')
    rows=[];labels=[];lag_rows=[];roundtrips=0;geometry_checks=0
    profiles=json.loads((ROOT/'results/divergence_text_hunt_20261023/PROFILES.json').read_bytes())
    for i,packet in enumerate(data['packets']):
        guard();key=data['keys'][family][i];S={}
        for j,n in enumerate(NAMES):
            pt=[ALPHABET.index(c) for c in packet['texts'][n]];ct=encode(family,key,pt)
            assert decode(family,key,ct)==pt;roundtrips+=1
            assert all(a!=b for a,b in zip(ct,ct[1:]));S[n]=ct
        S=add_markers(S)
        assert all(all(a!=b for a,b in zip(ct,ct[1:])) for ct in S.values())
        for r in profiles['pairs']:
            assert lcp(S[r['a']][1:],S[r['b']][1:])==r['common_prefix'];geometry_checks+=1
        all_hits=fast_scan(S,3,False)
        selected=[h for h in all_hits if h[7]<(h[2]-h[1])//2]
        labelled=[label_hit(h,packet,S) for h in selected]
        labels.append(dict(packet=packet['id'],hits=labelled))
        for threshold in (3,5,7):
            hs=[h for h in selected if h[6]>=threshold];ls=[l for l in labelled if l['evidence']>=threshold]
            unfiltered=[h for h in all_hits if h[6]>=threshold]
            row=dict(packet=packet['id'],regime=packet['regime'],threshold=threshold,hits=len(ls),
                     whole_true=sum(l['exact_whole'] for l in ls),core_true=sum(l['exact_core'] for l in ls),
                     repeat_equal=sum(l['equal_repeat_positions'] for l in ls),repeat_positions=sum(l['repeat_positions'] for l in ls),
                     singleton_equal=sum(l['equal_singleton_positions'] for l in ls),singleton_positions=sum(l['singleton_positions'] for l in ls),
                     endpoint_equal=sum(l['equal_endpoints'] for l in ls),endpoint_positions=sum(l['endpoint_positions'] for l in ls),
                     truth_pairs=len(packet['truth']),recalled_pairs=sum(phrase_detected(t,hs) for t in packet['truth']),
                     complete_recalled_pairs=sum(phrase_detected(t,hs,True) for t in packet['truth']),
                     unfiltered_recalled_pairs=sum(phrase_detected(t,unfiltered) for t in packet['truth']))
            rows.append(row)
        if i<8:
            lag_rows.append(conditional([S[n][50:] for n in NAMES],1999,SEED+20000000+FAMILIES.index(family)*1000+i))
        print(json.dumps(dict(family=family,packet=i,hits=len(selected))),flush=True)
    save(f'generated/HIT_LABELS_{family}.json',labels)
    save(f'generated/PRECISION_ROWS_{family}.json',rows)
    save(f'generated/ENCODER_LAGS_{family}.json',lag_rows)
    aggregates={str(t):{regime:aggregate_rows([r for r in rows if r['threshold']==t and (regime=='all' or r['regime']==regime)])
                            for regime in ['all','repeat','unrelated']} for t in (3,5,7)}
    save(f'PRECISION_{family}.json',dict(family=family,packets=len(data['packets']),roundtrips=roundtrips,
         geometry_checks=geometry_checks,thresholds=aggregates,lag_control_packets=len(lag_rows),
         lag_control_raw=summary([r['observed'] for r in lag_rows]),
         lag_control_conditional_rejections=sum(r['two_sided_bonferroni20']<=.05 for r in lag_rows),
         lag_control_diversity_pass=sum(r['diversity']['pass'] for r in lag_rows),created_utc=stamp()))


def target_messages():
    for kind in ['ordinary_uniform','ordinary_sparse','lag4_015','lag4_040','lag4_100']:load(f'POWER_{kind}.json')
    for family in FAMILIES:load(f'PRECISION_{family}.json')
    guard();raw=(ROOT/EYE).read_bytes();assert sha(raw)==EYE_SHA
    obj=json.loads(raw)
    if 'messages' in obj:obj=obj['messages']
    return {n:obj[n]['values'] for n in NAMES}


def eye_lag():
    S=target_messages();seqs=[S[n][50:] for n in NAMES]
    assert [len(s) for s in seqs]==TAIL_LENGTHS and lag4(seqs)==15
    result=conditional(seqs,19999,SEED+30000000)
    result.update(created_utc=stamp(),input_sha256=EYE_SHA,selection='original indices >=50, per-message endpoints fixed',
                  interpretation='Conditional reused-data diagnostic; no mechanism or plaintext inference, historical 20-lag two-sided penalty retained')
    save('EYE_LAG4.json',result)


def canonical_hit(h):
    a,s,e,b,t,u,ev,ident=h
    return (a,s,e,b,t,u,ev,ident) if a<b else (b,t,u,a,s,e,ev,ident)


def eye_detector():
    S=target_messages();env=upstream();real=env['scan'](S,minev=3)
    assert real==fast_scan(S,3,True)
    cached=json.loads((ROOT/'results/solitaire83_and_affine_audit_20261023/generated/sources/noiteyes_diag.json').read_bytes())
    old=[]
    for p in cached['pairs']:
        a,b=p['a'],p['b'];old.append(canonical_hit((a['msg'].replace('-',''),a['start'],a['end'],b['msg'].replace('-',''),b['start'],b['end'],p['evidence'],p['identical'])))
    assert set(map(canonical_hit,real))==set(old)
    rows=[]
    for a,s,e,b,t,u in PACKET:
        x,y=S[a][s:e],S[b][t:u];sites=repeat_sites(x);lo,hi=min(sites),max(sites)+1
        pairs=[[i,j] for i,j in itertools.combinations(range(len(x)),2) if x[i]==x[j]]
        assert all((x[i]==x[j])==(y[i]==y[j]) for i,j in itertools.combinations(range(len(x)),2))
        rows.append(dict(a=a,start_a=s,end_a=e,b=b,start_b=t,end_b=u,length=len(x),
                         extra_occurrences=len(x)-len(set(x)),repeated_pairs=pairs,
                         repeat_sites=sites,core=[lo,hi],singleton_overrun=[lo,len(x)-hi],
                         detector_hit=any(canonical_hit(h)[:6]==canonical_hit((a,s,e,b,t,u,0,0))[:6] for h in real)))
    f=env['dedup_classes'](S,3);g=fast_dedup_classes(S)
    nodes=[(n,i) for n in S for i in range(len(S[n]))]
    def partition_signature(find):
        ids={};signature=[]
        for node in nodes:
            root=find(node)
            if root not in ids:ids[root]=len(ids)
            signature.append(ids[root])
        return signature
    assert partition_signature(f)==partition_signature(g)
    dedup=env['dedup_recurrence'](S,dmax=4,minev=3)[4]
    save('EYE_DETECTOR.json',dict(created_utc=stamp(),exact_cached_packet_replay=True,all_hits=len(real),
         threshold_hits={str(t):sum(h[6]>=t for h in real) for t in (3,5,7)},named_spans=rows,
         source_exact_dedup_lag4=dedup,dedup_partition_source_parity=True,
         limits='Source dedup merges aligned positions without plaintext evidence; Poisson independence is not established'))


def dedup_sensitivity():
    S=target_messages();env=upstream();f=env['dedup_classes'](S,3)
    positions=[(n,i) for n in NAMES for i in range(54,len(S[n]))]
    def score(T,classes):
        return len({(classes((n,i-4)),classes((n,i))) for n,i in positions if T[n][i-4]==T[n][i]})
    observed=score(S,f);rng=random.Random(SEED+40000000)
    samplers={n:EulerSampler(S[n][50:]) for n in NAMES};frozen=[];recomputed=[]
    for trial in range(399):
        guard();T={n:S[n][:50]+samplers[n].draw(rng) for n in NAMES}
        frozen.append(score(T,f))
        # Entire selection is rerun, including isomorph mining. Frozen real unions
        # condition on target-selected relations and are descriptive only.
        ff=fast_dedup_classes(T);recomputed.append(score(T,ff))
    save('DEDUP_SENSITIVITY.json',dict(created_utc=stamp(),selection='same original >=50 lag4 positions',observed=observed,
         draws=399,frozen_target_unions=dict(null=summary(frozen),tail_ge=sum(v>=observed for v in frozen),
             limits='Target-selected unions held fixed; descriptive, not exchangeable conditional p'),
         reselected_unions=dict(null=summary(recomputed),tail_ge=sum(v>=observed for v in recomputed),
             upper_add_one=(1+sum(v>=observed for v in recomputed))/400,
             two_sided_bonferroni20=min(1,40*min((1+sum(v>=observed for v in recomputed))/400,(1+sum(v<=observed for v in recomputed))/400))),
         limits='Semantic premise unproved; recurrence classes are not independent Poisson slots. Small sensitivity budget cannot resolve corrected p below .1.'))


def fast_dedup_classes(S):
    par={}
    def f(x):
        while par.get(x,x)!=x:par[x]=par.get(par[x],par[x]);x=par[x]
        return x
    def u(x,y):
        x,y=f(x),f(y)
        if x!=y:par[x]=y
    for a,b in itertools.combinations(S,2):
        for i,(x,y) in enumerate(zip(S[a],S[b])):
            if x==y:u((a,i),(b,i))
    for a,s,e,b,t,_,_,_ in fast_scan(S,3,True):
        for i in range(e-s):u((a,s+i),(b,t+i))
    return f


def context():
    """Descriptive saved-hit labels only; no encoder or target computation."""
    result=[]
    for family in FAMILIES:
        packets=load(f'generated/HIT_LABELS_{family}.json')
        hits=[dict(packet=p['packet'],**h) for p in packets for h in p['hits']]
        small=[h for h in hits if h['end_a']-h['start_a']<=34]
        examples={}
        for label in ['true_core','false_core','unrelated_false']:
            for hit in hits:
                if (label=='true_core' and hit['exact_core']) or (label!='true_core' and not hit['exact_core'] and (label!='unrelated_false' or hit['packet'].startswith('unrelated'))):
                    examples[label]=hit;break
        result.append(dict(family=family,hit_length_min=min(h['end_a']-h['start_a'] for h in hits),
                           hit_length_max=max(h['end_a']-h['start_a'] for h in hits),
                           at_most_34=dict(hits=len(small),whole_true=sum(h['exact_whole'] for h in small),
                                           core_true=sum(h['exact_core'] for h in small)),examples=examples))
    save('HIT_CONTEXT.json',result)


def manifest():
    paths=[p for p in GEN.rglob('*') if p.is_file() and p.name!='.gitignore']
    save('MANIFEST.json',dict(created_utc=stamp(),dependencies='Python 3.12 standard library; existing scripts/class_xgak.py',
         dependency_hashes={'scripts/class_xgak.py':sha((ROOT/'scripts/class_xgak.py').read_bytes())},
         script=dict(path='scripts/lag4_isomorph_precision.py',sha256=sha(Path(__file__).read_bytes())),
         generated=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(paths)],
         seeds=dict(master=SEED),regeneration=[
             'Restore https://raw.githubusercontent.com/allthemalware/noiteyes/45d064942f6b1bf13dffb3529cac3fc0f2d3ff2f/tools/diagscan.py to generated/sources/diagscan.py and verify PREPARE hash; source is inert except AST-selected pure definitions.',
             'Use new task-owned output directory and newly authorized deadline for any future replay; historical receipts must not be overwritten.',
             'python -X utf8 scripts/lag4_isomorph_precision.py prepare',
             'python -X utf8 scripts/lag4_isomorph_precision.py controls',
             *['python -X utf8 scripts/lag4_isomorph_precision.py power --kind '+k for k in ['ordinary_uniform','ordinary_sparse','lag4_015','lag4_040','lag4_100']],
             *['python -X utf8 scripts/lag4_isomorph_precision.py precision --kind '+f for f in FAMILIES],
             'python -X utf8 scripts/lag4_isomorph_precision.py eye-lag',
             'python -X utf8 scripts/lag4_isomorph_precision.py eye-detector',
             'python -X utf8 scripts/lag4_isomorph_precision.py dedup',
             'python -X utf8 scripts/lag4_isomorph_precision.py context',
             'python -X utf8 scripts/lag4_isomorph_precision.py manifest']))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['prepare','controls','power','precision','eye-lag','eye-detector','dedup','context','manifest'])
    p.add_argument('--kind');args=p.parse_args();guard();begin=time.monotonic()
    if args.stage=='prepare':prepare()
    elif args.stage=='controls':unit_controls()
    elif args.stage=='power':power(args.kind)
    elif args.stage=='precision':precision(args.kind)
    elif args.stage=='eye-lag':eye_lag()
    elif args.stage=='eye-detector':eye_detector()
    elif args.stage=='dedup':dedup_sensitivity()
    elif args.stage=='context':context()
    else:manifest()
    print(json.dumps(dict(stage=args.stage,kind=args.kind,completed_utc=stamp(),elapsed_seconds=time.monotonic()-begin)),flush=True)


if __name__=='__main__':main()
