"""Administrative paired pilot controller; native puzzle settings stay frozen.

Each native process is owned, receives the original input, and is waited/reaped.
Polling sleeps one second. Overlap is conservatively charged from launch until
observed completion. No historical or partial scientific call is repeated.
"""
from m75_1018_search import *
from m75_1018_pilot import grade
def main():
    clock('stage2_paired_before',workers=2);am=read(R/'CONTROLLER_AMENDMENT1018.json');sentinel=ROOT/am['sentinel']
    assert sha(sentinel)==am['sentinel_sha256'];shutil.move(sentinel,G/'tmp/CONTROLLER_STOP_SENTINEL1018.txt')
    am.update(serial_controller_stopped_cleanly_at_input_guard=True,active_call_completed=True,no_process_signal_sent=True,no_answer_read=True,new_order='Shorter shapes, ANCHOR8/ORDER12/AFFINE6/RELAC/COPY/SCATTER; four truths then4wrong+2null per proposal. Then151 companion shapes in original proposal order. Two independent native calls at most; baseline paired with its proposal when both unstarted. All settings, data and grades unchanged.',native_worker_limit=2,conservative_charge='UTC elapsed +120seconds + observed two-native-process interval overlaps',stage2_machine_ceiling_seconds=10080)
    write(R/'CONTROLLER_AMENDMENT1018.json',am)
    jobs=read(G/'PILOT_JOBS1018.json');rows=read(G/'PILOT_ROWS1018.json');cache={};finished={r['job']for r in rows if r['kind']=='proposal'}
    for r in rows:
        if r['kind']=='baseline':
            j=jobs[r['job']];cache[digest([j['ct'],j['known'],j['A']])]=r
    priority=['ANCHOR8','ORDER12','AFFINE6','RELAC','COPY','SCATTER']
    order=sorted(range(len(jobs)),key=lambda i:(jobs[i]['tag']=='truth'and jobs[i]['shape']=='O151',priority.index(jobs[i]['proposal'])if jobs[i]['shape']!='O151'else list(IDS)[1:].index(jobs[i]['proposal']),0 if jobs[i]['tag']=='truth'else 1 if jobs[i]['tag']=='wrong'else 2,jobs[i]['plant']))
    def launch(name,j,baseline=False):
        prop='BASE'if baseline else j['proposal'];A=j['A'];data=[83,A,9,A,300,10000,0,0,-1,28]
        for d in[list(range(A)),list(range(A)),[0],[0]]:data +=[len(d),*d]
        data +=[-1]*83
        for c,k in zip(j['ct'],j['known']):data +=[len(c),len(k),*c,*k]
        if not baseline:data +=[IDS[prop],len(j['ties']),*sum((list(x)for x in j['ties']),[])]
        ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists(),name
        ip.write_text(' '.join(map(str,data))+'\n');fi=ip.open();fo=op.open('w');start=time.monotonic()
        proc=subprocess.Popen([str(G/('baseline_relation'if baseline else'engine')),str(G/'tables'/f'{A}_M61_A4.actions')],stdin=fi,stdout=fo);fi.close();fo.close()
        return dict(proc=proc,start=start,name=name,j=j,baseline=baseline,ip=ip,op=op,end=None)
    def finish(active):
        assert len(active)<=2
        while any(x['end']is None for x in active):
            for x in active:
                if x['end']is not None:continue
                code=x['proc'].poll()
                if code is not None:
                    assert code==0,(x['name'],code);x['end']=time.monotonic();x['proc'].wait()
                elif time.monotonic()-x['start']>325:
                    x['proc'].terminate();x['proc'].wait(timeout=10);raise AssertionError(('OWN_NATIVE_WALL_GUARD',x['name']))
            if any(x['end']is None for x in active):time.sleep(1)
        if len(active)==2:
            seconds=max(0,min(x['end']for x in active)-max(x['start']for x in active))
            append(R/'MACHINE_OVERLAP1018.jsonl',dict(names=[x['name']for x in active],overlap_seconds=seconds,observed_completion_poll_seconds=1,workers=2))
        result=[]
        for x in active:
            j=x['j'];raw=[json.loads(s)for s in x['op'].read_text().splitlines()];hs=raw[:-1];s=raw[-1];assert len(hs)==s['hits']
            s.update(name=x['name'],A=j['A'],N=83,proposal='BASE'if x['baseline']else j['proposal'],cap=300,fault=0,mode=0,rt=28,wall_seconds=x['end']-x['start'],input_sha256=sha(x['ip']),output_sha256=sha(x['op']))
            for h in hs:
                assert encrypt('M61_A4',h['w'],h['q'],h['text'],j['A'])==j['ct']and decode('M61_A4',h['w'],h['q'],j['ct'],j['A'])==h['text']
                assert all(a<0 or a==h['text'][b][t]for b,row in enumerate(j['known'])for t,a in enumerate(row))
                assert predicate(h,s['proposal'],[]if x['baseline']else j['ties'])
            append(G/'CALLS1018.jsonl',s);print('paired',x['name'],s['status'],s['hits'],s['nodes'],round(s['wall_seconds'],2),'machine',round(machine()/60,2),flush=True);result.append(s)
        return result
    halted=False;pending_negative=None
    for i in order:
        if i in finished:continue
        j=jobs[i];name=f'P_{j["proposal"]}_{j["shape"]}_{j["tag"]}_{j["plant"]}'
        required=600 if j['tag']=='truth'and digest([j['ct'],j['known'],j['A']])not in cache else 300
        if elapsed()+300+120>=7200 or machine()+required>=10080:halted=True;break
        active=[];key=digest([j['ct'],j['known'],j['A']]);br=None
        if j['tag']=='truth'and key not in cache:active.append(launch('B_'+name,j,True))
        elif j['tag']=='truth':br=cache[key]
        active.append(launch(name,j));out=finish(active)
        if len(active)==2:
            s=out[0];br=dict(kind='baseline',job=i,**s);rows.append(br);cache[key]=br
        s=out[-1];rows.append(dict(kind='proposal',job=i,baseline=br['name']if br else None,tag=j['tag'],shape=j['shape'],plant=j['plant'],group=j['group'],**s));finished.add(i);write(G/'PILOT_ROWS1018.json',rows)
        if len(finished)%4==0:clock('stage2_paired_progress',completed=len(finished),total=len(jobs),workers=2)
    write(R/'PILOT_OUTPUT_SEAL1018.json',dict(rows_sha256=sha(G/'PILOT_ROWS1018.json'),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],sealed_before_answer_read=True,calls=len(rows),jobs_completed=len(finished),total_jobs=len(jobs),time_limit=halted,controller_amendment_sha256=sha(R/'CONTROLLER_AMENDMENT1018.json')))
    clock('stage2_paired_outputs_sealed',calls=len(rows),jobs_done=len(finished),total_jobs=len(jobs));grade()
if __name__=='__main__':main()
