from m78_1038_models import *
from m78_1038_physical import physical,physical_table,recode_physical,uncode_physical
from m78_1038_sources import setup,plant_text
clock('stage2_controls_before')
setup()
write(R/'CONTROL_PROTOCOL1038.json',dict(status='FROZEN_BEFORE_CONTROL_PLANTS',models=KEPT,tiny_sets_per_candidate=12,tiny_seed='1038100000+100*model_index+i',full_truths_per_candidate=4,full_source_seed='1038110000+100*model_index+i',full_key_seed='1038120000+100*model_index+i',table_faults=dict(PAIREJECT=['wrong_transport','inverse_pull','identity_zero','swapped_letters'],GUSSET=['wrong_fold','inverse_pull','identity_zero','swapped_letters'],PAIRDIFF=['inverse_pull','identity_zero','swapped_letters'],RUNSUM=['inverse_pull','identity_zero','swapped_letters']),recoding_faults=['other_recurrence','primer_one','no_body_reset'],sensitive_fault_rule='Enumerate all12frozen tiny fixtures under a fault; choose first whose complete brute root set differs. Require>=2sensitive faults for each table path and>=2for each recoding path. Insensitive faults are disclosed and uncredited.',eye_payload_read=False))
summaries=[];reduced=[];faults=[];truths=[];tables=[];recoding=[]
for mi,m in enumerate(MODELS):
    clock('stage2_build_table',model=m)
    tab=table(m);pt=physical_table(m);assert tab.read_bytes()==pt.read_bytes(),('PHYSICAL_TABLE_MISMATCH',m)
    tables.append(dict(model=m,rows=27**3,table=pin(tab),physical_table=pin(pt),all_rows_agree=True))
    if m=='A4':
        base=ROOT/'results/rule_sweep_1036_20261105/generated/tables/A4_N83_A27_normal.actions'
        if base.exists():assert tab.read_bytes()==base.read_bytes()
        continue
    n,a=7,3;table(m,n,a);physical_table(m,n,a);fixtures=[];tinytext=[]
    for i in range(12):
        rng=random.Random(1038100000+100*mi+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
        text=[[rng.randrange(a)for _ in range(6+j)]for j in range(3)]
        ct=physical(m,n,a,w,q,text=text)[1]
        assert physical(m,n,a,w,q,ct=ct)[0]==text
        if i%4==3:ct[-1][-1]=(ct[-1][-1]+1)%n
        cr=recode(m,text,a);assert cr==recode_physical(m,text,a)and uncode(m,cr,a)==uncode_physical(m,cr,a)==text
        fixtures.append(packet(ct,cr,a,n));tinytext.append(text)
    brute,bc=batch('brute_'+m,m,fixtures,independent=True,brute=True)
    out,rec=batch('tiny_'+m,m,fixtures)
    assert all(b['status']==o['status']=='ROOT_CENSUS'and b['survivor_ids']==o['survivor_ids']for b,o in zip(brute,out))
    reduced.append(dict(model=m,sets=12,brute=bc,census=rec,roots=[b['survivor_ids']for b in brute]))
    muts=read(R/'CONTROL_PROTOCOL1038.json')['table_faults'][m];caught=0
    for mut in muts:
        table(m,n,a,mut);bad,brec=batch('fault_brute_'+m+'_'+mut,m,fixtures,independent=True,brute=True,mutant=mut)
        chosen=next((i for i,(b,g)in enumerate(zip(brute,bad))if b['survivor_ids']!=g['survivor_ids']),None)
        fr=dict(model=m,path='action_table',fault=mut,case=chosen,caught=chosen is not None,brute=brec)
        if chosen is not None:
            got,grec=batch('fault_'+m+'_'+mut,m,[fixtures[chosen]],mutant=mut)
            assert got[0]['survivor_ids']==bad[chosen]['survivor_ids']!=brute[chosen]['survivor_ids']
            fr.update(normal_roots=brute[chosen]['survivor_ids'],fault_roots=got[0]['survivor_ids'],census=grec);caught+=1
        faults.append(fr)
    assert caught>=2,('INSUFFICIENT_SENSITIVE_TABLE_FAULTS',m)
    if m in ['PAIRDIFF','RUNSUM']:
        rcaught=0
        for fault in ['other_recurrence','primer_one','no_body_reset']:
            badpackets=[]
            for p,text in zip(fixtures,tinytext):
                if fault=='other_recurrence':cr=recode('RUNSUM'if m=='PAIRDIFF'else'PAIRDIFF',text,a)
                elif fault=='no_body_reset':
                    flat=recode(m,[sum(text,[])],a)[0];at=0;cr=[]
                    for row in text:cr.append(flat[at:at+len(row)]);at+=len(row)
                else:
                    cr=recode(m,text,a)
                    for row in cr:
                        if m=='PAIRDIFF':row[0]=(row[0]-1)%a
                        else:row[:]=[(v+1)%a for v in row]
                badpackets.append(dict(p,cr=cr))
            bad,brec=batch('recode_brute_'+m+'_'+fault,m,badpackets,independent=True,brute=True)
            chosen=next((i for i,(b,g)in enumerate(zip(brute,bad))if b['survivor_ids']!=g['survivor_ids']),None)
            fr=dict(model=m,path='source_recode',fault=fault,case=chosen,caught=chosen is not None,brute=brec)
            if chosen is not None:
                got,grec=batch('recode_'+m+'_'+fault,m,[badpackets[chosen]])
                assert got[0]['survivor_ids']==bad[chosen]['survivor_ids']!=brute[chosen]['survivor_ids']
                fr.update(normal_roots=brute[chosen]['survivor_ids'],fault_roots=got[0]['survivor_ids'],census=grec);rcaught+=1
            recoding.append(fr)
        assert rcaught>=2,('INSUFFICIENT_SENSITIVE_RECODE_FAULTS',m)
    tests=[];roots=[];answers=[]
    for i in range(4):
        source,meta=plant_text([56600,56601][i%2],27,1038110000+100*mi+i)
        rng=random.Random(1038120000+100*mi+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
        ct=physical(m,83,27,w,q,text=source)[1]
        assert physical(m,83,27,w,q,ct=ct)[0]==source
        assert recode(m,source,27)==recode_physical(m,source,27)
        path=G/f'answers/truth_{m}_{i}.json';write(path,dict(w=w,q=q,text=source,ct=ct,source=meta));answers.append(pin(path));roots.append(27*w[0]+w[1])
        tests.append(packet(ct,crib(m,source)))
    out,rec=batch('truth_'+m,m,tests);ind,irec=batch('truth_ind_'+m,m,tests,independent=True)
    assert all(o['status']==b['status']=='ROOT_CENSUS'and t in o['survivor_ids']and o['survivor_ids']==b['survivor_ids']for t,o,b in zip(roots,out,ind))
    truths.append(dict(model=m,roots=roots,results=out,census=rec,physical=irec,answers=answers,characters=4108))
    summaries.append(dict(model=m,status='PASS',tiny_sets=12,full_truths=4,table_sensitive_faults=caught))
    write(R/'CONTROLS1038.json',dict(status='IN_PROGRESS',summaries=summaries,reduced=reduced,faults=faults,recoding_faults=recoding,truths=truths,tables=tables))
write(R/'CONTROLS1038.json',dict(status='PASS',passing=KEPT,summaries=summaries,reduced=reduced,faults=faults,recoding_faults=recoding,truths=truths,tables=tables,scope='All complete reduced root sets compared with complete-key brute force. Full-size roots are necessary forced-propagation compatibility only. All action rows independently rebuilt in forward physical coordinates. Source recoding independently rebuilt and inverse checked. No unknown-key recovery or owner-gate credit.'))
clock('stage2_controls_complete',models=len(KEPT),tiny_sets=48,supplied_truths=16,eye_payload_read=False)
