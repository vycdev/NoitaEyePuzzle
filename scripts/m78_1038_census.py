"""Frozen nulls-first root counts. No naming, language fit or key outputs."""
from m78_1038_models import *
from m78_1038_nulls import null
def entries():
    f=read(R/'PINS1038.json');p=next(p for p in f['files']if p['path'].endswith('EYE_MENU_A27.json'))
    assert sha(p['path'])==p['sha256'];z=read(p['path']);e=[v for v in z['real']if v['eligible']]+z['D1'];assert len(e)==1534
    return e,p
def freeze():
    clock('stage3_protocol_before');pilot=read(R/'PILOT1038.json');assert pilot['status']=='COMPLETE'
    passing=pilot['passing'];assert passing
    es,menupin=entries();pinned=read(R/'PINS1038.json');threshold=.01/len(passing)
    protocolpaths=[]
    for m in passing:
        menu=[]
        for j,e in enumerate(es):
            cr=[[ALPH.index(c)for c in s]for s in e['prefixes']];assert list(map(len,cr))==SHAPE
            menu.append(dict(entry=j,id=e.get('id',str(j)),natural_prefixes=e['prefixes'],crib=recode(m,cr,27)))
        mp=G/f'MENU_{m}1038.json';write(mp,menu)
        protocol=dict(status='FROZEN_BEFORE_EYE_PAYLOAD',utc=dt.datetime.now(dt.timezone.utc).isoformat(),candidate=m,all_tested_candidates=passing,menu=pin(mp),base_menu=menupin,entry_count=1534,alphabet=ALPH,shape=SHAPE,crib_letters=151,keywords=729,keyword_form='x,k,0,0;x,k in0..26;rootid27*x+k',eye_packet_sha256=pinned['eye_packet_sha256'],cap_seconds_per_entry=30,aggregate_census_minutes=100,absolute_stage3_cutoff_charged_minutes=170,nulls_per_entry=1,null_seeds='1038900000+4*j+i,i=0',null_law='Unchanged pinned1030/959/947/759: lengths,83labels,bodyhistograms,no doubles,36openingforks,detected isomorphblocks/borders,fixed opening/first-divergence positions,>=30changes and>=10percentfreechanges. No redraw or relaxed certificate.',order='Generate all1534matched nulls once; run and seal ALL candidate null counts before ANY candidate Eye counts. Run candidates in frozen kept order. No naming,language score,key output or fitting.',comparison=dict(test='one-sided exact paired discordance binomial (conditional McNemar)',alternative='Eye has more surviving entries than matched nulls',statistic='E=Eye-onlysurvivingentries,N=null-onlysurvivingentries;p=sum(C(E+N,k),k=E..E+N)/2**(E+N),or1 if no discordance',threshold=threshold,signal='p<0.01/number_candidates_tested; sole SIGNAL rule. LOW_POWER retained descriptively and not admitted todecode.',limitations='Overlapping menus and feasibility-conditioned nulls are not independent population observations. Diagnostic for this finite frozen menu, not family evidence.'),recheck='Seed1038920000+candidate_index;20dead Eye and20dead null entries per candidate plus EVERY survivor; independent compiled forward-position checker and separately built physical tables; compare all729rootIDs.',LOW_POWER=next(s['LOW_POWER']for s in pilot['candidates']if s['model']==m),reading_rule='No root is LEGALITY_EMPTY for this opening/model/domain. Root survival is necessary compatibility only, not a complete-key witness. Caps areUNRESOLVED, never dead.',stage4='Only nonLOW_POWER Eye survivors admit4exposedparents at300secondsP1 each. >=3of4owner98percent+exactphysicalequivalence admits one fresh4ENgate with8negatives,reservedbooks,protocol frozen before plants,outputs sealed before answers. Gatepass admits one survivor-onlyEye run,readability beside matchednulls. FreezeREQUEST_DRAFT1038if time insufficient.',implementations=[pin(ROOT/'scripts'/s)for s in ['m78_1038_models.py','m78_1038_physical.py','m78_1038_nulls.py','m78_1038_census.py','cr1033_roots.cpp','cr1033_checker.cpp','cl1030_nulls.py','cl1030_null_kernel.cpp','cl1030_null_detect.cpp']],binaries=[pin(G/'root_engine'),pin(G/'physical_checker')],table=pin(tablepath(m)),physical_table=pin(G/f'tables/PHYSICAL_{m}_N83_A27.actions'),pilot=pin(R/'PILOT1038.json'),prior_all_nine_information='Published959framing/forks/isomorphs;frozen1013/1019menu;1019/1023A4deaths;1030/1031CLdeaths;1033/1034/1036counts/earlybindingwall. No held-outmessage9claim.',unexamined_prediction='Does this frozen candidate retain any root for this transformed or original opening menu, and does paired root-entry survival exceed its matchednulls under the exact frozen test?')
        path=R/f'EYE_PROTOCOL_{m}1038.json';write(path,protocol);protocolpaths.append(pin(path))
    # Pricing uses already exposed synthetic pilot nulls, without Eye access.
    prices=[]
    for m in passing:
        s=next(s for s in pilot['candidates']if s['model']==m);call=next(c for c in s['calls']if c['model']==m)
        avg=call['wall_seconds']/call['packets'];prices.append(dict(model=m,seconds_per_pilot_entry=avg,census_minutes_with_fourfold_margin=avg*1534*2*4/60))
    write(R/'EYE_FREEZE1038.json',dict(status='FROZEN_BEFORE_EYE_PAYLOAD',candidates=passing,protocols=protocolpaths,threshold=threshold,prices=prices,projected_census_minutes=sum(p['census_minutes_with_fourfold_margin']for p in prices),eye_payload_read=False))
    clock('stage3_protocol_frozen',models=passing,threshold=threshold)
def run():
    clock('stage3_before');f=read(R/'EYE_FREEZE1038.json');models=f['candidates'];protocols={}
    for pp in f['protocols']:
        assert sha(pp['path'])==pp['sha256'];p=read(pp['path']);protocols[p['candidate']]=p
        for v in p['implementations']+p['binaries']+[p['table'],p['physical_table'],p['menu']]:assert sha(v['path'])==v['sha256']
    committed=subprocess.check_output(['git','log','-1','--format=%H','--',str(R/'EYE_FREEZE1038.json')],cwd=ROOT,text=True).strip()
    assert committed;subprocess.run(['git','merge-base','--is-ancestor',committed,'origin/main'],cwd=ROOT,check=True)
    write(R/'PROTOCOL_PUBLICATION1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),commit=committed,on_origin_main=True,protocols=f['protocols'],before_Eye_payload=True))
    pp=LANE3/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
    if not pp.exists():pp=ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
    # This is the FIRST Eye payload operation in this task, after publication.
    raw=pp.read_bytes();expected=next(iter(protocols.values()))['eye_packet_sha256'];assert hashlib.sha256(raw).hexdigest()==expected
    (G/'EYE_INPUT1038.json').write_bytes(raw);parent=json.loads(raw)['ciphertext'];assert list(map(len,parent))==L
    write(R/'EYE_ACCESS1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),input=pin(pp),publication=pin(R/'PROTOCOL_PUBLICATION1038.json'),reason='Owner-authorized frozen counts-only opening tests; no naming or language fit',prior_all_nine_information=next(iter(protocols.values()))['prior_all_nine_information'],unexamined_predictions=[dict(candidate=m,prediction=p['unexamined_prediction'])for m,p in protocols.items()]))
    started=time.monotonic();deadline=min(started+100*60,time.monotonic()+max(0,170-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60)*60)
    children=[];certs=[]
    with (G/'EYE_NULLS1038.jsonl').open('w')as out:
        for j in range(1534):
            child,cert=null(parent,1038900000+4*j);children.append(child);certs.append(cert)
            out.write(json.dumps(dict(entry=j,ciphertext=child,certificate=cert),separators=(',',':'))+'\n')
            if j%250==0:clock('stage3_null_build',entries=j)
    write(R/'NULL_INPUT_SEAL1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_census=True,entries=1534,all_certified=all(all(c['checks'].values())for c in certs),minimum_changes=min(c['changed']for c in certs),bulk=pin(G/'EYE_NULLS1038.jsonl')))
    outputs={};calls={};menus={m:read(protocols[m]['menu']['path'])for m in models}
    for kind in ['null','eye']:
        for m in models:
            clock('stage3_census_before',candidate=m,kind=kind)
            packets=[packet(children[e['entry']]if kind=='null'else parent,e['crib'])for e in menus[m]]
            remaining=deadline-time.monotonic()
            if remaining>0:out,call=batch('census_'+m+'_'+kind,m,packets,timeout_seconds=remaining)
            else:out=[];call=None
            outputs[m,kind]=out;calls[m,kind]=call
            complete=[o['status']=='ROOT_CENSUS'and o['words']==729 for o in out]
            assert all(not ok or(o.get('language_evaluations')==o.get('naming_branches')==o.get('key_outputs')==0)for ok,o in zip(complete,out))
            write(R/f'{m}_{kind.upper()}_SEAL1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_Eye_census=kind=='null',returned=len(out),complete=sum(complete),surviving_entries=sum(ok and bool(o['survivor_ids'])for ok,o in zip(complete,out)),output=call['output']if call else None))
            clock('stage3_census_complete',candidate=m,kind=kind,returned=len(out))
        if kind=='null':write(R/'ALL_NULL_COUNTS_SEALED1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_Eye_census=True,seals=[pin(R/f'{m}_NULL_SEAL1038.json')for m in models]))
    summaries=[];rechecks=[]
    for mi,m in enumerate(models):
        records=[]
        for kind in ['null','eye']:
            out=outputs[m,kind]
            for j,e in enumerate(menus[m]):
                o=out[j]if j<len(out)else dict(status='UNRESOLVED',survivor_ids=[],words=0)
                complete=o['status']=='ROOT_CENSUS'and o['words']==729
                records.append(dict(entry=j,id=e['id'],kind=kind,status='COMPLETE'if complete else'UNRESOLVED',roots=o['survivor_ids']if complete else None))
        complete=all(r['status']=='COMPLETE'for r in records)
        ns=[r for r in records if r['kind']=='null'];es=[r for r in records if r['kind']=='eye']
        E=sum(bool(e['roots'])and not n['roots']for e,n in zip(es,ns));N=sum(bool(n['roots'])and not e['roots']for e,n in zip(es,ns))
        numerator=sum(math.comb(E+N,k)for k in range(E,E+N+1))if complete and E+N else 1
        denominator=2**(E+N)if complete and E+N else 1;p=numerator/denominator if complete else None
        cp=R/f'CENSUS_{m}1038.json';write(cp,dict(candidate=m,counts=[[len(r['roots'])if r['roots']is not None else None for r in rows]for rows in [ns,es]],survivors=[r for r in records if r['roots']],unresolved=[r for r in records if r['status']!='COMPLETE']))
        rng=random.Random(1038920000+mi);selected=[]
        for rows in [ns,es]:
            dead=[r for r in rows if r['roots']==[]];selected+=rng.sample(dead,min(20,len(dead)));selected +=[r for r in rows if r['roots']]
        if selected:
            packets=[packet(parent if r['kind']=='eye'else children[r['entry']],menus[m][r['entry']]['crib'])for r in selected]
            out,rec=batch('physical_census_'+m,m,packets,independent=True)
            assert all(o['status']=='ROOT_CENSUS'and o['words']==729 and o['survivor_ids']==r['roots']for o,r in zip(out,selected))
            rechecks.append(dict(candidate=m,status='PASS',dead_eye=sum(r['kind']=='eye'and not r['roots']for r in selected),dead_null=sum(r['kind']=='null'and not r['roots']for r in selected),surviving_entries=sum(bool(r['roots'])for r in selected),selection=[dict(entry=r['entry'],kind=r['kind'])for r in selected],call=rec))
        ea=sum(bool(r['roots'])for r in es);na=sum(bool(r['roots'])for r in ns)
        summaries.append(dict(candidate=m,status='COMPLETE'if complete else'UNRESOLVED',verdict='LEGALITY_EMPTY'if complete and ea==0 else'OPEN'if complete else'UNRESOLVED',eye_surviving_entries=ea,null_surviving_entries=na,eye_surviving_roots=sum(len(r['roots']or[])for r in es),null_surviving_roots=sum(len(r['roots']or[])for r in ns),eye_entries=1534,null_entries=1534,eye_only=E,null_only=N,exact_p_numerator=str(numerator)if complete else None,exact_p_denominator=str(denominator)if complete else None,one_sided_exact_p=p,threshold=f['threshold'],SIGNAL=complete and p<f['threshold'],LOW_POWER=protocols[m]['LOW_POWER'],unresolved=sum(r['status']!='COMPLETE'for r in records),records=pin(cp),calls=[calls[m,k]for k in ['null','eye']if calls[m,k]]))
        write(R/'CENSUS1038.json',dict(status='IN_PROGRESS',candidates=summaries,rechecks=rechecks))
    write(R/'CENSUS1038.json',dict(status='COMPLETE'if all(s['status']=='COMPLETE'for s in summaries)else'UNRESOLVED',candidates=summaries,rechecks=rechecks,nulls_constructed=1534,naming_calls=0,language_evaluations=0,key_outputs=0,scope='Finite frozen menu and root domain only. No surviving root certifies a complete key; no family exclusion. Conditioned nulls have no mixing guarantee.'))
    clock('stage3_complete',summaries=[dict(candidate=s['candidate'],eye=s['eye_surviving_entries'],null=s['null_surviving_entries'],p=s['one_sided_exact_p'],status=s['status'])for s in summaries])
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
