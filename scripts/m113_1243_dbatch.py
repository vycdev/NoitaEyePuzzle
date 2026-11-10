"""Single controller for at most two owned, single-thread native children."""
from m113_1243_dcommon import *
import gzip
def batch(d,cases,label,serialize,limit=0,cap=None,keep_deaths=False):
    cap=cap or d['cap_seconds'];ready=[];active=[];done={}
    for i,(name,ct)in enumerate(cases):
        tag=label+'_'+name;ip=G/'inputs'/(tag+'.txt');serialize(ip,d,ct,limit=limit);ready.append(dict(i=i,name=name,tag=tag,ip=ip,op=G/'outputs'/(tag+'.json'),dp=G/'outputs'/(tag+'.deaths.u16'),lp=G/'logs'/(tag+'.log')))
    try:
        while ready or active:
            while ready and len(active)<2 and dt.datetime.now(dt.timezone.utc)<STOP:
                r=ready.pop(0);clock('before:'+r['tag']);disk('before:'+r['tag']);r['out']=r['op'].open('w');r['err']=r['lp'].open('w');cmd=[str(G/d.get('binary','tail_decoder')),str(r['ip'])]+([str(r['dp'])]if keep_deaths else[]);r['child']=subprocess.Popen(cmd,stdout=r['out'],stderr=r['err'],env=os.environ.copy());r['start']=time.monotonic();r['reason']='COMPLETE';active.append(r);event('CHILDREN1243',dict(action='launch',label=r['tag'],pid=r['child'].pid,threads=1))
            for r in active.copy():
                p=r['child']
                if p.poll()is None and(time.monotonic()-r['start']>cap or dt.datetime.now(dt.timezone.utc)>=STOP):r['reason']='CAPPED';p.terminate()
                if p.poll()is not None:
                    p.wait();r['out'].close();r['err'].close();active.remove(r);event('CHILDREN1243',dict(action='reaped',label=r['tag'],pid=p.pid,code=p.returncode,reason=r['reason'],seconds=time.monotonic()-r['start']))
                    rec=dict(status='UNKNOWN',label=r['tag'],reason=r['reason'],seconds=time.monotonic()-r['start'],input=pin(r['ip']),output=pin(r['op']))
                    if p.returncode==0 and r['reason']=='COMPLETE':
                        o=read(r['op']);assert o['visited']==d['count'];rec.update(status='COMPLETE',limit=limit,first=d['first'],count=o['visited'],legal_count=len(o['legal']),seconds=o['seconds'],trace_fnv64=o['trace_fnv64'],death_histogram=o['death_histogram'])
                        if keep_deaths:
                            rawpin=pin(r['dp']);gz=r['dp'].with_suffix('.u16.gz')
                            with r['dp'].open('rb')as src,gzip.open(gz,'wb',compresslevel=1)as dst:shutil.copyfileobj(src,dst,1024*1024)
                            r['dp'].unlink();rec['deaths']=dict(**pin(gz),uncompressed=rawpin,format='gzip little-endian uint16 per key;65535=survivor')
                        else:rec['certificate_storage']='Exact complete integer range, per-cell death histogram, all survivors and FNV64 of every ordered key/death pair; replayable from pinned checker/input. No individual full-search death array is needed.'
                    done[r['i']]=rec;print('BATCH_DONE',r['tag'],rec['status'],rec.get('legal_count'),round(rec['seconds'],3),flush=True)
            if dt.datetime.now(dt.timezone.utc)>=STOP and not active:break
            if active:time.sleep(.25)
        for r in ready:done[r['i']]=dict(status='NOT_RUN_DEADLINE',label=r['tag'])
    finally:
        for r in active:
            p=r['child']
            if p.poll()is None:p.terminate()
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill();p.wait()
            r['out'].close();r['err'].close();event('CHILDREN1243',dict(action='reaped',label=r['tag'],pid=p.pid,code=p.returncode,reason='CONTROLLER_FINALLY'))
    return[done[i]for i in range(len(cases))]
