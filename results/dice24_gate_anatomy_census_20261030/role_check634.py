import json
import anatomy634 as a
from execute634 import SRC

a.stamp('before_role_audit');q=[json.loads(s) for s in SRC.open()];sample=[a.score(x) for x in q if x['trial'] in (616100015,616100009)];rev=[dict(v,id={'DICE24':'DICE24_NULL','DICE24_NULL':'DICE24'}.get(v['id'],v['id'])) for v in sample];left=a.report(sample)['transitions']['DICE24/pooled'];right=a.report(rev)['transitions']['DICE24/pooled']
for field in ('J5','R','C5'):
 for k in ('00','01','10','11'):assert left[field].get(k,0)==right[field].get(k[::-1],0)
a.dump(a.P/'ROLE_AUDIT.json',{'status':'PASS','timing':'after census; pre-pilot control checked C5 only','trials':[616100015,616100009],'fields':['J5','R','C5'],'forward':{k:left[k] for k in ('J5','R','C5')},'reversed':{k:right[k] for k in ('J5','R','C5')}});a.stamp('role_audit_checkpoint')
