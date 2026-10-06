"""Exact capped variable-string source matcher with repeat-domain pruning.

No file access. A result is either a full verified shared key, finite-source
exhaustion, or UNKNOWN at the caller's node cap.
"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import time, json, re


class NodeCap(Exception):
    pass


def occurrence_index(text, width):
    index=defaultdict(list)
    for start in range(len(text)):
        for size in range(1,min(width,len(text)-start)+1):
            index[text[start:start+size]].append(start)
    return dict(index)


def select_local_template(bodies, max_tokens=12):
    """Globally shortest, then earliest (body,start), meeting thresholds 3, 2, then 1."""
    for threshold in (3, 2, 1):
        options=[]
        for bi, body in enumerate(bodies):
            for width in range(1, min(max_tokens,len(body))+1):
                for start in range(len(body)-width+1):
                    labels=body[start:start+width]
                    constraints=sum(n-1 for n in Counter(labels).values())
                    if constraints>=threshold:
                        options.append((width,bi,start,constraints,labels))
        if options:
            width,bi,start,constraints,labels=min(options,key=lambda x:(x[0],x[1],x[2]))
            return {'body_index':bi,'start':start,'width':width,'repeat_constraints':constraints,
                    'threshold':threshold,'labels':list(labels)}
    body=bodies[0]
    return {'body_index':0,'start':0,'width':min(max_tokens,len(body)),
            'repeat_constraints':0,'threshold':0,'labels':list(body[:max_tokens])}


def local_template_starts(labels,text,max_unit_length):
    """All overlapping offsets admitting some locally consistent width-1..max parse."""
    names={};parts=[]
    for label in labels:
        if label not in names:
            name=f'l{len(names)}';names[label]=name
            parts.append(f'(?P<{name}>.{{1,{max_unit_length}}})')
        else:
            parts.append(f'(?P={names[label]})')
    pattern=re.compile('(?=(' + ''.join(parts) + '))',re.DOTALL)
    return [m.start() for m in pattern.finditer(text)]


def make_unit_predicate(bodies,source_texts,max_unit_length,indexes,label_positions,chain_metrics=None):
    """Memoized exact equivalent of membership in every eagerly-built label domain."""
    occurrences={c:[(bi,row[c]) for bi,row in enumerate(label_positions) if c in row]
                 for c in {c for body in bodies for c in body}}
    cache={}
    metrics={'lazy_domain_units_tested':0,'lazy_domain_cache_hits':0,
             'lazy_domain_occurrence_checks':0}
    def allowed(label,unit):
        cache_key=(label,unit)
        if cache_key in cache:
            metrics['lazy_domain_cache_hits']+=1
            return cache[cache_key]
        valid=1<=len(unit)<=max_unit_length
        for bi,positions in occurrences[label]:
            metrics['lazy_domain_occurrence_checks']+=1
            possible=indexes[source_texts[bi]].get(unit,[])
            chain_ok=chain_possible(positions,possible,len(unit),len(bodies[bi]),
                                    len(source_texts[bi]),max_unit_length,chain_metrics)
            valid=valid and chain_ok
        cache[cache_key]=valid
        metrics['lazy_domain_units_tested']+=1
        return valid
    return allowed,metrics


def chain_possible_full(indices, positions, width, body_length, source_length, max_width):
    """Original exact DP retained as fallback and comparison oracle."""
    if len(positions)<len(indices):return False
    live=[p for p in positions if p>=indices[0]]
    for previous,current in zip(indices,indices[1:]):
        gap=current-previous-1
        low,high=width+gap,width+max_width*gap
        following=[]
        for p in positions:
            j=bisect_left(live,p-high)
            if j<len(live) and live[j]<=p-low:following.append(p)
        if not following:return False
        live=following
    remaining=body_length-indices[-1]-1
    return any(p+width+remaining<=source_length for p in live)


def chain_possible(indices, positions, width, body_length, source_length, max_width, metrics=None, force_fallback=False):
    """Exact lazy DAG reachability; after 2048 unique states use original full DP.

    force_fallback exists for an independent equivalence audit.
    """
    if force_fallback:
        if metrics is not None: metrics['lazy_forced_fallbacks']+=1
        return chain_possible_full(indices, positions, width, body_length, source_length, max_width)
    if len(positions)<len(indices):
        if metrics is not None: metrics['lazy_false']+=1
        return False
    start=bisect_left(positions,indices[0])
    failed=set(); visits=0
    remaining=body_length-indices[-1]-1
    try:
        def visit(step,j):
            nonlocal visits
            state=(step,j)
            if state in failed:return False
            if visits>=2048:raise OverflowError
            visits+=1
            if metrics is not None: metrics['lazy_state_visits']+=1
            p=positions[j]
            if step==len(indices)-1:
                if p+width+remaining<=source_length:return True
                failed.add(state);return False
            gap=indices[step+1]-indices[step]-1
            lo=p+width+gap;hi=p+width+max_width*gap
            a=bisect_left(positions,lo,j+1);b=bisect_right(positions,hi,a)
            for k in range(a,b):
                if visit(step+1,k):return True
            failed.add(state);return False
        answer=any(visit(0,j) for j in range(start,len(positions)))
        if metrics is not None:
            metrics['lazy_true' if answer else 'lazy_false']+=1
        return answer
    except OverflowError:
        if metrics is not None:metrics['lazy_fallbacks']+=1
        return chain_possible_full(indices,positions,width,body_length,source_length,max_width)


def solve(bodies, source_texts, max_unit_length=3, node_cap=200000):
    if not bodies or len(bodies)!=len(source_texts):raise ValueError('one source per nonempty body required')
    if not 1<=max_unit_length<=3 or node_cap<1:raise ValueError('width/cap')
    if any(not b or any(type(c)!=int or c<0 for c in b) for b in bodies):raise ValueError('labels')
    if any(not isinstance(s,str) for s in source_texts):raise ValueError('sources')
    timings={}; chain_metrics={'lazy_state_visits':0,'lazy_fallbacks':0,'lazy_forced_fallbacks':0,'lazy_true':0,'lazy_false':0}
    t=time.perf_counter();print(json.dumps({'stage':'index_build_start'}),flush=True)
    indexes={s:occurrence_index(s,max_unit_length) for s in set(source_texts)}
    timings['index_build_seconds']=time.perf_counter()-t
    print(json.dumps({'stage':'index_build_done','seconds':timings['index_build_seconds']}),flush=True)
    template=select_local_template(bodies,12)
    template_text=source_texts[template['body_index']]
    t=time.perf_counter()
    template_starts=local_template_starts(template['labels'],template_text,max_unit_length)
    timings['local_template_scan_seconds']=time.perf_counter()-t
    template_metrics={'local_template_body_index':template['body_index'],
                      'local_template_token_start':template['start'],
                      'local_template_token_width':template['width'],
                      'local_template_repeat_constraints':template['repeat_constraints'],
                      'local_template_threshold':template['threshold'],
                      'local_template_candidate_starts':len(template_starts)}
    label_positions=[]
    for body in bodies:
        row=defaultdict(list)
        for i,c in enumerate(body):row[c].append(i)
        label_positions.append(dict(row))
    labels=sorted({c for body in bodies for c in body})
    print(json.dumps({'stage':'lazy_domain_predicate_ready','labels':len(labels)}),flush=True)
    unit_allowed,domain_metrics=make_unit_predicate(
        bodies,source_texts,max_unit_length,indexes,label_positions,chain_metrics)
    stats={'label_count':len(labels)}
    key={};placements={};nodes=0
    global_count=Counter(c for body in bodies for c in body)

    def tick():
        nonlocal nodes
        if nodes>=node_cap:raise NodeCap
        nodes+=1

    def anchor(bi):
        body=bodies[bi];row=label_positions[bi]
        bound=[c for c in row if c in key]
        if bound:
            c=min(bound,key=lambda c:(-len(row[c]),len(indexes[source_texts[bi]].get(key[c],[])),c))
            return min(row[c],key=lambda i:abs(2*i-len(body))),(-sum(len(row[x]) for x in bound),0,bi)
        pairs=[(b-a,-len(row[c]),-global_count[c],a) for c,ps in row.items() for a,b in zip(ps,ps[1:])]
        if pairs:
            best=min(pairs)
            return best[-1],(0,best[0],bi)
        return len(body)//2,(0,len(body)+1,bi)

    def bound_possible(bi,left,right,lo,hi):
        body=bodies[bi];text=source_texts[bi];index=indexes[text]
        # Check the nearest assigned label in each direction before branching.
        for direction,positions in ((-1,range(left,-1,-1)),(1,range(right,len(body)))):
            unknown=0
            for i in positions:
                if body[i] not in key:
                    unknown+=1
                    continue
                unit=key[body[i]]
                if direction==1:lower,upper=hi+unknown,hi+max_unit_length*unknown
                else:lower,upper=lo-len(unit)-max_unit_length*unknown,lo-len(unit)-unknown
                possible=index.get(unit,[])
                j=bisect_left(possible,lower)
                if j>=len(possible) or possible[j]>upper:return False
                break
        return True

    def next_side(body,left,right):
        if left<0:return 1
        if right>=len(body):return -1
        def priority(start,step):
            c=body[start]
            if c in key:return (0,0,-global_count[c])
            distance=1
            i=start+step
            while 0<=i<len(body):
                if body[i] in key or body[i]==c:break
                distance+=1;i+=step
            return (1,distance,-global_count[c])
        return -1 if priority(left,-1)<priority(right,1) else 1

    def expand(bi,left,right,lo,hi,remaining):
        tick()
        body=bodies[bi];text=source_texts[bi]
        if left<0 and right==len(body):
            placements[bi]=(lo,hi)
            try:return search(remaining)
            finally:del placements[bi]
        # Exact lower bound on the remaining character span. A label already
        # assigned by another occurrence/body has a fixed unit width here;
        # unassigned labels need at least one character per remaining token.
        # This is strictly stronger than the token-count bound when a known
        # multi-character unit still occurs outside the current anchor.
        left_min=sum(len(key[body[i]]) if body[i] in key else 1 for i in range(left+1))
        right_min=sum(len(key[body[i]]) if body[i] in key else 1
                      for i in range(right,len(body)))
        if lo<left_min or len(text)-hi<right_min:return None
        if not bound_possible(bi,left,right,lo,hi):return None
        side=next_side(body,left,right)
        position=left if side==-1 else right
        c=body[position]
        bound=c in key
        widths=(len(key[c]),) if bound else range(1,max_unit_length+1)
        for width in widths:
            start,end=(lo-width,lo) if side==-1 else (hi,hi+width)
            if start<0 or end>len(text):continue
            unit=text[start:end]
            if (bound and unit!=key[c]) or (not bound and not unit_allowed(c,unit)):continue
            if not bound:key[c]=unit
            try:
                found=expand(bi,left-1 if side==-1 else left,right+1 if side==1 else right,
                             start if side==-1 else lo,end if side==1 else hi,remaining)
                if found is not None:return found
            finally:
                if not bound:del key[c]
        return None

    def search(remaining):
        tick()
        if not remaining:return {'key':dict(key),'placements':dict(placements)}
        if not key:
            # Filter only the first anchor's starts; the original expansion branches all widths.
            bi=template['body_index'];at=template['start']
        else:
            # Preserve frozen anchor selection after any key unit is bound.
            chosen=min((anchor(bi)[1],bi,anchor(bi)[0]) for bi in remaining)
            _,bi,at=chosen
        other=tuple(x for x in remaining if x!=bi)
        c=bodies[bi][at];text=source_texts[bi]
        bound=c in key
        widths=(len(key[c]),) if bound else range(1,max_unit_length+1)
        candidate_starts=template_starts if not key else range(len(text))
        for start in candidate_starts:
            for width in widths:
                end=start+width
                if end>len(text):continue
                unit=text[start:end]
                if (bound and unit!=key[c]) or (not bound and not unit_allowed(c,unit)):continue
                if not bound:key[c]=unit
                try:
                    found=expand(bi,at-1,at+1,start,end,other)
                    if found is not None:return found
                finally:
                    if not bound:del key[c]
        return None

    t=time.perf_counter();print(json.dumps({'stage':'backtracking_start'}),flush=True)
    try:
        found=search(tuple(range(len(bodies))))
        status='MATCHED_FINITE_SOURCE' if found is not None else 'EXCLUDED_FINITE_SOURCE'
    except NodeCap:
        found=None;status='UNKNOWN_NODE_CAP'
    timings['backtracking_seconds']=time.perf_counter()-t
    print(json.dumps({'stage':'backtracking_done','seconds':timings['backtracking_seconds'],'nodes':nodes}),flush=True)
    return {'status':status,'nodes':nodes,'key':None if found is None else found['key'],
            'placements':None if found is None else found['placements'],**stats,**timings,
            **template_metrics,**domain_metrics,'chain_metrics':chain_metrics}


def verify(bodies,sources,record,max_unit_length=3):
    if record['status']!='MATCHED_FINITE_SOURCE':
        if record['key'] is not None or record['placements'] is not None:raise ValueError('invalid nonmatch')
        return
    key=record['key'];places=record['placements']
    for i,(body,text) in enumerate(zip(bodies,sources)):
        plain=''.join(key[c] for c in body)
        lo,hi=places[i]
        if not 0<=lo<hi<=len(text) or text[lo:hi]!=plain:raise ValueError('bad literal witness')
    if any(not 1<=len(v)<=max_unit_length for v in key.values()):raise ValueError('bad unit length')
