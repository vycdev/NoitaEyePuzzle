from common import *
import onset,shape
V=load('v156',ROOT/'results/quarantine_amplitude_dial_20261029/independent.py')
def main():
 clock('Stage0 before saved-only replay');C=card();folders={'156':ROOT/'results/quarantine_amplitude_dial_20261029','121':ROOT/'results/tc_late_onset_20261029'};auth=[];selected=[];refs={}
 for kind,f in folders.items():
  stage='pilot' if kind=='156' else 'confirm';mf=json.loads((f/'GENERATED_MANIFEST.json').read_text())
  for tail in ['packets','scores']:
   p=f/'generated'/f'{stage}_{tail}.jsonl';x=pin(p);assert x==next(z for z in mf['files'] if Path(z['path']).name==p.name);auth.append(x)
  qs=rows(f/'generated'/f'{stage}_packets.jsonl');ss=rows(f/'generated'/f'{stage}_scores.jsonl');arm='QM8' if kind=='156' else 'TB3'
  selected += [(kind,q) for q in [q for q in qs if q['id']==arm and not q.get('control',False)][:8]]
  refs.update({(kind,s['id'],s['trial'],s.get('control',False)):s for s in ss})
 # Historical TB3 D66 comes from independently authenticated step140 saved rescore.
 f=ROOT/'results/tc_lag_profile_20261029';p=f/'generated/saved_shape_scores.jsonl';mf=json.loads((f/'GENERATED_MANIFEST.json').read_text());x=pin(p);assert x==next(z for z in mf['files'] if Path(z['path']).name==p.name);auth.append(x);shapes={(s['id'],s['trial']):s for s in rows(p)}
 jobs=[dict(saved_kind=kind,job={k:q[k] for k in (['id','trial','control','stage'] if kind=='156' else ['id','trial','m','level','c','stage'])}) for kind,q in selected]
 src=GEN/'saved_jobs.json';dst=GEN/'saved_replays.jsonl';src.write_text(json.dumps(jobs)+'\n');node(['saved',src,dst,time.time()+300],'saved.log',300);checks=[]
 for (kind,q),r in zip(selected,rows(dst)):
  assert q==r,('packet',q['id'],q['trial']);s=refs[kind,q['id'],q['trial'],q.get('control',False)];ca=C.score(r)[0]
  for k,v in ca.items():assert v==s[k],('card',k,v,s[k])
  o=onset.recount(q['S']);lag,opp=V.independent_lags(q['S']);assert lag==o['lag_counts']==s['lag_counts'] and opp==o['opportunities']==s['opportunities'];assert o['S2']==s['S2']==q['values']['S2'];sh=shape.from_lags(lag,opp);assert sh['shape']==(s if kind=='156' else shapes[q['id'],q['trial']])['shape']
  key=q['key'] if kind=='156' else {**q['key'],'id':'BASE'};assert [V.physical(key,a)[0] for a in q['S']]==q['pt'];checks.append(dict(id=q['id'],trial=q['trial'],full_packet_exact=True,all_card_fields_exact=True,all64lags_exact=True,S2=s['S2'],D66=sh['shape'],physical_decode=True))
 assert len(checks)==16;save('PRECHECK.json',dict(status='PASS',by_arm={'TB3':8,'QM8':8},checks=checks,authenticated=auth));clock('Stage0 saved replay PASS checkpoint')
if __name__=='__main__':main()
