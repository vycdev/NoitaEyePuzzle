import json,pathlib,sys
from run651 import D,G,node,dump,clock
from report651 import report,markdown
from audit651 import inspect

def replay(stage,ids):
 clock(stage+'_replay_start');p=G/stage;z=G/(stage+'_replay');z.mkdir(exist_ok=False);jobs=[x for x in json.loads((p/'jobs.json').read_text()) if x['trial'] in ids];dump(z/'jobs.json',jobs)
 from run651 import START,CAP,RESERVE
 node('produce651.cjs',z/'jobs.json',z/'packets.jsonl',START.timestamp()+CAP-RESERVE)
 a=[json.loads(x) for x in (p/'packets.jsonl').read_text().splitlines() if json.loads(x)['trial'] in ids];b=[json.loads(x) for x in (z/'packets.jsonl').read_text().splitlines()];assert a==b and len(b)==len(ids)*7
 rows=[json.loads(x) for x in (p/'rows.jsonl').read_text().splitlines()];n=len(rows)//7;obj=report(rows,n);assert obj==json.loads((D/(stage.upper()+'_SUMMARY.json')).read_text()) and markdown(obj)==(D/(stage.upper()+'_TABLE.md')).read_text()
 dump(D/(stage.upper()+'_REPLAY.json'),{'status':'PASS','regenerated_blocks':len(ids),'regenerated_packets':len(b),'empty_rebuild_json_and_markdown':'byte canonical equality'});clock(stage+'_replay_done')
if __name__=='__main__':
 stage=sys.argv[1]; ids=json.loads((D/'MAIN_AUDIT_FREEZE.json').read_text())['replay_trials'] if stage=='main' else sorted(set(x['trial'] for x in json.loads((G/stage/'jobs.json').read_text())))[:2];replay(stage,ids)
