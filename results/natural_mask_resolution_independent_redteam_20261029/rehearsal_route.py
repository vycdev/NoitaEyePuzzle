"""Nonphysical controlled effects and malformed records through actual production path."""
import copy,json,pathlib,subprocess,sys,hashlib
from measure import run
from reducer import build
from report import render
from rebuild import calculate
from run_stage import ENV,NODE,HERE,G
name=sys.argv[1] if len(sys.argv)>1 else 'rehearsal';D=G/(name+'_route');D.mkdir();fixture=G/name;ids=json.loads((fixture/'ids.json').read_text());packets=[json.loads(x) for x in (fixture/'packets.jsonl').read_text().splitlines()];pattern=[False]*4+[True]*4+[False]*4+[True]*13
controls=[]
for p0 in packets:
 p=copy.deepcopy(p0);p['S']=[[4+(t%2) for t in range(len(s))] for s in p['S']];p['S'][0]=[t%2 for t in range(len(p['S'][0]))]
 flags=[True]*24+(pattern if p['id']=='LF4' else [False]*25)+[False]*100;p['S'][1]=[(t%2 if flags[t] else 2+t%2) for t in range(len(p['S'][1]))];controls.append(p)
path=D/'instrument.jsonl';(D/'measured').mkdir();path.write_text(''.join(json.dumps(p,separators=(',',':'))+'\n' for p in controls));run(path,ids,D/'measured');a=build(D/'measured/pairs_direct.jsonl');(D/'aggregate.json').write_text(json.dumps(a));assert calculate(D/'measured/pairs_stream.jsonl')==a['rows'];(D/'report.md').write_text(render(D/'aggregate.json'))
rows=[r for r in a['rows'] if r['language']=='all'];assert len(rows)==36 and all(r['mask']==(2 if r['arm']=='LF4' else 0) for r in rows)
fail={}
for name in ('missing','duplicate','truncated','semantic'):
 subset=copy.deepcopy(packets)
 if name=='missing':subset.pop()
 if name=='duplicate':subset.append(copy.deepcopy(subset[0]))
 if name=='truncated':subset[0]['S'][0].pop()
 if name=='semantic':
  arr=subset[0]['S'][0];t=50;arr[t]=next(x for x in range(83) if x not in (arr[t],arr[t-1],arr[t+1]))
 f=D/(name+'.jsonl');f.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in subset));fhash=hashlib.sha256(f.read_bytes()).hexdigest()
 if name=='semantic':
  result=subprocess.run(NODE+[str(HERE/'physical.cjs'),str(f),str(D/'bad_physical.jsonl'),str(ids[0]),str(ids[1])],env=ENV,capture_output=True,text=True);assert result.returncode!=0 and 'physical mismatch' in result.stderr;fail[name]={'reason':'physical mismatch','rehashed_sha256':fhash}
 else:
  try:
   (D/('bad_'+name)).mkdir();run(f,ids,D/('bad_'+name))
  except (AssertionError,ValueError,KeyError) as e:fail[name]={'reason':str(e),'sha256':fhash}
  else:raise AssertionError('accepted '+name)
assert fail['missing']['reason']=='missing packets' and fail['duplicate']['reason']=='missing/duplicate/unexpected packet' and fail['truncated']['reason']==''
print(json.dumps({'instrument_packets':len(controls),'all_rows':36,'control_mask':'0/2','positive_mask':'2/2','independent_reducer':True,'faults':fail},indent=2))
