"""Independent observer: q-adic ranks, explicit allowed lists, direct rewards.
Never imports primary or its tables. Separate domain enumeration/sums/report.
"""
import json
from fractions import Fraction
import wire824 as W
F=Fraction
def code(a,word):
    rank=0;Q=1
    for symbol in list(word)+[a]:rank=rank*(a+1)+symbol;Q*=a+1
    m=0
    while True:
        scale=82**m;k=(rank*scale+Q-1)//Q
        if Q*(k+1)<=(rank+1)*scale:break
        m+=1
        if m>len(word)+1:raise ValueError('length_bound')
    return [(k//82**j)%82 for j in range(m-1,-1,-1)]
def physical(kind,N,a,word,p,naming='identity'):
    W.tick();digits=code(a,word) if kind=='S' else list(word)
    state=p;emitted=[]
    for rank in digits:
        allowed=[j for j in range(N) if j!=state]
        state=allowed[rank];emitted.append(state)
    if naming=='rotate1':
        labels=[(j+1)%N for j in emitted];final=(state+1)%N;incoming=(p+1)%N
    else:labels=emitted;final=state;incoming=p
    freq={}
    for symbol in labels:freq[symbol]=freq.get(symbol,0)+1
    return dict(kind=kind,N=N,a=a,word=list(word),p=p,incoming=incoming,digits=digits,
                labels=labels,counts=[[j,freq[j]] for j in sorted(freq)],final=final,
                weight=str(F(1,(a+1)**(1+len(word)))) if kind=='S' else '1',name=naming,complete=True)
def words(a,n):
    if n==0:yield []
    else:
        for first in range(a):
            for rest in words(a,n-1):yield [first]+rest
def catalogue(domain='full',naming='identity'):
    rows=[]
    if domain=='full':
        for alphabet in range(3,6):
            for length in range(0,6):
                for word in words(alphabet-1,length):
                    rows.extend(physical('U',alphabet,0,word,p,naming) for p in range(alphabet))
        for a in [2,3]:
            limit={2:5,3:3}[a]
            for length in range(limit+1):
                for word in words(a,length):
                    rows.extend(physical('S',83,a,word,p,naming) for p in range(83))
        # Recipes are frozen literals, not read from primary outcomes.
        recipes=[[],[0],[81]*32,[40]*31,[40]*32,[40]*30+[39,40],[40]*31+[41],[0,81,0,81]]
        for ds in recipes:rows.extend(physical('R',83,0,ds,p,naming) for p in range(83))
    else:
        for ds in [[],[0],[0,0],[0,0,0],[0,1],[0,0,1],[0,0,0,1],[2,2,1]]:
            rows.extend(physical('U',5,0,ds,p,naming) for p in range(5))
        for word in [[],[0],[1],[0,1,0,1,0],[1,1,1,1,1],[0,0,0,0,0]]:
            rows.extend(physical('S',83,2,word,p,naming) for p in range(83))
    return rows
def canonical_label(value,row):return (value-1)%row['N'] if row['name']=='rotate1' else value
def summarize(rows,domain='full',wide=False):
    by={}
    for r in rows:by.setdefault((r['kind'],r['N'],r['a'],tuple(r['word'])),[]).append(r)
    stat=dict(words=len(by),rows=len(rows),retaining_words=0,forgetting_words=0,empty_words=0,reward_dependent_words=0,max_initial_run=0)
    errors=[]
    for key,group in by.items():
        digits=group[0]['digits'];N=key[1]
        if not digits:r=0;stat['empty_words']+=1
        else:
            r=next((i for i,x in enumerate(digits) if x!=digits[0]),len(digits))
            stat['retaining_words' if len({x['final'] for x in group})>1 else 'forgetting_words']+=1
        stat['max_initial_run']=max(stat['max_initial_run'],r)
        stat['reward_dependent_words']+=int(len({tuple(tuple(y) for y in x['counts']) for x in group})>1)
        if len(group)!=N or sorted(x['p'] for x in group)!=list(range(N)):errors.append('register_domain')
        reference=next((x for x in group if x['p']==N-1),None)
        if reference is None:errors.append('missing_reference');continue
        base={canonical_label(j,reference):n for j,n in reference['counts']}
        for x in group:
            observed=[0]*N
            for j,n in x['counts']:observed[canonical_label(j,x)]=n
            predicted=[base.get(j,0) for j in range(N)]
            if digits and r%2 and x['p']<digits[0]+1:
                predicted[digits[0]+1]+=1;predicted[digits[0]]-=1
            if predicted!=observed:errors.append('reward_identity')
        if len({x['final'] for x in group})!=(N if not digits else 2 if r==len(digits) else 1):errors.append('state_class')
    laws=[]
    for a in ([2,3] if domain=='full' else [2]):
        D=5 if a==2 else 3;q=a+1
        kernel=[[F(0) for j in range(83)] for p in range(83)]
        reward=[[F(0) for j in range(83)] for p in range(83)]
        odd=[F(0)]*82;even=[F(0)]*82;initial=[F(0)]*82;sync=[F(0)]*83;ref=[F(0)]*83
        mass=F(0);length=F(0);selected=[x for x in rows if x['kind']=='S' and x['a']==a]
        for x in selected:
            w=F(x['weight']);p=x['p'];final=canonical_label(x['final'],x)
            kernel[p][final]+=w
            for j,n in x['counts']:reward[p][canonical_label(j,x)]+=w*n
            if p==82:
                mass+=w;length+=w*len(x['digits'])
                for j,n in x['counts']:ref[canonical_label(j,x)]+=w*n
                digits=x['digits'];first=digits[0];run=1
                for digit in digits[1:]:
                    if digit!=first:break
                    run+=1
                if run%2:initial[first]+=w
                if len(set(digits))==1:
                    if len(digits)%2:odd[first]+=w
                    else:even[first]+=w
                else:sync[final]+=w
        beta=[even[j]-odd[j] for j in range(82)]
        for p in range(83):
            targetK=sync[:];targetG=ref[:]
            for d in range(82):
                if p<=d:targetK[d+1]+=odd[d];targetK[d]+=even[d]
                else:targetK[d]+=odd[d];targetK[d+1]+=even[d]
                if p<=d:targetG[d+1]+=initial[d];targetG[d]-=initial[d]
            if targetK!=kernel[p]:errors.append('kernel_reduction')
            if targetG!=reward[p]:errors.append('reward_reduction')
            if sum(kernel[p])!=mass or sum(reward[p])!=length:errors.append('conservation')
        for d in range(82):
            for j in range(83):
                want=beta[d] if j==d else -beta[d] if j==d+1 else 0
                if kernel[d][j]-kernel[d+1][j]!=want:errors.append('eigen_identity')
        contrast=[]
        for count in [1,2,5]:
            total=F(0);difference=[F(0)]*83
            for d in range(82):
                power=F(1);coefficient=F(0)
                for i in range(count):coefficient+=initial[d]*power;power*=beta[d]
                total+=coefficient;difference[d]-=coefficient;difference[d+1]+=coefficient
            contrast.append({'B':count,'coefficient_sum':str(total),'endpoint_count_difference':[str(z) for z in difference]})
        omitted=F(a**(D+1),q**(D+1)) if domain=='full' else 1-mass
        tail=omitted*(D+a+2) if domain=='full' else F(q)
        if domain=='full':
            if mass+omitted!=1:errors.append('infinite_mass_tail')
            if any(odd[j]+even[j]>F(1,q) for j in range(82)):errors.append('prefix_free_constant_bound')
            if sum(initial)>mass:errors.append('initial_run_partition')
        encode=lambda xs:[str(x) for x in xs]
        laws.append(dict(a=a,D=D,source_words=sum(x['p']==82 for x in selected),rows=len(selected),mass=str(mass),R=str(omitted),T=str(tail),
          reward_tail_bound=str(tail*(2 if wide else 1)),length_partial=str(length),K=[encode(x) for x in kernel],G=[encode(x) for x in reward],
          constant_odd=encode(odd),constant_even=encode(even),beta=encode(beta),odd_initial_run=encode(initial),sync_final=encode(sync),reference_reward=encode(ref),
          finite_B_contrast_sums=contrast,infinite_initialization_L1_bound=str(F(2*q,q-1)),omitted_incoming_contrast_L1_bound=str(2*omitted)))
    return dict(statistics=stat,laws=laws,errors=sorted(set(errors)),catalogue_sha256=W.digest(rows),row_status=dict(complete=len(rows),missing=0,capped=0,rejected=0))
def decide(summary):
    return dict(status='FAILED_CONTROL' if summary['errors'] else 'REGISTER_MEMORY_THEOREM/CARRIED_REWARD_REDUCTION',native_stationary_reward='UNKNOWN',native_aggregate='NOT_RUN',physical_concentration='UNKNOWN',state_forgetting_implies_flatness=False,digit_factorization=False)
def render(summary,decision):
    # Independent formatting; same frozen wire contract.
    return 'REGISTER-MEMORY-824\nDECISION\t'+json.dumps(decision,separators=(',',':'),sort_keys=True)+'\nSUMMARY\t'+json.dumps(summary,separators=(',',':'),sort_keys=True)+'\n'
def finish(rows,domain='full',wide=False):
    s=summarize(rows,domain,wide);d=decide(s)
    return dict(domain=domain,rows=rows,summary=s,decision=d),render(s,d)
def consume(payload,report,expected_rows=None):
    errors=[]
    try:
        domain=payload['domain'];rows=payload['rows'];naming=rows[0]['name']
        if naming not in ['identity','rotate1'] or domain not in ['full','controls']:raise ValueError('domain')
        oracle=catalogue(domain,naming) if expected_rows is None else expected_rows
        if rows!=oracle:errors.append('complete_physical_stream')
        expected=summarize(oracle,domain)
        supplied=payload['summary']
        # Valid wider reward bounds are legal but receive no sensitivity credit.
        for truth,got in zip(expected['laws'],supplied['laws']):
            bound=F(got['reward_tail_bound'])
            if bound<F(truth['T']):errors.append('invalid_reward_tail')
            truth['reward_tail_bound']=str(bound)
        if supplied!=expected:errors.append('complete_semantic_stream')
        decision=decide(expected)
        if payload['decision']!=decision:errors.append('false_or_suppressed_decision')
        lines=report.splitlines()
        if len(lines)!=3 or lines[0]!='REGISTER-MEMORY-824':raise ValueError('report_framing')
        parsed={}
        for line in lines[1:]:
            key,content=line.split('\t',1);parsed[key]=json.loads(content)
        if parsed!={'SUMMARY':supplied,'DECISION':payload['decision']}:errors.append('report_parser')
        if report!=render(expected,decision):errors.append('complete_rendered_stream')
    except Exception as e:errors.append(type(e).__name__+':'+str(e)[:100])
    return {'status':'FAILED_CONTROL' if errors else 'PASS','errors':sorted(set(errors))}
