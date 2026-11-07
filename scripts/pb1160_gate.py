"""Fresh owner gate controller; one capped plant never skips other plants."""
from pb1160_campaign import call,generate,grade
from pb1160_common import *
from pb1160_model import DESIGNS

def freeze():
    processes('stage3_gate_protocol');clock('stage3_gate_protocol_before');rows=read(R/'LADDER1160.json')['rows'];routes=[]
    for d in DESIGNS:
        for l in ['CO','C12','C24','C49']:
            rs=[r for r in rows if r['host']==d['id'] and r['ladder']==l and r['verdict']=='FULL_POWERED']
            if rs:
                r=sorted(rs,key=lambda r:r['bank_rung']!='R2')[0];routes.append(dict(host=d['id'],bank_rung=r['bank_rung'],ladder=l,gate_kind='CIPHERTEXT_ONLY' if l=='CO' else 'WEAKER_OPENING_CRIB'));break
    for ep in read(R/'PROTOCOL1160.json')['files']+read(R/'PINS1160.json')['files']:assert pin(ROOT/ep['path'])==ep,ep
    runtime=[pin(G/'solver'),pin(G/'independent.dylib'),pin(G/'calibration_lm.npy'),pin(G/'lm27.npy')]
    assert pin(ROOT/'scripts/pb1160_solver.cpp')==read(R/'BUILD1160.json')['source'];assert runtime[0]==read(R/'BUILD1160.json')['binary']
    write(R/'GATE_PROTOCOL1160.json',dict(runtime_pins=runtime,status='FROZEN_BEFORE_GATE_CASE_GENERATION',routes=routes,Lstar_by_host={r['host']:r['ladder'] for r in routes},success_rule=read(R/'PROTOCOL1160.json')['gate'],solver_pins=read(R/'PROTOCOL1160.json')['files'],gate_controller=pin(Path(__file__)),pilot=pin(R/'LADDER1160.json'),budget_seconds=600,deadline_awake_seconds=8700,order='All4plants,case-majorinterleavedhosts;thenall4nulls,case-majorinterleavedhosts. ContinueaftereachCAPPEDplant because>=3/4success permits one failed plant. Only the declared stage deadline can leave later gate cases unrun.',prospective_scheduler_correction='BeforeANYgatecasegeneration: the pilot first-plant-WALL stopping policy must not be applied to a3-of4gate. Separatecontrollerfixesonlygate scheduling. Pilot code, frozen solver/model/source/nulls/600secondbudget/successrule remainunchanged. No gate answers or inputs exist when frozen.'))
    checkpoint('stage3 fresh gate freeze including continue-after-cap scheduling')
    if not routes:
        walls=[r for r in read(R/'PILOT_OUTPUT_SEAL1160.json')['rows'] if r['bank_rung']=='R2' and r['call']['status']=='CAPPED' and r['call'].get('seconds',1e9)<=9000]
        if walls:write(R/'REQUEST_DRAFT_1160_READY.json',dict(status='READY_NOT_SUBMITTED',submitted=False,wall_calls=walls,reason='No opening/ciphertextFULL_POWEREDrung;R2wallwithin10xdeclaredcap.',proposed_next='Stronger conditional bank/dial Hall propagation on fresh synthetic plants.'))
        write(R/'GATE1160.json',dict(rows=[],status='NO_ELIGIBLE_POWERED_RUNG',gate_cases_generated=0,gate_ran=False))

def run():
    processes('stage3_gate');clock('stage3_gate_before');gp=read(R/'GATE_PROTOCOL1160.json');frozen(R/'GATE_PROTOCOL1160.json');seal=read(R/'GATE_INPUT_SEAL1160.json');frozen(R/'GATE_INPUT_SEAL1160.json');deadline=START.timestamp()+8700;rows=[]
    for kind in ['plant','null']:
        for i in range(4):
            for route in gp['routes']:
                d=next(d for d in DESIGNS if d['id']==route['host']);rung=route['bank_rung'];l=route['ladder'];ent=next(e for e in seal['entries'] if e['host']==d['id'] and e['bank_rung']==rung and e['kind']==kind and e['case']==i);row=dict(host=d['id'],bank_rung=rung,ladder=l,kind=kind,case=i);remain=deadline-time.time()
                if remain<12:row['call']=dict(status='UNRUN_STAGE_TIME_LIMIT',external_blocker='Frozen2h25stage deadline')
                else:
                    aux=read(ROOT/ent['aux']['path']) if l!='CO' else {};ct=read(ROOT/ent['input']['path'])['ciphertext'];tag=f'gate_{d["id"]}_{rung}_{l}_{kind}{i}';c=call(d,rung,ct,tag,min(600,remain-3),crib=aux.get(l) if l!='CO' else None,support=l=='CO');row['call']=c;print('gate',d['id'],rung,l,kind,i,c['status'],round(c['seconds'],3),flush=True)
                rows.append(row);write(R/'GATE_PROGRESS1160.json',dict(rows=rows))
    write(R/'GATE_OUTPUT_SEAL1160.json',dict(rows=rows,all_outputs_before_grading=True,continue_after_capped_plants=True));checkpoint('stage3 seal all fresh gate outputs before answer reveal')
if __name__=='__main__':
    if sys.argv[1]=='generate':generate('gate')
    elif sys.argv[1]=='grade':grade('gate')
    else:globals()[sys.argv[1]]()
