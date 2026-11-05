"""Frozen synthetic pilot. The required narrow deaths test an impossible premise."""
from rd1039_model import *
from rd1039_nulls import null
import shutil
def source_context():
    context=dict(random=random,itertools=itertools,collections=collections,GEN=G,LENGTHS=L,SHAPE=SHAPE)
    tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text())
    context['COPIES']=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in n.targets))
    definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],context)
    return context
def freeze():
    clock('stage2_freeze_before');assert read(R/'CONTROLS1039.json')['status']=='PASS'
    books=[]
    for bid in [56600,56601]:
        p=LANE1/f'results/marathon77_1032_20261104/generated/books/A27_{bid}.txt';books.append(dict(book=bid,source=pin(p)))
    write(R/'PILOT_PROTOCOL1039.json',dict(status='FROZEN_BEFORE_GENERATION',books=books,
          cases=8,nonzero_cases=list(range(4)),zero_cases=list(range(4,8)),
          source_seed='1039200000+j',key_seed='1039210000+j',wrong_seed='1039220000+4*j+i',
          null_seed='1039230000+4*j+i',wrongs_per_parent=4,nulls_per_parent=4,
          source_law='Exact1036/1023English corpus-window equality chains:9bodies,1027letters,36forks,18copied34letterpassages; exposed56600/56601fine. No Eye payload or masks used.',
          offsets='cases0..3 independently uniform1..26 and1..55;cases4..7zero;commonreset',
          model=pin(R/'DOMAIN1039.json'),budget=dict(seconds_per_entry=30,root_reps=729),
          consumer='Quotiented forced propagation only. All nulls first, then wrong openings, then correct openings. Run both narrow and wide on every input. Seal all output files before answer grading.',
          pass_rule=dict(nonzero_narrow_deaths_required=4,nonzero_true_roots_wide_required=4,
                         zero_true_roots_both_required=4,wrong_kill_rate_at_least=.8,null_survival_rate_at_most=.25),
          predetermined_observation='DOMAIN1039proves narrow/wide legality identical. Expect0nonzero narrowdeaths; do not tune model or source to manufacture4.',
          stopping='Any pilot failure blocks Eye census and naming. Wrong/null thresholds additionally markLOW_POWER. No recovery-gate credit.',
          implementations=[pin(ROOT/'scripts'/s) for s in ['rd1039_model.py','rd1039_pilot.py','rd1039_nulls.py','rd1039_roots.cpp','rt1023_sources.py']],
          eye_payload_read=False))
    clock('stage2_pilot_frozen')
def run():
    clock('stage2_pilot_before');f=read(R/'PILOT_PROTOCOL1039.json');assert f['status']=='FROZEN_BEFORE_GENERATION'
    for p in f['implementations']:assert sha(p['path'])==p['sha256']
    for b in f['books']:
        p=b['source'];assert sha(p['path'])==p['sha256'];shutil.copyfile(p['path'],G/f'books/A27_{b["book"]}.txt')
    source=source_context()['plant_text'];jobs=[];sourcepins=[]
    for j in range(8):
        bid=f['books'][j%2]['book'];text,prov=source(bid,27,1039200000+j)
        rng=random.Random(1039210000+j);q=list(range(83));rng.shuffle(q)
        w=[rng.randrange(27),rng.randrange(27),rng.randrange(1,27) if j<4 else 0,rng.randrange(1,56) if j<4 else 0]
        ct=physical(83,27,w,q,text=text)[1];cr=[b[:s] for b,s in zip(text,SHAPE)]
        ans=G/f'answers/pilot{j}.json';write(ans,dict(w=w,q=q,text=text,ct=ct,source=prov))
        sourcepins.append(dict(case=j,book=bid,answer=pin(ans),source_digest=digest(prov)))
        def add(kind,ct,cr,i=None,cert=None):
            name=f'pilot{j}_{kind}'+('' if i is None else str(i));p=G/f'inputs/{name}.json';write(p,packet(ct,cr))
            row=dict(name=name,case=j,kind=kind,index=i,packet=pin(p))
            if cert is not None:
                cp=G/f'inputs/{name}_certificate.json';write(cp,cert);row['certificate']=pin(cp)
            jobs.append(row)
        add('plant',ct,cr)
        for i in range(4):
            wrong,_=source(bid,27,1039220000+4*j+i);wr=[b[:s] for b,s in zip(wrong,SHAPE)];assert wr!=cr
            add('wrong',ct,wr,i)
            child,cert=null(ct,1039230000+4*j+i);assert all(cert['checks'].values())
            add('null',child,cr,i,cert)
    write(R/'PILOT_INPUT_SEAL1039.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),jobs=jobs,sources=sourcepins,
          before_any_census_or_grading=True,blindness='Same executor generated synthetic plants; solver child receives only numeric packets, no answers or source coordinates. Procedural separation, not OS-enforced.'))
    ordered=[j for k in ['null','wrong','plant'] for j in jobs if j['kind']==k]
    narrow=[read(j['packet']['path']) for j in ordered];wide=[]
    for p in narrow:
        z=dict(p);z['domains']=[list(range(27)),list(range(27)),list(range(27)),list(range(56))];wide.append(z)
    no,nc=batch('pilot_narrow',narrow);wo,wc=batch('pilot_wide',wide)
    write(R/'PILOT_OUTPUT_SEAL1039.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
          outputs=[nc['output'],wc['output']],before_answer_grading=True))
    assert all(n['status']==w['status']=='ROOT_CENSUS' and n['words']==w['words']==729
               and n['survivor_ids']==w['survivor_ids']
               and [d[:4] for d in n['first_contradictions']]==[d[:4] for d in w['first_contradictions']]
               for n,w in zip(no,wo))
    cases=[]
    for j in range(8):
        at=next(i for i,r in enumerate(ordered) if r['case']==j and r['kind']=='plant')
        ans=read(G/f'answers/pilot{j}.json');root=27*ans['w'][0]+ans['w'][1]
        cases.append(dict(case=j,nonzero=j<4,offsets=ans['w'][2:],true_root=root,
                          narrow_root_survives=root in no[at]['survivor_ids'],
                          wide_root_survives=root in wo[at]['survivor_ids'],
                          narrow_opening_dies=not no[at]['survivor_ids'],wide_representatives=wo[at]['survivor_ids'],
                          wide_raw_root_count=wo[at]['surviving_raw_roots']))
    ws=[o for j,o in zip(ordered,wo) if j['kind']=='wrong'];ns=[o for j,o in zip(ordered,wo) if j['kind']=='null']
    wrongdead=sum(not o['survivor_ids'] for o in ws);nullalive=sum(bool(o['survivor_ids']) for o in ns)
    nzdead=sum(c['narrow_opening_dies'] for c in cases[:4]);nzwide=sum(c['wide_root_survives'] for c in cases[:4])
    zeroboth=sum(c['narrow_root_survives'] and c['wide_root_survives'] for c in cases[4:])
    low=wrongdead/len(ws)<.8 or nullalive/len(ns)>.25
    passed=nzdead==4 and nzwide==4 and zeroboth==4 and not low
    # Check true coordinates over every physical initial rotation, independently
    # of the P1 quotient, on all eight synthetic parents.
    ip=[]
    for j,c in enumerate(cases):
        p=wide[next(i for i,r in enumerate(ordered) if r['case']==j and r['kind']=='plant')]
        p=dict(p);x,k=divmod(c['true_root'],27);p['domains']=[[x],[k],list(range(27)),list(range(56))];ip.append(p)
    ph,pc=batch('pilot_physical_all_offsets',ip,engine='physical')
    assert all(o['words']==1512 and len(o['survivor_ids'])==1512 for o in ph)
    write(R/'PILOT1039.json',dict(status='PASS' if passed else 'FAIL_REQUIRED_NARROW_DEATH',LOW_POWER=low,
          cases=cases,nonzero_openings_killed_by_narrow=nzdead,nonzero_true_roots_kept_by_wide=nzwide,
          zero_true_roots_kept_by_both=zeroboth,wrong_killed=wrongdead,wrong_total=len(ws),
          null_survivors=nullalive,null_total=len(ns),narrow_wide_equal_entries=len(wo),
          all_first_contradictions_equal=True,calls=[nc,wc],independent_all_offset_check=pc,
          result='Common initial offsets do not widen the free-naming A4 plaintext model. The necessary requested pilot condition fails, so Stage3 is not admitted. This is a completed negative pilot, not a missing-implementation blocker.',
          naming_calls=0,owner_gate_credit=0,eye_payload_read=False))
    clock('stage2_complete',pass_required_narrow_deaths=nzdead,nonzero_wide=nzwide,zero_both=zeroboth,
          wrong_killed=wrongdead,wrong_total=len(ws),null_survivors=nullalive,null_total=len(ns),LOW_POWER=low)
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
