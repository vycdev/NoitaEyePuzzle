from lfn981_common import *
from lfn981_source import packet
from lfn981_whole import generate
from lfn981_nulls import null904
from lfn981_search import call
def known(plain,m):return[b[:int(n*m)]for b,n in zip(plain,OPEN)]
def wrong(plain,other,m):
 # A separate natural source packet supplies every asserted opening character.
 # At0x the empty wrong crib is a vacuous duplicate, retained explicitly.
 return known(other,m)
def outputs(name):return[json.loads(x)for x in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-1]
def grade(name,ans,s):
 h=outputs(name);h.sort(key=lambda x:(x['w'],x['q']));target=ans['source']['plaintext'];total=sum(map(len,target))
 counts=[sum(a==b for x,y in zip(row['text'],target)for a,b in zip(x,y))for row in h]
 return dict(correct=counts[0]if counts else 0,characters=total,selected_accuracy=counts[0]/total if counts else 0,all_returned_correct=counts,exhaustive=s['exhaustive'],legal=s['hits'],legal_keywords=s['legal_keywords'],status=s['status'],seconds=s['wall_seconds'],recovery=bool(h)and counts[0]>=math.ceil(.98*total)and s['exhaustive'],selected_text_sha256=digest(h[0]['text'])if h else None)
def main():
 clock('stage3_ladder_before');assert read(R/'WHOLE.json')['label']=='W_TIGHT'
 # Full short grid fits60*60=3600s. Only unresolved1x/0x truth cells
 # receive300s extensions; exhaustive controls are never repeated. The long
 # truth-only grid is priced adaptively after measured short-grid cost. A
 # control UNKNOWN prevents gate eligibility regardless of a truth witness.
 price('STAGE3_SHORT',60,60,4200,reserve_seconds=600)
 write(R/'LADDER_FREEZE.json',dict(rungs=[2,1.5,1,.5,0],plants_per_rung=4,cap_seconds=60,long_cap_seconds=300,long_rungs=[1,0],long_policy='Only unresolved plant cells restart at300s after all short calls; known exhaustive outputs retained. Controls unresolved at60s remain UNKNOWN unless a fresh remaining-budget price admits300s. No eligibility with an unresolved applicable control.',seeds='981200000+1000*rung_index+plant_index; wrong+2000,structural981210000+1000*rung_index+4*plant_index',books=read(R/'SOURCES.json')['pilot'],selection='numeric keyword then q, no language score',zero_wrong_crib='length0: empty assertion is identical to plant, not an independent contradictory control; duplicate exact same input is not charged twice and never called an empty control. Structural null must exhaust empty. Any0x wrong-control witness is reported as vacuous.',recovery='exhaustive selected>=98%, exact independent physical replay, every applicable wrong/null exhaustive0keys; unique plaintext requires exact match',seal='All short-grid outputs sealed before grading; long outputs separately sealed before grading'))
 prepared=[];certs=[]
 for ri,m in enumerate([2,1.5,1,.5,0]):
  for i,bid in enumerate(read(R/'SOURCES.json')['pilot']):
   name=f'ladder{ri}_{i}';source,w,q,ct=generate(name,bid,981200000+1000*ri+i)
   alt=packet('A27',bid,981202000+1000*ri+i);crib=known(source['plaintext'],m);bad=wrong(source['plaintext'],alt['plaintext'],m)
   assert m==0 or bad!=crib
   nul,cert=null904(ct,981210000+1000*ri+4*i,source['pairs']);assert nul is not None,cert;certs.append(cert)
   write(G/'inputs'/(name+'_null.json'),dict(ciphertext=nul));write(G/'inputs'/(name+'_cribs.json'),dict(true=crib,wrong=bad))
   prepared.append(dict(name=name,ri=ri,m=m,i=i,ct=ct,null=nul,crib=crib,wrong=bad))
 write(R/'LADDER_NULL_CERTIFICATES.json',dict(rows=certs))
 write(R/'LADDER_INPUT_SEAL.json',dict(answers={p['name']:sha(G/'answers'/(p['name']+'.json'))for p in prepared},inputs={p['name']:sha(G/'inputs'/(p['name']+'.json'))for p in prepared},before_solver=True))
 calls=[]
 startused=used()
 for p in prepared:
  for kind,ct,c in [('plant',p['ct'],p['crib']),('wrong',p['ct'],p['wrong']),('null',p['null'],p['crib'])]:
   if p['m']==0 and kind=='wrong':continue
   name=p['name']+'_'+kind;s,h=call(name,ct,c,60);calls.append(s)
  clock('stage3_short_cell_checkpoint',rung=p['m'],plant=p['i'],ladder_seconds=used()-startused)
 write(R/'LADDER_SHORT_OUTPUT_SEAL.json',dict(outputs={s['name']:s['output_sha256']for s in calls},sealed_before_grading=True))
 shortseconds=used()-startused;write(R/'LADDER_SHORT_COST.json',dict(seconds=shortseconds,budget_seconds=4200))
 # No starting a grid unless its entire worst-case extension fits the stage.
 unresolved=[p for p in prepared if p['m']in[1,0]and not next(s for s in calls if s['name']==p['name']+'_plant')['exhaustive']]
 extension=[]
 if unresolved and shortseconds+300*len(unresolved)+60<=4200:
  price('STAGE3_LONG',len(unresolved),300,4200-shortseconds-60,scope='unresolved truth cells only; controls carry forward their exact60s status')
  for p in unresolved:
   s,h=call(p['name']+'_plant300',p['ct'],p['crib'],300);extension.append(s);clock('stage3_long_cell_checkpoint',rung=p['m'],plant=p['i'],ladder_seconds=used()-startused)
 write(R/'LADDER_LONG_OUTPUT_SEAL.json',dict(outputs={s['name']:s['output_sha256']for s in extension},sealed_before_grading=True))
 rows=[]
 for p in prepared:
  name=p['name'];ans=read(G/'answers'/(name+'.json'));s=next(s for s in calls if s['name']==name+'_plant');g=grade(name+'_plant',ans,s)
  wrongs=next((s for s in calls if s['name']==name+'_wrong'),None);ns=next(s for s in calls if s['name']==name+'_null')
  clean=ns['status']=='EMPTY'and(wrongs is None or wrongs['status']=='EMPTY');g['recovery']=g['recovery']and clean
  row=dict(rung=p['m'],plant=p['i'],book=ans['source']['book'],short=g,wrong_keys=wrongs['hits']if wrongs else s['hits'],wrong_status=wrongs['status']if wrongs else'VACUOUS_IDENTICAL_PLANT',null_keys=ns['hits'],null_status=ns['status'],controls_clean=clean)
  e=next((s for s in extension if s['name']==name+'_plant300'),None)
  if e:
   row['long']=grade(name+'_plant300',ans,e);row['long']['recovery']&=clean
  rows.append(row)
 summary=[]
 for m in[2,1.5,1,.5,0]:
  rr=[r for r in rows if r['rung']==m];keysum=sum(r['null_keys']+(r['wrong_keys']if m else 0)for r in rr)
  summary.append(dict(rung=m,short_recoveries=sum(r['short']['recovery']for r in rr),long_recoveries=sum(r.get('long',r['short'])['recovery']for r in rr)if m in[1,0]else None,wrong_keys=sum(r['wrong_keys']for r in rr),wrong_scope='vacuous length0 duplicates'if m==0 else'natural contradictory openings',null_keys=sum(r['null_keys']for r in rr),control_keys=keysum,control_unknown=sum(r['null_status']=='UNKNOWN'or(m!=0 and r['wrong_status']=='UNKNOWN')for r in rr),short_statuses=[r['short']['status']for r in rr],long_statuses=[r['long']['status']if'long'in r else'NOT_NEEDED'if r['short']['exhaustive']else'NOT_PRICED'for r in rr]if m in[1,0]else None))
 loose=any(s['control_keys']for s in summary)
 best=[s['rung']for s in summary if max(s['short_recoveries'],s['long_recoveries']or 0)>=3]
 label='FN_LOOSE'if loose else'FN_0X'if 0 in best else'FN_1X'if 1 in best else'FN_LONG'if best else'FN_WALL'
 write(R/'LADDER.json',dict(label=label,summary=summary,rows=rows,seconds=used()-startused,whole_label='W_TIGHT',long_grid_fits=not unresolved or bool(extension),time_limit_skips=[]if not unresolved or extension else[p['name']for p in unresolved]))
 clock('stage3_ladder_checkpoint',label=label,seconds=used()-startused)
if __name__=='__main__':main()
