"""Conditional bridge-length diagnostic; no Eye or new source access."""
from bx1005_common import *
from bx1005_controls import verify

def main():
 clock('stage3b_begin');assert read(R/'PILOT1005.json')['label']=='BRIDGE_SAME_WALL'
 assert read(R/'SPARSE_CONTROLS1005.json')['passed'];began=time.monotonic();rows=[]
 frozen=dict(b_values=[17,12,8,4],givens='Last b positions of anchor17letterbridge: body6[37-b:37], serialized as sparse class-letter constraints. Original151openingletters retained.',caps_seconds=300,workers=2,stage_limit_seconds=1800,engine_sha256=sha(G/'bridge'),middle_sparse_sha256=sha(G/'middle_sparse'),meeting_position=28,witness_limit=1,success='Any returned key with planted full text; report exact original key separately. Cap is not absence. Allcalls planned before any result; no larger cap or changed split.',pilot_inputs=[sha(S1003/f'generated/inputs/pilot_middle_p{i}.in')for i in range(2)])
 write(R/'LENGTH_FREEZE1005.json',frozen)
 for b in frozen['b_values']:
  for model,engine in [('bridge',G/'bridge'),('middle1003',G/'middle_sparse')]:
   clock(f'stage3b_{b}_{model}_begin')
   if time.monotonic()-began+345>1800:
    rows.append(dict(b=b,engine=model,not_run='TIME_LIMIT_STAGE3B_30MIN',external_blocker='Explicit30minute stage ceiling would be exceeded by two300second calls.'));continue
   jobs=[];answers=[];pairs=[]
   for i in range(2):
    p,ex=parse(S1003/f'generated/inputs/pilot_middle_p{i}.in');p['limit']=1;ans=read(S981/f'generated/answers/ladder2_{i}.json');sp=[[6,j,ans['source']['plaintext'][6][j]]for j in range(37-b,37)]
    # These are supplied diagnostic givens, never a recovery gate.
    ext=list(map(int,ex))+([28]if model=='bridge'else[])+[len(sp),*[v for x in sp for v in x]]
    jobs.append(dict(name=f'length_b{b}_{model}_p{i}',packet=p,engine=engine,table='-',cap=300,extra=ext));answers.append(ans);pairs.append(ans['source']['pairs'])
   result=parallel(jobs)
   write(R/f'LENGTH_SEAL_b{b}_{model}.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for hs,s in result]))
   for i,(hs,s)in enumerate(result):
    ans=answers[i];chars=verify(hs,jobs[i]['packet'],'CL',pairs[i]);exact=any(h['text']==ans['source']['plaintext']for h in hs);original=any(h['text']==ans['source']['plaintext']and h['q']==ans['q']and h['w']==ans['w']for h in hs)
    assert all(all(h['text'][bb][j]==a for bb,j,a in [[6,j,ans['source']['plaintext'][6][j]]for j in range(37-b,37)])for h in hs)
    if s['exhaustive']:assert exact,'MISSING_PLANT'
    rows.append(dict(b=b,engine=model,plant=i,exact_text=exact,exact_original_key=original,physical_characters=chars,summary=s))
   write(R/'BRIDGE_LENGTHS1005.json',dict(rows=rows,in_progress=True));clock(f'stage3b_{b}_{model}_complete')
 smallest={}
 for model in ['bridge','middle1003']:
  smallest[model]={str(i):min([r['b']for r in rows if r.get('engine')==model and r.get('plant')==i and r.get('exact_text')],default=None)for i in range(2)}
 write(R/'BRIDGE_LENGTHS1005.json',dict(rows=rows,smallest_supplied_b=smallest,in_progress=False,gate_credit=0,claim='Finite sparse-given diagnostic on already-known development plants, no language/menu/crib-free recovery claim.'))
 write(R/'STAGE_DECISION1005.json',dict(pilot='BRIDGE_SAME_WALL',ladder={f'A{a}_{rung}':'NOT_RUN_BINDING_PILOT_STOP'for a in [27,30]for rung in ['1x','0.5x','0x']},L_star=None,gate='NOT_RUN_PREREQUISITE_FAILED',gate_plants=0,eye='NOT_RUN_NO_GATE',eye_parent_nulls=0,eye_runs=0))
 clock('stage3b_complete',smallest_supplied_b=smallest)
if __name__=='__main__':main()
