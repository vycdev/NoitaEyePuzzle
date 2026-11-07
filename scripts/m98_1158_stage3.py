"""Frozen synthetic pilot and conditional owner gate. Seal before grading."""
from m98_1158_models import *
SOURCE_CAP=420
DECODE_CAP=300
NULL_CAP=180
def run_source(name,seed,book,kind):
    key=key_draw(name,seed);held=G/f'answers/{name}_{kind}_heldkey.json';write(held,dict(seed=seed,book=book,key=key))
    inp=G/f'inputs/{name}_{kind}_source.json';out=G/f'outputs/{name}_{kind}_source.json';answer=G/f'answers/{name}_{kind}.json'
    write(inp,dict(name=name,grammar='G_NAT',book=book,key=key,seconds=SOURCE_CAP-5,output=str(answer),seed=seed))
    run=child('scripts/m98_1158_sourcesat.py',[inp,out],SOURCE_CAP,f'{name}_{kind}_source')
    o=read(out) if run['returncode']==0 and out.exists() else dict(verdict='CAP',scope='Source child time/memory cap')
    if o['verdict']!='WITNESS':return dict(status='SOURCE_WALL',source=o,child=run)
    witness=read(answer);assert witness['key']==key
    assert encode(name,key,witness['plaintext'])==witness['ciphertext']==independent_encode(name,key,witness['plaintext'])
    solver_in=G/f'inputs/{name}_{kind}_decode.json';write(solver_in,dict(mode='decode',name=name,ciphertext=witness['ciphertext']))
    return dict(status='READY',input=pin(solver_in),answer=pin(answer),source=o,held_key=pin(held))
def run_decode(inp,tag):
    out=G/f'outputs/{tag}_decode.json';run=child('scripts/m98_1158_sourcesat.py',[inp,out],DECODE_CAP,tag+'_decode')
    return out,read(out) if run['returncode']==0 and out.exists() else dict(status='CAPPED',complete=False,child=run)
def make_null(parent,seed,tag):
    inp=G/f'inputs/{tag}_nullbuild.json';out=G/f'outputs/{tag}_nullbuild.json';write(inp,dict(parent=parent,seed=seed))
    run=child('scripts/m98_1158_nulls.py',[inp,out],NULL_CAP,tag+'_nullbuild')
    o=read(out) if run['returncode']==0 and out.exists() else dict(status='CAPPED',scope='Null child cap')
    return o
def grade(name,stage,source_rows,outs,nulls):
    import m98_1158_readability as lm
    rows=[]
    for case,(source,o) in enumerate(zip(source_rows,outs)):
        if source['status']!='READY' or o.get('status')!='SAT':
            rows.append(dict(case=case,correct=None,status=o.get('status',source['status']),success=False));continue
        truth=read(ROOT/source['answer']['path']);pt=o['plaintext'];ct=truth['ciphertext'];key=o['key']
        assert encode(name,key,pt)==ct==independent_encode(name,key,pt)
        correct=sum(a==b for a,b in zip(sum(pt,[]),sum(truth['plaintext'],[])));unique=o['key_count']==1
        ok=(correct==1027 if unique else correct>=1007)
        rows.append(dict(case=case,correct=correct,total=1027,percentage=correct/1027,success=ok,status='SAT',key_count=o['key_count'],plaintext_unique=unique,residual_equivalence_certified=True,exact_reencryption=True,A27_v3=lm.score(pt)))
    null_rows=[]
    for case,o in enumerate(nulls):
        r=dict(case=case,status=o.get('status','UNRUN'),complete_witness=o.get('status')=='SAT')
        if o.get('status')=='SAT':r['A27_v3']=lm.score(o['plaintext'])
        null_rows.append(r)
    required=2 if stage=='pilot' else 3
    success=sum(r['success'] for r in rows)>=required and len(rows)==(2 if stage=='pilot' else 4) and len(null_rows)==len(rows) and all(r['status'] in ('UNSAT','CAPPED') for r in null_rows)
    return dict(id=name,stage=stage,plants=rows,nulls=null_rows,successes=sum(r['success'] for r in rows),required=required,status=('FULL_POWERED' if stage=='pilot' else 'GATE_PASS') if success else 'WALL',marginal=stage=='gate' and success and sum(r['success'] for r in rows)==3,crib_letters=0)
def cohort(name,stage,books):
    count=2 if stage=='pilot' else 4;base=1158100000 if stage=='pilot' else 1158400000;nullbase=1158150000 if stage=='pilot' else 1158450000
    sources=[];outs=[];nullouts=[];input_pins=[];output_pins=[]
    for case in range(count):
        if clock(f'stage3_{name}_{stage}_{case}_before')>9500:
            sources.append(dict(status='TIME_LIMIT_WALL'));outs.append(dict(status='UNRUN'));break
        source=run_source(name,base+case,books[case],f'{stage}{case}');sources.append(source)
        if source['status']!='READY':outs.append(dict(status='SOURCE_WALL'));break
        inp=ROOT/source['input']['path'];ct=read(inp)['ciphertext'];input_pins.append(pin(inp))
        null=make_null(ct,nullbase+case,f'{name}_{stage}{case}')
        if null['status']!='PASS':
            outs.append(dict(status='NULL_BUILD_WALL'));nullouts.append(dict(status='NULL_BUILD_WALL'));break
        nin=G/f'inputs/{name}_{stage}{case}_null_decode.json';write(nin,dict(mode='decode',name=name,ciphertext=null['ciphertext']));input_pins.append(pin(nin))
        # Seal every input before the solver receives it; no evaluator read yet.
        write(R/f'{name}_{stage.upper()}_INPUT_SEAL1158.json',dict(files=input_pins,sources=[{k:v for k,v in s.items() if k!='source'} for s in sources],seeds=[base+i for i in range(case+1)],null_seeds=[nullbase+i for i in range(case+1)],procedural_blinding='Answers in separate owned evaluator files. One executor, no OS or independent evaluator blindness claimed.'))
        op,o=run_decode(inp,f'{name}_{stage}{case}');outs.append(o);output_pins.append(pin(op) if op.exists() else dict(status='CAPPED_NO_FILE'))
        np,no=run_decode(nin,f'{name}_{stage}{case}_null');nullouts.append(no);output_pins.append(pin(np) if np.exists() else dict(status='CAPPED_NO_FILE'))
        if o['status']!='SAT':break
    write(R/f'{name}_{stage.upper()}_OUTPUT_SEAL1158.json',dict(files=output_pins,input_seal=pin(R/f'{name}_{stage.upper()}_INPUT_SEAL1158.json') if input_pins else None,sealed_before_grading=True))
    g=grade(name,stage,sources,outs,nullouts);g['source_outcomes']=[dict(status=s['status'],source=s.get('source')) for s in sources]
    write(R/f'{name}_{stage.upper()}_GRADE1158.json',g);return g
def main():
    clock('stage3_start')
    control=R/'CONTROLS1158.json'
    if not control.exists() or read(control).get('code')!=pin(ROOT/'scripts/m98_1158_controls.py'):
        run=child('scripts/m98_1158_controls.py',[],300,'controls');assert run['returncode']==0
    run=child('scripts/m98_1158_readability.py',[],180,'readability');assert run['returncode']==0
    res=read(R/'RESERVATIONS1158.json');selected=read(R/'SELECTION1158.json')['selected']
    assert len(res['roles']['pilot'])==2 and len(res['roles']['gate'])==4
    freeze=dict(status='FROZEN_BEFORE_PILOT_AND_GATE_PLANTS',models=selected,source_caps_seconds=SOURCE_CAP,decode_cap_seconds=DECODE_CAP,null_build_cap_seconds=NULL_CAP,solver_memory_cap_bytes=6*1024**3,memory_enforcement='DarwinRLIMIT_AS/DATAunavailable in sandbox; own-child proc_pidinfoRSSwatchdog sampled0.25s, hard kill/reap at6GiB. Full virtual mapping is not limited.',solver_threads=1,worker_max=2,source_grammar='SOURCESAT1151G_NAT4verbatim windows, first16000normalized book characters, original copy/fork/mask geometry, no-double plus unchanged1054metric contract.',source_roles=res['roles'],uniform_key_prior='Independent uniform pole from infinityplus56nonbank finite poles(projectiveonly), slope1..82, shift0..82at every phase. Affine pole fixed infinity. Held once at seed; no redraw on sourceWALL.',pilot_seeds=[1158100000,1158100001],pilot_null_seeds=[1158150000,1158150001],gate_seeds=list(range(1158400000,1158400004)),gate_null_seeds=list(range(1158450000,1158450004)),crib_letters=0,first_plant_WALL='Any first source/consumer/null-construction wall stops further plants for that design. No projection or fallback source.',selection='First canonical key tuple per phase, no language score.',pilot_rule='2/2at least98%and legal exact reencryption; unique plaintext requires exact recovery. NullsUNSATorCAPPEDwithout complete witness. Full-power authorizes fresh owner gate.',owner_rule='At least3/4>=98%with every residual certified by exact reencryption under a legal key; every message reencrypts; matched nulls have no readable text. Unique plaintext requires exact recovery;3/4is marginal.',controls=pin(R/'CONTROLS1158.json'),code=[pin(p) for p in (ROOT/'scripts').glob('m98_1158_*') if p.suffix in ('.py','.cpp')],before_Eye_import=True)
    write(R/'DECODER_FREEZE1158.json',freeze);checkpoint('stage3 freeze validated exact consumers held-key source and pilot gate rules')
    pilots=[];gates=[]
    for name in selected:
        p=cohort(name,'pilot',res['roles']['pilot']);pilots.append(p);write(R/'PILOT1158.json',dict(rows=pilots))
        if p['status']=='FULL_POWERED':g=cohort(name,'gate',res['roles']['gate'])
        else:g=dict(id=name,status='NOT_RUN',reason='NoFULL_POWEREDpilot',correct_counts=[],plants_generated=0)
        gates.append(g);write(R/'OWNER_GATE1158.json',dict(rows=gates,passed=[r['id'] for r in gates if r['status']=='GATE_PASS']))
    write(R/'REQUEST_DRAFT1158.json',dict(status='NOT_READY',reason='No observed timed decoder rung wall establishes a supportedlong-job recovery price; source walls do not forecast decoder power.' if any(p['status']=='WALL' for p in pilots) else 'Powered designs proceeded to the owner gate; no queued long job requested.'))
    clock('stage3_complete',pilot=[(r['id'],r['status'],r['successes']) for r in pilots],gate=[(r['id'],r['status']) for r in gates]);checkpoint('stage3 sealed pilot and conditional owner gate outcomes')
if __name__=='__main__':main()
