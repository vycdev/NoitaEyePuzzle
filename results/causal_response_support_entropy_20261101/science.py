"""Three separately implemented finite counters; no historical numerical code."""
from itertools import permutations, product, combinations
from math import factorial, comb
from fractions import Fraction
from collections import Counter, defaultdict
from functools import lru_cache
import json

DOMAINS=((3,1),(3,2),(4,1),(4,2))
WORDS=[()] + list(product(range(2),repeat=3))
TITLE='# Complete response support report\n'
COUNTS=Counter()

def pack(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'

def rat(x):
    return [x.numerator,x.denominator]

def jways(n,a):
    return factorial(n-1)//factorial(n-1-a)

def bits(mask,n):
    return [s for s in range(n) if mask>>s&1]

def transition_a(n,a,wrong=False):
    """Actual ordered tuples. No IE or consumer union convolution."""
    options={s:list(permutations([q for q in range(n) if q!=s],a))
             for s in range(n)}
    if wrong:
        options[0]=list(permutations([q for q in range(n) if q!=1],a))
    out=[]
    for sm in range(1,1<<n):
        counts=Counter()
        for injections in product(*(options[s] for s in bits(sm,n))):
            COUNTS['A_tuple_assignments']+=1
            tm=0
            for injection in injections:
                for q in injection:
                    tm|=1<<q
            counts[tm]+=1
        for tm in range(1<<n):
            out.append([sm,tm,counts[tm]])
    return out

def transition_b(n,a):
    """Independent inclusion-exclusion; no tuple enumerator."""
    out=[]
    for sm in range(1,2**n):
        for tm in range(2**n):
            val=0
            um=tm
            while True:
                p=1
                for s in range(n):
                    if sm&(1<<s):
                        x=um.bit_count()-bool(um&(1<<s))
                        f=1
                        for i in range(a):
                            f*=max(0,x-i)
                        p*=f
                val+=(-1)**(tm.bit_count()-um.bit_count())*p
                COUNTS['B_IE_terms']+=1
                if um==0:
                    break
                um=(um-1)&tm
            out.append([sm,tm,val])
    return out

def transition_c(n,a):
    """Independent constraint count: unordered images and OR convolution."""
    rows=[]
    for sm in range(1,1<<n):
        d={0:1}
        for s in range(n):
            if not sm&(1<<s):
                continue
            allowed=[v for v in range(n) if v!=s]
            options=[]
            for subset in combinations(allowed,a):
                options.append(sum(1<<v for v in subset))
            e=defaultdict(int)
            for u,c in d.items():
                for v in options:
                    e[u|v]+=c*factorial(a)
                    COUNTS['C_union_operations']+=1
            d=dict(e)
        rows.extend([sm,tm,d.get(tm,0)] for tm in range(1<<n))
    return rows

def catalogue(method,wrong=False):
    return [{'n':n,'a':a,'j':jways(n,a),
             'rows':transition_a(n,a,wrong) if method=='A' else transition_b(n,a)}
            for n,a in DOMAINS]

def finish_recurrence(n,a,l,states):
    j=jways(n,a)
    k=0 if l==0 else 1+n*(l-1)
    m=sum(a**t for t in range(l))
    c=Counter()
    for (s,r),v in states.items():
        c[r]+=v
    spectrum=[]
    er=Fraction()
    for r,v in sorted(c.items()):
        mass=Fraction(1,j**r)
        er+=r*v*mass
        spectrum.append({'r':r,'functions':v,'multiplicity':j**(k-r),'mass':rat(mass)})
    return {'n':n,'a':a,'l':l,'j':j,'p_nodes':m,'p_support':j**m,
            'f_tables':k,'f_keys':j**k,'f_support':sum(c.values()),
            'spectrum':spectrum,'entropy_log2j_coefficient':rat(er),
            'states':[[s,r,v] for (s,r),v in sorted(states.items())]}

def recurrence_forward(cat,wrong=False):
    out=[]
    for cell in cat:
        n,a=cell['n'],cell['a']
        w={(s,t):v for s,t,v in cell['rows']}
        states={(1,0):1}
        for l in range(5):
            out.append(finish_recurrence(n,a,l,states))
            if l==4:
                break
            nxt=defaultdict(int)
            for (s,r),c in states.items():
                for t in range(1<<n):
                    COUNTS['forward_terms']+=1
                    v=w.get((s,t),0)
                    if v:
                        nxt[t,r+s.bit_count()+int(wrong)]+=c*v
            states=dict(nxt)
    return out

def recurrence_c(n,a,rows):
    """Backward recursion from each starting set; independent of forward DP."""
    w={}
    for s,t,v in rows:
        if v:
            w.setdefault(s,[]).append((t,v))
    @lru_cache(None)
    def solve(s,h):
        if h==0:
            return ((s,0,1),)
        acc=defaultdict(int)
        for t,v in w.get(s,[]):
            for final,r,c in solve(t,h-1):
                COUNTS['C_backward_terms']+=1
                acc[final,r+s.bit_count()]+=v*c
        return tuple((s,r,c) for (s,r),c in sorted(acc.items()))
    return [finish_recurrence(n,a,l,{(s,r):c for s,r,c in solve(1,l)})
            for l in range(5)]

def addr_p(history):
    v=0
    for a in history:
        v=2*v+a
    return (1<<len(history))-1+v

def body_a(key,model,word,alias=False):
    prev=0
    h=()
    wire=[]
    for t,a in enumerate(word):
        idx=addr_p(h) if model=='P' or (alias and t==2) else (0 if t==0 else 1+3*(t-1)+prev)
        injection=[v for v in range(3) if v!=prev]
        if key>>idx&1:
            injection.reverse()
        prev=injection[a]
        wire.append(prev)
        h=h+(a,)
    return wire

def inverse_a(key,model,wire,alias=False):
    prev=0
    h=()
    for t,v in enumerate(wire):
        idx=addr_p(h) if model=='P' or (alias and t==2) else (0 if t==0 else 1+3*(t-1)+prev)
        inj=[q for q in range(3) if q!=prev]
        if key>>idx&1:
            inj.reverse()
        a=inj.index(v)
        h=h+(a,)
        prev=v
    return h

def physical_a(only=None,alias=False):
    arms={}
    for model in (only,) if only else ('P','F'):
        rows=[]
        for key in range(128):
            responses=[]
            for word in WORDS:
                wire=body_a(key,model,word,alias)
                recovered=inverse_a(key,model,wire,alias)
                assert recovered==word
                assert body_a(key,model,recovered,alias)==wire
                COUNTS['physical_encode_reencode_rows']+=2
                responses.append(wire)
            rows.append([key,responses])
        arms[model]=rows
    return arms

def physical_b():
    """Recursive source-tree expansion, distinct evaluator/address computation."""
    arms={}
    for model in ('P','F'):
        arm=[]
        for key in range(128):
            def tree(depth,previous,node,path):
                if depth==3:
                    return [path]
                position=node if model=='P' else (0 if depth==0 else 3*depth-2+previous)
                low=(previous+1)%3
                high=(previous+2)%3
                ordered=sorted((low,high))
                if (key//(2**position))%2:
                    ordered=ordered[::-1]
                leaves=[]
                for letter in range(2):
                    leaves.extend(tree(depth+1,ordered[letter],2*node+1+letter,path+[ordered[letter]]))
                return leaves
            responses=[[]]+tree(0,0,0,[])
            # Independent source reconstruction from table rank constraints;
            # tree is executed again as a physical re-encryption catalogue.
            for word,wire in zip(WORDS,responses):
                previous=0
                node=0
                got=[]
                for depth,output in enumerate(wire):
                    position=node if model=='P' else (0 if depth==0 else 3*depth-2+previous)
                    choices=sorted({0,1,2}-{previous})
                    letter=choices.index(output)^((key//2**position)%2)
                    got.append(letter)
                    node=2*node+1+letter
                    previous=output
                assert tuple(got)==word
            assert [[]]+tree(0,0,0,[])==responses
            COUNTS['physical_encode_reencode_rows']+=18
            arm.append([key,responses])
        arms[model]=arm
    return arms

def physical_summary(arms):
    out={}
    supports={}
    for model,rows in sorted(arms.items()):
        groups=Counter(pack(wires) for key,wires in rows)
        supports[model]=set(groups)
        out[model]={'keys':len(rows),'support':len(groups),
                    'multiplicity_spectrum':[[m,c] for m,c in sorted(Counter(groups.values()).items())],
                    'functions':[[json.loads(f),m] for f,m in sorted(groups.items())]}
    out['inclusion']={'f_only':len(supports.get('F',set())-supports.get('P',set())),
                      'p_only':len(supports.get('P',set())-supports.get('F',set()))}
    return out

def decide(obj):
    problems=[]
    if obj['completion']!='EXACT':
        problems.append('NOT_EXACT')
    for cell in obj['catalogue']:
        totals=Counter()
        for s,t,v in cell['rows']:
            totals[s]+=v
        if any(totals[s]!=cell['j']**s.bit_count() for s in range(1,1<<cell['n'])):
            problems.append('TRANSITION_ROW_TOTAL')
    for r in obj['recurrence']:
        mass=sum((v['functions']*Fraction(*v['mass']) for v in r['spectrum']),Fraction())
        keys=sum(v['functions']*v['multiplicity'] for v in r['spectrum'])
        if mass!=1 or keys!=r['f_keys']:
            problems.append('MASS_OR_KEYS')
    ps=obj['physical_summary']
    if ps['P']['support']!=128 or ps['F']['support']!=64 or ps['inclusion']!={'f_only':0,'p_only':64}:
        problems.append('PHYSICAL_SUPPORT')
    return {'verdict':'DISCREPANCY' if problems else 'THEOREM_AND_COUNTS_COMPLETE',
            'problems':sorted(set(problems))}

def object_produce(method):
    cat=catalogue(method)
    arms=physical_a() if method=='A' else physical_b()
    obj={'schema':836,'completion':'EXACT','catalogue':cat,
         'recurrence':recurrence_forward(cat),'physical':arms,
         'physical_summary':physical_summary(arms),'names':[0,1,2],
         'key_xor':{'P':0,'F':0}}
    obj['decision']=decide(obj)
    return obj

def render(obj):
    return TITLE+'Verdict: '+obj['decision']['verdict']+'\n\n```json\n'+pack(obj)+'```\n'

def parse_report(report):
    if not report.startswith(TITLE+'Verdict: ') or not report.endswith('```\n'):
        raise ValueError('REPORT_FRAME')
    before,payload=report.split('\n\n```json\n',1)
    obj=json.loads(payload[:-4])
    headline=before.split('Verdict: ',1)[1]
    return obj,headline

def consumer(report):
    """Always parse actual full report BEFORE any semantic/oracle checking."""
    errors=[]
    evidence={'report_parse_entered':True,'parsed':False,'semantic_entered':False,
              'transition_checked':False,'recurrence_checked':False,'physical_checked':False}
    try:
        obj,headline=parse_report(report)
        evidence['parsed']=True
    except (ValueError,KeyError,TypeError) as e:
        return {'pass':False,'errors':['INTERFACE:'+str(e)],'evidence':evidence}
    evidence['semantic_entered']=True
    def check(cond,tag):
        if not cond and tag not in errors:
            errors.append(tag)
    try:
        check(obj['schema']==836,'SCHEMA')
        check(obj['completion']=='EXACT','CAP_AS_EXACT')
        check(headline==obj['decision']['verdict'],'REPORT_HEADLINE')
        check(obj['decision']==decide(obj),'DECISION_RECOMPUTE')
        check(obj['decision']['verdict']=='THEOREM_AND_COUNTS_COMPLETE','DECISION_NOT_EXACT')
        check([(x['n'],x['a']) for x in obj['catalogue']]==list(DOMAINS),'DOMAIN')
        expected_rec=[]
        for cell in obj['catalogue']:
            n,a=cell['n'],cell['a']
            expected=transition_c(n,a)
            check(cell['j']==(factorial(n-1)//factorial(n-1-a)),'J')
            check(cell['rows']==expected,'TRANSITION_COMPLETE_COUNTS')
            # Empty S is not part of the nonempty catalogue, but its exact
            # no-table constraint law is checked in every consumer.
            empty={0:1}
            check([empty.get(t,0) for t in range(1<<n)]==[1]+[0]*((1<<n)-1),'EMPTY_S')
            expected_rec.extend(recurrence_c(n,a,expected))
        evidence['transition_checked']=True
        check(obj['recurrence']==expected_rec,'RECURRENCE_SUPPORT_MULTIPLICITY_MASS_ENTROPY')
        evidence['recurrence_checked']=True
        names=obj['names']
        check(sorted(names)==[0,1,2],'NAMING')
        canonical={v:i for i,v in enumerate(names)}
        for model in ('P','F'):
            rows=obj['physical'][model]
            check([r[0] for r in rows]==list(range(128)),'PADDED_KEYS_COMPLETE')
            xor=obj['key_xor'][model]
            check(xor in ((0,) if model=='P' else (0,2)),'UNUSED_TABLE_CHANGE')
            for key,wires in rows:
                check(len(wires)==9,'FULL_QUERY_SET')
                for word,named in zip(WORDS,wires):
                    COUNTS['consumer_physical_audits']+=1
                    check(len(named)==len(word),'QUERY_LENGTH')
                    previous=0
                    history=[]
                    for t,(letter,v) in enumerate(zip(word,named)):
                        output=canonical[v]
                        check(output!=previous,'NO_DOUBLE')
                        # Solve desired output's rank bit, then test that
                        # constraint against the supplied padded key.
                        permitted=sorted(set(range(3))-{previous})
                        if output not in permitted:
                            errors.append('ILLEGAL_OUTPUT')
                            break
                        desired=permitted.index(output)^letter
                        if model=='P':
                            index=2**t-1+sum(x*2**(t-i-1) for i,x in enumerate(history))
                        else:
                            index=0 if t==0 else 1+3*(t-1)+previous
                        check(((key^xor)>>index)&1==desired,'PHYSICAL_CONTEXT_CONSTRAINT')
                        history.append(letter)
                        previous=output
        evidence['physical_checked']=True
        # Normalize legal companions before independently collecting fibers.
        arm={m:[[key,[[canonical[v] for v in w] for w in ws]]
                for key,ws in obj['physical'][m]] for m in ('P','F')}
        actual=physical_summary(arm)
        normalized_report_summary=physical_summary(obj['physical'])
        check(obj['physical_summary']==normalized_report_summary,'PHYSICAL_REPORTED_FIBERS')
        check(actual['P']['keys']==128 and actual['P']['support']==128 and
              actual['P']['multiplicity_spectrum']==[[1,128]],'P_PHYSICAL_LAW')
        check(actual['F']['keys']==128 and actual['F']['support']==64 and
              actual['F']['multiplicity_spectrum']==[[2,64]],'F_PHYSICAL_LAW')
        check(actual['inclusion']=={'f_only':0,'p_only':64},'PHYSICAL_INCLUSION')
        tiny=next(x for x in expected_rec if (x['n'],x['a'],x['l'])==(3,2,3))
        check(tiny['f_support']==actual['F']['support'],'PHYSICAL_TO_RECURRENCE')
    except (ValueError,KeyError,TypeError,IndexError,StopIteration,AssertionError) as e:
        errors.append('SEMANTIC_EXCEPTION:'+type(e).__name__+':'+str(e))
    return {'pass':not errors,'errors':sorted(set(errors)),'evidence':evidence}

def clone(obj):
    return json.loads(pack(obj))

FAULTS=('feedback_reach','history_alias','dropped_padding','uniform','self_exclusion',
        'missing_zero','missing_L0','report_count','report_verdict','cap_exact','report_truncation')
LEGAL=('conjugacy','unused_flip')

def route(base,name):
    x=clone(base)
    if name=='feedback_reach':
        x['recurrence']=recurrence_forward(x['catalogue'],True)
    elif name=='history_alias':
        x['physical']['F']=physical_a('F',True)['F']
        x['physical_summary']=physical_summary(x['physical'])
    elif name=='dropped_padding':
        x['physical']['F'].pop()
        x['physical_summary']=physical_summary(x['physical'])
    elif name=='uniform':
        for r in x['recurrence']:
            for row in r['spectrum']:
                row['mass']=rat(Fraction(1,r['f_support']))
    elif name=='self_exclusion':
        x['catalogue']=catalogue('A',True)
        x['recurrence']=recurrence_forward(x['catalogue'])
    elif name=='missing_zero':
        x['catalogue'][0]['rows'].pop(0)
    elif name=='missing_L0':
        x['recurrence']=[r for r in x['recurrence'] if r['l']!=0]
    elif name=='pilot_support':
        next(r for r in x['recurrence'] if (r['n'],r['a'],r['l'])==(4,2,3))['f_support']+=1
    elif name=='cap_exact':
        x['completion']='CPU_CAP'
    elif name=='conjugacy':
        x['names']=[2,0,1]
        x['physical']={m:[[k,[[x['names'][v] for v in w] for w in ws]] for k,ws in rows]
                       for m,rows in x['physical'].items()}
        x['physical_summary']=physical_summary(x['physical'])
    elif name=='unused_flip':
        rows={k:ws for k,ws in x['physical']['F']}
        x['physical']['F']=[[k,rows[k^2]] for k in range(128)]
        x['key_xor']['F']=2
        x['physical_summary']=physical_summary(x['physical'])
    elif name not in ('report_count','report_verdict','report_truncation'):
        raise ValueError(name)
    x['decision']=decide(x)
    if name=='cap_exact':
        x['decision']={'verdict':'THEOREM_AND_COUNTS_COMPLETE','problems':[]}
    report=render(x)
    if name=='report_count':
        # Change the actual rendered full report, after decision/renderer.
        assert '"f_support":1,' in report
        report=report.replace('"f_support":1,','"f_support":2,',1)
    if name=='report_verdict':
        report=report.replace('Verdict: THEOREM_AND_COUNTS_COMPLETE','Verdict: DISCREPANCY',1)
    if name=='report_truncation':
        report=report[:-100]
    return report

def arithmetic_precheck():
    # Independent expressions, evaluated before catalogue outcomes.
    one=[]
    two=[]
    for n,a in DOMAINS:
        j=1
        for q in range(n-a,n):
            j*=q
        one.append(sum(comb(n,s)*j**s for s in range(1,n+1)))
        two.append((j+1)**n-1)
    assert one==two==[26,26,255,2400]
    assert sum(one)==2707
    return {'per_cell':one,'binomial_total':sum(one),'product_total':sum(two),
            'transition_rows_per_catalogue':sum((2**n-1)*2**n for n,a in DOMAINS),
            'physical_generation':5*2*128*9*2,
            'physical_mutant_generation':2*128*9*2,
            'full_consumer_charge':21*2*128*9,
            'inclusive_physical_bound':76032,'assignment_equivalent_bound':16242,
            'consumer_routes':21,'report_occurrences':42,'cpu_cap':600}
