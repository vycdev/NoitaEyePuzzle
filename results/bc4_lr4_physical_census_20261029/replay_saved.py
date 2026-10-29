from census import *
clock('historical source replay before')
old=json.loads((GEN/'oracle_saved.json').read_text());sel=[next(x for x in old if x['language']==l and x['arm']=='TB3' and not x['control']) for l in ['en','fi']]
p=GEN/'source_saved_trials_v2.json';p.write_text(json.dumps([x['trial'] for x in sel]));dst=GEN/'source_saved_bases_v2.jsonl';node('source_worker.cjs',p,dst)
for a,b in zip(sel,records(dst)):
 assert a['pt']==b['pt'] and {k:v for k,v in a['base'].items() if k not in ('id','H')}==b['key']
 assert [x['out'] for x in a['trace']]==b['S']
save('SOURCE_REPLAY.json',dict(status='PASS',fixtures=2,comparison='full source, base key and ciphertext',trials=[x['trial'] for x in sel],scope='Historical saved EN/FI replay; no new study draws'))
clock('historical source replay checkpoint PASS')
