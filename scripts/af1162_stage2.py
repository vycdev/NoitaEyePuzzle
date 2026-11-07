"""Frozen synthetic N0/C24/C12/R ladder with per-rung first-plant wall."""
from af1162_experiment import *
from concurrent.futures import ThreadPoolExecutor
clock('stage2_start')
race=read(R/'CONTROL_RACE1162.json');assert race['status']=='PASS'
encoding=race['winner'];res=read(R/'RESERVATIONS1162.json')
freeze=dict(status='FROZEN_BEFORE_PLANTS',models=list(DESIGNS),rungs=['N0','C24','C12','R'],encoding=encoding,N0='BITSET exact phase factorization, independently compared to unchanged1158consume after known naming inverse',source='Unchanged SOURCESAT1151G_NATfirst16000bookcharacters/4character tiles, fixed uniform legal key and fixed uniform naming; no key redraw',source_books=res['roles'],seeds=res['seeds'],caps=dict(source=420,ladder=600,R_plant0=900,null_build=60,AFFCOORD_plant=600),memory=6*1024**3,workers=2,selection='Original consumer selection; no language or answer optimization',first_plant_wall='Per rung: if plant0 does not recover>=98%with certified equivalence, plant1andboth null tests are UNRUN; next rung still runs. Source/null constructors are shared. First sourceWALLprevents all rungs but never rejects a cipher.',owner_rule='2/2pilot or>=3/4fresh gate recover>=98%with every residual certified equivalent, legal exact all-message reencryption, matched nulls unreadable. A unique plaintext must be exact.',null_law='Unchanged1084strict copy-preserving4cell block shuffle; no truth/output conditioning',seal='Input files contain no evaluator keys/answers except supplied naming atN0or declared opening crib; selected outputs pinned before answer comparison. One executor; no independent/OS blindness claimed.',AFFCOORD='EXACT82trace-replayed algebra then unchangedCP; separate conditional copy hypothesis, not consequence of nonlinear public charts',code=[pin(p) for p in sorted((ROOT/'scripts').glob('af1162_*.py'))])
write(R/'LADDER_FREEZE1162.json',freeze);checkpoint('stage2 freeze ladder before fresh planted source generation')

def design(name):
    sources=[];nulls=[]
    for case in range(2):
        clock(f'stage2_{name}_source{case}_before')
        s=run_source(name,1162100000+case,res['roles']['pilot'][case],f'{name}_plant{case}');sources.append(s)
        if s['status']!='READY':break
        ct=read(ROOT/s['answer']['path'])['ciphertext'];nu=null_build(ct,1162150000+case,f'{name}_plant{case}_nullbuild');nulls.append(nu)
    rungs=[];coord=[]
    for rung in ['N0','C24','C12','R']:
        clock(f'stage2_{name}_{rung}_before');plants=[];nrows=[];grades=[]
        wall=None
        for case in range(2):
            if wall or case>=len(sources) or sources[case]['status']!='READY':
                why=wall or 'Source construction WALL; no common packet';plants.append(unrun(why));nrows.append(unrun(why));grades.append(dict(status='UNRUN',correct=None,total=1027,success=False));continue
            source=sources[case];truth=read(ROOT/source['answer']['path']);cap=900 if rung=='R' and case==0 else 600
            spec=make_spec(name,truth['ciphertext'],rung,truth,cap,encoding)
            row=call('scripts/af1162_decode.py',spec,cap,f'{name}_{rung}_plant{case}');plants.append(row)
            g=grade(source,row);grades.append(g)
            if rung=='N0' and row['result']['status']=='SAT':
                inv=[truth['naming'].index(g) for g in range(83)];canonical=consume(name,[[inv[g] for g in rr] for rr in truth['ciphertext']])
                got=load_result(row);assert canonical['status']=='SAT' and canonical['key']==got['key'] and canonical['plaintext']==got['plaintext']
                g['exact1158factorized_selection_match']=True;g['key_count1158']=canonical['key_count']
            if case==0 and not g['success']:
                wall='First-plant WALL at'+rung+'; next rung remains declared';nrows.append(unrun(wall));continue
            if case<len(nulls) and nulls[case]['result']['status']=='PASS':
                ct=load_result(nulls[case])['ciphertext'];ns=make_spec(name,ct,rung,truth,600,encoding)
                nrows.append(call('scripts/af1162_decode.py',ns,600,f'{name}_{rung}_null{case}'))
            else:nrows.append(unrun('Strict parent-null constructor WALL'))
        unreadable=all(r['result']['status'] in ('UNSAT','CAPPED') or (r['result']['status']=='SAT' and not r['result'].get('A27_v3',{}).get('accepted_v3',False)) for r in nrows)
        powered=all(g['success'] for g in grades) and unreadable and all(r['result']['status']!='UNRUN' for r in nrows)
        rungs.append(dict(rung=rung,plants=plants,nulls=nrows,grades=grades,status='FULL_POWERED' if powered else 'WALL',FULL_POWERED=powered,plant_summary=summarize(plants),null_summary=summarize(nrows),nulls_unreadable=unreadable))
        write(R/f'LADDER_{name}1162.json',dict(design=name,sources=sources,null_builds=nulls,rungs=rungs,AFFCOORD=coord))
    for case in range(2):
        clock(f'stage2_{name}_coord{case}_before')
        if case<len(sources) and sources[case]['status']=='READY':
            ct=read(ROOT/sources[case]['answer']['path'])['ciphertext'];coord.append(call('scripts/af1162_coord_exact.py',dict(ciphertext=ct,seconds=598),600,f'{name}_AFFCOORD_plant{case}',score=False))
        else:coord.append(unrun('No source packet'))
    row=dict(design=name,sources=sources,null_builds=nulls,rungs=rungs,AFFCOORD=coord)
    write(R/f'LADDER_{name}1162.json',row);return row

import af1162_readability as lm
lm.prepare()
with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(design,DESIGNS))
powered={row['design']:[r['rung'] for r in row['rungs'] if r['FULL_POWERED']] for row in rows}
stars={name:next((r for r in ['R','C12','C24','N0'] if r in good),None) for name,good in powered.items()}
common=next((r for r in ['R','C12','C24','N0'] if all(r in v for v in powered.values())),None)
write(R/'LADDER1162.json',dict(rows=rows,L_star=common,L_star_by_design=stars,encoding=encoding))
clock('stage2_complete',L_star=common,L_star_by_design=stars)
checkpoint('stage2 sealed synthetic ladder and affine-coordinate plants')
