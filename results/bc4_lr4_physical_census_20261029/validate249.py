"""Post-seal independent packet, full structure, replay, and summary audit."""
from census import *

def norm(h):return sorted(json.dumps(x,sort_keys=True,separators=(',',':')) for x in h)
def run():
 clock('main independent validation before')
 from run249 import verify
 protocol=verify();seal=read('MAIN_SEAL249.json');assert seal['protocol_sha256']==pin(OUT/'PROTOCOL249.json')['sha256']
 for item in seal['files']:assert pin(item['path'])==item
 trials=json.loads((GEN/'main_trials.json').read_text());want=identities(trials);q=writer.read(GEN/'main_packets.jsonl',want);saved=writer.read(GEN/'main_scores.jsonl',want)
 assert len(q)==len(saved)==192
 rescored=[];chars=0
 for i,(x,old) in enumerate(zip(q,saved)):
  s=score(x);assert clean(s)==old,(i,'score mismatch');chars+=valid(x,s);rescored.append(s)
  if (i+1)%24==0:clock(f'independent codec/recount checkpoint {i+1}/192')
 selected=[]
 for lang in ['en','fi']:
  selected += [t for t in trials if ('en' if t%9<3 else 'fi')==lang][:4]
 assert selected==protocol['independent_full_structure_and_replay']
 done=0;structure=[]
 for x,s in zip(q,rescored):
  if x['trial'] not in selected:continue
  h=red.detect(x['S']);assert norm(h)==norm(x['H']),(x['trial'],x['id'],'detector')
  independent,meta=redcard.score({'S':x['S'],'H':h},exact=True)
  assert independent['closure_status']!='UNKNOWN',(x['trial'],x['id'],'full closure timeout')
  for k in ['passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures']:
   assert independent[k]==s[k],(x['trial'],x['id'],k,independent[k],s[k])
  assert independent['hits']==s['hits'],(x['trial'],x['id'],'hits')
  structure.append({'trial':x['trial'],'id':x['id'],'control':x['control'],'closures_exact':independent['closures'],'closure_status':independent['closure_status']});done+=1
  if done%6==0:clock(f'independent full-structure checkpoint {done}/48')
 assert done==48
 jobs=GEN/'validation_replay_trials.json';jobs.write_text(json.dumps(selected)+'\n');f=GEN/'validation_replay_bases.jsonl';node('source_worker.cjs',jobs,f);newbase=records(f);oldbase={x['trial']:x for x in records(GEN/'main_bases.jsonl')}
 for b in newbase:assert b==oldbase[b['trial']],(b['trial'],'source replay')
 for x in make_packets(newbase,'main'):
  old=next(z for z in q if z['trial']==x['trial'] and z['id']==x['id'] and z['control']==x['control'])
  assert all(x[k]==old[k] for k in x),(x['trial'],x['id'],'candidate replay')
 repro=GEN/'independent_reproduction';assert not repro.exists();z=finalize(repro,trials,q,rescored);assert clean(z)==json.loads((OUT/'MAIN_SUMMARY.json').read_text())
 assert all(len([x for x in q if x['trial']==t])==6 for t in trials)
 save('VALIDATION249.json',dict(status='PASS',packets=192,characters_per_direction=chars,independent_lag_and_scalar_packets=192,structure_packets=done,structure_groups=selected,structure=structure,replayed_groups=len(selected),all_summaries_reproduced=True,denominators={'groups':32,'EN':16,'FI':16,'references_original':32,'references_control':32,'contrasts_per_arm_per_control':32}))
 clock('main independent validation checkpoint PASS')
if __name__=='__main__':run()
