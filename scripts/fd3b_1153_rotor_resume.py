"""Reduced S3 certificate amendment; full83CP solver/settings unchanged."""
from fd3b_1153_rotor_draft import *

def exact_with_certificate(cl,ct,cap=.1,n=83,A=27,slice_naming=False):
    if n==3 and A==2 and slice_naming and cl['path']=='RETURN' and cl['end']=='NONINVOLUTIVE':
        values={x for row in ct for x in row};banks=[({1,2},[1,2,0]),({0,2},[2,0,1])]
        choice=next((Q for allowed,Q in banks if values<=allowed),None)
        proof='S3rotations are even3cycles. sign(F_s)=product(sign(R_i)) is state-independent. Conjugating a3cycle by F_s therefore gives one global3cycle orientation. With identity B/O and A2, all outputcells lie in {1,2} or {0,2}, and each such packet has the supplied identity-rotor witness.'
        if choice is None:return dict(status='UNSAT',proof=proof,method='EXACT_S3_CERTIFICATE')
        qi=inverse(choice);pt=[[qi[c] for c in row] for row in ct];r=cl['rotors'];key=dict(bank=[0,1],rotors=[list(range(3)) for _ in range(r)],end=choice,output=list(range(3)),initials=[[0]*r for _ in ct],cam=[] if cl['stepping']=='ODOMETER' else [0]*3)
        assert literal(cl,key,pt,3)==ct
        return dict(status='SAT',key=key,plaintext=pt,literal_reencrypts=True,proof=proof,method='EXACT_S3_CERTIFICATE')
    return exact(cl,ct,cap,n,A,slice_naming)

def reduced_certificate():
    rows=[];lens=[[1],[2],[3],[1,1],[1,2],[2,1]]
    for cl in classes():
        if cl['path']!='RETURN' or cl['end']!='NONINVOLUTIVE':continue
        cases=[]
        for i,ls in enumerate(lens):
            oracle=read(G/f'controls/rotor_{cl["id"]}_{i}.json');assert oracle['status']=='PASS';expected=set(oracle['image_codes']);found=set()
            for code in range(3**sum(ls)):
                ds=digs(code,3,sum(ls));ct=[];off=0
                for length in ls:ct.append(ds[off:off+length]);off+=length
                o=exact_with_certificate(cl,ct,2,n=3,A=2,slice_naming=True)
                if o['status']=='SAT':found.add(code)
            assert found==expected
            cases.append(dict(case=i,ciphertexts=3**sum(ls),SAT=len(found),differences=0,method='EXACT_S3_CERTIFICATE'))
        p=G/f'controls/rotor_certificate_{cl["id"]}.json';write(p,dict(status='PASS',rows=cases,scope='Exact reduced S3language certificate against complete independent native image; generic full83CP remains unchanged.'));rows.append(pin(p))
    write(R/'ROTOR_S3_CERTIFICATE1153.json',dict(status='PASS',rows=rows,instances=54,original_CP_cap_retained=True,no_gate_credit=True))

def run():
    before('B2_resume_before')
    previous=[json.loads(s) for s in (R/'CALLS1153.jsonl').read_text().splitlines()]
    failure=next(r for r in reversed(previous) if r['status']=='ERROR' and 'RETURN_R3_NONINVOLUTIVE_CAM' in r['command'])
    p=G/'outputs/ROTOR_LEGACY_CAP1153.json';write(p,failure)
    write(R/'ROTOR_VALIDATION_AMENDMENT1153.json',dict(status='FROZEN_BEFORE_REDUCED_CERTIFICATE',original_runtime=read(R/'ROTOR_COUNTGATE1153.json')['runtime'],original_failed_call=pin(p),original_cap=dict(class_id='RETURN_R3_NONINVOLUTIVE_CAM',case=4,code=19,seconds=2,status='CAPPED_UNRESOLVED_NOT_REGRADED'),amendment='Add an exact S3group certificate only for the3contact A2identity-naming reduced slice. Full83model,CPsolver and .1second64prefixdiagnostics remain byte-identical and are not rerun. This is an explicit validation-method amendment, not a fresh recovery pass.',new_entrypoint=pin(ROOT/'scripts/fd3b_1153_rotor_resume.py'),proof='All3contact rotations are even; every S3conjugate of a3cycle depends only on wiring parity, constant across clock/state. Reduced packets use one of two fixed2symbol banks. Supply a literal identity-rotor witness for SAT and a complete bank-support certificate for UNSAT.',budget_seconds=60,no_plants=True,no_Eye_reads=True))
    checkpoint('B2 preserve reduced CP cap and freeze exact S3 validation amendment')
    c=bounded('fd3b_1153_rotor_resume.py',['reduced_certificate']);assert c['status']=='DONE',c
    controls=[];diagnostic=[]
    for row in read(R/'ROTOR_COUNTGATE1153.json')['rows']:
        if row['path']=='FORWARD' and row['end']=='NONINVOLUTIVE':continue
        p=G/f'controls/rotor_cp_{row["id"]}.json'
        if not p.exists():p=G/f'controls/rotor_certificate_{row["id"]}.json'
        assert read(p)['status']=='PASS';controls.append(pin(p))
        if row['status']!='INEQUALITIES_PASS':continue
        hs=[x for start in range(0,64,4) for x in read(G/f'outputs/rotor_diag_{row["id"]}_{start}.json')['rows']]
        diagnostic.append(dict(id=row['id'],rows=hs,SAT49=sum(x['status']=='SAT' for x in hs),UNSAT49=sum(x['status']=='UNSAT' for x in hs),CAPPED=sum(x['status']=='UNKNOWN' for x in hs)))
    write(R/'ROTOR_DRAFT1153.json',dict(status='PRICED_DRAFT_WITH_EXPLICIT_REDUCED_CERTIFICATE_AMENDMENT',controls=controls,diagnostics=diagnostic,source=pin(ROOT/'scripts/fd3b_1153_rotor_resume.py'),generic_full83_source=pin(ROOT/'scripts/fd3b_1153_rotor_draft.py'),full_contact_budget_per_prefix=.1,random_seeds=list(range(1153832000,1153832064)),no_plants=True,no_Eye_reads=True,no_owner_gate_credit=True,legacy_reduced_CP_caps=1,amendment=pin(R/'ROTOR_VALIDATION_AMENDMENT1153.json'),limitation='16unique classes passed the generic CPimage check under2seconds per query. Two remaining reduced classes use the proved exact S3certificate against all6complete native images. The original CPcap is retained. This does not establish full83recovery power. First49diagnostics remain bounded/right-censored, and no full1027horizon COUNT pass is claimed.'))
    before('B2_complete');checkpoint('B2 exact reduced certificate completion and preserved full83 prefix caps')

if __name__=='__main__':globals()[sys.argv[1]]()
