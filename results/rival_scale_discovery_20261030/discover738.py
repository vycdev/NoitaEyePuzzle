from core738 import *
from run738 import worker,PYTHON
import shutil,statistics
S555=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/n11_discovery_new_paradigm_20261030')
S732=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/root_tie_scale_audit_20261030')
def copied(src,sub):
    dst=ROOT/sub;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    rows=read('DISCOVERY_INPUT_PINS.json') if (ROOT/'DISCOVERY_INPUT_PINS.json').exists() else []
    rows.append(dict(source=str(src),copy=sub,sha256=digest(src)));save('DISCOVERY_INPUT_PINS.json',rows)
def run(tag,cap,role):
    clock(f'discovery_{role}_{tag}_before');stem=f'{role}_{tag}'
    timing=worker([PYTHON,'-B',str(ROOT/'discovery/worker738.py'),str(tag),stem,str(cap-2)],cap,f'generated/solver/{stem}.log')
    sub=f'generated/solver/{stem}.output.json';path=ROOT/sub
    if not path.exists():
        progress=ROOT/f'generated/solver/{stem}.progress.json'
        out=json.loads(progress.read_text()) if progress.exists() else dict(classes=[],complete=False,costs={},seconds=timing['seconds'],final_status='UNKNOWN')
        out['complete']=False;out['final_status']='UNKNOWN';out['whole_cap_reached']=timing['timeout'];save(sub,out)
    else:out=read(sub)
    if timing['returncode'] and not timing['timeout']:raise RuntimeError((ROOT/f'generated/solver/{stem}.log').read_text()[-5000:])
    row=dict(tag=tag,role=role,classes=len(out['classes']),complete=out['complete'],
        first_class_seconds=min((r['found_seconds'] for r in out['classes']),default=None),
        exhaustion_seconds=out['seconds'] if out['complete'] else None,cap_seconds=cap,
        inclusive_seconds=timing['seconds'],costs=out.get('costs',{}),status='COMPLETE' if out['complete'] else 'UNKNOWN',
        output=sub,sha256=digest(path),timeout=timing['timeout'])
    print(role,tag,row['status'],row['classes'],row['first_class_seconds'],flush=True)
    clock(f'discovery_{role}_{tag}_checkpoint');return row
def grade(row,answer):
    out=read(row['output']);truth=canon(x for b in answer['plaintext'] for x in b);A=answer['key']['a'];L=len(truth);values=[]
    packet=read(f'generated/solver/packet{row["tag"]}.input.json')
    for j,r in enumerate(out['classes']):
        d,pm=alignment(truth,r['plaintext'],A);G=(L-d)/L
        tx=split(r['plaintext'],packet['params']['lengths'])
        assert legal(r['key']) and physical(r['key'],tx)==packet['ciphertext']
        values.append(dict(index=j,changed=d,G=G,found_seconds=r['found_seconds'],plant_class=canon(r['plaintext'])==truth))
    row.update(plant_class_seconds=min((v['found_seconds'] for v in values if v['plant_class']),default=None),
        first_useful_seconds=min((v['found_seconds'] for v in values if v['G']>=.98),default=None),
        best_G=max((v['G'] for v in values),default=0),class_G=values,
        useful_classes=sum(v['G']>=.98 for v in values),characters=L)
    row['after_first_share']=(row['exhaustion_seconds']-row['first_class_seconds'])/row['exhaustion_seconds'] if row['complete'] and row['first_class_seconds'] is not None else None
    row['after_useful_share']=(row['exhaustion_seconds']-row['first_useful_seconds'])/row['exhaustion_seconds'] if row['complete'] and row['first_useful_seconds'] is not None else None
    return row
def main():
    now=clock('stage4_before')
    if now['remaining_seconds']<5700:
        save('STAGE4.json',dict(status='NOT_RUN',label='NOT_RUN',blocker='Less than95minutes remain at Stage4 start',rows=[],checkpoint=now));return
    begin=time.monotonic();pilot=[]
    for tag in (555000000,555000001):
        copied(S555/f'generated/solver/packet{tag}.input.json',f'generated/solver/packet{tag}.input.json')
        pilot.append(run(tag,300,'pilot'))
    save('DISCOVERY_PILOT_SEAL.json',dict(rows=pilot,checkpoint=clock('pilot_outputs_sealed_before_grading')))
    for r in pilot:
        answer=json.loads((S555/f'generated/evaluator/packet{r["tag"]}.answer.json').read_text());grade(r,answer)
    save('DISCOVERY_PILOT.json',dict(rows=pilot))
    if any(r['first_class_seconds'] is None for r in pilot):
        save('STAGE4.json',dict(status='PILOT_STOP',label='NOT_RUN',blocker='At least one saved555 N9 packet had no first class by300s',rows=[],pilot=pilot,checkpoint=clock('stage4_pilot_stop')));return
    # Offline complete-catalogue audit on16 saved N9,A3,m1 packets. They are
    # rerun through the same instrumented P2; original catalogue is independent
    # enumerator732, so both class content and completeness can be compared.
    saved=[r for r in json.loads((S732/'PILOT_ROWS.json').read_text())['rows'] if r['k']==1 and r['complete']][:16]
    assert len(saved)==16;n9=[]
    for oldrow in saved:
        tag=int(oldrow['id']);src=S732/f'generated/packets/{tag}.input.json'
        copied(src,f'generated/solver/packet{tag}.input.json')
        r=run(tag,min(90,max(5,4200-(time.monotonic()-begin)-8*300-30)),'offlineN9')
        # Sealed single replay before loading its saved evaluator/catalogue.
        save(f'generated/solver/offlineN9_{tag}.seal.json',dict(output=r['output'],sha256=r['sha256']))
        answer=json.loads((S732/f'generated/packets/{tag}.answer.json').read_text());grade(r,answer)
        cat=json.loads((S732/f'generated/packets/{tag}.catalogue.json').read_text())
        from fractions import Fraction
        refs={tuple(x['plaintext']) for x in cat['rows'] if Fraction(x['A_weight'])>0}
        got={tuple(x['plaintext']) for x in read(r['output'])['classes']}
        if r['complete']:assert got==refs,(tag,len(got),len(refs))
        true=canon(x for b in answer['plaintext'] for x in b)
        ref_ds=[alignment(true,x,3)[0] for x in refs]
        r.update(saved_catalogue_complete=True,saved_positive_classes=len(refs),saved_useful_classes=sum(50*d<=len(true) for d in ref_ds),
            saved_useful_share=sum(50*d<=len(true) for d in ref_ds)/len(refs),exact_P2_catalogue_match=r['complete'] and got==refs)
        n9.append(r);save('OFFLINE_N9_ROWS.json',dict(rows=n9))
    # Generate all8 fresh N11 inputs at the explicitly requested A3 cell.
    import importlib.util
    spec=importlib.util.spec_from_file_location('factory_c738',ROOT/'discovery/common555.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
    h=c.history();tags=list(range(738400000,738400008))
    for tag in tags:
        p,ct,answer=h.make_case(11,4,tag)
        assert p['a']==3 and p['m']==2
        save(f'generated/solver/packet{tag}.input.json',dict(tag=tag,params=p,ciphertext=ct))
        save(f'generated/evaluator/packet{tag}.answer.json',answer)
    cap=min(475,(4200-(time.monotonic()-begin)-30)/8, (clock('stage4_main_allocation')['remaining_seconds']-1500-30)/8)
    assert cap>=5,'Stage4 time exhausted before N11 main'
    save('N11_INPUT_SEAL.json',dict(tags=tags,cap_seconds=cap,stage_elapsed=time.monotonic()-begin,
        inputs={str(t):digest(ROOT/f'generated/solver/packet{t}.input.json') for t in tags},checkpoint=clock('N11_inputs_sealed')))
    rows=[]
    for tag in tags:
        rows.append(run(tag,cap,'mainN11'));save('N11_UNGRADED_ROWS.json',dict(rows=rows))
    save('N11_OUTPUT_SEAL.json',dict(rows=rows,checkpoint=clock('all_N11_outputs_sealed_before_grading')))
    for r in rows:grade(r,read(f'generated/evaluator/packet{r["tag"]}.answer.json'))
    save('N11_ROWS.json',dict(rows=rows))
    save('STAGE4.json',dict(status='RUN',label=stage4_label(rows,n9),rows=rows,
        useful_packets=sum(r['best_G']>=.98 for r in rows),offline_complete=sum(r['complete'] for r in n9),
        stage_seconds=time.monotonic()-begin,checkpoint=clock('stage4_checkpoint')))
if __name__=='__main__':main()
