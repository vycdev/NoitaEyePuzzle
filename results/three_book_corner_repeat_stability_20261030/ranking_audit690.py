import json
from fractions import Fraction
import measure690 as m,pilot690 as p
for s in ('644','661'):
 p.clock('rank_audit_'+s+'_before');d=json.loads((m.D/('TABLES_'+s+'.json')).read_text())
 for key,v in d['marginal_rankings'].items():
  scope,event,arms=key.split(' / ');a,b=arms.split(' vs ')
  def cmp(mask):
   x=d['masks'][mask][scope]['marginals'];u,w=x[a],x[b]
   if u['n']==0 or w['n']==0:return None
   x=Fraction(u[event],u['n'])-Fraction(w[event],w['n']);return (x>0)-(x<0)
  before=cmp('reference');assert before==v['reference_sign'];values={k:cmp(k) for k in d['masks'] if k!='reference'}
  assert sorted(v['reversals'])==sorted(k for k,x in values.items() if x is not None and before is not None and x*before<0)
  assert sorted(v['ties'])==sorted(k for k,x in values.items() if x==0 and before is not None)
  assert sorted(v['departures_from_reference_tie'])==sorted(k for k,x in values.items() if x is not None and before==0 and x!=0)
  assert sorted(v['undefined'])==sorted(k for k,x in values.items() if x is None)
 (m.D/('RANK_VALIDATION_'+s+'.json')).write_text(json.dumps({'status':'PASS','records':len(d['marginal_rankings'])},indent=2)+'\n');p.clock('rank_audit_'+s+'_checkpoint')
