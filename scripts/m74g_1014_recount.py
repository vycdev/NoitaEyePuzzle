"""Saved-input census, seal audit and physical reencryption, without search code."""
from m74g_1014_common import *
from m74g_1014_physical import replay,decode

def parse(path):
 vals=list(map(float,path.read_text().split()));z=iter(vals)
 N,A,B,base,cap,limit,mode,fault,skip=[next(z)for _ in range(9)];N,A,B=map(int,[N,A,B])
 dom=[]
 for _ in range(4):n=int(next(z));dom.append([int(next(z))for _ in range(n)])
 fixed=[int(next(z))for _ in range(N)];ct=[];crib=[]
 for _ in range(B):
  n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);crib.append([int(next(z))for _ in range(c)])
 assert next(z,None)is None
 return dict(A=A,N=N,B=B,cap=cap,domain=math.prod(map(len,dom)),ct=ct,crib=crib)

def phase(n):
 if n.startswith('GATE_'):return'owner_gate'
 if n.startswith('CL_POWER_'):return'CL_power'
 if n.startswith('CL_'):return'CL_eye_null'if re.search(r'_n[0-3]_',n)else'CL_eye'
 if n.startswith('A4_'):return'A4_eye_null'if re.search(r'_n[0-3]_',n)else'A4_eye'
 return'other'

def main():
 clock('stage4_recount_before');calls=[json.loads(s)for s in(G/'CALLS1014.jsonl').read_text().splitlines()];stats={};witnesses=0;characters=0;names=set();keyhashes=[]
 for c in calls:
  n=c['name'];assert n not in names;names.add(n);ip=G/'inputs'/(n+'.in');op=G/'outputs'/(n+'.jsonl');assert sha(ip)==c['input_sha256']and sha(op)==c['output_sha256']
  p=parse(ip);lines=[json.loads(s)for s in op.read_text().splitlines()];hs=lines[:-1];s=lines[-1]
  for k in s:assert c[k]==s[k],(n,k)
  assert len(hs)==s['hits']and p['domain']==(27**4 if n.startswith('CL')else p['A']**2)
  if s['exhaustive']:assert s['words']==p['domain']
  model='CL'if n.startswith('CL')else'M61_A4'
  for h in hs:
   assert sorted(h['q'])==list(range(83))and len(h['w'])==4 and all(type(x)is int and 0<=x<p['A']for x in h['w'])
   if model!='CL':assert h['w'][2:]==[0,0]
   assert all(b[:len(a)]==a for a,b in zip(p['crib'],h['text']))
   assert decode(model,h['w'],h['q'],p['ct'],p['A'])==h['text']
   characters+=replay(model,h['w'],h['q'],h['text'],p['ct'],p['A']);witnesses+=1;keyhashes.append(digest([h['w'],h['q']]))
  k=f'{phase(n)}_A{p["A"]}';st=stats.setdefault(k,dict(calls=0,keys=0,caps=0,exhaustive=0,native_seconds=0.,wall_seconds=0.,kinds={}))
  st['calls']+=1;st['keys']+=len(hs);st['caps']+=not s['exhaustive'];st['exhaustive']+=s['exhaustive'];st['native_seconds']+=s['seconds'];st['wall_seconds']+=c['wall_seconds'];st['kinds'][c['kind']]=st['kinds'].get(c['kind'],0)+1
 # Authenticate every complete input/output seal from separately saved bytes.
 sealentries=0
 for f in sorted(R.glob('*OUTPUT_SEAL*1014.json')):
  x=read(f)
  for row in x['outputs']:
   assert sha(G/'outputs'/(row['name']+'.jsonl'))==row['sha256'];sealentries+=1
  assert digest(x['outputs'])==x['digest']
 # Independent grading from raw physical witnesses, not the campaign's certificate.
 gate=[]
 if(R/'GATE_RESULT1014.json').exists():
  for arm in read(R/'GATE_RESULT1014.json')['arms']:
   A=arm['A'];contexts=read(G/f'GATE_CONTEXTS_A{A}_1014.json');grades=[];negativekeys=negativecaps=0
   for c in contexts:
    if c['role']=='plant':
     ans=read(G/'answers'/(c['name']+'.json'));hs=[]
     for q in c['calls']:
      for n in q['physical']:hs +=[json.loads(s)for s in(G/'outputs'/(n+'.jsonl')).read_text().splitlines()][:-1]
      if q['entry']!=ans['truth_entry']:negativekeys+=q['witnesses'];negativecaps+=not q['summary']['exhaustive']
      elif not q['witnesses']and not q['summary']['exhaustive']:negativecaps+=1
     selected=hs[0]if hs else None;correct=sum(x==y for a,b in zip(selected['text'],ans['text'])for x,y in zip(a,b))if selected else 0
     if selected:
      assert replay('M61_A4',ans['w'],ans['q'],ans['text'],c['ct'],A)==1027
      assert replay('M61_A4',selected['w'],selected['q'],selected['text'],c['ct'],A)==1027
     published=next(g for g in arm['plants']if g['name']==c['name']);assert correct==published['correct'];grades.append(correct)
    else:
     negativekeys+=sum(q['witnesses']for q in c['calls']);negativecaps+=sum(not q['summary']['exhaustive']for q in c['calls'])
   assert negativekeys==arm['negative_keys']and negativecaps>=arm['negative_caps']
   passed=sum(x>=1007 for x in grades)>=3 and not negativekeys and not negativecaps and all(len(c['calls'])==408 for c in contexts);admit=next(a for a in read(R/'GATE_ADMISSION1014.json')['arms']if a['A']==A);assert passed==admit['passed'];gate.append(dict(A=A,correct=grades,passed=passed,negative_caps=negativecaps,campaign_reported_pass=arm['passed']))
 pins=read(R/'PINS1014.json')
 for name,v in pins['files'].items():assert sha(Path(name)if name.startswith('/')else ROOT/name)==v['sha256'],name
 write(R/'RECOUNT1014.json',dict(passed=True,calls=len(calls),witnesses=witnesses,reencrypted_characters=characters,sealed_outputs=sealentries,stats=stats,gates=gate,all_original_pins_preserved=True,unique_key_hashes=len(set(keyhashes)),source='separate saved-input parser and raw output census, no search/campaign imports'))
 clock('stage4_recount_pass',calls=len(calls),witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
