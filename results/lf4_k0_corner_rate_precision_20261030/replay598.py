import run598 as R
import json,subprocess,os,pathlib,hashlib
R.clock('replay_before');g=R.G/'replay';g.mkdir();main=R.G/'main';jobs=json.loads((main/'jobs.json').read_text());trials=[]
for q in jobs:
 if q['trial'] not in trials:trials.append(q['trial'])
trials=trials[:16];subset=[q for q in jobs if q['trial'] in trials];(g/'jobs.json').write_text(json.dumps(subset));
subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(R.D/'worker582.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(R.START.timestamp()+R.LIMIT-1200)],cwd=R.ROOT,check=True,stderr=open(g/'worker.log','w'),env=os.environ)
orig={(q['id'],q['trial']):q for q in R.load(main/'packets.jsonl')};scores={(q['id'],q['trial']):q for q in R.load(main/'scores.jsonl')};packets=R.load(g/'packets.jsonl');n=0
for q in packets:
 key=q['id'],q['trial'];assert q==orig[key];assert R.S.verify(q)==1027;v=R.S.score(q);assert v==scores[key];s=R.slow.count(q['S'],q['H']);assert all(s[k]==v[k] for k in s if k not in ('closures','closure_status'));assert (s['closures']>=69)==(v['closures']>=69) and (s['closure_status']=='UNKNOWN')==(v['closure_status']=='UNKNOWN');n+=1
rebuilt=R.final(list(scores.values()));assert rebuilt==json.loads((R.D/'MAIN_TABLES.json').read_text());R.save('REPLAY.json',dict(blocks=len(trials),languages={'en':sum(t%9<3 for t in trials),'fi':sum(t%9>=3 for t in trials)},carriers=n,characters=1027*n,packet_and_score_canonical_match=True,slow_structure_and_physical_match=True,all_tables_rebuilt=True));R.clock('replay_checkpoint')
