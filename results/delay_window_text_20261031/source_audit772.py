print('772_GLOBAL_SOURCE_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
clock('source_scope_audit_before');counts=collections.Counter();bad=[];hard_fail=[]
for stage,path in[('audit',G/'source_audit.jsonl'),('pilot',G/'pilot/sources.jsonl'),('main',G/'main/sources.jsonl')]:
 for s in rows(path):
  w,d,sh,mode=json.loads(s['source_tag']);p=plan(w,d,sh,mode);name=stage+'/'+s['source_tag'];counts[name]+=1
  try:
   with map_context(d,sh):S.hard_check(s['pt'],p)
   if mode=='F4':F.separate_check(s['pt'],p,mode)
  except AssertionError:hard_fail.append(dict(stage=stage,trial=s['trial'],context=s['source_tag']))
  offending=[]
  for i,j,f in S.TREE:
   start=None
   for t in range(f+1,min(L[i],L[j])+1):
    eq=t<min(L[i],L[j])and s['pt'][i][t]==s['pt'][j][t]
    if eq and start is None:start=t
    if not eq and start is not None:
     if t-start>=24:offending.append(dict(pair=[i,j],start=start,end=t,length=t-start,touches_selected_site=any(a==i and b==j and start<=x<t for a,b,x in p['sites'])))
     start=None
  if offending:bad.append(dict(stage=stage,trial=s['trial'],index=s['index'],context=s['source_tag'],source_hash=s['source_hash'],runs=offending))
save('GLOBAL_SOURCE_SCOPE_AUDIT.json',dict(stage='LATE_DESCRIPTIVE_SCOPE_AUDIT',counts=dict(counts),global_violations=len(bad),by_context=dict(collections.Counter(v['stage']+'/'+v['context']for v in bad)),offending=bad,pinned759_hard_failures=hard_fail,all_violations_outside_pinned_site_scope=all(not h['touches_selected_site']for v in bad for h in v['runs']),no_values_changed=True,clock=clock('source_scope_audit_complete')))
print(canon(dict(global_sources_with_run24=len(bad),hard759_failures=len(hard_fail),by_context=dict(collections.Counter(v['stage']+'/'+v['context']for v in bad)))),flush=True)
