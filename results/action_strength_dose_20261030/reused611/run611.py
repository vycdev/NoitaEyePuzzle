"""Pre-frozen single-worker pilot/main. Runtime choice precedes pilot aggregation."""
from common599 import *
import study599 as T
from second599 import verify
import sys,statistics,csv,collections

def export(name,ss,n):
 z=T.aggregate(ss,n);save(name.upper()+'_SUMMARY.json',z)
 (D/(name.upper()+'_TABLE.md')).write_text(T.table(z))
 lang={l:T.aggregate([r for r in ss if r['language']==l],n//2,l) for l in ('en','fi')};save(name.upper()+'_LANGUAGES.json',lang)
 (D/(name.upper()+'_LANGUAGE_TABLES.md')).write_text('\n'.join('## '+l+'\n\n'+T.table(lang[l]) for l in ('en','fi')))
 fields=['id','trial','language','book',*T.FLOORS,'joint','six_joint','group_corner','doubles','S2','E8',*[f'occupancy_{s}' for s in T.BINS],'shape_distance','rise_ratio','flatness','b','bc','run13','E1W1_run13','E1W1_mask','max_offsets',*[f'class_{a}_{b}' for a in ('F_fraction','chisq') for b in ('all','b','bc')]]
 with (D/(name.upper()+'_FEATURES.csv')).open('w') as f:w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(ss)
 return z

def stage(name,base,n,cells,freeze):
 left=clock(name+'_before');checkseal(freeze);started=time.monotonic();g=G/name;g.mkdir(exist_ok=False)
 use_ng=json.loads((D/'GUARD_MEASURABLE.json').read_text())['status']=='PASS'
 ts=balanced(base,n);jobs=[dict(id=c,trial=t,stage=name) for t in ts for c in T.REFS+cells+([T.NG] if use_ng else [])];save('generated/'+name+'/jobs.json',jobs)
 node('worker599.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=left)
 qs=T.rows(g/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};ss=[];chars=0
 for i,q in enumerate(qs):
  if q['control']:T.S.null_verify(q,by[q['trial'],q['parent_id']])
  else:chars+=verify(q)
  ss.append(T.score(q))
  if q['id']==T.NG:
   k=q['key'].copy();p=by[q['trial'],'QT_TC6_3'];pk=p['key'].copy();k.pop('id');pk.pop('id');k['guard']=True;assert k==pk and q['source_hash']==p['source_hash'] and q['pt']==p['pt']
  if(i+1)%64==0:clock(name+'_scored_'+str(i+1))
 with (g/'scores.jsonl').open('w') as f:
  for r in ss:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
 elapsed=time.monotonic()-started
 # No aggregate, rank or floor inspection has occurred before this runtime-only choice.
 if name=='pilot':
  remaining=clock('stage3_runtime_before_floor_inspection');per=elapsed/len(qs);rows_per_group=2*(len(T.REFS)+3)+int(use_ng)
  forecasts={str(m):2*per*m*rows_per_group for m in (64,128)}
  chosen=128 if forecasts['128']<=remaining else 64 if forecasts['64']<=remaining else None
  save('MAIN_SIZE_FREEZE.json',dict(status='FROZEN' if chosen else 'UNPOWERED',n=chosen,pilot_elapsed_seconds=elapsed,pilot_rows=len(qs),seconds_per_row=per,doubled_forecasts=forecasts,remaining_research_seconds=remaining,choice_uses_only_runtime=True,worst_case_kept_arms=3,decision_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 z=export(name,ss,n)
 save(name.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,cells=cells,packet_rows=len(qs),originals=len(jobs),nulls=len(qs)-len(jobs),roundtrip_characters=chars,elapsed_seconds=elapsed,files=[pin(g/x) for x in ('jobs.json','packets.jsonl','scores.jsonl','packets.jsonl.IO.json')]))
 clock(name+'_checkpoint');return ss,z

def pilot():
 clock('stage3_before');ss,z=stage('pilot',611100000,16,T.CELLS,'FREEZE.json');ts=balanced(611100000,16);by={(r['id'],r['trial']):r for r in ss};vals=lambda c,f:[by[c,t][f] for t in ts]
 tests=dict(noncommutation=T.exact_flip(vals('K0','noncommuting'),vals('K0_NULL','noncommuting')),planted_effect=T.exact_flip(vals('QT_TC6_3','occupancy_1_4'),vals('K0','occupancy_1_4')))
 size=json.loads((D/'MAIN_SIZE_FREEZE.json').read_text());passed=all(t['exact_two_sided_p']<=.05 for t in tests.values()) and size['n'] is not None
 selection=T.select(z) if passed else None
 save('PILOT_GATE.json',dict(status='PASS' if passed else 'UNPOWERED',tests=tests,main_size=size,selection=selection,needed_group_counts={k:v['needed_groups_observed_effect'] for k,v in tests.items()}))
 if not passed:
  save('VERDICT.json',dict(verdict='UNPOWERED',weights={},needed_group_counts={k:v['needed_groups_observed_effect'] for k,v in tests.items()},main='NOT_RUN_BINDING_GATE'));save('GUARD_VERDICT.json',dict(verdict='NOT_ESTIMATED_BINDING_PILOT_STOP',weights={}))
 else:seal('MAIN_FREEZE.json')
 clock('stage3_checkpoint');print(json.dumps(json.loads((D/'PILOT_GATE.json').read_text()),indent=2))

def main():
 gate=json.loads((D/'PILOT_GATE.json').read_text());assert gate['status']=='PASS';cells=gate['selection']['kept'];n=gate['main_size']['n'];clock('stage4_before')
 ss,z=stage('main',611200000,n,cells,'MAIN_FREEZE.json')
 verdict=T.finish(ss,z,cells) if cells else dict(verdict='DOUBLES_KILL' if all(v=='DOUBLES_KILL' for v in gate['selection']['kills'].values()) else 'FLOOR_KILL',best_cell=None,cells={},weights={})
 verdict['pilot_kills']=gate['selection']['kills'];save('VERDICT.json',verdict);save('GUARD_VERDICT.json',T.guard_report(ss));save('STRUCTURAL_CONTRASTS.json',T.structural_contrasts(ss,cells))
 clock('stage4_checkpoint');print(json.dumps(verdict,indent=2));print(json.dumps(T.guard_report(ss),indent=2))
if __name__=='__main__':{'pilot':pilot,'main':main}[sys.argv[1]]()
