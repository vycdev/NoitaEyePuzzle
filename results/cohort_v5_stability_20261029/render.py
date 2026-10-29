import json,collections,math,pathlib,sys,hashlib
root=pathlib.Path('results/cohort_v5_stability_20261029');g=root/'generated';p=g/'main.jsonl';seals=json.load(open(root/'OUTPUT_SEAL.json'));assert hashlib.sha256(p.read_bytes()).hexdigest()==seals['sha256']
stats=collections.defaultdict(lambda:dict(n=0,v3=0,v5=0,fail=collections.Counter(),failed_counts=collections.Counter(),onsets=collections.Counter(),literal_difference=0,discordance=collections.Counter()))
for q in map(json.loads,p.open()):
 s=stats[(q['mode'],q['cohort'])];a=q['result'];s['n']+=1;s['v3']+=a['v3'];s['v5']+=a['v5'];failed=[k for k,v in a['flags'].items() if not v];s['fail'].update(failed);s['failed_counts'][len(failed)]+=1;s['onsets'][a['onset']]+=1;s['literal_difference']+=q['literal_v3']!=a['v3'] or q['literal_v5']!=a['v5'];s['discordance'][(a['v3'],a['v5'])]+=1
out=[]
for (mode,name),s in sorted(stats.items()):
 n=s['n'];assert n==4096
 out.append({'mode':mode,'cohort':name,'n':n,'v3_pass':s['v3'],'v5_pass':s['v5'],'v3_fraction':s['v3']/n,'v5_fraction':s['v5']/n,'v5_minus_v3':(s['v5']-s['v3'])/n,'v3_mc_se':math.sqrt((s['v3']/n)*(1-s['v3']/n)/n),'v5_mc_se':math.sqrt((s['v5']/n)*(1-s['v5']/n)/n),'component_failures':dict(s['fail']),'failed_count_distribution':dict(sorted(s['failed_counts'].items())),'onset_distribution':dict(sorted(s['onsets'].items())),'literal_decision_changes':s['literal_difference']})
(root/'TABLES.json').write_text(json.dumps(out,indent=2)+'\n');print('rendered',len(out))
