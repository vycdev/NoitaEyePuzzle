"""Owned native children, exact input serialization and complete key census."""
from m113_1243_dmodels import *
def build():
    setup();clock('native_build');disk('native_build');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m113_1243_tail_core_native.cpp'),'-o',str(G/'decoder')],check=True,env=os.environ.copy())
    dump('NATIVE_BUILD1243',dict(utc=utc(),source=pin(ROOT/'scripts/m113_1243_tail_core_native.cpp'),binary=pin(G/'decoder'),environment={k:os.environ[k]for k in('TMPDIR','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS')},threads=1))
def serialize(path,d,ct,first=None,count=None,limit=0):
    offsets=list(itertools.accumulate([0]+L));pr=sorted(offsets[b]+t for b,t in protected());hp=sorted(offsets[b]+t for b,t in hash_cells());cells=data_cells(d['recipe'])
    path.write_text(' '.join(map(str,[d['recipe'],d['first']if first is None else first,d['count']if count is None else count,limit,len(pr),len(cells),len(hp)]))+'\n'+' '.join(map(str,sum(ct,[])))+'\n'+' '.join(map(str,pr))+'\n'+' '.join(map(str,hp))+'\n'+'\n'.join(f'{b} {t}'for b,t in cells)+'\n')
def census(d,ct,label,limit=0,first=None,count=None,cap=None):
    clock('before:'+label);disk('before:'+label);ip=G/'inputs'/(label+'.txt');op=G/'outputs'/(label+'.json');dp=G/'outputs'/(label+'.deaths.u16');lp=G/'logs'/(label+'.log')
    serialize(ip,d,ct,first,count,limit);start=time.monotonic();cap=cap or d['cap_seconds'];reason='COMPLETE'
    with op.open('w')as out,lp.open('w')as err:
        child=subprocess.Popen([str(G/'decoder'),str(ip),str(dp)],stdout=out,stderr=err,env=os.environ.copy());event('CHILDREN1243',dict(action='launch',label=label,pid=child.pid,threads=1))
        try:
            while child.poll()is None:
                time.sleep(.2)
                if time.monotonic()-start>cap or dt.datetime.now(dt.timezone.utc)>=STOP:
                    reason='CAPPED';child.terminate();break
            try:code=child.wait(timeout=5)
            except subprocess.TimeoutExpired:child.kill();code=child.wait();reason='CAPPED_OWN_KILL'
        finally:
            if child.poll()is None:child.kill();child.wait()
            event('CHILDREN1243',dict(action='reaped',label=label,pid=child.pid,code=child.returncode,reason=reason,seconds=time.monotonic()-start))
    if code or reason!='COMPLETE':return dict(status='UNKNOWN',label=label,reason=reason,seconds=time.monotonic()-start,input=pin(ip),output=pin(op),log=pin(lp))
    obj=read(op);assert obj['visited']==(d['count']if count is None else count)
    return dict(status='COMPLETE',label=label,limit=limit,first=d['first']if first is None else first,count=obj['visited'],legal_count=len(obj['legal']),seconds=obj['seconds'],input=pin(ip),output=pin(op),deaths=pin(dp),trace_fnv64=obj['trace_fnv64'],death_histogram=obj['death_histogram'])
def grade_one(d,ct,candidate):
    p=candidate['plaintext'];key=candidate['key'];ans=decode(d['recipe'],key,ct);assert ans['status']=='LEGAL'and ans['plaintext']==p
    assert encode(d['recipe'],key,p,ct)==ct
    return dict(key=key,characters=len(p),exact_reencryption=True,full_text=''.join(ABC[v]for v in p))
if __name__=='__main__':build()
