import itertools, json, hashlib, re, sys, time, os
from pathlib import Path
P=Path('results/be_grid_long_run_census_20261029'); G=P/'generated'/'completion'
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/be_rate_length_map_20261029')
def digest(x): return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def stream(a,b):
 n=min(len(a),len(b));d=0
 while d<n and a[d]==b[d]: d+=1
 if d==0 or d==n:return None
 runs=[];s=None
 for k in range(d+1,n+1):
  eq=k<n and a[k]==b[k]
  if eq and s is None:s=k
  if not eq and s is not None:runs.append([s,k]);s=None
 mask=n>=d+25 and all(a[d+k]!=b[d+k] if k<4 or 8<=k<12 else a[d+k]==b[d+k] for k in range(25))
 return d,runs,mask,n
def direct(a,b):
 n=min(len(a),len(b)); bits=''.join('1' if x==y else '0' for x,y in zip(a[:n],b[:n])); m=re.match(r'1+0',bits)
 if not m:return None
 d=m.end()-1; runs=[[d+1+x.start(),d+1+x.end()] for x in re.finditer(r'1+',bits[d+1:])]
 return d,runs,bits[d:d+25]=='0000111100001111111111111',n
def scan(S):
 pairs=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j]; x=stream(a,b);y=direct(a,b)
  assert x==y,(i,j,x,y)
  if x is None:continue
  d,runs,mask,n=x; end=min(n,d+65); primary=[[s,min(e,end)] for s,e in runs if s<end and min(e,end)-s>=13];whole=[r for r in runs if r[1]-r[0]>=13]
  pairs.append({'i':i,'j':j,'d':d,'lengths':[len(a),len(b)],'end':n,'lag_opportunities':max(0,end-d-1),'censored':end<n,'mask_opportunities':int(n>=d+25),'mask':mask,'runs':runs,'primary':primary,'whole':whole})
 return pairs

def prep():
 n=0
 for length in range(17):
  for bits in itertools.product(range(2),repeat=length):
   a=[0]*length;b=[0 if z else 1 for z in bits];assert stream(a,b)==direct(a,b);n+=1
 fixtures=[]
 def f(bits,expected):
  a=[0]*len(bits); b=[0 if c=='1' else 1 for c in bits]; x=stream(a,b);assert x==direct(a,b);assert expected(x),(bits,x);fixtures.append(bits)
 for d in range(1,33):
  bits='1'*d+'0'+'1'*13+'0'; f(bits,lambda x,d=d:x[0]==d and x[1]==[[d+1,d+14]] and not x[2])
 pattern='000011110000'+'1'*13
 f('1'*24+pattern,lambda x:x[0]==24 and x[2] and x[1][-1]==[36,49])
 f('1'*24+pattern[:-1]+'0',lambda x:not x[2])
 f('1'*3+'0'+'0'*50+'1'*13+'0',lambda x:x[1]==[[54,67]])
 f('1'*3+'0'+'0'*51+'1'*13+'0',lambda x:x[1]==[[55,68]])
 f('1'*3+'0'+'1'*13,lambda x:x[1]==[[4,17]])
 f('0'+'1'*30,lambda x:x is None);f('1'*30,lambda x:x is None)
 (P/'PREPARATION.json').write_text(json.dumps({'exhaustive_strings':n,'distinct_long_fixtures':len(set(fixtures)),'status':'PASS'},indent=2)+'\n')

def physical(row,key):
 pt=[]; out=[]
 for body in row['S']:
  deck=key['deck'][:]; decoded=[]; encoded=[]
  for c in body:
   a=next((i for i,p in enumerate(key['read']) if deck[p]==c),None);assert a is not None
   decoded.append(a);encoded.append(deck[key['read'][a]])
   new=[None]*83
   for dest,origin in enumerate(key['actions'][a]):new[dest]=deck[origin]
   deck=new
  pt.append(decoded);out.append(encoded)
 assert pt==row['pt'] and out==row['S']
 assert all(all(x!=y for x,y in zip(s,s[1:])) for s in row['S'])
 assert [len(x) for x in pt]==[98,102,117,101,136,123,118,119,113]
 prefixes=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
 for bodies in (pt,row['S']):
  assert [next((k for k,(a,b) in enumerate(zip(bodies[i],bodies[j])) if a!=b),min(len(bodies[i]),len(bodies[j]))) for i,j in itertools.combinations(range(9),2)]==prefixes
 replay=[]
 for body in pt:
  deck=key['deck'][:]; z=[]
  for a in body:
   z.append(deck[key['read'][a]]); deck=[deck[v] for v in key['actions'][a]]
  replay.append(z)
 assert replay==row['S']
 lag=[0]*32
 for i,j in itertools.combinations(range(9),2):
  x=stream(row['S'][i],row['S'][j])
  if x:
   d,_,_,n=x
   for k in range(1,min(33,n-d)):lag[k-1]+=row['S'][i][d+k]==row['S'][j][d+k]
 assert sum(lag)==row['metrics']['S2'] and sum(lag[:8])==row['metrics']['early'] and lag==row['metrics']['lag']
 return sum(map(len,pt))
def process(mode):
 expected={'pilot':(607447,'e79e27d33cc044dc1b84f30c9549ebb46b2cb676bf57fe9100cb62590c8937c1',8,7),'main':(5369656,'985a6f377f7cff6fb32fe0c347374839866f32693af05a41fd83696d0f70a7db',32,17)}[mode]
 path=SRC/'generated'/f'{mode}.jsonl'; q=pin(path);assert (q['bytes'],q['sha256'])==expected[:2]
 rows=[json.loads(l) for l in path.open()];assert len(rows)==expected[2]*expected[3]
 base={r['trial']:r for r in rows if r['id']=='T0'};assert len(base)==expected[2]
 seen=set();chars=0
 with (G/(mode+'_census.jsonl')).open('x') as f, (G/(mode+'_detector_input.jsonl')).open('x') as h:
  for r in rows:
   b=base[r['trial']]; ident=(r['trial'],r['id'],r.get('p'),r.get('L'));assert ident not in seen;seen.add(ident)
   assert digest(b['key'])==r['key_hash'] and digest(b['pt'])==b['source_hash'];assert r['id']=='T0' or r['baseline_hash']==b['source_hash']
   assert r['language']==b['language'] and r['book']==b['book'];chars+=physical(r,b['key']); pairs=scan(r['S']);
   result={'identity':ident,'language':r['language'],'book':r['book'],'pairs':pairs,'any13':any(x['primary'] for x in pairs),'whole13':any(x['whole'] for x in pairs),'mask':any(x['mask'] for x in pairs),'fixed_mask':any(x['i']==0 and x['j']==1 and x['mask'] for x in pairs),'fixed_d24':any(x['i']==0 and x['j']==1 and x['mask'] and x['d']==24 for x in pairs),'Lmax':max((min(e,min(x['end'],x['d']+65))-s for x in pairs for s,e in x['runs'] if s<min(x['end'],x['d']+65)),default=0)}
   f.write(json.dumps(result,separators=(',',':'))+'\n');h.write(json.dumps({'uid':ident,'S':r['S']},separators=(',',':'))+'\n')
  f.write(json.dumps({'footer':len(rows),'characters':chars})+'\n')
 print(mode,len(rows),chars)
if __name__=='__main__':
 {'prep':prep,'pilot':lambda:process('pilot'),'main':lambda:process('main')}[sys.argv[1]]()
