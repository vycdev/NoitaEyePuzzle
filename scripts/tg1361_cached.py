"""Replay the unchanged historical grader with read-only pinned-table caching.

Only np.load of the two sealed language tables is cached. Every historical
function is the original AST; selection, equations and success rules are intact.
"""
import tg1361_grade as t
from tg1361_grade import *

def run():
    clock('cached_replay_before')
    import numpy as np
    original=t.historical
    cache={}
    for lang in ('en','fi'):
        path=G/f'lm_{lang}.npz'
        expected=next(x['copy'] for x in read(R/'SEAL.json')['copies'] if x['copy']['path']==str(path.relative_to(ROOT)))
        assert pin(path)==expected
        with np.load(path) as data:
            cache[str(path)]={k:data[k] for k in data.files}
        for array in cache[str(path)].values():array.flags.writeable=False
    class CachedNumpy:
        def __getattr__(self,name):return getattr(np,name)
        def load(self,path,*args,**kwargs):
            return cache[str(path)] if str(path) in cache else np.load(path,*args,**kwargs)
    def historical_cached():
        ns=original()
        ns['np']=CachedNumpy()
        return ns
    # Match every pre-answer replay decision and scalar, including exact LM and
    # objective checks, before the cached per-segment evaluation is run.
    ns=historical_cached()
    old={x['tag']:x for x in read(R/'PREANSWER_REPLAY.json')['rows']}
    for row in read(R/'SEAL.json')['rows']:
        got=dict(tag=row['tag'],**replay(ns,read(ROOT/row['input']['copy']['path']),read(ROOT/row['output']['copy']['path'])))
        assert got==old[row['tag']]
    write(R/'CACHE_EQUIVALENCE.json',dict(status='PASS',six_selected_replays_identical=True,
          historical_functions_unchanged=True,cached_files=[pin(Path(p)) for p in cache],
          reason='Avoid re-reading the full npz four-gram array at each character; arrays are read-only.',
          checkpoint=clock('cache_equivalence_checkpoint')))
    t.historical=historical_cached
    t.stage1()

if __name__=='__main__':
    if sys.argv[1:]==['--run']:run()
    else:
        clock('cached_replay_launch')
        proc=None;start=time.clock_gettime(time.CLOCK_UPTIME_RAW)
        try:
            with (G/'tmp/cached_replay.log').open('w') as fd:
                proc=subprocess.Popen([PY,'-B',str(Path(__file__)),'--run'],stdout=fd,stderr=subprocess.STDOUT)
                with (R/'CHILDREN.jsonl').open('a') as f:
                    f.write(json.dumps(dict(utc=utc(),event='launch',stage='cached_replay',pid=proc.pid,cap=600))+'\n')
                proc.wait(timeout=600)
        finally:
            if proc is not None:
                if proc.poll() is None:proc.kill()
                proc.wait()
                with (R/'CHILDREN.jsonl').open('a') as f:
                    f.write(json.dumps(dict(utc=utc(),event='reap',stage='cached_replay',pid=proc.pid,returncode=proc.returncode,
                        seconds=time.clock_gettime(time.CLOCK_UPTIME_RAW)-start))+'\n')
        assert proc.returncode==0,(G/'tmp/cached_replay.log').read_text()[-5000:]
        print(json.dumps(dict(stage='cached_replay',status='PASS',clock=clock('cached_replay_reaped'))))
