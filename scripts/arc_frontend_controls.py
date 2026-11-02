"""Two independent exhaustive tiny counters and real-path retention/fault tests."""
from arc_frontend_common import *
from arc_frontend_engine import solve, encrypt, verify
from arc_frontend_source import packet, arm_input
from arc_frontend_check import input_plan, final_label, validate_input
from arc_frontend_study import run_solver
import itertools, random, copy

def banksets(n,a):
    # Counter1 enumerates independent subsets then all origins.
    for xs in itertools.combinations(range(n),a):
        if any((x+1)%n in xs for x in xs):continue
        for j in range(a):yield list(xs[j:]+xs[:j])

def gapbanks(n,a):
    # Counter2 independently enumerates positive empty-gap compositions.
    for cuts in itertools.combinations(range(1,n-a),a-1):
        z=(0,)+cuts+(n-a,);g=[z[j+1]-z[j]+1 for j in range(a)]
        for origin in range(n):
            r=[origin]
            for d in g[:-1]:r.append((r[-1]+d)%n)
            yield r

def literal_counter(p):
    """Enumerate every labelled initial deck and independent ordered bank.
    Observations have length4, so no action has yet affected an emission.
    Count physical FULL keys by multiplying all unused legal action choices.
    """
    n,a=p['N'],p['A'];total=0;visits=0
    for r in banksets(n,a):
        sites=[]
        for text in p['crib']:
            sites.append([(r[(x+sum(v+1 for v in text[max(0,t-3):t]))%a]+t)%n for t,x in enumerate(text)])
        for deck in itertools.permutations(range(n)):
            visits+=1
            if all(all(deck[site]==c for site,c in zip(row,tape)) for row,tape in zip(sites,p['cipher'])):total+=1
    return total,visits

def anchor_counter(p):
    """Count anchored faces analytically, completing unused names factorially.
    Independent bank generation and inverse-position reasoning, no encoder.
    """
    n,a=p['N'],p['A'];total=0;checked=0
    for r in gapbanks(n,a):
        checked+=1;face_to_site={};site_to_face={};ok=True
        for b,text in enumerate(p['crib']):
            rolling=0
            for t,x in enumerate(text):
                ix=(x+rolling)%a;site=(r[ix]+t)%n;face=p['cipher'][b][t]
                if face in face_to_site and face_to_site[face]!=site:ok=False
                if site in site_to_face and site_to_face[site]!=face:ok=False
                face_to_site[face]=site;site_to_face[site]=face
                rolling+=x+1
        if ok:total+=math.factorial(n-len(face_to_site))
    return total,checked

def tiny(seed,n,a,wrong=False):
    rng=random.Random(seed);r=rng.choice(list(banksets(n,a)));d=list(range(n));rng.shuffle(d)
    X=sorted(r);Y=[q for q in range(n) if q not in r]
    sw=[]
    for _ in range(a):sw.append([rng.sample(X,2),rng.sample(Y,2)])
    key=dict(N=n,A=a,D=d,read=r,X=X,Y=Y,swaps=sw)
    text=[[rng.randrange(a) for _ in range(4)] for b in range(2)]
    text[1][0]=text[0][0]
    p=dict(N=n,A=a,K=1,cipher=encrypt(key,text),crib=copy.deepcopy(text),tree=[],passages=[],solver_seed=seed)
    if wrong:p['crib'][0][1]=(p['crib'][0][1]+1)%a
    p['class_digest']=digest(input_plan(p))
    return p,key,text

def run():
    clock('stage2_before');start=time.monotonic();tinyrows=[]
    freeze=read(D/'FRONTEND_FREEZE.json');mode=freeze['selected']
    for j,(n,a) in enumerate([(6,2),(6,3),(7,2),(7,3),(8,2),(8,3)]):
        for wrong in (False,True):
            p,k,pt=tiny(924020000+j*2+int(wrong),n,a,wrong)
            one,visits=timed('tiny_literal',lambda:literal_counter(p))
            two,banks=timed('tiny_anchors',lambda:anchor_counter(p))
            assert one==two,(n,a,wrong,one,two)
            z=timed('tiny_frontend_count',lambda:solve(p,25,mode,enumerate_nuisance=True,expected=p['class_digest']))
            absent=n-len(set(sum(p['cipher'],[])))
            frontend=z['projected_count']*math.factorial(absent)
            assert z['count_exact'] and frontend==one,(n,a,wrong,one,frontend,z['status'])
            actions=(math.comb(a,2)*math.comb(n-a,2))**a
            row=dict(N=n,A=a,wrong=wrong,seed=p['solver_seed'],counter1=one,counter2=two,frontend=frontend,
                     full_key_count=str(one*actions),unused_actions_multiplier=actions,physical_visits=visits,
                     banks=banks,quotient_models=z['projected_count'],absent_label_multiplier=math.factorial(absent),
                     status=z['status'],seconds=z['seconds'],exact=True)
            tinyrows.append(row);write(D/'CONTROLS_CHECKPOINT.json',dict(tiny=tinyrows))
            clock('tiny_complete',N=n,A=a,wrong=wrong,count=one)
    supplied=[];packets=[]
    for i in range(4):
        p,t=timed('control_generation',lambda i=i:packet(f'control{i}',i,924021000+i))
        q=arm_input(p,t['source']['pt'],'H+E');q['fixed']=t['key']
        z=run_solver(q,f'control_{i}',45,mode)
        assert z['status']=='SAT'
        assert z['key']['read']==t['key']['read'] and z['key']['D']==t['key']['D']
        assert maps(z['key'])==maps(t['key'])
        assert z['plaintext']==t['source']['pt']
        supplied.append(dict(case=i,status=z['status'],true_labels_bank_origin_retained=True,seconds=z['seconds'],framing=t['framing'],output=z['output_pin']))
        packets.append((q,t))
        write(D/'CONTROLS_CHECKPOINT.json',dict(tiny=tinyrows,supplied=supplied))
        clock('supplied_key_complete',case=i,status=z['status'])
    faults=[];p,t=packets[0]
    # Hard crib corruption through the same solver and production final label.
    for name in ('wrong_crib_letter','crib_shifted_one'):
        q=copy.deepcopy(p)
        if name=='wrong_crib_letter':q['crib'][0][0]=(q['crib'][0][0]+1)%27
        else:q['crib'][0][:24]=t['source']['pt'][0][1:25]
        z=run_solver(q,f'fault_{name}',30,mode)
        label=final_label([dict(kind='true',arm='H+E',status=z['status'],shrink_bits=z['shrink_bits'])])
        assert label=='FAILED_CONTROL'
        faults.append(dict(fault=name,status=z['status'],final_label=label,real_solver_path=True,output=z['output_pin']))
    q=copy.deepcopy(p);q['passages']=q['passages'][:-1]
    try:
        run_solver(q,'fault_dropped_class',30,mode)
        raise RuntimeError('dropped class escaped input validator')
    except AssertionError as e:
        label=final_label([],controls_passed=False)
        faults.append(dict(fault='dropped_equality_class',final_label=label,real_input_path=True,reason=str(e)))
    assert time.monotonic()-start<=600, '10 machine minute stage2 ceiling'
    write(D/'CONTROLS.json',dict(passed=True,tiny=tinyrows,supplied_key=supplied,faults=faults,
      independent_counters_agree=True,full_size_framing_checked_before_solve=True,
      seconds=time.monotonic()-start))
    clock('stage2_complete',tiny=len(tinyrows),supplied_key=4,faults=3)
if __name__=='__main__':run()
