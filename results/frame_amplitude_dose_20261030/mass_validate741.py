from analysis741 import *
from second741 import verify

def audit(name):
 clock('mass_physical_'+name+'_before');src=D/('MASS_'+name.upper()+'.json');dst=G/('mass_'+name+'_physical.jsonl');node('mass_export741.cjs',src,dst,timeout=600);expected={(a['id'],k['trial']):k for a in load(src) for k in a['keys']};chars=0;keys=[]
 for z in rows(dst):
  O=V=0;k=expected[z['id'],z['trial']]
  for p in z['replicas']:
   p.update(id=z['id'],trial=z['trial'],key=z['key']);chars+=verify(p);g=gaps(p['S']);assert not any(x==y for s in p['S'] for x,y in zip(s,s[1:])),(z['id'],z['trial']);O+=g['O'];V+=g['V']
  assert [O,V,O/(O+V),O/(O+V)<.2]==[k['O'],k['V'],k['Omega'],k['below']];keys.append(dict(id=z['id'],trial=z['trial'],O=O,V=V,Omega=O/(O+V)))
  if len(keys)%64==0:clock('mass_physical_'+name+'_'+str(len(keys)))
 save('MASS_'+name.upper()+'_PHYSICAL.json',dict(status='PASS',keys=len(keys),iid_groups=len(keys)*16,independent_physical_characters=chars,every_replica_raw_gap_and_classification_replayed=True,all_no_double=True,audits=keys,file=pin(dst)));clock('mass_physical_'+name+'_checkpoint')
if __name__=='__main__':audit(sys.argv[1])
