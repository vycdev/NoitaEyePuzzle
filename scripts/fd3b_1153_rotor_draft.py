"""Priced exact rotor decoder draft; reduced enumeration and iid diagnostics only."""
from fd3b_1153_rotor import *
from fd3b_1153_count import random_packet
from fd3b_1153_models import digs

def invcount(n):
    a,b=1,1
    for k in range(2,n+1):a,b=b,b+(k-1)*a
    return b

def counting():
    rows=[];n=83;A=27;w=math.factorial(n);bank=w//math.factorial(n-A);noninv=w-invcount(n)
    for cl in classes():
        if cl['path']=='RETURN' and cl['end']=='NONE':continue
        r=cl['rotors'];cam=1 if cl['stepping']=='ODOMETER' else (2**r)**83
        endpoint=noninv if cl['path']=='RETURN' else 1
        # Firstbody ring origins are already fixed to0. Boundary translations
        # act freely on B and the r wirings, so divide their83^(r+1)exact gauge.
        raw=w**r*w*bank*n**(8*r)*cam*endpoint;gauge=n**(r+1);assert raw%gauge==0;K=raw//gauge
        e49=math.log10(K)+49*math.log10(A/n);upper=math.log10(K)+1027*math.log10(A/n)
        row=cl|dict(paid_key_count=K,mechanical_bits=r*math.log2(w)+8*r*math.log2(n)+math.log2(cam)+math.log2(endpoint)-r*math.log2(n),naming_bits=math.log2(w)+math.log2(bank)-math.log2(n),paid_bits=math.log2(K),boundary_gauge=gauge,exact_reach=27,expected_paid49_log10=e49,expected_alias1027_upper_log10=upper,expected_alias1027_lower_log10=math.log10(math.factorial(27))+1027*math.log10(A/n),alias_classes_upper=K,alias_classes_lower=math.factorial(27),status='INEQUALITIES_PASS' if e49>=0 and upper<=-6 else 'UNRESOLVED_ALIAS_INTERVAL_STOP',reach_proof='For every key and every prior ciphertext prefix, state is determined without plaintext and the next emission is an injection of27namedletters. Exactly27^Hciphertext prefixes exist perkey. Linearity yields K*(27/83)^H without key-event independence.',alias_proof='Alltextaliasclasses<=paid canonicalkeys. At least27!distinct functions arise by permuting namedletters in a fixed bank. A straddling interval is not a proved failure.',gauge_proof='S_i(s) respects fixed boundary translations because shifts commute. Set B[0]=0 and R_i[0]=0 using r+1boundarytranslations, adjusting O and conjugating Q on RETURN. Firstbody ring-origin gauge is separately fixed to0. No source-letter renaming is free.',endpoint_note='FORWARD endQ is exactly absorbed into unknown O; with/without noninvolutive end are identical classes and are paid once.' if cl['path']=='FORWARD' else 'RETURNnoninvolutiveQ is paid; its conjugacy cannot in general be absorbed into O across varying states.')
        rows.append(row)
    write(R/'ROTOR_COUNTGATE1153.json',dict(status='CERTIFIED_EXPECTATION_BOUNDS_WITH_PRICED_DIAGNOSTIC_DRAFT',rule='Unchanged1141:Epaid49>=1 and Ealltextalias1027<=1e-6; no average reach.',rows=rows,diagnostics='64iid first49legality diagnostics per distinct class clearing both inequalities. SAT49is right-censored at49, UNSAT49is a certified horizon<=49, solver caps are unknown. Full1027horizon diagnostics remain beyond this deliberately priced draft, and no FULL_POWERED/gate credit is claimed.',budget=dict(full_contact_prefix_seconds=.1,outer_job_seconds=60,reduced_seconds=2),runtime=pin(ROOT/'scripts/fd3b_1153_rotor_draft.py')))

def literal(cl,key,pt,n=83):
    out=[];r=cl['rotors'];inverses=[inverse(p) for p in key['rotors']]
    for b,row in enumerate(pt):
        s=list(key['initials'][b]);rr=[]
        for t,a in enumerate(row):
            x=key['bank'][a]
            for i in range(r):x=(key['rotors'][i][(x+s[i])%n]-s[i])%n
            x=key['end'][x]
            if cl['path']=='RETURN':
                for i in range(r-1,-1,-1):x=(inverses[i][(x+s[i])%n]-s[i])%n
            c=key['output'][x];rr.append(c)
            if cl['stepping']=='ODOMETER':
                carry=1
                for i in range(r):
                    if carry:s[i]=(s[i]+1)%n;carry=s[i]==0
            else:
                mask=key['cam'][t%n if cl['stepping']=='CAM' else c]
                s=[(v+((mask>>i)&1))%n for i,v in enumerate(s)]
        out.append(rr)
    return out

def exact(cl,ct,cap=.1,n=83,A=27,slice_naming=False):
    from ortools.sat.python import cp_model
    started=time.monotonic();m=cp_model.CpModel();r=cl['rotors']
    def var(name):return m.new_int_var(0,n-1,name)
    def perm(name):
        p=[var(f'{name}_{i}') for i in range(n)];m.add_all_different(p);return p
    bank=[var('B'+str(a)) for a in range(A)];m.add_all_different(bank)
    Oinv=perm('Oinv');RR=[perm('R'+str(i)) for i in range(r)];RI=[perm('RI'+str(i)) for i in range(r)]
    for x,y in zip(RR,RI):m.add_inverse(x,y)
    if slice_naming:
        for a in range(A):m.add(bank[a]==a)
        for x in range(n):m.add(Oinv[x]==x)
    else:
        m.add(bank[0]==0)
        for row in RR:m.add(row[0]==0)
    Q=perm('Q')
    useQ=cl['end']=='NONINVOLUTIVE' and (cl['path']=='RETURN' or slice_naming)
    if useQ:
        different=[]
        for x in range(n):
            q2=var('q2_'+str(x));m.add_element(Q[x],Q,q2);b=m.new_bool_var('Qnoninv'+str(x));m.add(q2!=x).only_enforce_if(b);m.add(q2==x).only_enforce_if(b.negated());different.append(b)
        m.add_bool_or(different)
    else:
        for x in range(n):m.add(Q[x]==x)
    cam=[[m.new_bool_var(f'cam_{j}_{i}') for i in range(r)] for j in range(n)] if cl['stepping']!='ODOMETER' else None
    initials=[];plain=[]
    def apply(x,s,P,tag):
        u=var(tag+'in');y=var(tag+'wire');z=var(tag+'out');m.add_modulo_equality(u,x+s,n);m.add_element(u,P,y);m.add_modulo_equality(z,y-s+n,n);return z
    for b,row in enumerate(ct):
        s=[var(f's{b}_0_{i}') for i in range(r)];initials.append(s)
        if b==0:
            for v in s:m.add(v==0)
        aa=[]
        for t,c in enumerate(row):
            a=m.new_int_var(0,A-1,f'a{b}_{t}');aa.append(a);x=var(f'b{b}_{t}');m.add_element(a,bank,x)
            for i in range(r):x=apply(x,s[i],RR[i],f'F{b}_{t}_{i}')
            y=var(f'end{b}_{t}');m.add_element(x,Q,y);x=y
            if cl['path']=='RETURN':
                for i in range(r-1,-1,-1):x=apply(x,s[i],RI[i],f'G{b}_{t}_{i}')
            m.add(x==Oinv[c])
            if t+1<len(row):
                ns=[var(f's{b}_{t+1}_{i}') for i in range(r)]
                if cam is None:
                    carry=m.new_constant(1)
                    for i in range(r):
                        m.add_modulo_equality(ns[i],s[i]+carry,n)
                        if i+1<r:
                            atmax=m.new_bool_var(f'max{b}_{t}_{i}');m.add(s[i]==n-1).only_enforce_if(atmax);m.add(s[i]!=n-1).only_enforce_if(atmax.negated());z=m.new_bool_var(f'carry{b}_{t}_{i}');m.add_multiplication_equality(z,[carry,atmax]);carry=z
                else:
                    flags=cam[t%n if cl['stepping']=='CAM' else c]
                    for i in range(r):m.add_modulo_equality(ns[i],s[i]+flags[i],n)
                s=ns
        plain.append(aa)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=cap;solver.parameters.random_seed=1153
    status=solver.solve(m)
    assert status!=cp_model.MODEL_INVALID,solver.response_stats()
    if status==cp_model.INFEASIBLE:return dict(status='UNSAT',seconds=time.monotonic()-started)
    if status not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:return dict(status='UNKNOWN',execution_status='CAPPED',seconds=time.monotonic()-started,solver_status=solver.status_name(status))
    v=solver.value;key=dict(bank=[v(x) for x in bank],rotors=[[v(x) for x in row] for row in RR],end=[v(x) for x in Q],output=inverse([v(x) for x in Oinv]),initials=[[v(x) for x in row] for row in initials],cam=[sum(v(x)<<i for i,x in enumerate(row)) for row in cam] if cam else [])
    if cl['path']=='FORWARD' and cl['end']=='NONINVOLUTIVE' and not slice_naming:
        canonical=list(range(n));canonical[:3]=[1,2,0]
        key['end']=canonical;key['output']=compose(key['output'],inverse(canonical))
    if cl['end']=='NONINVOLUTIVE':assert compose(key['end'],key['end'])!=list(range(n))
    if n==83:key['initials'] += [[0]*r for _ in range(9-len(key['initials']))]
    pt=[[v(x) for x in row] for row in plain];assert literal(cl,key,pt,n)==ct
    return dict(status='SAT',key=key,plaintext=pt,literal_reencrypts=True,seconds=time.monotonic()-started)

def reduced_check(cid):
    cl=next(c for c in classes() if c['id']==cid);lens=[[1],[2],[3],[1,1],[1,2],[2,1]];rows=[]
    for i,ls in enumerate(lens):
        oracle=read(G/f'controls/rotor_{cid}_{i}.json');assert oracle['status']=='PASS'
        expected=set(oracle['image_codes']);found=set();H=sum(ls)
        for code in range(3**H):
            ds=digs(code,3,H);ct=[];off=0
            for length in ls:ct.append(ds[off:off+length]);off+=length
            o=exact(cl,ct,cap=2,n=3,A=2,slice_naming=True);assert o['status']!='UNKNOWN',(cid,i,code,o)
            if o['status']=='SAT':found.add(code)
        assert found==expected,(cid,i,sorted(found),sorted(expected))
        rows.append(dict(case=i,ciphertexts=3**H,SAT=len(found),differences=0))
    write(G/f'controls/rotor_cp_{cid}.json',dict(status='PASS',rows=rows,scope='Exact decoder image equals independent complete native image on6reduced packets, with identity B/O slice.'))

def diagnostics(cid,start):
    cl=next(c for c in classes() if c['id']==cid);rows=[]
    for i in range(start,start+4):
        ct=[random_packet(1153832000+i)[0][:49]];o=exact(cl,ct,cap=.1)
        p=G/f'outputs/rotor_prefix_{cid}_{i}.json';write(p,dict(seed=1153832000+i,ciphertext=ct,output=o))
        rows.append(dict(seed=1153832000+i,status=o['status'],certified_UNSAT_horizon_upper=49 if o['status']=='UNSAT' else None,right_censored_at=49 if o['status']=='SAT' else None,conditioned_status=o['status'],artifact=pin(p)))
    write(G/f'outputs/rotor_diag_{cid}_{start}.json',dict(rows=rows))

def run():
    before('B2_before')
    if read(R/'ROTOR_SCREEN1153.json')['status']=='NOT_RUN':return
    c=bounded('fd3b_1153_rotor_draft.py',['counting']);assert c['status']=='DONE',c
    checkpoint('B2 rotor paid bits exact reach boundary gauges and alias bounds')
    rows=read(R/'ROTOR_COUNTGATE1153.json')['rows'];controls=[];diagnostic=[]
    for row in rows:
        # FORWARDendQ is the same class once unknown O is explicitly paid.
        if row['path']=='FORWARD' and row['end']=='NONINVOLUTIVE':continue
        c=bounded('fd3b_1153_rotor_draft.py',['reduced_check',row['id']]);assert c['status']=='DONE',c
        controls.append(pin(G/f'controls/rotor_cp_{row["id"]}.json'))
        if row['status']!='INEQUALITIES_PASS':continue
        for start in range(0,64,4):
            c=bounded('fd3b_1153_rotor_draft.py',['diagnostics',row['id'],str(start)]);assert c['status']=='DONE',c
        hs=[x for start in range(0,64,4) for x in read(G/f'outputs/rotor_diag_{row["id"]}_{start}.json')['rows']]
        diagnostic.append(dict(id=row['id'],rows=hs,SAT49=sum(x['status']=='SAT' for x in hs),UNSAT49=sum(x['status']=='UNSAT' for x in hs),CAPPED=sum(x['status']=='UNKNOWN' for x in hs)))
    write(R/'ROTOR_DRAFT1153.json',dict(status='PRICED_EXACT_DECODER_DRAFT_WITH_REDUCED_VALIDATION',controls=controls,diagnostics=diagnostic,source=pin(ROOT/'scripts/fd3b_1153_rotor_draft.py'),full_contact_budget_per_prefix=.1,random_seeds=list(range(1153832000,1153832064)),no_plants=True,no_Eye_reads=True,no_owner_gate_credit=True,limitation='First49diagnostics are deliberately bounded and right-censored; no complete1027recovery or fullhorizon operational COUNT pass is claimed. B2was authorized to draft a later decoder, not to launch plants or read Eyes.'))
    before('B2_complete');checkpoint('B2 validated exact rotor decoder draft and64bounded iid prefix diagnostics')

if __name__=='__main__':
    if sys.argv[1]=='diagnostics':diagnostics(sys.argv[2],int(sys.argv[3]))
    elif sys.argv[1]=='reduced_check':reduced_check(sys.argv[2])
    else:globals()[sys.argv[1]]()
