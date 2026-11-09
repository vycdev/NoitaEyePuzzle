"""Fresh synthetic cap screen and longer-cap puzzle calibration, frozen first."""
from cr1235_common import *
from cr1235_runtime import Native,fullcrib
from cr1235_model import config,draw,encode,replay,legal,result_key,check
from cr1235_sources import source_packet
from cr1235_prefilter import prefilter
defs(ROOT/'scripts/m104_1193_bank.py',{'errors','history_collisions','segment_shuffle'},globals())

def adapter_audit():
    tests=[]
    for name,names in [('model',{'config','draw','legal','T','encode','replay','result_key','check'}),('runtime',{'vec','rows','serialize','fullcrib','Native'}),('prefilter',{'prefilter'}),('sources',{'Corpus','source_packet'})]:
        old=ast.parse((ROOT/f'scripts/cj1220_{name}.py').read_text());new=ast.parse((ROOT/f'scripts/cr1235_{name}.py').read_text())
        def grab(t):return {n.name:ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names}
        a=grab(old);b=grab(new)
        if name=='sources':a={k:v.replace("results/cribjob_1218_20261109/SOURCES1218.json","SOURCES1235.json") for k,v in a.items()}
        for n in names:
            if name=='sources'and n=='Corpus':
                # Only the receipt location changes; all source sampling code is identical.
                aa=next(n for n in old.body if isinstance(n,ast.ClassDef)and n.name=='Corpus');bb=next(n for n in new.body if isinstance(n,ast.ClassDef)and n.name=='Corpus')
                sa=ast.unparse(aa).replace("ROOT / 'results/cribjob_1218_20261109/SOURCES1218.json'","R / 'SOURCES1235.json'");assert sa==ast.unparse(bb)
            else:assert a[n]==b[n],(name,n)
        tests.append(dict(module=name,functions=sorted(names),same_scientific_functions=True))
    cfg=config(6);assert cfg==read(ROOT/'results/cribjob2_1220_20261109/PILOT_FREEZE1220.json')['model']
    dump('ADAPTER_AUDIT1235',dict(utc=utc(),status='PASS',rows=tests,model_byte_identical_after_canonical_JSON=True,no_scientific_settings_changed=True))

def freeze():
    setup();clock('stage1_freeze');pushed('RESERVATIONS1235');adapter_audit()
    f=dict(utc=utc(),status='FROZEN_BEFORE_PLANTS',model=config(6),decoder=pin(ROOT/'generated/cd1186/cd1186_solver'),sources=pin(R/'SOURCES1235.json'),reservations=pin(R/'RESERVATIONS1235.json'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cr1235_*.py'))],construction='Byte-identical1220 generator and full C12 BANK1193 overwrite: EN non-LETTER; FI LETTER; same TREE/MASK/copied cores, fresh key. One paired segment_shuffle decoy with same body bags/errors/history_collisions conditions.',first_plants=16,extra_if_fewer_than_3_true_caps=16,first_languages=['EN','FI']*8,seeds=list(range(612350000000,612350000032)),decoy_seeds=list(range(612350100000,612350100032)),screen_cap_seconds=120,screen_stage_max_seconds=4200,workers=1,sealing='All screen outputs sealed before any answer grading; same for ladder. Procedural single executor separation, not independent blindness.',screen_success='At least3 true entries CAPPED. If fewer after16, add pairs in seed order, up to16 extra within stage budget. UNSAT true is FAILED_CONTROL.',ladder=dict(cap_seconds=1800,max_true=6,max_decoy=4,selection='First capped true entries in plant order, at most6; first capped decoys in plant order, at most4; prioritize true calls. Drop decoys from the end first if time requires. Full Stage1 capped-true count is the success denominator; no selected subset regrading.',success='POWERED_RECAP iff >=75% of ALL screen capped true entries resolve exact1027/1027 with independent physical legal re-encryption, and no tested decoy has exactSAT+>=98%legal-equivalent recovery or unchanged A27v3 acceptance. Decoy caps UNKNOWN, not rejection. Any unrun true stays unresolved.',job_cap='clip(2*slowest resolved true native seconds,1800,3600)',runtime='At most2 single-thread numerical children, only after runner reports1220ended; stop launch before step deadline minus35minutes. No tuning or answer-driven changes.'),A27_v3_SHA=RULE,Eye_parent_payloads_read=0)
    dump('CAPSCREEN_FREEZE1235',f);checkpoint('stage1 capscreen and capladder freeze before synthetic plants')

def build(start,stop,specs):
    cfg=config(6);bank=[json.loads(s)for s in (ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl').read_text().splitlines()]
    for i in range(start,stop):
        seed=612350000000+i;lang='EN'if i%2==0 else'FI';pt,prov=source_packet(lang,seed)
        candidates=[(j,e)for j,e in enumerate(bank)if(e['persona']=='LETTER')==(lang=='FI')]
        index,e=random.Random(seed+50000).choice(candidates);opening=e['letters'];assert not errors(opening)and not history_collisions(opening)
        for row,s in zip(pt,opening):row[:12]=[ABC.index(c)for c in s]
        assert all(next(t for t,(a,b)in enumerate(zip(pt[u],pt[v]))if a!=b)==k for u,v,k in TREE)
        assert [a==b for a,b in zip(pt[0][:49],pt[1][:49])]==MASK
        key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
        ap=G/f'answers/plant{i}.json';write(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov,seed=seed,language=lang,bank_index=index,entry_id=e['id']))
        ss,tries=segment_shuffle(opening,612350100000+i)
        for kind,text in [('true',opening),('decoy',ss)]:
            t=time.monotonic();pf=prefilter(ct,[[ABC.index(c)for c in row]for row in text]);sec=time.monotonic()-t
            if kind=='true':assert pf['status']=='SURVIVES'
            specs.append(dict(id=f'{kind}_{i:02}',kind=kind,plant=i,language=lang,bank_index=index,entry_id=e['id'],letters=text,config=cfg,ct=ct,crib=fullcrib(text),prefilter=pf,prefilter_seconds=sec))
    write(G/'inputs/screen_specs.json',specs)
    dump('CAPSCREEN_INPUT_SEAL1235',dict(utc=utc(),specs=pin(G/'inputs/screen_specs.json'),plants=stop,calls=len(specs),answers=[pin(G/f'answers/plant{i}.json')for i in range(stop)],Eye_parent_payloads_read=0))
    return specs

def grade(specs,outs,phase):
    from cr1235_readability import score
    rows=[]
    for s in specs:
        o=outs.get(s['id'])
        if o is None:continue
        g=dict(id=s['id'],kind=s['kind'],plant=s['plant'],language=s['language'],status=o['status'],solver_seconds=o.get('seconds'),wall_seconds=o.get('wall_seconds'),output=o.get('output'),resource=o.get('resource'),exact=False,qualifier=False)
        if o['status']=='SAT':
            check(o,s['config'],s['ct']);a=read(G/f'answers/plant{s["plant"]}.json')
            assert replay(a['config'],a['key'],a['sigma'],a['plaintext'])==s['ct']
            correct=sum(x==y for r,q in zip(o['plaintext'],a['plaintext'])for x,y in zip(r,q));eq=legal(s['config'],result_key(o),o['sigma'])and replay(s['config'],result_key(o),o['sigma'],o['plaintext'])==s['ct'];sf=score(o['plaintext'])
            g.update(correct=correct,exact=correct==1027 and eq,independent_reencryption=eq,equivalence_certified=eq,A27_v3=sf,qualifier=eq and(correct>=1007 or bool(sf['accepted_v3'])))
        rows.append(g)
    true=[r for r in rows if r['kind']=='true'];decoy=[r for r in rows if r['kind']=='decoy']
    return dict(utc=utc(),phase=phase,rows=rows,true_statuses=dict(collections.Counter(r['status']for r in true)),decoy_statuses=dict(collections.Counter(r['status']for r in decoy)),true_exact=sum(r['exact']for r in true),decoy_qualifiers=sum(r['qualifier']for r in decoy),failed_control=any(r['status']=='UNSAT'for r in true),caps_are_UNKNOWN=True)

def run_calls(specs,ids,cap,phase,workers,end):
    outs={};active={};todo=list(ids);unrun=[];last=0;path=G/f'{phase}_state.json'
    if path.exists():outs=read(path)['outs'];todo=[i for i in todo if i not in outs]
    byid={s['id']:s for s in specs}
    def save():write(path,dict(outs=outs,remaining=todo,active=list(active),utc=utc()))
    def preflight(tag,outer):
        clock(phase+'_launch');disk(phase+'_launch');assert dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=outer)<end
    try:
        while todo or active:
            while todo and len(active)<workers:
                if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+8:unrun=todo[:];todo.clear();break
                id=todo.pop(0);s=byid[id]
                if s['prefilter']['status']=='UNSAT':outs[id]=dict(status='UNSAT',source='sound_prefilter',seconds=s['prefilter_seconds'],wall_seconds=s['prefilter_seconds']);save();continue
                tag=phase+'_'+id
                # Recover a finished call if the controller was interrupted between
                # its durable resource receipt and the state checkpoint.
                op=G/f'outputs/{tag}.json';rp=G/f'logs/{tag}.resource.json'
                if op.exists()and rp.exists()and read(rp)['reason']=='EXIT':
                    o=read(op)|dict(output=pin(op),resource=pin(rp),wall_seconds=read(rp)['seconds']);check(o,s['config'],s['ct']);outs[id]=o;save();continue
                active[id]=Native(dict(config=s['config'],ct=s['ct'],crib=s['crib']),cap,tag,preflight=preflight)
                save()
            for id,c in list(active.items()):
                if c.poll():
                    assert c.resource['reason']in('EXIT','TIME'),c.resource
                    o=c.output;check(o,byid[id]['config'],byid[id]['ct']);outs[id]=o;del active[id];save()
                    event('CHILDREN1235',c.resource);print(json.dumps(dict(event='done',phase=phase,id=id,status=o['status'],seconds=o.get('seconds'),wall_seconds=o['wall_seconds'])),flush=True)
            if time.monotonic()-last>30:save();disk(phase+'_running',False);last=time.monotonic()
            if active:time.sleep(.5)
    finally:
        for c in active.values():c.stop()
    seal=G/f'outputs/{phase}_seal.json';write(seal,outs)
    dump(phase.upper()+'_OUTPUT_SEAL1235',dict(utc=utc(),outputs=pin(seal),before_answer_grading=True,unrun=unrun))
    return outs,unrun

def screen():
    setup();clock('stage1_screen_start');pushed('CAPSCREEN_FREEZE1235');started=dt.datetime.now(dt.timezone.utc);end=min(started+dt.timedelta(seconds=4200),DEADLINE-dt.timedelta(minutes=120))
    specs=read(G/'inputs/screen_specs.json')if(G/'inputs/screen_specs.json').exists()else build(0,16,[])
    outs,unrun=run_calls(specs,[s['id']for s in specs],120,'capscreen',1,end)
    caps=lambda:sum(outs[s['id']]['status']=='CAPPED'for s in specs if s['kind']=='true'and s['id']in outs)
    while caps()<3 and len(specs)<64 and not unrun and(end-dt.datetime.now(dt.timezone.utc)).total_seconds()>248:
        n=len(specs)//2;specs=build(n,n+1,specs);more,unrun=run_calls(specs,[s['id']for s in specs],120,'capscreen',1,end);outs=more
    g=grade(specs,outs,'CAPSCREEN1235');g.update(started=started.isoformat(),seconds=(dt.datetime.now(dt.timezone.utc)-started).total_seconds(),true_caps=[s['id']for s in specs if s['kind']=='true'and outs.get(s['id'],{}).get('status')=='CAPPED'],decoy_caps=[s['id']for s in specs if s['kind']=='decoy'and outs.get(s['id'],{}).get('status')=='CAPPED'],unrun=unrun)
    g['status']='ENOUGH_CAPS'if len(g['true_caps'])>=3 and not g['failed_control']else'INSUFFICIENT_CAPS'
    dump('CAPSCREEN1235',g);checkpoint('stage1 fresh120second capscreen sealed and graded')

def ladder():
    setup();clock('stage3_ladder_start');assert ' running,'not in job_status('stage3_ladder_start'),'1220_STILL_RUNNING'
    pushed('CAPSCREEN1235');s=read(R/'CAPSCREEN1235.json');specs=read(G/'inputs/screen_specs.json');true=s['true_caps'][:6];decoy=s['decoy_caps'][:4]
    end=DEADLINE-dt.timedelta(minutes=35)
    selected=true+decoy
    dump('CAPLADDER_SELECTION1235',dict(utc=utc(),true=true,decoy=decoy,all_true_cap_denominator=len(s['true_caps']),end=end.isoformat(),cap=1800,frozen_order=True))
    outs,unrun=run_calls(specs,selected,1800,'capladder',2,end)
    g=grade([r for r in specs if r['id']in selected],outs,'CAPLADDER1235');resolved=sum(r['exact']for r in g['rows']if r['kind']=='true');den=len(s['true_caps']);powered=den>=3 and resolved>=math.ceil(.75*den)and not g['failed_control']and g['decoy_qualifiers']==0
    secs=[r['solver_seconds']or r['wall_seconds']for r in g['rows']if r['kind']=='true'and r['exact']]
    g.update(status='POWERED_RECAP'if powered else'UNPOWERED',capped_true_denominator=den,resolved_exact_true=resolved,required=math.ceil(.75*den),selected_true=true,selected_decoys=decoy,unrun=unrun,omitted_true=s['true_caps'][6:],omitted_decoys=s['decoy_caps'][4:],job_cap_seconds=min(3600,max(1800,2*max(secs)))if secs else None)
    dump('CAPLADDER1235',g);checkpoint('stage3 longercap synthetic calibration '+g['status'])

if __name__=='__main__':
    {'freeze':freeze,'screen':screen,'ladder':ladder}[sys.argv[1]]()
