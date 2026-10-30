import datetime,hashlib,json,pathlib,sys,time
from route453 import GEN,HERE,build,detect,attach,audit,dump,pin,report
trials=[437100003,437100000,437100004,437100001,437100005,437100002,437100012,437100006]
arms=['WF00','WF11','SF11']
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def seal(name,paths,extra):
 dump(HERE/(name+'.json'),dict(utc=now(),files={str(p.relative_to(HERE)):pin(p) for p in paths},**extra))
if sys.argv[1]=='freeze':
 paths=[HERE/x for x in ['engine453.py','export453.py','source453.cjs','detect453.cjs','route453.py','geometry453.py','run453.py','REHEARSAL.json']]+[GEN/'selectors.json',GEN/'source_all.jsonl']
 seal('FREEZE',paths,dict(scope='Before historical action/ciphertext/score comparison; historical plaintext and scalar selectors exposed. Written conventions are planner-supplied.',pilot_trials=trials[:2],arms=arms))
elif sys.argv[1] in ('pilot','full'):
 mode=sys.argv[1];ts=trials[:2] if mode=='pilot' else trials
 start=time.monotonic(); selections=json.loads((GEN/'selectors.json').read_text()); lookup={(s['id'],s['trial']):s for s in selections}
 sels=[lookup[a,t] for t in ts for a in arms];expected=[(a,t) for t in ts for a in arms]
 rows=build(sels,GEN/(mode+'_physical.json'));dump(GEN/(mode+'_selectors.json'),sels)
 rows=attach(rows,detect(rows,mode)); audit(rows,sels,expected)
 dump(GEN/(mode+'_scored.json'),rows);(GEN/(mode+'_report.md')).write_text(report(rows))
 elapsed=time.monotonic()-start
 seal(mode.upper()+'_SEAL',[GEN/(mode+x) for x in ['_selectors.json','_physical.json','_H.json','_scored.json','_report.md']],dict(records=len(rows),elapsed_seconds=elapsed,forecast_seconds=2*elapsed*24/len(rows)+900,provenance='independent geometry, direct deck and inverse locations, lag recount; shared detector and graph/scalar counter'))
 print(mode,len(rows),'seconds',elapsed,'forecast',2*elapsed*24/len(rows)+900,flush=True)
