import csv,hashlib,itertools,json,math,re,sys,time
from pathlib import Path
P=Path('results/tb3_fresh_long_return_census_20261029');G=P/'generated'; SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated')
MASK='0000111100001111111111111'
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def digest(v):return hashlib.sha256(json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def stream(a,b,limit):
 n=min(len(a),len(b));d=0
 while d<n and a[d]==b[d]:d+=1
 if not d or d==n:return None
 end=min(n,d+1+limit) if limit is not None else n
 runs=[];start=None;returns=0;early=0;s2=0
 for k in range(d+1,end+1):
  eq=k<end and a[k]==b[k]
  if eq:
   returns+=1;s2+=k<=d+32;early+=k<=d+8
   if start is None:start=k
  elif start is not None:runs.append([start,k]);start=None
 mask=n>=d+25 and all((a[d+k]==b[d+k])==(c=='1') for k,c in enumerate(MASK))
 return dict(d=d,end=end,body_end=n,opportunities=end-d-1,mask_opportunity=n>=d+25,mask=mask,runs=runs,returns=returns,s2=s2,early=early,clipped=end<n)
def direct(a,b,limit):
 n=min(len(a),len(b));bits=''.join('1' if a[k]==b[k] else '0' for k in range(n));m=re.match('1+0',bits)
 if not m:return None
 d=m.end()-1;end=min(n,d+1+limit) if limit is not None else n;s=bits[d+1:end];runs=[[d+1+x.start(),d+1+x.end()] for x in re.finditer('1+',s)]
 return dict(d=d,end=end,body_end=n,opportunities=len(s),mask_opportunity=n>=d+25,mask=bits[d:d+25]==MASK,runs=runs,returns=s.count('1'),s2=s[:32].count('1'),early=s[:8].count('1'),clipped=end<n)
def pairrows(S):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  for scope,limit in [('lag64',64),('body',None)]:
   a=stream(S[i],S[j],limit);b=direct(S[i],S[j],limit);assert a==b,(i,j,scope,a,b)
   out.append(dict(i=i,j=j,scope=scope,eligible=a is not None,**(a or {})))
 return out
def summarise(rows,drop=False):
 a=[x for x in rows if x['eligible'] and (not drop or (x['i'],x['j'])!=(0,1))];runs=[e-s for x in a for s,e in x['runs']];returns=sum(x['returns'] for x in a)
 return dict(eligible=len(a),opportunities=sum(x['opportunities'] for x in a),mask_opportunities=sum(x['mask_opportunity'] for x in a),Lmax=max(runs,default=0),N4=sum(x>=4 for x in runs),N8=sum(x>=8 for x in runs),RF=sum(x for x in runs if x>=2)/returns if returns else None,returns=returns,S2=sum(x['s2'] for x in a),early=sum(x['early'] for x in a),any13=any(x>=13 for x in runs),mask=any(x['mask'] for x in a))
def prep():
 count=0
 for n in range(17):
  for k in range(1<<n):
   a=[0]*n;b=[0 if k>>i&1 else 1 for i in range(n)]
   for lim in (64,None):assert stream(a,b,lim)==direct(a,b,lim)
   count+=1
 fixtures=[]
 for d in range(1,33):fixtures.append('1'*d+'0'+'1'*13+'0')
 fixtures+=['1'*24+MASK,'1'*24+MASK[:-1]+'0','1'*4+'0'+'1'*14+'0','1'*4+'0'+'1'*12+'0'+'1','1'*4+'0'+'0'*51+'1'*13+'0','1'*4+'0'+'1'*13,'0'+'1'*40,'1'*40,'1'*5+'0'+'0'*30]
 for bits in fixtures:
  a=[0]*len(bits);b=[0 if z=='1' else 1 for z in bits]
  for lim in (64,None):assert stream(a,b,lim)==direct(a,b,lim)
 assert stream([0]*49,[0 if z=='1' else 1 for z in '1'*24+MASK],64)['mask']
 assert stream([0]*48,[0 if z=='1' else 1 for z in '1'*24+MASK[:-1]],64)['mask_opportunity']==False
 assert summarise([dict(i=0,j=1,scope='lag64',eligible=True,**stream([0]*36,[0]*5+[1]*31,64))])['RF'] is None
 (P/'PREPARATION.json').write_text(json.dumps(dict(status='PASS',binary_strings=count,long_fixtures=len(set(fixtures)),checks=['clipping','no prefix','no mismatch','zero RF','mask boundary','direct/stream']),indent=2)+'\n')
def physical(q,score):
 key=q['key']; chars=0
 for pt,ct in zip(q['pt'],q['S']):
  pos=[0]*83
  for site,label in enumerate(key['deck']):pos[label]=site
  decoded=[];encoded=[]
  for c in ct:
   matches=[a for a,s in enumerate(key['read']) if pos[c]==s];assert len(matches)==1;a=matches[0];decoded.append(a);encoded.append(pos.index(key['read'][a])); inv=[0]*83
   for dest,origin in enumerate(key['actions'][a]):inv[origin]=dest
   pos=[inv[p] for p in pos]
  assert decoded==pt and encoded==ct;chars+=len(ct)
 assert chars==1027
 lags=[0]*64;opp=[0]*64
 for i,j in itertools.combinations(range(9),2):
  a,b=q['S'][i],q['S'][j];n=min(len(a),len(b));d=next((k for k in range(n) if a[k]!=b[k]),n)
  if d==0 or d==n:continue
  for z in range(1,min(65,n-d)):opp[z-1]+=1;lags[z-1]+=a[d+z]==b[d+z]
 assert lags==score['lag_counts'] and opp==score['opportunities'] and sum(lags[:32])==score['S2']
 return chars
def load():
 jobs=json.loads((SRC/'main_v2_jobs.json').read_text());pack=[json.loads(x) for x in (SRC/'main_v2_packets.jsonl').open()];scores=[json.loads(x) for x in (SRC/'main_v2_scores.jsonl').open()]
 assert len(jobs)==len(pack)==len(scores)==512
 for rows in (jobs,pack,scores):assert len({(x['trial'],x['id']) for x in rows})==512
 assert {(x['trial'],x['id']) for x in jobs}=={(x['trial'],x['id']) for x in pack}=={(x['trial'],x['id']) for x in scores}
 by={(x['trial'],x['id']):x for x in pack};sc={(x['trial'],x['id']):x for x in scores};trials=list(dict.fromkeys(x['trial'] for x in jobs));assert len(trials)==256
 from collections import Counter
 assert Counter(by[t,'T0']['language'] for t in trials)=={'en':128,'fi':128}
 for t in trials:
  a,b=by[t,'T0'],by[t,'TB3'];assert a['key']==b['key'] and a['key_hash']==digest(a['key'])==b['key_hash'] and a['source_hash']==digest(a['pt'])==b['baseline_source_hash'] and b['source_hash']==digest(b['pt']);assert a['language']==b['language'] and a['book']==b['book'] and a['source_trial']==b['source_trial'] and a['key_trial']==b['key_trial']
 return trials,by,sc
def run(mode):
 trials,by,sc=load()
 if mode=='pilot':
  trials=[t for lang in ('en','fi') for t in [v for v in trials if by[v,'T0']['language']==lang][:4]]
 t0=time.monotonic();chars=0
 with (G/(mode+'_pairs.jsonl')).open('x') as f,(G/(mode+'_detector_input.jsonl')).open('x') as h:
  for t in trials:
   for arm in ('T0','TB3'):
    q=by[t,arm];chars+=physical(q,sc[t,arm]);rows=pairrows(q['S']);identity=[t,arm];f.write(json.dumps(dict(identity=identity,language=q['language'],book=q['book'],pairs=rows),separators=(',',':'))+'\n');h.write(json.dumps(dict(uid=identity,S=q['S']),separators=(',',':'))+'\n')
  f.write(json.dumps(dict(footer=2*len(trials),characters=chars))+'\n')
 print(json.dumps(dict(mode=mode,groups=len(trials),characters=chars,seconds=time.monotonic()-t0)),flush=True)
if __name__=='__main__':{'prep':prep,'pilot':lambda:run('pilot'),'main':lambda:run('main')}[sys.argv[1]]()
