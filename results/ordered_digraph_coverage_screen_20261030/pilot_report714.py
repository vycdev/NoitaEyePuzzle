#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,time
from report714 import validate,placement,markdown
from bootstrap714 import bootstrap
from independent714 import independent,render
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
paths={'644':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl'),'662':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/generated/main_rows.json')}
def corner(r,c):
 h=r['lag_counts'] if c=='644' else r['raw_hits'];o=r['opportunities'] if c=='644' else r['raw_opportunities']
 assert sum(h[:32])==r['S2']; joint=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN' and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 sel=joint and 45<=sum(h[:32])<=95 and sum(h[:4])*144<=6*sum(o[:4]) and sum(h[4:8])*144>=8*sum(o[4:8])
 assert sel==r['group_corner' if c=='644' else 'C5'];return sel
pilot=json.loads((G/'pilot_profile.json').read_text()); data=[]
for c,path in paths.items():
 items=pilot[c]['rows'];wanted={(q['trial'],q['id']) for q in items}
 saved=([json.loads(line) for line in path.open()] if c=='644' else json.loads(path.read_text()));idx={(r['trial'],r['id']):r for r in saved if (r['trial'],r['id']) in wanted}
 assert len(idx)==48
 for q in items:
  r=idx[q['trial'],q['id']];assert q['language']==r['language'] and q['book']==r['book']['id'];data.append({'cohort':c,'role':q['id'],'block':q['trial'],'language':q['language'],'book':q['book'],'parent':('R_6_3' if c=='644' else 'DP24') if q['id'].endswith('_NULL') else None,'corner':corner(r,c),'D':q['D'],'C':q['C']})
validate(data,{'644':16,'662':16});target={'D':800,'C':400};t=time.monotonic();actual=placement(data,target);draws=bootstrap(data,target);rebuilt=independent(data,target,seed=71420261030);assert draws==rebuilt;assert markdown(actual)==render(actual)
print(json.dumps({'status':'PASS','groups':len(data),'blocks_per_cohort':16,'corner_reduced_from_saved_primitives':True,'draws':2000,'all_draws_equal':True,'render_equal':True,'seconds':time.monotonic()-t,'target':'arbitrary fixture values; no Eye access'},indent=2))
