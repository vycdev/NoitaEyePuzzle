from ed1286_common import *

def freeze():
    clock('stage1_freeze_before')
    for src,dest in [('eg1279_detect.cpp','detect.dylib'),('eg1279_oracle.cpp','oracle.dylib')]:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dest)],check=True,timeout=90)
    source=read(R/'SOURCES.json');assert read(R/'ALIAS_CHECK.json')['passed'];corpora(R/'SOURCES.json')
    pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ed1286_*'))]
    dump('PLANT_FREEZE',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(R/'PROTOCOL.json'),code=pins,sources=pin(R/'SOURCES.json'),alias_check=pin(R/'ALIAS_CHECK.json'),target_counts={k:v['cards'] for k,v in read(R/'STAGE0.json')['counts'].items()},detected_background='Only all measured opening equalities. No nominal copy/repair/background truth is supplied.',reference_attempts_per_language=200,missing_reference_rule='All200 draws are reported. If fewer than200 have enough DIRECT common cards for the selected S3 target, the specified200-reference power gate is NOT ESTABLISHED. No replacement draws or conditionally selected reference pool.',stage1_start_utc=next(json.loads(s)['utc'] for s in (R/'CLOCK.jsonl').read_text().splitlines() if json.loads(s)['stage']=='stage1_sources_before')))
    clock('stage1_frozen',pilot=80,reference=400)

def repair(ct,windows,base,stem,cap=120):
    inp=G/'plants'/f'{stem}_repair_in.json';out=G/'plants'/f'{stem}_repair.json';log=G/'plants'/f'{stem}_repair.log'
    write(inp,dict(ciphertext=ct,windows=windows,base=base))
    beg=time.monotonic();timed_out=False
    with log.open('w') as f:
        child=subprocess.Popen([sys.executable,'-B',str(ROOT/'scripts/ed1286_child.py'),str(inp),str(out),str(max(.1,cap-2))],stdout=f,stderr=subprocess.STDOUT,cwd=ROOT)
        try:child.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            timed_out=True;child.terminate()
            try:child.wait(timeout=2)
            except subprocess.TimeoutExpired:child.kill();child.wait(timeout=2)
        finally:
            if child.poll() is None:child.kill();child.wait(timeout=2)
    z=read(out) if out.exists() else dict(status='CAPPED',minimum=None,optimal_sets=[])
    z.update(child_seconds=time.monotonic()-beg,child_returncode=child.returncode,child_timed_out=timed_out,child_reaped=True)
    if child.returncode and not timed_out:raise RuntimeError(log.read_text()[-5000:])
    return z

def one(language,law,index,phase,corpus,cap=120):
    seed=(1286400000000 if phase=='pilot' else 1286600000000 if phase=='reference' else 1286800000000)+(language=='fi')*100000000+index
    stem=f'{phase}_{language}_{law}_{index}'
    solver,answer=packet(law,language,'T',seed,corpus,index%2);verification=roundtrip(solver,answer)
    ct=solver['ciphertext'];g=geometry()['S3']
    oracle=measure(ct,g['windows'],g['fixed_background'],g['edit_cells'])
    ws=[dict(w,id=k) for k,w in enumerate(solver['detected_windows'])]
    base=[[[i,t],[j,t]] for o in solver['openings'] for i,j in [(o['i'],o['j'])] for t in range(o['length'])]
    fit=repair(ct,ws,base,stem,cap)
    detected=None
    if fit['status']=='EXACT' and fit['optimal_sets']:
        detected=measure(ct,ws,base,fit['optimal_sets'][0])
    targets=read(R/'PLANT_FREEZE.json')['target_counts'];samples={}
    for tag,target in targets.items():
        samples[tag]={}
        for mi,(mode,m) in enumerate([('oracle',oracle),('detected',detected)]):
            samples[tag][mode]=sample(m,target,seed+LAWS.index(law)*1000000+mi*100000) if m is not None else dict(available=0,sampled=0,value=None,reason='REPAIR_CAPPED')
    row=dict(phase=phase,language=language,law=law,index=index,seed=seed,book=answer['book'],windows=len(ws),repair_status=fit['status'],repair_minimum=fit['minimum'],repair_seconds=fit['child_seconds'],repair_capped=fit['status']!='EXACT',samples=samples,oracle=dict(eligible_pairs=oracle['eligible_pairs'],cards=oracle['cards'],primary=oracle['primary']),detected={k:detected[k] for k in ('eligible_pairs','cards','primary')} if detected else None,roundtrip=verification)
    write(G/'plants'/f'{stem}.json',dict(solver=solver,answer=answer,repair=fit,oracle=oracle,detected=detected,row=row))
    return row

def summarize(rows):
    spreads=[];powers=[]
    for lang in ('en','fi'):
        for phase,law in [('pilot',l) for l in LAWS]+[('reference','C0nd')]:
            arm=[r for r in rows if r['language']==lang and r['law']==law and r['phase']==phase]
            if not arm:continue
            d=dict(language=lang,law=law,phase=phase,count=len(arm),repair_capped=sum(r['repair_capped'] for r in arm),statistics={})
            for mode in ('oracle','detected'):
                vals=[r['samples']['S3'][mode]['value'] for r in arm];good=[v for v in vals if v is not None]
                d['statistics'][mode]=dict(valid=len(good),missing=len(vals)-len(good),sampled_primary_spread=spread(good),full_primary_spread=spread([r[mode]['primary'] for r in arm if r[mode] and r[mode]['primary'] is not None]),cards_spread=spread([r[mode]['cards'] for r in arm if r[mode]]))
            spreads.append(d)
        refs=[r['samples']['S3']['detected']['value'] for r in rows if r['language']==lang and r['phase']=='reference'];good=[v for v in refs if v is not None]
        threshold=spread(good)[2] if good else None
        plants=[r for r in rows if r['language']==lang and r['phase']=='pilot' and r['law']=='L1249']
        wins=sum(r['samples']['S3']['detected']['value'] is not None and threshold is not None and r['samples']['S3']['detected']['value']>threshold for r in plants)
        powers.append(dict(language=lang,reference_attempts=len(refs),reference_valid=len(good),reference95=threshold,L1249_exceedances=wins,required=8,powered=len(plants)==10 and len(good)>=200 and wins>=8))
    return dict(rows=len(rows),pilot_completed=sum(r['phase']=='pilot' for r in rows),reference_completed=sum(r['phase']=='reference' for r in rows),spreads=spreads,power=powers,powered=all(p['powered'] for p in powers),roundtrips=sum(bool(r['roundtrip']) for r in rows),all_children_reaped=True)

def main():
    clock('stage1_plants_before');f=read(R/'PLANT_FREEZE.json')
    for p in f['code']:assert pin(ROOT/p['path'])==p,'FROZEN_CODE_CHANGED'
    corpus=corpora(R/'SOURCES.json');rows=[]
    started=dt.datetime.fromisoformat(f['stage1_start_utc']);deadline=started+dt.timedelta(seconds=3600)
    jobs=[(lang,law,i,'pilot') for lang in ('en','fi') for law in LAWS for i in range(10)]+[(lang,'C0nd',i,'reference') for i in range(200) for lang in ('en','fi')]
    for k,(lang,law,i,phase) in enumerate(jobs):
        remaining=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if remaining<15:break
        row=one(lang,law,i,phase,corpus,min(120,remaining-5));rows.append(row)
        with (G/'ROWS.jsonl').open('a') as out:out.write(json.dumps(row,allow_nan=False)+'\n')
        if k%10==9:
            dump('PILOT_PROGRESS',summarize(rows));clock('stage1_batch_checkpoint',completed=k+1,phase=phase,law=law,language=lang,last_repair_seconds=round(row['repair_seconds'],3))
    summary=summarize(rows);summary['complete']=len(rows)==len(jobs);summary['incomplete_blocker']=None if summary['complete'] else 'Stage1 60-minute limit reached; unrun cases retained as incomplete, power not established.'
    dump('STAGE1',summary)
    clock('stage1_checkpoint',complete=summary['complete'],power=summary['power'],powered=summary['powered'])
    if not summary['powered']:dump('STAGE2',dict(status='SKIPPED_UNPOWERED',reason='Binding Stage1 power rule did not pass in both languages. No calibrated law rejection or width ceiling.'))
if __name__=='__main__':{'freeze':freeze,'main':main}[sys.argv[1]]()
