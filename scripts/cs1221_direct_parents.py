"""Explicit direct-from-Eye structural cohort; preserve the descendant cohort."""
from cs1221_campaign import *
from cs1221_root import root
from cs1221_nulls import generate

def main():
 clock('direct_parent_cohort');dump('DIRECT_PARENT_FREEZE1221',dict(utc=utc(),code=pin(Path(__file__)),skeleton=pin(R/'SKELETON1221.json'),builder=pin(ROOT/'scripts/cs1221_nulls.py'),kernel=pin(ROOT/'scripts/m62_null_kernel.cpp'),seeds=[1221260000+j for j in range(8)],source='Canonical Eye ciphertext; read only after this disclosed-root/control freeze is pushed.',scope='Correct source-cohort ambiguity: original PARENTS1221 are descendants of eight sealed parents. Preserve those files and every original result. Build eight direct parents; reuse sealed Eye root verdicts without refitting the Eye. Additional native calls are parents only, with original3600/1800caps. No new Eye search or gate change.',Eye_fit_calls=0,selection='Original eight Eye verdicts and retained designs remain unchanged. Both parent cohorts are descriptive; no held-out or new SIGNAL claim.'));checkpoint('stage3 supplement freeze direct parent cohort before source read');pushed('DIRECT_PARENT_FREEZE1221')
 from cs1221_audit import load_packets
 ct=load_packets()[0][1];parents=[]
 for j in range(8):
  heartbeat('direct_parent_build');nu,cert=generate(ct,1221260000+j);p=G/f'inputs/direct_parent{j}.json';write(p,dict(ct=nu));parents.append(dict(packet=pin(p),certificate=cert,source='canonical Eye ciphertext'))
 dump('DIRECT_PARENTS1221',dict(rows=parents,n=8,source='canonical Eye; not descendants',freeze=pin(R/'DIRECT_PARENT_FREEZE1221.json')));rs=[];old=read(R/'ROOT1221.json')
 for d in designs():
  prior=next(x for x in old['rows']if x['name']==d['name']);eye=prior['Eye'];rows=[]
  for j,p in enumerate(parents):
   heartbeat('direct_parent_roots');rr=root(d,read(ROOT/p['packet']['path'])['ct']);op=G/f'outputs/direct_root_{d["name"]}_{j}.json';write(op,rr);rows.append(dict(packet=j,status=rr['status'],seconds=rr['seconds'],artifact=pin(op)))
  counts=collections.Counter(x['status']for x in rows);contrast=(eye=='REJECTS'and counts['SURVIVES']>=6)or(eye=='SURVIVES'and counts['REJECTS']>=6);rs.append(dict(name=d['name'],Eye=eye,Eye_reused_from=prior['packets'][0]['artifact'],parent_counts=dict(counts),EYE_CONTRAST1221=contrast,packets=rows));print('DIRECT_ROOT',d['name'],dict(counts),contrast,flush=True)
 dump('DIRECT_ROOT1221',dict(rows=rs,value=any(r['EYE_CONTRAST1221']for r in rs),no_new_Eye_search=True));dump('EYE_CONTRAST_DESCENDANT1221',read(R/'EYE_CONTRAST1221.json'));dump('EYE_CONTRAST1221',dict(value=any(r['EYE_CONTRAST1221']for r in rs),rows=rs,cohort='direct from canonical Eye',descendant_cohort=pin(R/'EYE_CONTRAST_DESCENDANT1221.json'),disclosed=True));checkpoint('stage3 supplemental direct parent invariants and root verdicts')
 freeze=dict(utc=utc(),parents=pin(R/'DIRECT_PARENTS1221.json'),models=designs(),binary=pin(G/'solver'),serializer=pin(ROOT/'scripts/cs1221_engine.py'),runner=pin(Path(__file__)),caps='3600sfirst3gateddesigns/4directparents;1800sother5designs/2directparents',Eye_calls=0,gate_change=False,purpose='Supplemental matched-parent legality; no repeated Eye or legal-contrast call.');dump('DIRECT_PARENT_CALL_FREEZE1221',freeze);checkpoint('freeze supplemental direct-parent native calls');pushed('DIRECT_PARENT_CALL_FREEZE1221');out=[];retained=read(R/'ROOT1221.json')['retained']
 for d in designs():
  n=4 if d['name']in retained else 2;cap=3600 if n==4 else 1800;entries=[]
  for j,p in enumerate(parents[:n]):entries.append((f'directparent_{d["name"]}_{j}',dict(host=d,ct=read(ROOT/p['packet']['path'])['ct'],ties=SK),cap))
  oo=wave(entries,'directparents_'+d['name']);rr=[]
  for j,p in enumerate(parents[:n]):
   o=oo[f'directparent_{d["name"]}_{j}'];verify(o,d,read(ROOT/p['packet']['path'])['ct']);r=location(o)
   if o['status']=='SAT':r['readability']=score(o['plaintext'])
   rr.append(r)
  out.append(dict(name=d['name'],parents=rr,cap_seconds=cap));dump('DIRECT_PARENT_CALLS1221',dict(rows=out,Eye_calls=0));checkpoint('supplemental direct parent results '+d['name'])
 with(ROOT/'notes/COPYSPAN_20261109.md').open('a')as f:f.write('\nDirect-parent supplement: the original Stage2cohort consists of descendants of the sealed parents, as its source pins show. DIRECT_PARENT_FREEZE1221 was pushed before constructing eight parents directly from canonical Eye ciphertext. All invariants and both root cohorts are preserved separately. Supplemental native calls use the same3600/1800secondcaps and never repeat an Eye or planted gate call. EYE_CONTRAST1221 now names the direct cohort, with the earlier cohort retained under EYE_CONTRAST_DESCENDANT1221.\n')
 checkpoint('direct parent supplement complete without new Eye calls')
if __name__=='__main__':main()
