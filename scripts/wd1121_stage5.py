"""Fresh owner gates and one cached complete-census Eye decode per pass."""
from wd1121_stage3 import *
_LP=None
def score_text(pt):
 global _LP
 if _LP is None:_LP=np.memmap(G/'selector27.bin',dtype='<f8',mode='r')
 offsets={k:sum(27**j for j in range(1,k)) for k in range(1,6)};score=0.
 for row in pt:
  for t in range(len(row)):
   k=min(5,t+1);ix=0
   for a in row[t-k+1:t+1]:ix=27*ix+a
   score+=float(_LP[offsets[k]+ix])
 return score

def main():
 clock('stage5_before');census=read(R/'EYE_CENSUS1121.json');opened=sorted(census.get('OPEN',[]),key=lambda p:(p['keys'],p['family'],p['model']))[:2]
 if not opened:
  write(R/'GATE1121.json',dict(status='COMPLETED_FALSE_CONDITION_NO_EYE_OPEN_PAIR',fresh_owner_gates=0,gate_passes=0,Eye_decodes=0,readable_Eye_text=False,reason='No complete nonempty powered hidden-rung Eye census; capped models areUNKNOWNand do not authorize a decode.',owner_gate_unchanged=True));clock('stage5_complete',gates=0,Eye_decodes=0);checkpoint('stage5 close no-OPEN gate and decode branch');return
 fr=read(R/'FREEZE1121.json')
 for pinrow in fr['pins']+fr['binaries']:assert sha(ROOT/pinrow['path'])==pinrow['sha256']
 books=fresh_sources('gate')
 write(R/'GATE_FREEZE1121.json',dict(status='FROZEN_BEFORE_FRESH_GATE_PLANTS',prior_freeze=pin(R/'FREEZE1121.json'),engine_pins=fr['pins'],gate_code=pin(ROOT/'scripts/wd1121_stage5.py'),pairs=opened,plants=4,nulls=4,cap_seconds=PILOT_CAP,key_cap=KEY_CAP,workers=2,plantseed='1121400000+100*p+case',nullseed='1121450000+100*p+case',p_order=[dict(model=p['model'],family=p['family']) for p in opened],source_books=[b['book'] for b in books],pass_rule='Atleast3/4fresh complete plants retaintruehiddenkey,>=98%correct, everyresidualcertifiedbyexactlegalreencryptionofplantedandselectedtexts; unique plaintext mustbeexact. All4strictnulls COMPLETEandnoreadableA27v3candidateamongtheirentirelegalkeysets. Infeasiblenulls fail. Samefrozenhiddenmodel,census,cap,selector,sourcebuilderandverdictasEye.',Eye_decode='Onpassonly,oneSELECTOR1076rankingofalreadycompletefrozenEye keyset; no newcensusorparameterfit. IndependentliteralreencryptionandA27v3verdict. Onecallperpassingpair,max2. No Eye source reimport.'))
 checkpoint('stage5 freeze fresh owner gates before generating plants');pushed(R/'GATE_FREEZE1121.json');cases=[]
 for pindex,p in enumerate(opened):
  pair=dict(model=p['model'],family=p['family'],pair_index=p['pair_index']);rung=dict(count=p['count'],index=next(r['index'] for r in rungs(p['model'],p['family']) if r['count']==p['count']))
  for i,b in enumerate(books):cases.append(make_case(pair,rung,i,b,'gate',pindex))
 write(R/'GATE_INPUTS1121.json',dict(status='SEALED_BEFORE_CALLS',cases=cases));checkpoint('stage5 seal fresh hidden-recipe gate inputs');pushed(R/'GATE_INPUTS1121.json')
 def call(task):
  row,kind=task;x=read(ROOT/row[kind]['path']);ct=x['ciphertext'];tag=label(row)+f'_gate_{kind}{row["i"]}'
  if ct is None:
   op=G/f'outputs/{tag}.json';write(op,dict(status=x['status'],accepted_keys=None,selected=None));c=dict(status=x['status'],accepted_keys=None,seconds=0,output=pin(op))
  else:_,c=solve_wide(row['model'],row['family'],row['count'],ct,tag,cap=PILOT_CAP,score=True)
  return dict(model=row['model'],family=row['family'],i=row['i'],kind=kind,call=c)
 with ThreadPoolExecutor(max_workers=2) as pool:calls=list(pool.map(call,[(r,k) for r in cases for k in ['plant','null']]))
 write(R/'GATE_OUTPUT_SEAL1121.json',dict(status='ALL_OUTPUTS_SEALED_BEFORE_GRADING',calls=calls));checkpoint('stage5 seal all gate selections before answer reveal');pushed(R/'GATE_OUTPUT_SEAL1121.json');grades=[];summary=[]
 for row in cases:
  cc=[c for c in calls if (c['model'],c['family'],c['i'])==(row['model'],row['family'],row['i'])];grades.append(grade_case(row,next(c['call'] for c in cc if c['kind']=='plant'),next(c['call'] for c in cc if c['kind']=='null')))
 for p in opened:
  rr=[r for r in grades if (r['model'],r['family'])==(p['model'],p['family'])];success=sum(r['plant_success'] for r in rr);passed=success>=3 and len(rr)==4 and all(r['null_ok'] for r in rr);summary.append(dict(model=p['model'],family=p['family'],count=p['count'],pass_gate=passed,successes=success,plants=4,correct=[r['correct'] for r in rr],nulls_ok=sum(r['null_ok'] for r in rr)))
 write(R/'GATE1121.json',dict(status='COMPLETE',pairs=summary,rows=grades,gate_passes=sum(p['pass_gate'] for p in summary),Eye_decodes=0));checkpoint('stage5 grade fresh owner gates before any Eye decode')
 decoded=[]
 for p in opened:
  if not next(g['pass_gate'] for g in summary if (g['model'],g['family'])==(p['model'],p['family'])):continue
  marker=R/f'EYE_DECODE_STARTED_{p["family"]}_{p["model"]}_1121.json';assert not marker.exists(),'ONE_FROZEN_EYE_DECODE';write(marker,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),gate=pin(R/'GATE1121.json')));pushed(R/'GATE1121.json')
  ct=read(G/'inputs/EYE1121.json')['ciphertext'];obj=read(ROOT/p['call']['output']['path']);assert obj['status']=='COMPLETE';best=None;order=None;records=0
  with (ROOT/obj['all_keys']['path']).open() as f:
   for line in f:
    w=json.loads(line);assert w['D']==list(catalogue(p['model'],p['family'])[w['hidden']]);assert physical_literal_d(p['model'],w['key'],w['text'],w['naming'],w['D'])==ct;records+=1;val=score_text(w['text']);candidate=(-val,sum(w['text'],[]),w['key'],w['naming'],w['hidden'])
    if order is None or candidate<order:order=candidate;best=w
  assert records==p['keys'] and best is not None;vf=features(best['text']);vi=independent_features(best['text']);assert all(abs(vf[k]-vi[k])<1e-7 for k in vf);plain=[''.join(ABC[a] for a in row) for row in best['text']];bulk=G/f'outputs/EYE_DECODE_{p["family"]}_{p["model"]}_1121.json';write(bulk,dict(key=best,score=-order[0],plaintext=plain,A27v3=vf,exact_reencryption=True))
  receipt=dict(model=p['model'],family=p['family'],count=p['count'],keys=records,decode_calls=1,output=pin(bulk),A27v3=vf,readable=bool(vf['accepted_v3']),exact_reencryption=True)
  if receipt['readable']:
   text=R/f'READABLE_EYE_{p["family"]}_{p["model"]}_1121.txt';text.write_text('\n'.join(plain)+'\n');receipt['exact_text']=pin(text)
  decoded.append(receipt)
 write(R/'EYE_DECODE1121.json',dict(status='COMPLETE',rows=decoded,Eye_decodes=len(decoded),readable=any(r['readable'] for r in decoded)));g=read(R/'GATE1121.json');g['Eye_decodes']=len(decoded);g['readable_Eye_text']=any(r['readable'] for r in decoded);write(R/'GATE1121.json',g)
 clock('stage5_complete',gates=len(opened),passes=sum(p['pass_gate'] for p in summary),Eye_decodes=len(decoded),readable=any(r['readable'] for r in decoded));checkpoint('stage5 one frozen Eye selection only for fresh gate passes')
if __name__=='__main__':main()
