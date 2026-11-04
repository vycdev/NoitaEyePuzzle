"""Post-seal search anatomy, with no new grower or key-recovery calls."""
from gr1029_common import *
import mmap,struct
assert (R/'ARM_OUTPUT_SEAL1029.json').exists()
clock('anatomy_start')
selection=read(R/'ARM_SELECTION1029.json');seal=read(R/'ARM_OUTPUT_SEAL1029.json');analysis=[]
for case in range(4):
 old=ROOT/'results/marathon76_1025_20261104/generated';d=read(old/f'inputs/pilot_{case}_plant.json');ans=read(old/f'answers/pilot_{case}.json');a=d['a'];events=[];history=[[]for _ in range(9)];contexts=[]
 for pos in range(32):
  groups={}
  for j,row in enumerate(d['ct']):groups.setdefault(tuple(row[:pos+1]),[]).append(j)
  for bodies in groups.values():
   events.append(dict(position=pos,bodies=bodies));contexts.append([v[-4:]for v in history])
   for j in bodies:history[j].append(len(events)-1)
 truth=''.join(chr(97+ans['text'][e['bodies'][0]][e['position']])for e in events)
 with (H13/f'generated/models/A{a}_order5.bin').open('rb')as f:
  model=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
  def increment(parent,letter,step):
   e=events[step];score=0.0
   for j in e['bodies']:
    n=min(5,e['position']+1);ids=contexts[step][j][-(n-1):]if n>1 else[];index=0
    for index_event in ids:index=index*a+ord(parent[index_event])-97
    index=index*a+letter;offset=sum(a**k for k in range(1,n));score+=struct.unpack_from('<f',model,4*(offset+index))[0]
   return score
  bands=[];cost=0;score=0.0
  for step,char in enumerate(truth):
   values=[increment(truth[:step],letter,step)for letter in range(a)];order=sorted(range(a),key=lambda v:(-values[v],v));rank=order.index(ord(char)-97)+1;cost+=rank!=1;score+=values[ord(char)-97]
   bands.append(dict(events=step+1,position=events[step]['position'],bodies=events[step]['bodies'],true_letter_local_rank=rank,required_discrepancy_band=cost,true_score=score))
  for arm in['B','D']:
   grade=next(g for g in selection['grades']if g['case']==case and g['arm']==arm);last=grade['true_events'];row=dict(case=case,arm=arm,A=a,true_events=last,true_depths=grade['true_body_depths'],true_uniform_depth=grade['true_uniform_depth'],last_true_rank=grade['true_rank'],required_band_at_last=bands[last-1]['required_discrepancy_band']if last else 0,next_true_extension=bands[last]if last<len(bands)else None)
   if arm=='B':
    record=next(r for r in seal['records']if r['case']==case and r['arm']==arm and r['variant']=='plant')['call'];frontiers=[]
    for z in map(json.loads,Path(record['output']['path']).read_text().splitlines()):
     if z['type']=='frontier':frontiers.append(z)
    lost=next((z for z in frontiers if truth[:z['step']+1]not in {p[0]for p in z['prefixes']}),None)
    row['first_loss']=None
    if lost is not None:
     step=lost['step'];parents=[['',0.0, a*a]]if step==0 else frontiers[step-1]['prefixes'];truecode=truth[:step+1];target=bands[step]['true_score'];rank=1
     for p in parents:
      for letter in range(a):
       code=p[0]+chr(97+letter);value=p[1]+increment(p[0],letter,step)
       if value>target+1e-9 or(abs(value-target)<=1e-9 and code<truecode):rank+=1
     row['first_loss']=dict(events=step+1,position=lost['position'],bodies=lost['bodies'],true_rank_among_all_language_extensions_before_legality=rank,retained=lost['retained'],legal_rank_lower_bound=lost['retained']+1,reason='True keyword passed every true-prefix check; true parent retained but true child is below the finite retained language frontier. Rank before legality is descriptive; no discarded legal candidates are re-tested.')
   else:
    active=grade['summary']['active_band'];required=bands[last]['required_discrepancy_band']if last<len(bands)else None
    row['active_band']=active;row['completed_band']=grade['summary']['completed_band'];row['reason']='Next true prefix requires a discrepancy band beyond the active capped band.'if required is not None and required>active else'Budget ends within the current language-ordered discrepancy band before the next true branch is visited.'
   analysis.append(row)
  model.close()
write(R/'ANATOMY1029.json',dict(status='POST_SEAL_DESCRIPTIVE_ONLY',rows=analysis,source_score_scope='Frozen order5 scores sum copied prefix letters once per body; not a normalized joint source likelihood. D local rank and required band are computed without changing the order, retrying or regrading a call.',readable_complete_text=False,new_search_calls=0))
clock('anatomy_complete')
