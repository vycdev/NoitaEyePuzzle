import json,math,pathlib,sys,hashlib,collections,statistics,datetime
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/tc_be3_rate_mixture_20261029'); O=pathlib.Path(__file__).parent
sys.path.insert(0,str(O));import account
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane14/results/lag_shape_redteam_20261029'); import counter
q=account.rows('pilot_packets.jsonl');scores={(x['id'],x['trial']):x for x in account.rows('pilot_scores.jsonl')};pairs=json.loads((O/'PAIRS.json').read_text());tab=json.loads((O/'BIN_ACCOUNTING.json').read_text());summary=json.loads((O/'SUMMARY.json').read_text());err=0
for x in q:
 s=scores[x['id'],x['trial']]; counts,opp=counter.pool(counter.count_packet(x['S'])); assert counts==s['bins'];assert abs(counter.deviance(counts,opp)-s['shape'])<1e-9
 m=counter.stats(counts,opp); ours=pairs[str(x['trial'])][x['id'].lower()]['marginals'];assert all((a is None and b is None) or abs(a-b)<1e-9 for a,b in zip(m,ours))
for b in range(1,6):
 c=collections.Counter();
 for x in tab:
  if x['bin']==b:c[x['event']]+=x['count']
 assert c['gain']-c['loss']==summary['pooled']['mix']['bins'][b-1]-summary['pooled']['base']['bins'][b-1]
for r,g in summary['groups'].items():
 d=[x for x in pairs.values() if x['rate']==int(r)]
 for arm in ('base','mix'):
  assert g[arm]['bins']==[sum(x[arm]['bins'][i] for x in d) for i in range(5)];assert abs(g[arm]['D66_mean']-sum(x[arm]['D66'] for x in d)/len(d))<1e-12
f=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/lag_shape_redteam_20261029/counter.py')
(O/'INDEPENDENT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','step155_counter_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'packets':len(q),'all_64_integer_bins_D66_and_four_marginals':True,'independent_group_bin_reproduction':True},indent=2)+'\n')
