"""Serial own-child puzzle calls, with monitor retry and self-report fallback."""
from tp1168_common import *
from tp1168_limit import supervise

def child(engine, packet, tag, cap=None):
    cap=float(cap or packet['cap']); ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json'
    assert not op.exists();write(ip,packet)
    for attempt,monitor in enumerate(('libproc','libproc','self_report')):
        log=G/f'tmp/{tag}_{attempt}.log'
        argv=[engine,str(ip),str(op)]
        start=time.monotonic()
        with log.open('w') as stream:
            oldout=os.dup(1);olderr=os.dup(2)
            try:
                sys.stdout.flush();sys.stderr.flush();os.dup2(stream.fileno(),1);os.dup2(stream.fileno(),2)
                rec=supervise(cap,str(ROOT/'scripts/tp1168_worker.py'),argv,5632*2**20,monitor)
            finally:
                os.dup2(oldout,1);os.dup2(olderr,2);os.close(oldout);os.close(olderr)
        rec.update(tag=tag,engine=engine,attempt=attempt,log=pin(log),input=pin(ip),seconds=time.monotonic()-start)
        with (R/'CHILDREN1168.jsonl').open('a') as f:f.write(json.dumps(rec,sort_keys=True)+'\n')
        if rec['reason']!='MONITOR_FAULT':break
    if not op.exists():
        progress=read(str(op)+'.progress.json') if Path(str(op)+'.progress.json').exists() else {}
        resource_abort=any(w in log.read_text().lower() for w in ('out_of_memory','out of memory','memout','max. memory'))
        write(op,dict(status='CAPPED' if rec['reason'] in ('TIME','MEMORY') or resource_abort else 'ERROR',reason='NATIVE_ALLOCATOR_MEMORY' if resource_abort else rec['reason'] or 'PROCESS_EXIT_WITHOUT_OUTPUT',keys=[],progress=progress,seconds=rec['seconds']))
    got=read(op)
    if got['status']=='ERROR' and any(x in got.get('reason','').lower() for x in ('memory','memout')):
        got['status']='CAPPED';write(op,got)
    rec['status']=got['status'];rec['output']=pin(op)
    write(G/f'outputs/{tag}_seal.json',dict(output=pin(op),utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_grading=True))
    print('CALL',tag,engine,got['status'],round(rec['seconds'],3),round(max(rec['peak_rss_bytes'],rec.get('wait4_ru_maxrss_bytes') or 0)/2**20,2),flush=True)
    return got,rec
