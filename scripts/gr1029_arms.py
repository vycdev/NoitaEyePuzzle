"""Frozen exposed-case arm comparison; evaluator opens truth only after all seals."""
from gr1029_runner import *
def freeze():
 engine=read(R/'ENGINE1029.json');assert engine['status']=='PASS'
 write(R/'ARM_FREEZE1029.json',dict(status='FROZEN_BEFORE_CALLS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),engine=pin(R/'ENGINE1029.json'),binary=engine['binary'],runner=pin(ROOT/'scripts/gr1029_arms.py'),models=[pin(H13/f'generated/models/A{a}_order5.bin')for a in[27,30]],inputs=read(OLD/'PILOT_INPUT_SEAL1025.json')['inputs'],old_outputs_exposed=True,alphabet=[27,27,30,30],cap_seconds_per_call=300,call_order='For each case0..3: Bnull,Bplant,Dnull,Dplant. One serial worker; all16 outputs sealed before evaluator truth comparisons.',B=dict(kind=0,width=engine['beam_width_price'],depth=32,price_seconds=engine['beam_wave_price_seconds'],ranking='FrozenMODELS1013 order5 sum across all bodies; ASCII event-code ties; provably lower-scoring children skipped only after8192 legal children retained.'),D=dict(kind=4,depth=32,search='Complete finite language-ordered limited-discrepancy DFS. Letter options ordered by same order5 increment then letter. Best option costs0; every non-best costs1. Bands0 through number_of_events. Legality at every child; no fixed-width beam. A cap remains UNKNOWN; empty requires every band complete and zero full-depth leaves.'),selection='Compare largest verified true logical-event prefix, summarized by its minimum letters across9bodies. Arm wins a plant if this uniform depth is strictly greater. Pick more wins. Tie: fewer surviving null prefixes at uniform depth8, with unfinished or unvisited depth scored unbounded (never zero). Exact tie chooses B. D rank/frontier means unique legality-verified visited prefixes at same event depth, not an exhaustively enumerated breadth frontier; this distinction is retained in reporting.',stop_rule='If neither arm reaches strictly more than8letters/body in at least2of4exposed plants, stop before any fresh power plant.',sealing='Procedural separation by one executor, not OS-enforced or independent human blindness. No answers passed to a search process.'))

def execute():
 f=read(R/'ARM_FREEZE1029.json');assert f['status']=='FROZEN_BEFORE_CALLS'and sha(f['binary']['path'])==f['binary']['sha256']
 calls=[];clock('stage2_start')
 for i in range(4):
  for arm,kind in [('B',0),('D',4)]:
   for variant in ['null','plant']:
    d=read(OG/f'inputs/pilot_{i}_{variant}.json');rows,call=run(f'arm_{arm}_{i}_{variant}',d,kind=kind,width=f['B']['width'],depth=32,cap=300,binary=Path(f['binary']['path']))
    calls.append(dict(case=i,arm=arm,variant=variant,call=call));write(G/'ARM_PROGRESS1029.json',calls)
 write(R/'ARM_OUTPUT_SEAL1029.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),records=calls,before_truth_comparison=True,freeze=pin(R/'ARM_FREEZE1029.json')))
 clock('stage2_all_outputs_sealed')

def evaluate():
 sealed=read(R/'ARM_OUTPUT_SEAL1029.json');grades=[];wins={'B':0,'D':0};null_tie={'B':0,'D':0};null_unbounded={'B':False,'D':False}
 for i in range(4):
  ans=read(OG/f'answers/pilot_{i}.json');d=read(OG/f'inputs/pilot_{i}_plant.json');ev=events(d['ct'],32);truth=''.join(chr(97+ans['text'][e['bodies'][0]][e['position']])for e in ev)
  lengths=[[0]*9]
  for e in ev:
   q=lengths[-1][:]
   for j in e['bodies']:q[j]+=1
   lengths.append(q)
  pair={};records=[]
  for arm in ['B','D']:
   by_variant={}
   for variant in ['plant','null']:
    c=next(c for c in sealed['records']if c['case']==i and c['arm']==arm and c['variant']==variant)['call'];assert sha(c['output']['path'])==c['output']['sha256']
    allrows=[json.loads(s)for s in Path(c['output']['path']).read_text().splitlines()];level={};step_rows=[]
    if arm=='B':
     for row in allrows:
      if row['type']!='frontier':continue
      k=row['step']+1;level[k]={p[0]:p[1]for p in row['prefixes']};step_rows.append(dict(events=k,body_depths=lengths[k],uniform_depth=min(lengths[k]),frontier_size=len(level[k]),scope='retained finite beam'))
    else:
     for row in allrows:
      if row['type']!='visit':continue
      k=len(row['code']);level.setdefault(k,{})[row['code']]=row['score']
     for k,v in sorted(level.items()):step_rows.append(dict(events=k,body_depths=lengths[k],uniform_depth=min(lengths[k]),frontier_size=len(v),scope='unique visited legal prefixes; unresolved DFS remains pending on cap'))
    if variant=='plant':
     true_rows=[];deepest=0;first_loss=None
     for row in step_rows:
      k=row['events'];rank=None;order=sorted(level[k],key=lambda c:(-level[k][c],c))
      if truth[:k]in level[k]:rank=order.index(truth[:k])+1;deepest=max(deepest,k)
      elif first_loss is None:first_loss=k
      true_rows.append(dict(**row,true_rank=rank))
     pair[arm]=dict(arm=arm,case=i,A=d['a'],true_events=deepest,true_body_depths=lengths[deepest],true_uniform_depth=min(lengths[deepest]),true_rank=next((r['true_rank']for r in true_rows if r['events']==deepest),None),first_absent_event=first_loss,summary=c['summary'],per_event=true_rows,claim='D describes visited true prefixes and remains incomplete when capped; B describes retained completed waves.')
    by_variant[variant]=dict(summary=c['summary'],per_event=step_rows)
    if variant=='null':
     k8=max(k for k in range(len(lengths))if min(lengths[k])==8)
     if arm=='B'and k8 in level:null_tie[arm]+=len(level[k8])
     elif c['summary']['status']=='EMPTY':pass
     else:null_unbounded[arm]=True
   pair[arm]['null']=by_variant['null'];records.append(pair[arm])
  if pair['B']['true_uniform_depth']>pair['D']['true_uniform_depth']:wins['B']+=1
  if pair['D']['true_uniform_depth']>pair['B']['true_uniform_depth']:wins['D']+=1
  grades.extend(records)
 def tkey(arm):return (null_unbounded[arm],null_tie[arm])
 selected='B'if wins['B']>wins['D']else'D'if wins['D']>wins['B']else min(['B','D'],key=lambda a:(tkey(a),a))
 counts={a:sum(r['arm']==a and r['true_uniform_depth']>8 for r in grades)for a in['B','D']};admitted=any(c>=2 for c in counts.values())
 write(R/'ARM_SELECTION1029.json',dict(status='PASS_DEPTH'if admitted else'STOP_DEPTH',selected_arm=selected,wins=wins,counts_past8=counts,null_tiebreak=dict(counts=null_tie,unbounded=null_unbounded),grades=grades,power_pilot_admitted=admitted,output_seal=pin(R/'ARM_OUTPUT_SEAL1029.json'),scope='Exposed1025 development cases, not fresh power or owner gate. No body text is a recovered complete message. Caps and finite pruning remain UNKNOWN for family exclusion.',gate_calls=0,eye_calls=0))
 clock('stage2_complete',selected=selected,counts=counts,status='PASS_DEPTH'if admitted else'STOP_DEPTH')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='run':execute();evaluate()
