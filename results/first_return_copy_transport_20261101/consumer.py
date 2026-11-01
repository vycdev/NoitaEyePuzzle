"""Independent artifact consumer; checks supplied certificates, no discovery build."""
import hashlib
import json
from itertools import combinations
from algebra import specs,PILOT_PAIRS

def require(test,reason):
    if not test:raise ValueError(reason)

def duplicate_safe(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate_key');d[k]=v
    return d

def load(raw):return json.loads(raw,object_pairs_hook=duplicate_safe)

def equality(trace):
    prior={};result=[]
    for value in trace:
        if value not in prior:prior[value]=len(prior)
        result.append(prior[value])
    return result

def validate_cell(c,expected,pairs):
    for k in ('id','p','n','menus','b'):require(c[k]==expected[k],'specification')
    n=c['n'];p=c['p'];keys=sorted({b for menu in c['menus'] for b in menu})
    require([x[0] for x in c['maps']]==keys,'map_letters')
    table=dict(c['maps']);names=c['naming']
    require(len(names)==n and len(set(names))==n,'naming')
    for b,m in table.items():
        require(sorted(m)==list(range(n)),'map_coverage_zero')
        x=0;seen=set()
        for _ in range(n):seen.add(x);x=m[x]
        require(len(seen)==n and x==0,'full_cycle')
        if p is not None:
            for x,y in enumerate(m):
                raw=(x+b)%p;hops=1
                while raw>=n:
                    raw=(raw+b)%p;hops+=1
                    require(hops<=p,'return_cap')
                require(raw==y,'raw_first_return')
    require(table[1]==[(x+1)%n for x in range(n)],'anchor')
    require(len(c['rotations'])==len(c['menus']),'rotation_menus')
    for menu,records in zip(c['menus'],c['rotations']):
        require([r[0] for r in records]==list(range(n)),'rotation_coverage')
        for d,claim,witness in records:
            first=None
            for b in menu:
                for x in range(n):
                    if table[b][(x+d)%n]!=(table[b][x]+d)%n and first is None:first=[b,x]
            require(claim==(first is None) and witness==first,'false_commuting')
    allowed={r[0] for r in c['rotations'][-1] if r[1]}
    require(c['universal_all_pairs']==(len(allowed)==n),'fitted_promoted_universal')
    wanted=[[x,a,b] for a,b in combinations(keys,2) for x in range(n) if table[a][x]==table[b][x]]
    require(c['collisions']==wanted,'local_collision_tag')
    require([r['pair'] for r in c['rows']]==[list(x) for x in pairs],'omitted_pair_zero')
    emitted=0;transport=0;witnesses=0
    for r in c['rows']:
        s,t=r['pair'];d=(t-s)%n
        require(r['delta']==d,'delta')
        bad=[k for k in range(n) if table[c['b']][(t+k)%n]!=(table[c['b']][(s+k)%n]+d)%n]
        q=bad[0] if bad else None
        require(r['q']==q and r['transport']==(q is None),'q_or_transport')
        length=n+(q if q is not None else 0)+1
        require(r['length']==length and length<=2*n,'word_length')
        for start,trace,part in zip((s,t),r['traces'],r['partitions']):
            require(len(trace)==length,'virtual_start_emitted')
            x=start
            for i,label in enumerate(trace):
                x=table[1 if i<length-1 else c['b']][x]
                require(label==names[x],'physical_trace')
            require(part==equality(trace),'partition')
        require(len(r['traces'])==2 and len(r['partitions'])==2,'trace_arity')
        same=r['partitions'][0]==r['partitions'][1]
        require(same==(q is None),'false_equal_partition')
        if q is not None:
            j=r['traces'][0][:n].index(r['traces'][0][-1])
            require(r['index']==j,'broken_witness_index')
            require(r['traces'][1][j]!=r['traces'][1][-1],'witness_relation')
            witnesses+=1
        else:
            require(r['index'] is None and d in allowed,'transport_companion');transport+=1
        emitted+=2*length
    return dict(pairs=len(c['rows']),witnesses=witnesses,transport=transport,labels=emitted,
                rotations=sum(len(x) for x in c['rotations']),collisions=len(c['collisions']))

def consume(raw,report,decision,expected=None):
    obj=load(raw);dec=load(decision)
    # Delivery route is checked before any independent generic oracle comparison.
    lines=report.decode().splitlines()
    require(len(lines)==5 and lines[0]=='COPY_TRANSPORT_V1','altered_report')
    require(lines[1]=='sha256='+hashlib.sha256(raw).hexdigest(),'altered_report')
    require(obj['version']==1 and not obj['capped'],'cap_called_exact')
    require(not obj['disagreement'],'suppressed_disagreement')
    expected=specs(obj['pilot']) if expected is None else expected
    require(len(obj['cells'])==len(expected),'cell_coverage')
    totals={k:0 for k in ('pairs','witnesses','transport','labels','rotations','collisions')}
    for c,spec in zip(obj['cells'],expected):
        pairs=PILOT_PAIRS if obj['pilot'] else list(combinations(range(c['n']),2))
        stats=validate_cell(c,spec,pairs)
        for k,v in stats.items():totals[k]+=v
    label='PILOT_COMPLETE' if obj['pilot'] else 'CENTRALIZER_AND_COPY_WITNESS_COMPLETE'
    require(lines[2]=='label='+label and lines[3]=='pairs='+str(totals['pairs']) and
            lines[4]=='witnesses='+str(totals['witnesses']),'altered_report')
    require(dec==dict(label=label,totals=totals,eye_access=False),'decision')
    return dict(accepted=True,label=label,totals=totals)
