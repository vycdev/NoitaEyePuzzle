"""Conditional p29 development ladder; inaccessible after a Stage0 failure."""
from tz1294_run import *

class TimeLimit(Exception):pass

def require_time(seconds,stage):
    left=12600-clock(stage)
    if left<seconds+300:
        dump('LIMIT',dict(stage=stage,remaining=left,required=seconds,reason='HARD_AWAKE_LIMIT_PLUS_300S_CLOSEOUT_RESERVE'))
        raise TimeLimit(stage)

def batch(tags,cap):
    require_time(cap,'batch_'+ '_'.join(tags));assert len(tags)<=2
    processes=[];records=[]
    try:
        for tag in tags:
            clock('launch_'+tag,solver=True);op=G/'outputs'/(tag+'.json');assert not op.exists()
            fd=(G/'tmp'/(tag+'.log')).open('w');beg=time.monotonic()
            c=subprocess.Popen([PY,'-B',str(ROOT/'scripts/tz1294_run.py'),'solve',tag,str(cap)],stdout=fd,stderr=subprocess.STDOUT)
            processes.append((tag,c,fd,beg));event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,timeout=cap+5))
        for tag,c,fd,beg in processes:
            capped=False
            try:rc=c.wait(timeout=max(.01,cap+5-(time.monotonic()-beg)))
            except subprocess.TimeoutExpired:capped=True;c.kill();rc=c.wait()
            fd.close();op=G/'outputs'/(tag+'.json')
            if not op.exists():write(op,dict(status='CAPPED',reason='OUTER_CAP_OR_CHILD_ERROR',certificate=False,seconds=time.monotonic()-beg))
            row=dict(event='reap',tag=tag,pid=c.pid,returncode=rc,capped=capped,reaped=True,seconds=time.monotonic()-beg,output=pin(op));event('CHILDREN',row);records.append(row)
    finally:
        for _,c,fd,_ in processes:
            if c.poll() is None:c.kill();c.wait()
            fd.close()
    name='SEAL_'+ '_'.join(tags);dump(name,dict(sealed_utc=utc(),rows=records));return name

def grades(tags,sealname):
    seal=read(R/(sealname+'.json'));rows=[]
    for tag,s in zip(tags,seal['rows']):
        assert pin(G/'outputs'/(tag+'.json'))==s['output']
        p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
        rr=grade(p,ans,out);rr.update(tag=tag,seal=sealname)
        if rr['certified'] and not rr['success']:rr['failure_diagnosis']='Ranking failure: legal selected text beats true LM.' if rr['selected_LM']>rr['true_LM'] else 'Search failure: true LM higher.'
        summaries=[]
        for path in sorted((G/'outputs').glob(tag+'.w*.survival.jsonl')):
            curve=[json.loads(s) for s in path.read_text().splitlines()]
            summaries.append(dict(width=int(path.name.split('.w')[1].split('.')[0]),first_loss=next((r for r in curve if not r['true_survives']),None),last=curve[-1] if curve else None,bulk=pin(path)))
        rr['survival']=summaries;rows.append(rr)
    dump('GRADE_'+ '_'.join(tags),dict(graded_utc=utc(),rows=rows,seal=sealname));return rows

def dev(lang,frac):
    tag=f'dev_{lang}_{int(frac*100)}';base=read(G/'inputs'/f'p29_{lang}.json');ans=read(G/'answers'/f'p29_{lang}.json')
    p=dict(base,crib=[[x if t<int(len(rr)*frac) else None for t,x in enumerate(rr)] for rr in ans['plaintext']])
    write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);observer_input(tag);return tag

def null(lang,frac):
    tag=f'null_{lang}_{int(frac*100)}';seed=1294000000000+(0 if lang=='en' else 100)
    bs=[b for b in read(OLD/'SOURCES.json')['books'] if b['language']==lang and b['role']=='plant'];b=bs[0 if lang=='en' else 1]
    assert pin(ROOT/b['body']['path'])==b['body']
    pt,draws=source((ROOT/b['body']['path']).read_text(),seed,True);key,tries=keygen(seed+10**13,29)
    p=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=[[x if t<int(frac*len(rr)) else None for t,x in enumerate(rr)] for rr in pt],language=lang)
    ans=dict(plaintext=pt,key=key,seed=seed,draw_offsets=draws,rejection_attempts=tries,kind='shuffled',book=b['id'])
    write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);return tag

def run():
    assert read(R/'STAGE0.json')['status']=='PASS','MANDATORY_STAGE0_STOP'
    dump('LADDER_PROTOCOL',dict(frozen_utc=utc(),code=pin(ROOT/'scripts/tz1294_ladder.py'),beam_protocol=pin(R/'PROTOCOL.json'),rungs=[.5,.25,.1,0],budgets=dict(known=1200,zero=1800),nulls='Shuffled source letters through same geometry; each language at0 and lowest passing rung.',success='>=1007/1027; legal independent exact9-message replay; every residual equivalent.',gate='Both languages pass some rung below511 known, or any ciphertext-only pass.'))
    rows=[dict(read(R/'POSITIVE.json'),tag='p29_fi_known50',fraction=.5)]
    try:
        for frac in (.5,.25,.1,0):
            clock('stage1_rung_before',fraction=frac)
            langs=['en'] if frac==.5 else ['en','fi'];tags=[dev(lang,frac) for lang in langs]
            seal=batch(tags,1800 if frac==0 else 1200);rr=grades(tags,seal)
            for r in rr:r['fraction']=frac
            rows+=rr;dump('LADDER',dict(status='RUNNING',rows=rows));clock('stage1_rung_checkpoint',fraction=frac)
        lowest={lang:min((r['fraction'] for r in rows if r['language']==lang and r['success']),default=None) for lang in ('en','fi')}
        nullrows=[]
        for frac in sorted({0,*[v for v in lowest.values() if v is not None]}):
            tags=[null(lang,frac) for lang in ('en','fi') if frac==0 or lowest[lang]==frac]
            seal=batch(tags,1800 if frac==0 else 1200);rr=grades(tags,seal)
            for r in rr:r['fraction']=frac;r['null']=True
            nullrows+=rr;dump('NULLS',dict(rows=nullrows));clock('stage1_null_checkpoint',fraction=frac)
        joint=[frac for frac in (.5,.25,.1,0) if all(any(r['language']==lang and r['fraction']==frac and r['success'] for r in rows) for lang in ('en','fi'))]
        gate=any(frac<.5 for frac in joint) or any(r['fraction']==0 and r['success'] for r in rows)
        dump('LADDER',dict(status='COMPLETE',rows=rows,lowest_passing=lowest,joint_passing_rungs=joint,gate=gate,nulls=nullrows));clock('stage1_after',gate=gate)
    except TimeLimit as exc:dump('LADDER',dict(status='TIME_LIMIT',rows=rows,reason=str(exc),fresh_tested=0))

if __name__=='__main__':run()
