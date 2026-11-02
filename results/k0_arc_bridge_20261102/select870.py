"""Select exactly two own-null parents after main, using the frozen ordering."""
from report870 import *
checkpoint('main_selection_before');rs=rows('main');counts={a:1024 for a in PRIMARY};validate(rs,counts,'main',read(D/'PLANS.json'))
for a in PRIMARY:
 for lang in ['en','fi']:assert sum(r['id']==a and r['language']==lang for r in rs)==512
z=primitives(rs);out={f:z[f] for f in ['selected','best_other']};out.update(utc=utc(),counts=z['groups'],selection='CMm5 then LATE5 then F1L then fixed listed order; no main-dependent rule change')
write(D/'MAIN_SELECTION.json',out);checkpoint('main_selection_complete',selected=out['selected'],best_other=out['best_other'])
