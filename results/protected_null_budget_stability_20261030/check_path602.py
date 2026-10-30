"""Independent literal archived RNG and null path, written from specification."""
import collections,hashlib,json
def check_fresh_traces(originals,nulls,traces):
    from reduce602 import lcp
    parents={(p['trial'],p['id']):p for p in originals};outputs={(z['trial'],z['family'],z['stream'],z['h']):z for z in nulls};seen=set();call_count=0
    def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
    def consume(state,calls):
        for n,v in calls:
            state=(state+1831565813)&0xffffffff
            t=((state^(state>>15))*(state|1))&0xffffffff
            t^=(t+(((t^(t>>7))*(t|61))&0xffffffff))&0xffffffff
            assert ((t^(t>>14))&0xffffffff)*n//4294967296==v,'fresh RNG'
        return state
    for trace in traces:
        key=trace['trial'],trace['family'],trace['stream'];assert key not in seen,'duplicate trace';seen.add(key)
        p=parents[key[:2]];S=p['S'];tags=json.dumps([370000000,'block-null',key[0],trace['seed_id']],separators=(',',':'))
        state=int.from_bytes(hashlib.sha256(tags.encode()).digest()[:4],'little');assert state==trace['initial_state']
        fixed=[set(range(max(lcp(s,t) for j,t in enumerate(S) if i!=j)+1)) for i,s in enumerate(S)];protected=[set() for _ in S]
        for h in p['H']:
            for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):protected[i].update(range(start,start+h['length']))
        must={S[i][t] for i in range(9) for t in protected[i]&fixed[i]};free=[len(s)-len(fixed[i]|protected[i]) for i,s in enumerate(S)]
        assert len(trace['placement'])==65536 and all(n==83 for n,v in trace['placement'])
        previous=0;selfs=musts=0
        for c in trace['completion']:
            h=c['h'];z=outputs[(*key,h)];prefix=trace['placement'][2*previous:2*h]
            state=consume(state,prefix);call_count+=len(prefix)
            for a,b in zip(prefix[::2],prefix[1::2]):
                if a[1]==b[1]:selfs+=1
                elif a[1] in must or b[1] in must:musts+=1
            assert state==z['placement_state'] and z['ticks']['self']==selfs and z['ticks']['must']==musts
            assert sum(z['ticks'].values())==h
            expected_bounds=[]
            efforts=z['attempts']+([z['failed_attempts']] if z['failed_body'] is not None else [])
            for n,effort in zip(free,efforts):expected_bounds.extend(list(range(n,1,-1))*effort)
            assert [n for n,v in c['calls']]==expected_bounds,'completion order/attempt effort'
            assert consume(state,c['calls'])==z['completion_state'];call_count+=len(c['calls'])
            assert len(c['calls'])==z['completion_calls'] and digest(c['calls'])==z['completion_trace_hash']
            assert digest(trace['placement'][:2*h])==z['placement_trace_hash'];previous=h
    assert len(seen)==4*len(parents) and len(outputs)==4*len(seen)
    return dict(status='PASS',streams=len(seen),outputs=len(outputs),independent_word_checks=call_count,prefix_tick_counts=True,completion_order_effort=True)
def replay(p,trace):
    tags=json.dumps([370000000,'block-null',p['trial'],p['id']],separators=(',',':'))
    state=int.from_bytes(hashlib.sha256(tags.encode()).digest()[:4],'little');at=0
    def below(n):
        nonlocal state,at
        state=(state+1831565813)&0xffffffff
        word=((state^(state>>15))*(state|1))&0xffffffff
        word^=(word+(((word^(word>>7))*(word|61))&0xffffffff))&0xffffffff
        word=(word^(word>>14))&0xffffffff;v=word*n//4294967296
        assert trace[at]==[n,v],('call',at);at+=1;return v
    S=p['S'];fixed=[set(range(c+1)) for c in (24,24,24,5,9,5,20,20,20)];protected=[set() for _ in S]
    for h in p['H']:
        protected[h['i']].update(range(h['start'],h['start']+h['length']));protected[h['j']].update(range(h['other_start'],h['other_start']+h['length']))
    must={S[i][t] for i in range(9) for t in fixed[i]&protected[i]}
    def partial(P):
        result=[]
        for i,body in enumerate(S):
            known={t:body[t] for t in fixed[i]}
            known.update({t:P[body[t]] for t in protected[i]-fixed[i]})
            if collections.Counter(known.values())-collections.Counter(body):return None
            if any(t-1 in known and known[t-1]==v for t,v in known.items()):return None
            result.append(known)
        return result
    P=list(range(83));counts=dict(self=0,must=0,rejected=0,accepted=0)
    for _ in range(2048):
        a,b=below(83),below(83)
        if a==b:counts['self']+=1;continue
        if a in must or b in must:counts['must']+=1;continue
        alt=P[:];alt[a],alt[b]=alt[b],alt[a]
        if partial(alt) is None:counts['rejected']+=1
        else:P=alt;counts['accepted']+=1
    knowns=partial(P);output=[];attempts=[];free_count=0
    for i,known in enumerate(knowns):
        free=[t for t in range(len(S[i])) if t not in known];remaining=collections.Counter(S[i])-collections.Counter(known.values())
        pool=sorted(remaining.elements());free_count+=len(free)
        for attempt in range(1,100001):
            v=pool[:]
            for j in range(len(v)-1,0,-1):
                k=below(j+1);v[j],v[k]=v[k],v[j]
            body=[known.get(t) for t in range(len(S[i]))]
            for t,x in zip(free,v):body[t]=x
            if all(x!=y for x,y in zip(body,body[1:])):break
        else:raise AssertionError('unexpected cap')
        attempts.append(attempt);output.append(body)
    assert at==len(trace)
    return dict(S=output,P=P,ticks=counts,attempts=attempts,free_positions=free_count,calls=at)
