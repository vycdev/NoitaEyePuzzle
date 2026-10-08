"""Hard-legal depth-one map repair and must-link partition operators.
Pure synthetic solver mechanics; callers supply a fixed truth-independent text scorer.
"""
from __future__ import annotations
from collections import defaultdict
from itertools import combinations
import argparse,json,math,random,time
from typing import Callable,Iterable

Map=tuple[int,...]
Score=Callable[[Map],float]

def components(bodies:Iterable[Iterable[int]],n_labels:int)->list[tuple[int,...]]:
    parent=list(range(n_labels))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        x,y=find(a),find(b)
        if x!=y:parent[max(x,y)]=min(x,y)
    for body in bodies:
        for a,b,c in zip(body,body[1:],body[2:]):
            if a==c and a!=b:union(a,b)
    groups=defaultdict(list)
    for q in range(n_labels):groups[find(q)].append(q)
    return sorted(tuple(v) for v in groups.values())

def violations(bodies:Iterable[Iterable[int]],m:Map)->list[tuple[int,int,int,int]]:
    """(body index, first position, second position, repeated label) witnesses."""
    out=[]
    for bi,body0 in enumerate(bodies):
        last={}
        for i,q in enumerate(body0):
            c=m[q]
            if last.get(c,(None,None))[0]==q:
                out.append((bi,last[c][1],i,q))
            last[c]=(q,i)
    return out

def is_legal(bodies:Iterable[Iterable[int]],m:Map)->bool:
    return not violations(bodies,m)

def component_violations(cs:list[tuple[int,...]],m:Map)->list[tuple[int,...]]:
    return [g for g in cs if len({m[q] for q in g})>1]

def _merge(m:Map,source:int,target:int)->Map:
    if source==target:return m
    return tuple(target if c==source else c for c in m)

def _candidate_merges(bodies:list[list[int]],m:Map,cs:list[tuple[int,...]])->list[Map]:
    successors=set()
    # A forced ABA component must become one class. Any pair of represented
    # classes can be coarsened; all intervening labels remain must-linked.
    for group in component_violations(cs,m):
        colors=sorted({m[q] for q in group})
        for a,b in combinations(colors,2):
            successors.add(_merge(m,a,b));successors.add(_merge(m,b,a))
    # Repair the first physical violation by joining its class to a class in
    # the open interval. Whole-class coarsening is exact and monotone.
    v=violations(bodies,m)
    if v:
        bi,i,j,q=v[0];body=bodies[bi];color=m[q]
        for label in body[i+1:j]:
            other=m[label]
            if other!=color:
                successors.add(_merge(m,color,other));successors.add(_merge(m,other,color))
    successors.discard(m)
    return sorted(successors)

def _fallback_maps(m:Map,vocab:int)->list[Map]:
    return [tuple([c]*len(m)) for c in range(vocab)]

def repair_beam(bodies:list[list[int]],initial:Map,vocab:int,text_score:Score,*,beam_width:int=64,node_cap:int=10000,top_k:int=8,batch_text_score:Callable[[list[Map]],dict[Map,float]]|None=None)->dict:
    """Bounded minimum-depth merge beam; text scoring is batched when provided."""
    if not m_valid(bodies,initial,vocab):raise ValueError('bad map/body/vocabulary')
    cs=components(bodies,len(initial));cache={};scored=0
    def score_batch(maps):
        nonlocal scored
        pending=list(dict.fromkeys(m for m in maps if m not in cache))
        if scored+len(pending)>node_cap:return False
        values=batch_text_score(pending) if batch_text_score else {m:text_score(m) for m in pending}
        if any(m not in values or not math.isfinite(values[m]) for m in pending):raise ValueError('text scorer must return a finite raw text score for every arbitrary map')
        cache.update({m:values[m] for m in pending});scored+=len(pending);return True
    fallback=[tuple([min(initial)]*len(initial))]
    if not score_batch([initial,*fallback]):return {'status':'UNKNOWN_NODE_CAP','legal_repairs':[],'nodes_scored':scored,'pruned':False,'aba_components':cs}
    initial_score=cache[initial];states=[initial];seen={initial};pruned=False
    if any(any(a==b for a,b in zip(body,body[1:])) for body in bodies):
        return {'status':'UNSAT_INPUT_ADJACENT_REPEAT','legal_repairs':[],'nodes_scored':scored,'aba_components':cs}
    max_depth=len(set(initial))-1
    for depth in range(max_depth+1):
        legal=[m for m in states if is_legal(bodies,m) and not component_violations(cs,m)]
        if legal:
            legal=sorted(set(legal),key=lambda x:(-cache[x],x))[:top_k]
            return {'status':'LEGAL_FOUND','legal_repairs':[{'map':list(m),'text_score':cache[m],'merge_count':len(set(initial))-len(set(m)),'text_score_loss':initial_score-cache[m]} for m in legal],
                    'nodes_scored':scored,'beam_width':beam_width,'node_cap':node_cap,'pruned':pruned,'minimum_merge_depth_proven':not pruned,'aba_components':cs,
                    'fallback_maps':[{'map':list(m),'text_score':cache[m]} for m in fallback]}
        successors=[]
        for m in states:
            for nxt in _candidate_merges(bodies,m,cs):
                if nxt not in seen:seen.add(nxt);successors.append(nxt)
        if not successors:break
        if not score_batch(successors):
            return {'status':'UNKNOWN_NODE_CAP','legal_repairs':[{'map':list(fallback[0]),'text_score':cache[fallback[0]],'merge_count':len(set(initial))-1,'text_score_loss':initial_score-cache[fallback[0]]}] if is_legal(bodies,fallback[0]) else [],'nodes_scored':scored,'pruned':pruned,'aba_components':cs}
        successors=sorted(set(successors),key=lambda x:(len(violations(bodies,x))+len(component_violations(cs,x)),-cache[x],x))
        if len(successors)>beam_width:successors=successors[:beam_width];pruned=True
        states=successors
    fallback_legal=[m for m in fallback if is_legal(bodies,m)]
    fallback_legal=sorted(fallback_legal,key=lambda x:(-cache[x],x))
    return {'status':'FALLBACK_LEGAL' if fallback_legal else 'UNKNOWN_NO_REPAIR','legal_repairs':[{'map':list(m),'text_score':cache[m],'merge_count':len(set(initial))-len(set(m)),'text_score_loss':initial_score-cache[m]} for m in fallback_legal[:top_k]],'nodes_scored':scored,'beam_width':beam_width,'node_cap':node_cap,'pruned':pruned,'minimum_merge_depth_proven':False,'aba_components':cs}

def m_valid(bodies,m,vocab):
    return bool(m) and all(type(x) is int and 0<=x<vocab for x in m) and all(type(q) is int and 0<=q<len(m) for b in bodies for q in b)

def source_guided_groups(source_map:Map,cs:list[tuple[int,...]])->list[tuple[int,...]]:
    """Close source-map character classes under ABA must-link components."""
    comp_of={q:i for i,g in enumerate(cs) for q in g};parent=list(range(len(cs)))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[max(a,b)]=min(a,b)
    by_symbol=defaultdict(list)
    for q,c in enumerate(source_map):by_symbol[c].append(comp_of[q])
    for ids in by_symbol.values():
        ids=sorted(set(ids))
        for i in ids[1:]:union(ids[0],i)
    groups=defaultdict(list)
    for ci,g in enumerate(cs):groups[find(ci)].extend(g)
    return sorted(tuple(sorted(g)) for g in groups.values())

def partition_proposal(bodies:list[list[int]],m:Map,vocab:int,rng:random.Random,*,origin_map:Map|None=None)->Map|None:
    """Draw one whole-component recolor; subset size is not capped."""
    cs=components(bodies,len(m));by_color=defaultdict(list)
    for g in cs:
        colors={m[q] for q in g}
        if len(colors)==1:by_color[next(iter(colors))].append(g)
    if not by_color:return None
    chosen=None;dest=None
    if origin_map is not None and rng.random()<0.5:
        guided=source_guided_groups(origin_map,cs);options=[]
        for group in guided:
            colors={m[q] for q in group};origins=sorted({origin_map[q] for q in group})
            for target in origins:
                if colors!={target}:options.append((group,target))
        if options:chosen,dest=rng.choice(options)
    if chosen is None:
        src=rng.choice(sorted(by_color));groups=by_color[src]
        take=rng.randint(1,len(groups));chosen=tuple(q for g in rng.sample(groups,take) for q in g)
        targets=[c for c in range(vocab) if c!=src]
        if not targets:return None
        dest=rng.choice(targets)
    out=list(m)
    for q in chosen:out[q]=dest
    nxt=tuple(out)
    if nxt==m or not is_legal(bodies,nxt) or component_violations(cs,nxt):return None
    return nxt

def hard_legal_anneal(bodies:list[list[int]],seed_maps:list[Map],vocab:int,score:Score,*,chain_seeds:list[int],origin_maps:list[Map]|None=None,proposals_per_chain:int=1000,t0:float=4.0,t1:float=0.05,score_cap:int=200000,deadline:float|None=None)->dict:
    """Metropolis search whose states/proposals are always physically legal."""
    if len(chain_seeds)!=len(seed_maps):raise ValueError('one seed per start map required')
    if origin_maps is None:origin_maps=list(seed_maps)
    if len(origin_maps)!=len(seed_maps):raise ValueError('one origin map per chain required')
    cs=components(bodies,len(seed_maps[0]));best=[];chain_bests=[];accepted=0;attempted=0;score_cache={};score_cap_hit=False;time_cap_hit=False;top_maps={}
    def cached_score(m):
        nonlocal score_cap_hit
        if m not in score_cache:
            if len(score_cache)>=score_cap:score_cap_hit=True;return None
            value=score(m)
            if value is None:score_cap_hit=True;return None
            score_cache[m]=value
        return score_cache[m]
    for start,seed,origin in zip(seed_maps,chain_seeds,origin_maps):
        if not is_legal(bodies,start) or component_violations(cs,start):raise ValueError('all chain starts must be legal and ABA-closed')
        rng=random.Random(seed);cur=start;cur_s=cached_score(cur)
        if cur_s is None:break
        best_map,best_s=cur,cur_s
        def remember(mm,ss):
            top_maps[mm]=ss
            if len(top_maps)>16:
                worst=sorted(top_maps.items(),key=lambda kv:(-kv[1],kv[0]))[-1][0]
                del top_maps[worst]
        remember(cur,cur_s)
        for step in range(proposals_per_chain):
            if deadline is not None and time.monotonic()>=deadline:time_cap_hit=True;break
            attempted+=1;temps=t0*((t1/t0)**(step/max(1,proposals_per_chain-1)))
            nxt=partition_proposal(bodies,cur,vocab,rng,origin_map=origin)
            if nxt is None:continue
            nxt_s=cached_score(nxt)
            if nxt_s is None:break
            remember(nxt,nxt_s)
            delta=nxt_s-cur_s
            if delta>=0 or rng.random()<math.exp(max(-700.0,delta/temps)):
                cur,cur_s=nxt,nxt_s;accepted+=1
                if cur_s>best_s or (cur_s==best_s and cur<best_map):best_map,best_s=cur,cur_s
        chain_bests.append({'map':list(best_map),'joint_score':best_s,'chain_seed':seed,'final_score':cur_s})
    best=sorted([{'map':list(m),'joint_score':v} for m,v in top_maps.items()],key=lambda x:(-x['joint_score'],x['map']))
    unique=[];seen=set()
    for row in best:
        key=tuple(row['map'])
        if key not in seen:seen.add(key);unique.append(row)
    return {'status':'UNKNOWN_SCORE_CAP' if score_cap_hit else ('UNKNOWN_TIME_CAP' if time_cap_hit else 'COMPLETE'),'best_legal_maps':unique,'chain_best_maps':sorted(chain_bests,key=lambda x:(-x['joint_score'],x['map'],x.get('chain_seed',-1))),'accepted_moves':accepted,'attempted_moves':attempted,'unique_maps_scored':len(score_cache),'score_cap':score_cap,'aba_components':cs,'hard_legality_enforced':True,'time_cap_hit':time_cap_hit,'sampling_interpretation':'heuristic, not stationary MCMC'}

def _all_maps(vocab,n):
    if n==0:yield ();return
    for tail in _all_maps(vocab,n-1):
        for c in range(vocab):yield tail+(c,)

def self_test():
    # Exhaustive direct legality and ABA witness checks on generated toy words.
    bodies=[[0,1,0,2,3,2]];cs=components(bodies,4)
    assert cs==[(0,1),(2,3)]
    assert is_legal(bodies,(0,0,1,1)) and not is_legal(bodies,(0,1,2,3))
    assert is_legal(bodies,(0,0,0,0))
    # Coarsening cannot create a new violating occurrence-pair, even from an
    # illegal map. Compare canonical (body,first-position,second-position,q).
    words=[list(w) for n in range(1,7) for w in _words(3,n)]
    comparisons=0;maps=0
    for body in words:
        for m in _all_maps(3,3):
            maps+=1;before=set(violations([body],m))
            for a in range(3):
                for b in range(3):
                    if a==b:continue
                    nxt=_merge(m,a,b)
                    after=set(violations([body],nxt))
                    assert after.issubset(before),(body,m,a,b,before,after)
                    comparisons+=1
    # Repair by targeted class merges succeeds for every no-adjacent-repeat
    # assignment on tiny words. Use a score that is defined for illegal maps.
    repaired=0
    for body in words:
        if any(a==b for a,b in zip(body,body[1:])):continue
        for m in _all_maps(3,3):
            r=repair_beam([body],m,3,lambda x:0.0,beam_width=10000,node_cap=100000,top_k=1)
            assert r['status'] in ('LEGAL_FOUND','FALLBACK_LEGAL') and all(is_legal([body],tuple(x['map'])) for x in r['legal_repairs'])
            repaired+=1
    # Every single-label-vs-rest split fails the ABA must-link control;
    # the multi-component partition {0,1}/{2,3} is legal.
    def all_bipartitions(group):
        n=len(group)
        for mask in range(1,(1<<n)-1):
            if not(mask&1):continue
            yield {group[i] for i in range(n) if mask>>i&1}
    start=(0,0,0,0);legal_splits=[]
    for subset in all_bipartitions(cs):
        m=list(start)
        for gi,g in enumerate(cs):
            if gi in subset:
                for q in g:m[q]=1
        if is_legal(bodies,tuple(m)) and not component_violations(cs,tuple(m)):legal_splits.append(tuple(m))
    singleton_splits=[]
    for q in range(4):
        m=[0,0,0,0];m[q]=1
        if is_legal(bodies,tuple(m)) and not component_violations(cs,tuple(m)):singleton_splits.append(tuple(m))
    assert not singleton_splits and legal_splits
    # Source-map guidance has no component cap: the complete source class is
    # moved as one proposal even when it contains more than eight components.
    many_body=[list(range(12))];origin=(0,)*12;current=(1,)*12
    class FixedChoice:
        def random(self):return 0.0
        def choice(self,seq):return seq[0]
    guided=partition_proposal(many_body,current,2,FixedChoice(),origin_map=origin)
    assert guided==(0,)*12 and is_legal(many_body,guided)
    # Every proposed transition keeps must-link components intact and legal.
    starts=[(0,0,0,0),(0,0,1,1)]
    for m in starts:
        if not is_legal(bodies,m):continue
        proposals=[partition_proposal(bodies,m,3,random.Random(seed),origin_map=m) for seed in range(30)]
        assert all(x is None or (is_legal(bodies,x) and not component_violations(cs,x)) for x in proposals)
    return {'status':'PASS','toy_words':len(words),'coarsening_comparisons':comparisons,'maps_repaired':repaired,'forced_components':[list(x) for x in cs],'multi_component_legal_split_count':len(legal_splits),'singleton_vs_rest_legal_split_count':len(singleton_splits),'source_guided_group_components':12,'source_guided_move_over_eight':'PASS'}

def _words(a,n):
    if n==0:yield ();return
    for tail in _words(a,n-1):
        for c in range(a):yield tail+(c,)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--self-test',action='store_true');args=ap.parse_args()
    if args.self_test:print(json.dumps(self_test(),indent=2));return
    ap.error('No input mode in this synthetic-only prototype; future trial runner must be separately frozen and reviewed.')
if __name__=='__main__':main()
