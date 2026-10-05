import itertools, json, random, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
M=83; WIDTH=30

def qset(m,width,a,add0):
    q={(a+j)%m for j in range(width)}
    if add0:q.add(0)
    return q

def sumset(a,b,m):
    return {(x+y)%m for x in a for y in b}

def capacity(m,width,a,add0=False):
    # Distinct-label edges cannot use zero under an injective x.
    p=qset(m,width,a,add0)-{0}
    return len(sumset(p,p,m))

def twohop_counts(n,edges):
    out=[set() for _ in range(n)]
    for u,v in edges:
        if u!=v: out[u].add(v)
    counts=[]
    for u in range(n):
        reach=set()
        for z in out[u]: reach.update(out[z])
        counts.append(len(reach))
    return counts

def survivors(m,width,n,edges,add0=False):
    cnt=twohop_counts(n,edges)
    return [a for a in range(m) if max(cnt,default=0)<=capacity(m,width,a,add0)]

def exact_offsets(m,width,n,edges,add0=False):
    valid=[]
    for a in range(m):
        q=qset(m,width,a,add0)
        exists=False
        for x in itertools.permutations(range(m),n):
            if x[0]!=0: continue
            if all((x[v]-x[u])%m in q for u,v in edges):
                exists=True;break
        if exists:valid.append(a)
    return valid

def tiny_exhaustive():
    m=5;width=2;graphs=0; variants=0; exact_variants=0; false_reject=0; alloffset_reject=0
    for n in (1,2,3):
        arcs=tuple((u,v) for u in range(n) for v in range(n) if u!=v)
        for mask in range(1<<len(arcs)):
            edges=tuple(e for i,e in enumerate(arcs) if mask>>i&1);graphs+=1
            for add0 in (False,True):
                variants+=1
                ex=exact_offsets(m,width,n,edges,add0)
                surv=survivors(m,width,n,edges,add0)
                exact_variants+=bool(ex)
                false_reject+=int(bool(set(ex)-set(surv)))
                alloffset_reject+=int(bool(not ex and not surv))
    return {'modulus':m,'width':width,'loop_free_directed_graphs':graphs,'optional_zero_variants':2,'graph_variants':variants,'exact_feasible_variants':exact_variants,'exact_offsets_false_rejected':false_reject,'infeasible_variants_rejected_all_offsets':alloffset_reject}

def plant(seed,a,add0):
    m=83;rng=random.Random(seed);x=list(range(m));rng.shuffle(x);label_at={z:i for i,z in enumerate(x)}
    q=qset(m,WIDTH,a,add0);p=sorted(q-{0});lengths=[115,115]+[114]*6
    bodies=[];edges=[]
    for length in lengths:
        cur=rng.randrange(m);body=[label_at[cur]]
        for _ in range(length-1):
            cur=(cur+rng.choice(p))%m;body.append(label_at[cur])
        bodies.append(body);edges.extend(zip(body,body[1:]))
    actual=set(edges)
    valid=all((x[v]-x[u])%m in q for u,v in actual)
    counts=twostats=len(twostats_list:=twohop_counts(m,actual))
    surv=survivors(m,WIDTH,m,actual,add0)
    return {'seed':seed,'bodies':len(bodies),'body_lengths':lengths,'event_count':sum(lengths),'within_body_edge_events':sum(x-1 for x in lengths),'unique_directed_edges':len(actual),'all_labels_used':len({c for b in bodies for c in b})==m,'literal_plant_valid':valid,'interval_offset':a,'optional_zero':add0,'max_exact_twohop_vertices':max(twostats_list,default=0),'capacity_at_true_offset':capacity(m,WIDTH,a,add0),'surviving_offsets':surv,'true_offset_survives':a in surv}

def overflow_control():
    # 10 distinct middle vertices each expose 6 new endpoints: 60 distinct
    # exact-two-hop vertices from root 0, exceeding every cyclic interval's
    # sumset capacity (at most 59).
    mids=list(range(1,11)); targets=list(range(11,71)); edges=[]
    for z in mids:edges.append((0,z))
    for i,z in enumerate(mids):
        for v in targets[i*6:(i+1)*6]:edges.append((z,v))
    counts=twohop_counts(83,edges)
    caps=[capacity(83,WIDTH,a,False) for a in range(83)]
    caps_zero=[capacity(83,WIDTH,a,True) for a in range(83)]
    return {'vertices':83,'edges':len(edges),'root0_exact_twohop_count':counts[0],'max_interval_capacity':max(caps),'max_optional_zero_capacity':max(caps_zero),'all_offsets_rejected':all(counts[0]>capacity(83,WIDTH,a,False) for a in range(83)) and all(counts[0]>capacity(83,WIDTH,a,True) for a in range(83))}

def extra_controls():
    m=7;q={1,2};edges={(0,1),(0,2),(1,3),(1,4),(2,5),(2,0)}
    out=[0]*m;ind=[0]*m
    for u,v in edges:out[u]+=1;ind[v]+=1
    counts=twohop_counts(m,edges);cap=len(sumset(q,q,m))
    degree_negative={'modulus':m,'Q':sorted(q),'edges':[list(e) for e in sorted(edges)],'max_in_or_out_degree':max(max(out),max(ind)),'twohop_from_0':counts[0],'sumset_capacity':cap,'detected_despite_degree_bound_passing':counts[0]>cap}
    m2=11;arb={1,2,4};edges2={(u,(u+q)%m2) for u in range(m2) for q in arb}
    counts2=twohop_counts(m2,edges2);arb_cap=len(sumset(arb,arb,m2))
    interval_cap=max(len(sumset({(a+j)%m2 for j in range(3)}, {(a+j)%m2 for j in range(3)},m2)) for a in range(m2))
    noninterval={'modulus':m2,'arbitrary_Q':sorted(arb),'full_cayley_plant_valid':True,'outdegree':len(arb),'twohop_from_0':counts2[0],'arbitrary_sumset_capacity':arb_cap,'max_width3_interval_capacity':interval_cap,'rejects_interval_only':counts2[0]>interval_cap,'does_not_reject_arbitrary_Q':counts2[0]<=arb_cap}
    return {'degree_passing_negative':degree_negative,'noninterval_arbitrary_Q_scope_control':noninterval}

def main():
    t=time.monotonic();tiny=tiny_exhaustive();plants=[plant(2026100511,11,False),plant(2026100512,25,True)];overflow=overflow_control();extra=extra_controls()
    ok=tiny['exact_offsets_false_rejected']==0 and all(p['literal_plant_valid'] and p['all_labels_used'] and p['true_offset_survives'] for p in plants) and overflow['all_offsets_rejected'] and extra['degree_passing_negative']['detected_despite_degree_bound_passing'] and extra['noninterval_arbitrary_Q_scope_control']['rejects_interval_only'] and extra['noninterval_arbitrary_Q_scope_control']['does_not_reject_arbitrary_Q']
    result={'status':'PASS_SYNTHETIC_ONLY' if ok else 'FAIL','scope':'synthetic only; no actual ciphertext/data read','criterion':'for each start a, P=Q_a minus {0}; each vertex has at most |P+P| distinct directed exact-two-hop endpoints','uniform_capacity_max':max(capacity(83,WIDTH,a,False) for a in range(83)),'uniform_capacity_max_optional_zero':max(capacity(83,WIDTH,a,True) for a in range(83)),'tiny_exhaustive':tiny,'positive_plants':plants,'overflow_negative_control':overflow,'additional_controls':extra,'elapsed_seconds':round(time.monotonic()-t,3)}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
    if not ok:raise SystemExit(1)
if __name__=='__main__':main()

