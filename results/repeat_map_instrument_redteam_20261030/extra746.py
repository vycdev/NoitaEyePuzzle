"""At most10min, archived-row-only supplemental 2x2. No packet recount."""
from instrument746 import *

def main():
 start=clock('stage3_extra_before');paths={
 'IRREG_R6_3':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/sparse_reader_dose_20261030/generated/main/rows.jsonl'),
 'WF11':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/wf_fresh_run_confinement_20261030/generated/main_rows.jsonl'),
 'PAIR':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/pair_action_null_gate_anatomy_20261030/generated/primitives.jsonl')}
 out={}
 for name,path in paths.items():
  if time.monotonic()-start>600:out[name]={'skipped':'10minute supplemental limit'};continue
  if not path.exists():out[name]={'skipped':'named archived rows absent','path':str(path)};continue
  raw=list(stream(path));assert raw;rs=[]
  for r in raw:
   arm=r.get('id',r.get('role',r.get('arm')));trial=r.get('trial',r.get('block'))
   assert arm is not None and trial is not None,(name,'identity schema',list(r))
   lag=r.get('lag_counts',r.get('lag'));s2=r.get('S2',sum(lag[:32]) if lag is not None else None);assert s2 is not None,(name,'S2 schema',list(r))
   corner=r.get('group_corner',r.get('corner',r.get('C5')))
   if corner is None:
    # Pair-action primitives deliberately omit derived flags. Reduce archived
    # counters only; never rediscover or rescore a packet in this supplement.
    opp=r['opportunities'];joint=all(r[k]>=v for k,v in FLOORS.items()) and r['closure_status']!='UNKNOWN' and r['triangle_failures']==0
    corner=bool(r['doubles']==0 and joint and 45<=s2<=95 and sum(lag[:4])/sum(opp[:4])<=6/144 and sum(lag[4:8])/sum(opp[4:8])>=8/144)
   assert type(corner) is bool,(name,'corner schema',list(r))
   rs.append({'id':arm,'trial':trial,'S2':s2,'band':45<=s2<=95,'group_corner':corner,'language':r.get('language','unknown')})
  roles=sorted(set(r['id'] for r in rs));chosen=[a for a in roles if not a.endswith('_NULL') and a+'_NULL' in roles and (name=='PAIR' or name in a)]
  assert chosen,(name,'no requested role+null',roles)
  result={}
  for arm in chosen:
   pairs=by_pair(rs,arm,arm+'_NULL');cells={}
   for a,b in itertools.product((True,False),repeat=2):cells[f'{"in" if a else "out"},{"in" if b else "out"}']=test_pairs([(x,y) for x,y in pairs if x['band']==a and y['band']==b],'group_corner')
   result[arm]={'common_blocks':len(pairs),'cells':cells,'original_in_null_below45':sum(x['band'] and y['S2']<45 for x,y in pairs),'original_in_null_above95':sum(x['band'] and y['S2']>95 for x,y in pairs)}
  out[name]={'path':str(path),'hash':digest(path),'rows':len(rs),'roles':roles,'tables':result,'scope':'DESCRIPTIVE archived row fields only; no independent recount or control credit for parent study'}
 save('EXTRA_ARCHIVED_BAND_CROSS.json',{'tables':out,'seconds':time.monotonic()-start,'limit_seconds':600,'report_only':True});clock('stage3_extra_checkpoint')
if __name__=='__main__':main()
