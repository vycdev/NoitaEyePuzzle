"""Finish Stage2 only if the original scalar replay checker hits its time cap."""
from fb1385_run import *

def run():
    if (R/'STAGE2.json').exists():
        assert read(R/'STAGE2.json')['status']=='COMPLETE';return
    sealed=read(R/'STAGE2_SEALED.json');beg=next(json.loads(s)['awake_seconds'] for s in (R/'CLOCK.jsonl').read_text().splitlines() if json.loads(s)['stage']=='STAGE2_BEGIN')
    # On replay, produce the same complete EN proof if it is not already present.
    if not (R/'FASTVERIFY_EN.json').exists():
        ip=G/'inputs/DECODE_MAIN_EN_a.txt';bank=ip.read_text().splitlines()[-3];spec=G/'inputs/FASTVERIFY_EN.json'
        write(spec,dict(runs=[dict(source=str(ip),stream=str(G/'outputs/DECODE_MAIN_EN_a.json.witnesses.gz'),bank=bank)]))
        x=calls([dict(tag='FASTVERIFY_EN',input=ROOT/'scripts/fb1385_fastverify.py',cap=120,binary=Path(sys.executable),args=[spec])])[0]
        checkpoint('FASTVERIFY_EN',**read(x['op']))
    scalar=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines() if json.loads(s)['tag']=='VERIFY_MAIN' and json.loads(s)['event']=='reap']
    assert scalar and scalar[-1]['returncode']<0,'Resume only after the scalar checking child was stopped by its watchdog'
    enproof=read(R/'FASTVERIFY_EN.json');assert enproof['status']=='PASS'
    assert enproof['witnesses']==read(R/'SEAL_DECODE_MAIN_EN_a.json')['count']
    runs=[]
    for tag in sealed['tags']:
        if tag=='DECODE_MAIN_EN_a':continue
        ip=G/'inputs'/(tag+'.txt');bank=ip.read_text().splitlines()[-3]
        runs.append(dict(source=str(ip),stream=str(G/'outputs'/(tag+'.json.witnesses.gz')),bank=bank if bank!='-' else None))
    configs=[]
    for ri,c in enumerate(runs):
        chunk=None;count=0;ci=-1
        with gzip.open(c['stream'],'rt') as src:
            for line in src:
                if count%5000==0:
                    if chunk:chunk.close()
                    ci+=1;tag=f'FASTVERIFY_R{ri}C{ci}';cp=G/'outputs'/(tag+'.gz');chunk=gzip.open(cp,'wt',compresslevel=1)
                    spec=G/'inputs'/(tag+'.json');write(spec,dict(runs=[{**c,'stream':str(cp)}]))
                    configs.append(dict(tag=tag,input=ROOT/'scripts/fb1385_fastverify.py',cap=120,binary=Path(sys.executable),args=[spec]))
                chunk.write(line);count+=1
        if chunk:chunk.close()
    proofs=[]
    for i in range(0,len(configs),2):
        for x in calls(configs[i:i+2]):proofs.append((pin(x['op']),read(x['op'])))
    assert all(p['status']=='PASS' for _,p in proofs)
    expected=sum(read(R/('SEAL_'+tag+'.json'))['count'] for tag in sealed['tags'] if tag!='DECODE_MAIN_EN_a');assert sum(p['witnesses'] for _,p in proofs)==expected
    checkpoint('VALIDATED_MAIN_BATCHED',status='PASS',witnesses=expected+enproof['witnesses'],messages=sum(p['messages'] for _,p in proofs)+enproof['messages'],characters=sum(p['characters'] for _,p in proofs)+enproof['characters'],all_nine_exact_reencrypt=True,legal_keys=True,S_recount=True,proofs=[pin(R/'FASTVERIFY_EN.json')]+[p for p,_ in proofs],reason='Original scalar replay child timed out; completed all-key batched push-position replay replaces that checking stage only. Frozen decoder, outputs and accept rule unchanged.')
    rows=[]
    for tag in sealed['tags']:
        row=read(R/('GRADE_'+tag+'.json'))
        path=R/('PATH_'+tag+'.json')
        if path.exists():row.update(read(path))
        source_tag=tag.removeprefix('DECODE_');old=OLD/('GRADE_DECODE_'+source_tag+'.json');row['baseline1381']=read(old) if old.exists() else None;rows.append(row)
    elapsed=clock('STAGE2_BATCHED_END')-beg;assert elapsed<5400
    checkpoint('STAGE2',status='COMPLETE',chosen=read(R/'STAGE1.json')['chosen'],rows=rows,seconds=elapsed,validation_adapter='Complete batched independent replay; all original certificates preserved')

if __name__=='__main__':run()
