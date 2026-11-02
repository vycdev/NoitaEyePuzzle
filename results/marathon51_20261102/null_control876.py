"""Additional isolated protected-block fault, preserving the null histogram."""
from common876 import *
from pipeline876 import *
from study876 import reference,save_report
clock('supplemental_null_control_before')
ref=reference();want=next(r['trial']for r in ref if r['closures']>69)
folder=ROOT/'results/gap_miss_redteam_20261102/generated/rebuild'
w=next(p for part in range(2)for p in lines(folder/f'packets{part}.jsonl')if p['trial']==want)
p=dict(trial=want,index=0,stage='control',arm='QUOTA',language='fixture',S=w['ct'],site_free=False,provenance=[dict(origin='synthetic_reference',kind='observer_fixture')],carries_message=False)
p['row']=observe(p['S']);q=own_null(p);found=False
for body,s in enumerate(q['S']):
 if found:break
 fixed=set(q['protected'][body]);free=set(range(len(s)))-fixed
 for a in sorted(fixed):
  if found:break
  for b in sorted(free):
   if s[a]==s[b]:continue
   z=s[:];z[a],z[b]=z[b],z[a]
   if all(x!=y for x,y in zip(z,z[1:])):
    q['S'][body]=z;found=True;break
assert found,'need a nondegenerate protected/free transposition'
assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(q['S'],q['parent_S']))
q['row']=observe(q['S']);result,text=finalize([p,q],'A','control',[],1,1,full=True)
assert result['label']=='FAILED_CONTROL'and result['error']=='null broke a protected structure'
save_report(result,text,'CONTROL_NULL_PROTECTED_ONLY')
write(D/'NULL_CONTROL_SUPPLEMENT.json',dict(status='PASS',label=result['label'],reason=result['error'],histograms_preserved=True,no_doubles_preserved=True,numerical_study_values_changed=0,scope='Sharpens original control, which also changed the histogram; this fault uniquely reaches protected-structure validation. No generator, metric, card, null or verdict rule changed.'))
checkpoint('supplemental_null_control_complete',label=result['label'])
