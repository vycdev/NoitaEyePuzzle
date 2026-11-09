"""Independent scalar replay of disjoint release cores and closure uppers."""
from s3c1230_verify import *
from s3c1230_release import PROV,POOLS

def core_ok(d,k,ct,dom,c):
 gs=c['glyphs'];cs=[]
 for j in c['edges']:
  e=PROV[j];a,b=e['source'],e['target'];g,h=ct[a[0]][a[1]],ct[b[0]][b[1]];u,v=letters(d,k,a),letters(d,k,b)
  if len(gs)==1:
   assert g==h==gs[0];cs.append((u,v))
  else:
   assert sorted((g,h))==gs
   if g!=gs[0]:u,v=v,u
   cs.append((u,v))
 expected={tuple(PROV[j]['target'])for j in c['edges']if PROV[j]['kind']=='copy'};assert expected==set(map(tuple,c['targets']))
 if len(gs)==1:return not any(all(a.get(x,-1)==b.get(x,-2)for a,b in cs)for x in dom[gs[0]])
 return not any(x!=y and all(a.get(x,-1)==b.get(y,-2)for a,b in cs)for x in dom[gs[0]]for y in dom[gs[1]])

def verify():
 clock('independent_release_bound_verification',True);agg=read(R/'RELEASE_BOUNDS1230.json');packets=None
 for j in range(2):
  p=G/'inputs'/('bound_batch_'+str(j)+'.json')
  if p.exists():
   seal=read(R/('SEAL_bound_batch_'+str(j)+'.json'));assert pin(p)==seal['input'];packets=dict(read(p)['packets']);break
 assert packets is not None;rows=[];cores=uppers=orientations=0
 for r in agg['rows']:
  d=next(d for d in hosts()if d['name']==r['name']);ct=packets[r['packet']];path=ROOT/r['proof']['path'];assert pin(path)==r['proof'];b=read(path);assert len(b['keys'])==16
  for key in b['keys']:
   k=key['key'];dom=initial(d,k,ct);orientations+=1
   if key.get('base_infeasible'):assert any(not v for v in dom.values())or not hall(dom);continue
   for pool,z in key['pools'].items():
    allowed=set(POOLS[pool])
    if z['infeasible']:
     c=z['permanent_core'];assert core_ok(d,k,ct,dom,c)and not(set(map(tuple,c['targets']))&allowed);cores+=1;continue
    used=set()
    for c in z['disjoint_cores']:
     assert core_ok(d,k,ct,dom,c);support=set(map(tuple,c['targets']))&allowed;assert support==set(map(tuple,c['allowed_support']))and support and not(support&used);used|=support;cores+=1
    assert z['lower']==len(z['disjoint_cores'])
    w=z.get('closure_witness')
    if w:
     assert sorted(w['sigma'])==list(range(83))and not w['complete_encoder_witness'];inv={g:x for x,g in enumerate(w['sigma'])};V=set(map(tuple,w['V']));assert V<=allowed and len(V)==z['upper'];assert all(inv[g]in v for g,v in dom.items())
     for e in PROV:
      a,c=e['source'],e['target']
      if e['kind']=='copy'and tuple(c)in V:continue
      al=letters(d,k,a)[inv[ct[a[0]][a[1]]]];bl=letters(d,k,c)[inv[ct[c[0]][c[1]]]];assert al==bl
     uppers+=1
  rows.append(dict(name=d['name'],packet=r['packet'],orientations=16));dump('BOUND_VERIFICATION_PROGRESS1230',dict(rows=rows,cores=cores,closure_uppers=uppers));print('BOUND_VERIFIED',d['name'],r['packet'],flush=True)
 dump('BOUND_VERIFICATION1230',dict(utc=utc(),status='PASS',packets=len(rows),orientations=orientations,independent_literal_core_checks=cores,independent_closure_upper_replays=uppers,scope='Necessaryimage/equalityclosureonly. Nofullstatepathencoderorplaintextclaim; proof-replay of alreadyfrozencalls, no newactualmodelquery.'))
if __name__=='__main__':verify()
