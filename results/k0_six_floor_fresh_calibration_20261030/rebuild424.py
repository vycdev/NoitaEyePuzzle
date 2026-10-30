from calibrate424 import *
clock('independent regeneration start')
for name,base,n in [('pilot',424010000,8),('main',424100000,64)]:
 original=W/name
 qs,ss=stage(name+'_rebuild',balanced(base,n),name)
 fresh=W/(name+'_rebuild')
 for file in ['jobs.json','packets.jsonl','scores.jsonl','detector.json']:
  assert (original/file).read_bytes()==(fresh/file).read_bytes(),(name,file)
 assert summary(ss)==json.loads((O/(name.upper()+'_SUMMARY.json')).read_text())
 write(O/(name.upper()+'_REBUILD.json'),{'status':'PASS','n':n,'byte_identical':['jobs.json','packets.jsonl','scores.jsonl','detector.json'],'summary_reconstructed':True,'physical_and_lag_and_triangle_independent_replayed':n})
clock('independent regeneration complete')
