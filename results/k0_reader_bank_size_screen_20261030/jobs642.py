import json,pathlib
D=pathlib.Path(__file__).resolve().parent / "generated"
for stage,base,n in [('pilot',642000000,8),('main',642100000,16)]:
 a=[];b=[];i=base
 while len(a)<n or len(b)<n:
  dest=a if i%9<3 else b
  if len(dest)<n:dest.append(i)
  i+=1
 trials=[x for pair in zip(a,b) for x in pair]
 (D/stage/'jobs.json').write_text(json.dumps({'trials':trials,'stage':stage})+'\n')
 if stage=='main':(D/'validation/jobs.json').write_text(json.dumps({'trials':trials[:8],'stage':stage})+'\n')
