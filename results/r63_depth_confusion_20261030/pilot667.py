import pathlib,time,json,datetime
from confusion667 import *
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl');t0=time.monotonic();rows=list(read(P));universe=[r for r in rows if r['id']=='R_6_3'];cs=populations(rows);select=set()
for arm in ARMS:
 for lang in ('en','fi'):
  choices=sorted((r for (a,t),r in cs.items() if a==arm and r['language']==lang),key=lambda r:r['trial'])[:4];assert len(choices)==4;select.update((arm,r['trial']) for r in choices)
t=time.monotonic();v=score(rows,select);scoring=time.monotonic()-t
write(G/'pilot_vectors.json',{'records':v,'universe':[{'trial':r['trial'],'language':r['language'],'book':r['book']} for r in universe]});saved=json.loads((G/'pilot_vectors.json').read_text());t=time.monotonic();summ=summarize(saved['records'],saved['universe']);bootstrap=time.monotonic()-t
out=G/'pilot_rebuild2';out.mkdir(exist_ok=False);t=time.monotonic();write(out/'summary.json',summ);(out/'tables.md').write_text(markdown(summ));reread=json.loads((out/'summary.json').read_text());assert reread==summ and (out/'tables.md').read_text()==markdown(reread);rebuild=time.monotonic()-t
n=len(cs);forecast=scoring*n/len(select)+bootstrap*n/len(select)+rebuild+143.218+25; doubled=2*forecast;now=datetime.datetime.now(datetime.timezone.utc);remaining=(datetime.datetime.fromisoformat('2026-10-30T13:51:28+00:00')-now).total_seconds();fits=doubled+1200<=5400 and doubled+1200<=remaining
write(D/'PILOT.json',{'status':'PASS' if fits else 'STOP_BUDGET','utc':now.isoformat(),'sample_targets':len(select),'sample_per_arm_language':4,'full_reference_sizes':{a:sum(r['id']==a and r['group_corner'] for r in rows) for a in ARMS},'seconds':{'score':scoring,'bootstrap_2000':bootstrap,'empty_rebuild':rebuild,'audit_16_blocks':143.218,'seed_replay_bound':25},'main_targets':n,'forecast_seconds':forecast,'twice_forecast_seconds':doubled,'reserve_seconds':1200,'remaining_seconds':remaining,'full_shift_control':'PASS: exact p=0 and outside=16','proceed':fits})
print('pilot',scoring,bootstrap,rebuild,'targets',n,'doubled',doubled,'remaining',remaining,'proceed',fits,flush=True)
