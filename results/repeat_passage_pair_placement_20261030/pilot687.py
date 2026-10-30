from placement687 import *
clock('pilot_full_consumers_before'); t=time.monotonic();jobs=load(BASE/'generated/main/jobs.json'); rs={(r['id'],r['trial']):r for r in rows(BASE/'generated/main/rows.jsonl')}; fixed=time.monotonic()-t
v=[];tie=[4,4,4,2,1,1,1,1]+[0]*28; low=[1]*8+[0]*28;high=[9]+[1]*7+[0]*28
for q in jobs:
 r=rs[q['id'],q['trial']];P,A,B,F=stats(tie);v.append(dict(trial=q['trial'],id=q['id'],language=r['language'],book_language=r['book']['language'],book=r['book']['id'],source_hash=str(q['trial']),corner=True,vector=tie,P=P,A=A,B=B,F=F))
t=time.monotonic(); x=output(v); render=md(x); duration=time.monotonic()-t
for a in ARMS:
 for lang in ('all','en','fi'):
  assert x[a][lang]['A']['q']==x[a][lang]['F']['q']==.5
for vec,want in [(low,1),(high,0)]:
 for r in v:
  r['vector']=vec; r['P'],r['A'],r['B'],r['F']=stats(vec)
 x=output(v)
 assert all(x[a][lang]['F']['q']==want for a in ARMS for lang in ('all','en','fi'))
 # Actual serializer, stratification, and bootstrap are used for strict shifts.
 t=time.monotonic();b=bootstrap(v);bootstrap_seconds=time.monotonic()-t
 assert all(z['q_interval']==[want,want] and z['undefined']==0 for k,z in b.items() if k.endswith('/F'))
 save(G/f'pilot_shift_{want}.json',b)
clock('pilot_full_consumers_checkpoint');save(D/'PILOT_FULL.json',dict(status='PASS',allocated_rows=len(v),fixed_input_seconds=fixed,full_rank_render_seconds=duration,full_bootstrap_seconds=bootstrap_seconds,all_A_F_ties_q=.5,strict_shift_q=[0,1],uses_serialized='pilot_shift_*.json',timing_note='Pair pilot elapsed includes select scan; fixed input load separately timed.'))
