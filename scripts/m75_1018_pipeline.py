"""Work-conserving two-native-worker pilot queue, no repeated puzzle calls."""
from m75_1018_search import *
from m75_1018_pilot import grade
def main():
    clock('stage2_pipeline_before',workers=2);am=read(R/'PIPELINE_AMENDMENT1018.json');p=ROOT/am['sentinel']
    assert sha(p)==am['sentinel_sha256'];shutil.move(p,G/'tmp/PIPELINE_STOP_SENTINEL1018.txt')
    am.update(paired_controller_completed_both_children_before_guard=True,no_process_signal_sent=True);write(R/'PIPELINE_AMENDMENT1018.json',am)
    jobs=read(G/'PILOT_JOBS1018.json');rows=read(G/'PILOT_ROWS1018.json');finished={r['name']for r in rows};cache={};tasks=[]
    for r in rows:
        if r['kind']=='baseline':j=jobs[r['job']];cache[digest([j['ct'],j['known'],j['A']])]=r['name']
    priority=['ANCHOR8','ORDER12','AFFINE6','RELAC','COPY','SCATTER']
    order=sorted(range(len(jobs)),key=lambda i:(jobs[i]['tag']=='truth'and jobs[i]['shape']=='O151',priority.index(jobs[i]['proposal'])if jobs[i]['shape']!='O151'else list(IDS)[1:].index(jobs[i]['proposal']),0 if jobs[i]['tag']=='truth'else 1 if jobs[i]['tag']=='wrong'else 2,jobs[i]['plant']))
    for i in order:
        j=jobs[i];name=f'P_{j["proposal"]}_{j["shape"]}_{j["tag"]}_{j["plant"]}';br=None
        if j['tag']=='truth':
            key=digest([j['ct'],j['known'],j['A']])
            if key not in cache:
                br='B_'+name;cache[key]=br
                if br not in finished:tasks.append(dict(kind='baseline',job=i,name=br,baseline=None))
            else:br=cache[key]
        if name not in finished:tasks.append(dict(kind='proposal',job=i,name=name,baseline=br))
    write(G/'PIPELINE_QUEUE1018.json',tasks);active=[];cursor=0;halted=False;last=time.monotonic();seen_max=0
    def charge():
        nonlocal last
        now=time.monotonic()
        if len(active)>1:append(R/'MACHINE_OVERLAP1018.jsonl',dict(overlap_seconds=now-last,native_workers=len(active),controller='pipeline',conservative_observed_interval=True))
        last=now
    def launch(t):
        j=jobs[t['job']];A=j['A'];baseline=t['kind']=='baseline';data=[83,A,9,A,300,10000,0,0,-1,28]
        for d in[list(range(A)),list(range(A)),[0],[0]]:data +=[len(d),*d]
        data +=[-1]*83
        for c,k in zip(j['ct'],j['known']):data +=[len(c),len(k),*c,*k]
        if not baseline:data +=[IDS[j['proposal']],len(j['ties']),*sum((list(x)for x in j['ties']),[])]
        ip=G/'inputs'/(t['name']+'.in');op=G/'outputs'/(t['name']+'.jsonl');assert not ip.exists()and not op.exists(),t['name']
        ip.write_text(' '.join(map(str,data))+'\n');fi=ip.open();fo=op.open('w');started=time.monotonic()
        proc=subprocess.Popen([str(G/('baseline_relation'if baseline else'engine')),str(G/'tables'/f'{A}_M61_A4.actions')],stdin=fi,stdout=fo);fi.close();fo.close()
        append(G/'OWN_CHILD_LIFECYCLE1018.jsonl',dict(event='start',name=t['name'],pid=proc.pid,monotonic=started))
        return dict(**t,proc=proc,start=started,ip=ip,op=op)
    def finish(x):
        j=jobs[x['job']];raw=[json.loads(s)for s in x['op'].read_text().splitlines()];hs=raw[:-1];s=raw[-1];assert len(hs)==s['hits']
        s.update(name=x['name'],A=j['A'],N=83,proposal='BASE'if x['kind']=='baseline'else j['proposal'],cap=300,fault=0,mode=0,rt=28,wall_seconds=time.monotonic()-x['start'],input_sha256=sha(x['ip']),output_sha256=sha(x['op']))
        # Verification runs only after the completed child has freed its slot.
        # With one other native child still active, this remains <=2 workers.
        for h in hs:
            assert encrypt('M61_A4',h['w'],h['q'],h['text'],j['A'])==j['ct']and decode('M61_A4',h['w'],h['q'],j['ct'],j['A'])==h['text']
            assert all(a<0 or a==h['text'][b][t]for b,row in enumerate(j['known'])for t,a in enumerate(row))
            assert predicate(h,s['proposal'],[]if x['kind']=='baseline'else j['ties'])
        append(G/'CALLS1018.jsonl',s)
        r=dict(kind=x['kind'],job=x['job'],**s)
        if x['kind']=='proposal':r.update(baseline=x['baseline'],tag=j['tag'],shape=j['shape'],plant=j['plant'],group=j['group'])
        rows.append(r);write(G/'PILOT_ROWS1018.json',rows)
        append(G/'OWN_CHILD_LIFECYCLE1018.jsonl',dict(event='reaped',name=x['name'],pid=x['proc'].pid,monotonic=time.monotonic()))
        print('pipeline',x['name'],s['status'],s['hits'],s['nodes'],round(s['wall_seconds'],2),'machine',round(machine()/60,2),flush=True)
    while active or cursor<len(tasks):
        charge()
        # Observe completions before launching another native process.
        completed=[]
        for x in active:
            code=x['proc'].poll()
            if code is not None:assert code==0,(x['name'],code);completed.append(x)
            elif time.monotonic()-x['start']>325:
                x['proc'].terminate();x['proc'].wait(timeout=10);raise AssertionError(('OWN_NATIVE_WALL_GUARD',x['name']))
        for x in completed:
            charge();active.remove(x);x['proc'].wait();finish(x)
        while len(active)<2 and cursor<len(tasks)and not halted:
            pending=sum(max(0,330-(time.monotonic()-x['start']))for x in active)
            if elapsed()+330+120>=7200 or machine()+pending+330>=11400:halted=True;break
            charge();active.append(launch(tasks[cursor]));cursor+=1;seen_max=max(seen_max,len(active))
        if halted and not active:break
        time.sleep(1)
    assert not active
    done=sum(r['kind']=='proposal'for r in rows)
    write(R/'PILOT_OUTPUT_SEAL1018.json',dict(rows_sha256=sha(G/'PILOT_ROWS1018.json'),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],sealed_before_answer_read=True,calls=len(rows),jobs_completed=done,total_jobs=len(jobs),time_limit=halted,max_native_workers=seen_max,controller_amendment_sha256=sha(R/'CONTROLLER_AMENDMENT1018.json'),pipeline_amendment_sha256=sha(R/'PIPELINE_AMENDMENT1018.json'),unstarted_tasks=[dict(name=t['name'],job=t['job'],kind=t['kind'])for t in tasks[cursor:]]))
    clock('stage2_pipeline_outputs_sealed',calls=len(rows),jobs_done=done,total_jobs=len(jobs),max_native_workers=seen_max);grade()
if __name__=='__main__':main()
