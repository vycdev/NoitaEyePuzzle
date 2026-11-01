"""C: independent numeric catalogue, action arrays, inverse, law and consumer.

Imports neither spec nor either engine nor observers. The JSON schema is shared.
Every expected scalar is checked after omissions or mismatches, in fixed order.
"""
from fractions import Fraction as Q
from functools import lru_cache

def numeric_catalogue(small=False,only=None):
    entries=[]
    for size,alphabet in [(5,3)] if small else [(5,3),(83,27),(83,30)]:
        words=[[],[0],[1],[2],[0,1],[0,2]]
        if size==5 and not small:
            words=[]
            for length in [0,1,2,3]:
                for number in range(3**length):
                    v=number;word=[0]*length
                    for j in range(length-1,-1,-1):word[j]=v%3;v//=3
                    words.append(word)
        for naming in ['id','cube']:
            if only=='named' and naming!='cube':continue
            for prior in ['uniform','tied','distinct']:
                if only in ['uniform','tied'] and prior!=only:continue
                for rule in ['ADD','SWAP']:
                    kept=[w[:] for w in words if only!='epsilon' or w==[]]
                    if only=='empty':kept=[]
                    if only=='unchanged':kept=[w[:] for w in words if w==[0]]
                    ident='.'.join(map(str,[size,alphabet,naming,prior,rule]))
                    entries.append((size,alphabet,naming,prior,rule,ident,kept))
    return entries
def arrays(entry):
    n,a,naming,prior,rule,ident,words=entry
    jumps=[1+((11*j+3)%(n-1)) for j in range(a)]
    labels=[(x*x*x+7)%n if naming=='cube' else x for x in range(n)]
    invnames={label:coordinate for coordinate,label in enumerate(labels)}
    if prior=='uniform': nums=[1 for _ in range(a)]
    elif prior=='distinct':nums=[a-j for j in range(a)]
    else:nums=[2 if j==0 else 1 if j in [1,2] else j+1 for j in range(a)]
    total=sum(nums);prob=[Q(v,total) for v in nums]
    transitions=[]
    for q in range(n):
        sources=list(range(a))
        if rule=='SWAP' and q==jumps[0]:sources[1],sources[2]=sources[2],sources[1]
        transitions.append([(q+jumps[s])%n for s in sources])
    return labels,invnames,prob,transitions
def encode(word,t,labels):
    sequence=[0]
    for symbol in word:sequence.append(t[sequence[-1]][symbol])
    return sequence,[labels[q] for q in sequence[1:]]
@lru_cache(maxsize=256)
def reverse_row(row):return {r:j for j,r in enumerate(row)}
def decode(wire,t,invnames):
    q=0;source=[];coordinates=[0]
    for label in wire:
        nxt=invnames[label]
        inverse=reverse_row(tuple(t[q]))
        if nxt not in inverse:return None,coordinates
        source.append(inverse[nxt]);coordinates.append(nxt);q=nxt
    return source,coordinates
def expected(small=False,only=None,cap=None):
    catalog=numeric_catalogue(small,only);rows=[];kernels=[];hist=[];mass=[];decisions=[];data={}
    if cap!=0:
        for entry in catalog:
            n,a,naming,prior,rule,ident,words=entry
            labels,invnames,prob,table=arrays(entry);kr=[];h={}
            for q in range(n):
                inverse={r:s for s,r in enumerate(table[q])}
                owners=[];weights=[]
                for r in range(n):
                    owners.append(inverse.get(r,-1));weights.append(str(prob[inverse[r]]) if r in inverse else '0')
                kr.append(dict(q=q,owner=owners,p=weights))
            k=dict(id=ident,rows=kr);kernels.append(k);data[ident]=(entry,labels,invnames,prob,table,k)
            for word in words:
                states,wire=encode(word,table,labels);inv,istates=decode(wire,table,invnames)
                replay=None if inv is None else encode(inv,table,labels)[1]
                source_replay=encode(word,table,labels)[1];weight=Q(1)
                for j in word:weight=weight*prob[j]
                iw=Q(1) if inv is not None else Q(0)
                if inv is not None:
                    for j in inv:iw=iw*prob[j]
                rule_checks=[states[0]==0]+[table[q][j]==r for q,j,r in zip(states,word,states[1:])]
                nd=[labels[states[0]]]+wire
                row=dict(id=ident+'/'+(','.join(map(str,word)) if word else 'e'),source=word,coordinates=states,wire=wire,inverse=inv,inverse_coordinates=istates,replay=replay,source_replay=source_replay,mass=str(weight),observer=dict(rule_ok=all(rule_checks),source_ok=inv==word,replay_ok=replay==wire,source_replay_ok=source_replay==wire,no_doubles=not sum(x==y for x,y in zip(nd,nd[1:])),legal=inv is not None,weight_ok=iw==weight))
                rows.append(row);bucket=h.setdefault(len(word),{});tw=tuple(wire);bucket[tw]=bucket.get(tw,Q(0))+weight
            for length in sorted(h):
                bucket=h[length];total=Q(0)
                for value in bucket.values():total+=value
                hist.append(dict(id=ident,length=length,total=str(total),atoms=[[list(w),str(bucket[w])] for w in sorted(bucket)]))
        for entry in catalog:
            n,a,naming,prior,rule,ident,words=entry
            if rule!='ADD':continue
            other=ident[:-3]+'SWAP';base=ident[:-4]
            _,labels,invnames,p,ta,ka=data[ident];_,lb,ib,pb,tb,kb=data[other]
            diffs=0;supportdiffs=0
            for q in range(n):
                for r in range(n):
                    x=Q(ka['rows'][q]['p'][r]);y=Q(kb['rows'][q]['p'][r]);diffs+=x!=y;supportdiffs+=(x>0)!=(y>0)
            wa=encode([0,1],ta,labels)[1];wb=encode([0,1],tb,lb)[1]
            decisions.append(dict(id=base,support_equal=supportdiffs==0,kernel_equal=diffs==0,fixed_source_equal=wa==wb,reset_singletons_equal=ta[0]==tb[0],witness_source=[0,1],witness_wires=[wa,wb],verdict='WIRE_DIFFERENT' if diffs else 'WIRE_EQUAL'))
            selected={tuple(row['wire']) for row in rows if row['id'].split('/')[0] in [ident,other]};atoms=[]
            for wire in sorted(selected):
                probs=[]
                for table,inames,weights in [(ta,invnames,p),(tb,ib,pb)]:
                    source,_=decode(wire,table,inames);weight=Q(1) if source is not None else Q(0)
                    if source is not None:
                        for j in source:weight*=weights[j]
                    probs.append(str(weight))
                atoms.append([list(wire)]+probs)
            mass.append(dict(id=base,atoms=atoms))
    summary=dict(rows=len(rows),events=sum(len(x['source']) for x in rows),epsilon=sum(x['source']==[] for x in rows),kernel_states=sum(len(k['rows']) for k in kernels),kernel_cells=sum(len(r['p']) for k in kernels for r in k['rows']),positive=sum(v!='0' for k in kernels for r in k['rows'] for v in r['p']),zero=sum(v=='0' for k in kernels for r in k['rows'] for v in r['p']))
    for target,flag in [('rule_fail','rule_ok'),('source_fail','source_ok'),('replay_fail','source_replay_ok'),('weight_fail','weight_ok'),('doubles','no_doubles')]:summary[target]=sum(not r['observer'][flag] for r in rows)
    return dict(schema='857.v1',status='INCOMPLETE' if cap==0 else 'COMPLETE',selection=dict(small=small,only=only),rows=rows,kernels=kernels,hist=hist,mass=mass,decisions=decisions,summary=summary)

def consume(parsed,small=False,only=None,cap=None,syntax_ok=True):
    oracle=expected(small,only,cap);errors={};examples=[];leaves=0;badrows=set();kp=0;ko=0
    def visit(want,got,path):
        nonlocal leaves
        if isinstance(want,dict):
            if not isinstance(got,dict):record(path,'type');got={}
            for key in want:visit(want[key],got.get(key,Missing),path+'/'+str(key))
            for key in got:
                if key not in want:record(path+'/'+str(key),'extra')
        elif isinstance(want,list):
            if not isinstance(got,list):record(path,'type');got=[]
            if len(want)!=len(got):record(path,'length')
            for i,value in enumerate(want):visit(value,got[i] if i<len(got) else Missing,path+'/'+str(i))
        else:
            leaves+=1
            if type(want) is not type(got) or want!=got:record(path,'value')
    def record(path,why):
        nonlocal kp,ko
        top=path.split('/')[1] if '/' in path else 'root';errors[top]=errors.get(top,0)+1
        parts=path.split('/')
        if top=='rows' and len(parts)>2 and parts[2].isdigit():badrows.add(int(parts[2]))
        if top=='kernels' and '/p/' in path:kp+=1
        if top=='kernels' and '/owner/' in path:ko+=1
        if len(examples)<12:examples.append(dict(path=path,reason=why))
    visit(oracle,parsed,'')
    planned=sum(len(e[-1]) for e in numeric_catalogue(small,only))
    return dict(accepted=syntax_ok and not errors,syntax_ok=syntax_ok,errors=errors,examples=examples,expected_rows_visited=len(oracle['rows']),planned_rows_visited=planned,kernel_states_visited=oracle['summary']['kernel_states'],kernel_probability_cells_visited=oracle['summary']['kernel_cells'],kernel_owner_cells_visited=oracle['summary']['kernel_cells'],mass_cells_visited=sum(2*len(x['atoms']) for x in oracle['mass']),scalar_checks=leaves,bad_rows=len(badrows),unchanged_rows=max(0,len(oracle['rows'])-len(badrows)),kernel_probability_mismatches=kp,kernel_owner_mismatches=ko,semantic_physical_credit=syntax_ok)
Missing=object()
