"""Run only the pushed, gated menu; compact per-recipe census receipts."""
from cd1089_common import *
from cd1089_driver import waves

def run():
 clock('stage3_run_before');f=read(R/'EYE_FREEZE1089.json')
 waves([(f'eye_{r["recipe"]}',['scripts/cd1089_eye.py','recipe',r['recipe']])for r in f['recipes']])
 summarize()

def summarize():
 f=read(R/'EYE_FREEZE1089.json');rows=[];draft=[]
 for r in f['recipes']:
  p=R/f'EYE_{r["recipe"]}1089.json';x=read(p)if p.exists()else dict(kinds={},calls_count=0,stop='NOT_STARTED',charged_seconds=0)
  summary={}
  for kind,z in x['kinds'].items():
   group='null'if'null'in kind else kind
   q=summary.setdefault(group,dict(calls=0,empty=0,capped=0,legal=0))
   for k,v in z.items():q[k]+=v
  rows.append(dict(recipe=r['recipe'],Lstar=r['shape'],menus=dict(real=r['menu_entries'],decoy=r['menu_entries'],frozen_prefix_each=r['prefix_entries']),summary=summary,calls=x['calls_count'],charged_seconds=x['charged_seconds'],worker_seconds=x.get('worker_seconds',x['charged_seconds']),stop=x['stop'],details=pin(p)if p.exists()else None))
  # Entry/kind omissions are explicit, including partly started entries.
  called={(q['entry'],q['kind'])for q in [json.loads(s)for s in(ROOT/x['stream']['path']).read_text().splitlines()]}if x.get('stream')else set()
  draft.append(dict(recipe=r['recipe'],status='REQUEST_DRAFT_1089_READY',submitted=False,full_entries_each=r['menu_entries'],frozen_prefix_entries_each=r['prefix_entries'],executed_calls=len(called),unsubmitted_calls=10*r['menu_entries']-len(called),menu=r['real'],decoy=r['decoy'],reason='One frozen prefix under the measured worker budget; the remainder is recorded, not submitted or treated EMPTY.'))
 totals={k:sum(r['summary'].get(k,{}).get('calls',0)for r in rows)for k in ['real','decoy','null']};legal=sum(z['legal']for r in rows for z in r['summary'].values());caps=sum(z['capped']for r in rows for z in r['summary'].values());empty=sum(z['empty']for r in rows for z in r['summary'].values())
 write(R/'REQUEST_DRAFT_1089_READY.json',dict(rows=draft,submitted=False))
 write(R/'EYE1089.json',dict(recipes=rows,**totals,calls=sum(totals.values()),legal=legal,legal_class_counts_are_lower_bounds=True,capped=caps,empty=empty,readable=None if legal else 0,verdict='LEGAL_CLASS_REVIEW'if legal else'FROZEN_PREFIX_NO_LEGAL_WITNESS'))
 clock('stage3_checkpoint',calls=sum(totals.values()),legal=legal,caps=caps);checkpoint('stage3 frozen Eye menu prefix census and unsubmitted remainder')

if __name__=='__main__':globals()[sys.argv[1]]()
