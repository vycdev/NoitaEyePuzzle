import json,pathlib
D=pathlib.Path(__file__).resolve().parent/'generated'
def jobs(base,n,stage,path):
 en=[];fi=[];t=base
 while min(len(en),len(fi))<n:
  a=en if t%9<3 else fi
  if len(a)<n:a.append(t)
  t+=1
 z=[v for pair in zip(en,fi) for v in pair];path.write_text(json.dumps({'trials':z,'stage':stage})+'\n')
jobs(625000000,8,'pilot',D/'pilot/jobs.json');jobs(625100000,16,'main',D/'main/jobs.json')
a=json.loads((D/'main/jobs.json').read_text());(D/'validation/jobs.json').write_text(json.dumps({'trials':a['trials'][:8],'stage':'main'})+'\n')
