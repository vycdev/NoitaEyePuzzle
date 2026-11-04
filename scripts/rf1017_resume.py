"""Resume frozen queue after a bookkeeping exception; never resubmit a saved call.

Original frozen consumer/protocol files are unchanged. The sole controller fix
uses the job tag, because native summaries do not contain controller job tags.
Every elapsed second since the original alphabet start remains charged.
"""
from rf1017_gate import *

def main():
 clock('stage2_resume_before');f=checkfreeze();arms=[];record=G/'RELATION_CALLS1017.jsonl';saved={s['name']:s for s in[json.loads(t)for t in record.read_text().splitlines()]if s['name'].startswith('GATE_')};clocks=[json.loads(t)for t in(R/'CLOCK1017.jsonl').read_text().splitlines()]
 for A in[30,27]:
  books=[b for b in f['books']if b['A']==A]
  if len(books)<4:arms.append(dict(A=A,passed=False,status='FEWER_THAN_FOUR_FRESH_BOOKS',calls=0));continue
  jp=G/f'GATE_A{A}_jobs.json'
  if jp.exists():
   jobs=read(jp);utc=next(z['utc']for z in clocks if z['stage']=='stage2_alphabet_before'and z['A']==A);used_before=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(utc)).total_seconds();start=time.monotonic()-used_before
  else:clock('stage2_alphabet_before',A=A);start=time.monotonic();jobs=prepare(A,books)
  rows=[];halt=None;price=None
  for j in jobs:
   if j['name']in saved:
    s=saved[j['name']];hs=witnesses(s['name'])
   else:
    used=time.monotonic()-start
    if used+f['cap_seconds']>2700 or elapsed()+f['cap_seconds']>7200:halt='PRICING_OR_STAGE2_TIME_LIMIT';break
    s,hs=run(j['name'],j['ct'],j['known'],A,cap=f['cap_seconds'])
   rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s));used=time.monotonic()-start
   if j['plant']==0 and len(rows)>=3 and used>=60 and used/len(rows)*252>2700:halt='FIRST_PLANT_PRICE_EXCEEDS_45_MINUTES';break
   if len(rows)==63:
    price=dict(first_plant_calls=63,seconds=used,projected_gate_seconds=used*4,limit_seconds=2700,first_plant_keys=sum(s['hits']for s in rows if s['tag']=='p0'))
    if used*4>2700:halt='FIRST_PLANT_PRICE_EXCEEDS_45_MINUTES';break
    if not any(s['hits']for s in rows if s['tag']=='p0'):halt='FIRST_PLANT_NO_RECOVERY';break
   if j['tag']!=f'p{j["plant"]}'and(not s['exhaustive']or hs):halt='NEGATIVE_NOT_EXHAUSTIVE_EMPTY';break
   if len(rows)%21==0:print('gate progress',A,len(rows),round(used,2),flush=True)
  used=time.monotonic()-start;price=price or dict(calls=len(rows),seconds=used,projected_gate_seconds=used/max(1,len(rows))*252,limit_seconds=2700,halt=halt);write(R/f'PRICE_A{A}_1017.json',price);arm=grade(A,jobs,rows,halt,used);arms.append(arm);write(R/'GATE_RESULT1017.json',dict(arms=arms,authorized=[a['A']for a in arms if a['passed']]))
  clock('stage2_alphabet_done',A=A,passed=arm['passed'],plants=arm['plant_passes'],calls=len(rows),caps=arm['all_caps'],status=arm['status'])
 clock('stage2_checkpoint',authorized=[a['A']for a in arms if a['passed']])
if __name__=='__main__':main()
