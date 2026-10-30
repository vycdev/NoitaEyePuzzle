from core738 import *
import subprocess,statistics,sys
PYTHON='/Users/vycdev/eyeloop/venv/bin/python'
def worker(cmd,cap,log):
    before=time.monotonic();p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    timedout=False
    try:out,err=p.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        timedout=True;p.terminate()
        try:out,err=p.communicate(timeout=3)
        except subprocess.TimeoutExpired:p.kill();out,err=p.communicate()
    (ROOT/log).write_text(out+err)
    return dict(seconds=time.monotonic()-before,timeout=timedout,returncode=p.returncode)
def toy_one(tag,k,arm,stage,cap,n=7):
    clock(f'toy_{tag}_before');cmd=[PYTHON,'-B',str(ROOT/'toy_worker738.py'),str(tag),str(k),arm,stage,str(max(.01,cap-3)),str(n)]
    timing=worker(cmd,cap,f'generated/packets/{tag}.log');path=ROOT/f'generated/packets/{tag}.row.json'
    if path.exists():row=read(str(path.relative_to(ROOT)))
    else:
        row=dict(id=str(tag),N=n,A=4,k=k,arm=arm,stage=stage,complete=False,characters=125*k,rivals=[],G=None,gate_safe=False,
            blocker='per-packet inclusive cap' if timing['timeout'] else 'worker crash',error=(ROOT/f'generated/packets/{tag}.log').read_text()[-2000:])
        if not timing['timeout']:raise RuntimeError(row['error'])
    row.update(inclusive=timing);clock(f'toy_{tag}_checkpoint');print(tag,arm,125*k,row['complete'],len(row['rivals']),round(timing['seconds'],3),flush=True)
    return row
def toys():
    assert read('CONTROL_CHECKLIST.json')['status']=='PASS';clock('stage3_before');begin=time.monotonic();rows=[];tag=738100000
    (ROOT/'generated/packets').mkdir(exist_ok=True)
    for arm in ('SHARED','TAIL'):
        for j in range(8):
            rows.append(toy_one(tag,1,arm,'pilot',60));tag+=1;save('TOY_ROWS.json',dict(rows=rows))
    power=any(row.get('all_legal',{}).get('beyond_root',0)>0 for row in rows)
    if not power:
        save('TOY_STATUS.json',dict(status='PILOT_RATE_TOO_LOW_TO_SCALE',pilot_complete=sum(r['complete'] for r in rows),
            packets=len(rows),reason='No legal beyond-root rival in either125-character pilot; all longer toy cells skipped by task rule.',checkpoint=clock('stage3_toy_checkpoint')));return
    for k in (2,4):
        for arm in ('SHARED','TAIL'):
            for j in range(8):
                rows.append(toy_one(tag,k,arm,'pilot',min(60,3300-(time.monotonic()-begin)-10)));tag+=1;save('TOY_ROWS.json',dict(rows=rows))
    left=3300-(time.monotonic()-begin);remaining=144;maxpilot=max(r['inclusive']['seconds'] for r in rows)
    cap=min(300,max(1,(left-30)/remaining));save('TOY_ALLOCATION.json',dict(pilot_max_seconds=maxpilot,forecast_144_seconds=144*maxpilot,remaining_stage_seconds=left,inclusive_cap=cap,rule='equal remaining stage allocation, maximum300s; no retrospective cap credit'))
    for j in range(24):
        for k in (1,2,4):
            for arm in ('SHARED','TAIL'):
                if time.monotonic()-begin>3300-cap-5:break
                rows.append(toy_one(tag,k,arm,'main',cap));tag+=1;save('TOY_ROWS.json',dict(rows=rows))
    optional=[]
    if 3300-(time.monotonic()-begin)>=1210 and clock('optional_N9_allocation')['remaining_seconds']>=2400:
        for j in range(4):
            optional.append(toy_one(738200000+j,1,'SHARED','optional_N9',300,9));save('OPTIONAL_N9_ROWS.json',dict(rows=optional))
    save('TOY_STATUS.json',dict(status='RUN',optional_N9_attempted=len(optional),checkpoint=clock('stage3_toy_checkpoint')))
def n83():
    clock('stage3_N83_before');assert read('CONTROL_CHECKLIST.json')['status']=='PASS'
    tags=[]
    for language,residues in [('en',[0,1,2]),('fi',[3,4,5,6,7,8])]:
        start=738300000
        group=[t for t in range(start,start+500) if t%9 in residues][:15];tags+=group
    save('generated/n83_jobs.json',tags)
    subprocess.run(['node','--v8-pool-size=1',str(ROOT/'factory738.cjs'),str(ROOT/'generated/n83_jobs.json'),str(ROOT/'generated/n83_sources.json')],check=True)
    from source_bounds import old
    from controls738 import independent_roots
    rows=[]
    for source in read('generated/n83_sources.json'):
        tag=source['tag'];text=source['plaintext'];A=source['key']['a'];p=old.params(83,A);p.update(f=A,m=1)
        for law,key in [('K0_661',source['key']),('EXT_613',old.make_key(p,random.Random(tag+10000)))]:
            clock(f'N83_{tag}_{law}_before');start=time.monotonic();rr=find(key,text)
            expected=independent_roots(key,text[0][0]);observed=[x['letter'] for x in rr if x['kind']=='ROOT'];assert sorted(expected)==sorted(observed)
            packet=dict(tag=tag,law=law,language=source['language'],book=source['book'],key=key,plaintext=text,ciphertext=encode(key,text))
            save(f'generated/n83/{tag}_{law}.json',dict(packet=packet,rivals=rr))
            row=dict(tag=tag,law=law,language=source['language'],A=A,expected_root_count=len(expected),found_root_count=len(observed),
                rivals=[{k:v for k,v in r.items() if k not in ('key','plaintext','H')} for r in rr],seconds=time.monotonic()-start,
                packet_sha256=digest(ROOT/f'generated/n83/{tag}_{law}.json'))
            rows.append(row);save('N83_ROWS.json',dict(rows=rows));clock(f'N83_{tag}_{law}_checkpoint')
            print(tag,law,'root',len(observed),'period2',sum(r['kind']=='PERIOD_TWO' for r in rr),flush=True)
    save('N83_STATUS.json',dict(status='COMPLETE',verdict=finalize(dict(controls=True,finder_power=True,rows=rows)),checkpoint=clock('stage3_N83_checkpoint')))
if __name__=='__main__':globals()[sys.argv[1]]()
