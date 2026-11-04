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
 input_seals=0
 for f in sorted(R.glob('*INPUT_SEAL*1014.json')):
  x=read(f)
  for field,folder in [('inputs','inputs'),('answers','answers')]:
   for name,h in x.get(field,{}).items():assert sha(G/folder/(name+'.json'))==h;input_seals+=1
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
   from m74g_1014_nulls import certificate
   pairs=[(b,t,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,t)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]
   certs={c['name']:c for c in read(R/f'GATE_NULL_CERTIFICATES_A{A}_1014.json')}
   for c in contexts:
    if c['role']!='null':continue
    p=read(G/'inputs'/(c['name'].replace('_n','_p')+'.json'))['ct'];cert=certs[c['name']];z=certificate(p,c['ct'],cert['permutation'],cert['blocks'],pairs);assert z['label']=='NULL_CERTIFIED'and z['checks']==cert['checks']
   assert negativekeys==arm['negative_keys']and negativecaps>=arm['negative_caps']
   passed=sum(x>=1007 for x in grades)>=3 and not negativekeys and not negativecaps and all(len(c['calls'])==408 for c in contexts);admit=next(a for a in read(R/'GATE_ADMISSION1014.json')['arms']if a['A']==A);assert passed==admit['passed'];gate.append(dict(A=A,correct=grades,passed=passed,negative_caps=negativecaps,campaign_reported_pass=arm['passed']))
 # Recount each null-first actual menu from the saved call schedule and bytes.
 eye_recounts=[]
 for tag in ['A4_A27','A4_A30','CL_EYE_A27']:
  rp=R/f'{tag}_RESULT1014.json'
  if not rp.exists():continue
  out=read(rp);A=out['A'];cs=read(G/f'{tag}_CONTEXTS1014.json');expected=[]
  if tag.startswith('CL'):
   eligible=set(read(R/'CL_ADMISSION1014.json')['eligible']);fs=[m for m in read(R/'CL_MENU_FREEZE1014.json')['menus']if m['family']in eligible];pre='CL_'
  else:
   fs=[m for m in read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')['menus']if m['A']==A];pre=''
  for m in fs:
   menu=read(G/f'{pre}menu_{m["family"]}_A{A}.json')
   for kind in ['real','D1','D2']:expected+=menu[kind]
  assert len(expected)==out['menu'];parents={i:read(G/'inputs'/f'{tag}_n{i}.json')['ct']for i in range(4)};parents[None]=read(G/'inputs'/f'{tag}_parent.json')['ct']
  seen_calls=set();wkeys={'null':0,'eye':0};caps={'null':0,'eye':0};nums={'null':0,'eye':0};kinds={k:0 for k in ['real','D1','D2']}
  for q in cs:
   e=expected[q['rank']];assert e['id']==q['entry']and e['kind']==q['kind'];key=(q['role'],q['null'],q['rank']);assert key not in seen_calls;seen_calls.add(key)
   if q['role']=='eye':assert nums['null']==4*len(expected)and not wkeys['null']and not caps['null']
   distinct=[]
   for n in q['physical']:
    pp=parse(G/'inputs'/(n+'.in'));assert pp['ct']==parents[q['null']];assert pp['crib']==[[ALPH[A].index(c)for c in x]for x in e['prefixes']]
    distinct +=[json.loads(x)for x in(G/'outputs'/(n+'.jsonl')).read_text().splitlines()][:-1]
   count=len({digest(h)for h in distinct});assert count==q['witnesses']
   role=q['role'];wkeys[role]+=count;caps[role]+=not q['summary']['exhaustive'];nums[role]+=1
   if role=='eye':kinds[q['kind']]+=1
  assert [nums['null'],nums['eye'],wkeys['null'],wkeys['eye'],caps['null'],caps['eye']]==[out['null_calls'],out['eye_calls'],out['null_keys'],out['eye_keys'],out['null_caps'],out['eye_caps']]
  assert kinds==out['counts']
  emptystatus=nums['eye']==len(expected)and nums['null']==4*len(expected)and not any(wkeys.values())and not any(caps.values())
  assert (out['status']=='EYE_EMPTY')==emptystatus
  # Check certificates independently from saved parent/null values and frozen masks.
  from m74g_1014_nulls import certificate
  for i,c in enumerate(read(R/f'{tag}_NULL_CERTIFICATES1014.json')):
   check=certificate(parents[None],parents[i],c['permutation'],c['blocks']);assert check['label']=='NULL_CERTIFIED'and check['checks']==c['checks']
  eye_recounts.append(dict(tag=tag,status=out['status'],calls=nums,keys=wkeys,caps=caps,all_menu_schedules_and_null_certificates_match=True))
 # CL power: independently select numeric(keyword,naming), regrade from bytes.
 cl_recounts=[]
 if(R/'CL_POWER1014.json').exists():
  for f in read(R/'CL_POWER1014.json')['families']:
   cs=read(G/f'CL_POWER_CONTEXTS_{f["family"]}_1014.json');correct=[];wrong=capcount=0
   for c in cs:
    ans=read(G/'answers'/(c['name']+'.json'));hs=[]
    for q in c['calls']:
     for n in q['physical']:hs +=[json.loads(x)for x in(G/'outputs'/(n+'.jsonl')).read_text().splitlines()][:-1]
     if q['entry']!=ans['truth_entry']:wrong+=q['witnesses']
     capcount+=not q['summary']['exhaustive']
    hs.sort(key=lambda h:(h['w'],h['q']));h=hs[0]if hs else None;n=sum(x==y for a,b in zip(h['text'],ans['text'])for x,y in zip(a,b))if h else 0;correct.append(n)
    assert n==next(g for g in f['plants']if g['name']==c['name'])['correct']
   passed=correct==[1027,1027]and wrong==0 and capcount==0 and all(len(c['calls'])==f['menu']for c in cs)
   assert [passed,wrong,capcount]==[f['passed'],f['wrong_keys'],f['caps']];cl_recounts.append(dict(family=f['family'],correct=correct,passed=passed))
 pins=read(R/'PINS1014.json')
 for name,v in pins['files'].items():assert sha(Path(name)if name.startswith('/')else ROOT/name)==v['sha256'],name
 write(R/'RECOUNT1014.json',dict(passed=True,calls=len(calls),witnesses=witnesses,reencrypted_characters=characters,sealed_outputs=sealentries,stats=stats,gates=gate,eyes=eye_recounts,CL_power=cl_recounts,all_original_pins_preserved=True,unique_key_hashes=len(set(keyhashes)),input_seal_entries=input_seals,source='separate saved-input parser and raw output census, no search/campaign imports'))
 clock('stage4_recount_pass',calls=len(calls),witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
