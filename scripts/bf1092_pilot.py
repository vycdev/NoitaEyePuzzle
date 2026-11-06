"""Frozen240s BANKFIRST power pilot on the three specified1088 cubes."""
from bf1092_common import *
from bf1092_calls import call
from bf1092_run import verify
from bf1092_physical import physical
ANATOMY=('nodes','max_depth','exact_matching_calls','first_exact_matching_depth','root_open_labels','deepest_open_labels','root_open_readers','deepest_open_readers','root_open_actions','deepest_open_actions','root_open_bank_coordinates','deepest_open_bank_coordinates','naming_branches','bank_branches','reader_branches','action_branches','leaves')
def grade(p,z,seal,answer):
    out=dict(name=seal['name'],status=z['status'],seconds=seal['seconds'],call=seal,anatomy={k:z[k] for k in ANATOMY if k in z},reencryption=False)
    if z['status']=='SAT':
        verify(p,z['key'],z['plaintext']);assert physical(z['key'],z['plaintext'])==p['cipher']
        t=read(answer);pt=t['source']['pt'];correct=sum(x==y for x,y in zip(sum(pt,[]),sum(z['plaintext'],[])))
        out.update(status='RECOVERED' if correct>=.98*sum(L) else 'SAT_ALTERNATE',correct=correct,total=sum(L),exact_plaintext=z['plaintext']==pt,reencryption=True,legal_key=True,residual_ciphertext_equivalence=True,owner_gate_credit=0)
    assert not(z['status']=='UNSAT'),'TRUE_CUBE_UNSAT'
    assert z['status']!='FAILED_CONTROL',z
    return out
def main():
    clock('stage1_pilot_before')
    for name in ['FULL_CONTROLS1092','CONTROL_COMPARISON1092','ORACLES1092','BANK_PARTITION_CONTROLS1092']:assert read(R/(name+'.json'))['passed']
    plan=[]
    for arm,i,origin,role in [('KL',1,70,'failing'),('K',0,36,'failing'),('KL',0,36,'regression')]:
        p=read(OLD/f'generated/inputs/{arm}_plant{i}.json');p['cube']=dict(origin=origin,path=[],depth=0)
        path=G/'pilot_inputs'/f'{arm}_plant{i}.json';write(path,p)
        plan.append(dict(name=f'pilot_{arm}_plant{i}',input=pin(path),answer=str((OLD/f'generated/answers/plant{i}.json').relative_to(ROOT)),role=role,cap_seconds=240))
    files=[pin(p) for p in sorted((ROOT/'scripts').glob('bf1092_*')) if p.is_file()]
    freeze=dict(before_any_benchmark=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=files,binary=pin(G/'solver'),build=pin(R/'BUILD1092.json'),pins=pin(R/'PINS1092.json'),reservations=pin(R/'RESERVATIONS1092.json'),controls=[pin(R/(name+'.json')) for name in ['ORACLES1092','FULL_CONTROLS1092','CONTROL_COMPARISON1092','BANK_PARTITION_CONTROLS1092']],pilot=plan,
        model='Frozen1088 TRANSPORT_MATCH, unchanged constraints and root origin cubes; BANKFIRST changes order only; membership decisions exhaustively split the same legal bank layouts.',
        branching='initial naming MRV, X/Y bank membership by constrained-edge site use, readers MRV, then queried action images',
        bank_lookahead=False,workers=1,library_threads=1,pilot_pass='At least1/2 failing cubes recovers with exact re-encryption AND KL_plant0 regression recovers.',
        stage2=dict(plants=4,law='964 public word-window/context3 repaired source,867 key sampler, affine naming',seeds=[1092101000+i for i in range(4)],key_seeds=[1092201000+i for i in range(4)],naming_seeds=[1092111000+i for i in range(4)],KL_true_cap=480,KL_wrong_cap=180,K_true_cap=240,pass_rule='>=3/4 exact or98%+equivalent true cubes and>=3/4 wrong-origin UNSAT'),
        ladder=dict(rungs=['P4','P2','P1'],lengths={'P4':[96,96,96,20,36,20,80,80,80],'P2':[48,48,48,10,18,10,40,40,40],'P1':[24,24,24,5,9,5,20,20,20]},cap_seconds=450,stop='first rung with0recoveries',wrong_crib='one other-book call at each reached rung; no key that re-encrypts crib'),
        scope='Synthetic only, no owner gate credit or Eye access. No live M69 tree access or slot submission.')
    write(R/'BANKFIRST1092.json',freeze)
    clock('stage1_frozen',binary=freeze['binary']['sha256'])
    rows=[]
    for row in plan:
        assert clock('stage1_before_pilot_call',name=row['name'])<55*60-245
        p=read(ROOT/row['input']['path']);assert sha(ROOT/row['input']['path'])==row['input']['sha256']
        z,s=call(p,row['name'],row['cap_seconds'],'pilot');r=grade(p,z,s,ROOT/row['answer']);r['role']=row['role'];rows.append(r)
        write(R/'PILOT_CHECKPOINT1092.json',dict(rows=rows))
        clock('stage1_pilot_call_checkpoint',name=row['name'],status=r['status'],seconds=r['seconds'],anatomy=r['anatomy'])
    passed=any(r['role']=='failing' and r['status']=='RECOVERED' for r in rows) and all(r['status']=='RECOVERED' for r in rows if r['role']=='regression')
    write(R/'PILOT1092.json',dict(passed=passed,verdict='BANKFIRST_PASSES' if passed else 'BANKFIRST_WEAK',rows=rows,stage2_authorized=passed))
    clock('stage1_checkpoint',passed=passed,next_stage=2 if passed else 5)
if __name__=='__main__':main()
