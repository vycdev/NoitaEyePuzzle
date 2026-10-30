import os,json,datetime,hashlib,random,re,itertools,collections,statistics,sys
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from scipy.stats import spearmanr
P=Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane10')
RAW=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/raw.jsonl')
SCO=RAW.parent/'scores.jsonl'
LF=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated')
L=[98,102,117,101,136,123,118,119,113]; K=[8,16,32]
def clock(stage):
 t=datetime.datetime.now(datetime.timezone.utc); start=datetime.datetime.fromisoformat('2026-10-30T07:13:44+00:00'); elapsed=(t-start).total_seconds(); assert elapsed<9000
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=t.isoformat(),elapsed_seconds=elapsed))+'\n')
def save(path,x): path.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def canonical(x):return json.dumps(json.loads(json.dumps(x,ensure_ascii=False)),sort_keys=True,ensure_ascii=False)
def opening(i,j):
 if i<3 and j<3:return 24
 if i>=3 and j>=3:
  if i in (6,7,8) and j in (6,7,8):return 20
  if i in (4,6,7,8) and j in (4,6,7,8):return 9
  return 5
 return 2
def measure(bodies,masked=False):
 masks={k:[set() for _ in bodies] for k in K}; longest=0
 for a,b in itertools.combinations(range(len(bodies)),2):
  cutoff=opening(a,b) if masked else 0
  x,y=bodies[a],bodies[b]; idx=collections.defaultdict(list)
  for j in range(cutoff,len(y)-7):idx[tuple(y[j:j+8])].append(j)
  for i in range(cutoff,len(x)-7):
   for j in idx.get(tuple(x[i:i+8]),[]):
    if i>cutoff and j>cutoff and x[i-1]==y[j-1]:continue
    n=8
    while i+n<len(x) and j+n<len(y) and x[i+n]==y[j+n]:n+=1
    longest=max(longest,n)
    for k in K:
     if n>=k:masks[k][a].update(range(i,i+n));masks[k][b].update(range(j,j+n))
  if longest<8:
   for i in range(cutoff,len(x)):
    for j in range(cutoff,len(y)):
     n=0
     while i+n<len(x) and j+n<len(y) and x[i+n]==y[j+n]:n+=1
     longest=max(longest,n)
 return {'coverage':{str(k):sum(map(len,masks[k]))/sum(map(len,bodies)) for k in K},'longest':longest}
def runmax(S):
 best=0
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b)); d=0
  while d<n and a[d]==b[d]:d+=1
  if not 0<d<n:continue
  run=0
  for pos in range(d+1,min(n,d+65)):
   run=run+1 if a[pos]==b[pos] else 0;best=max(best,run)
 return best
def batchread(p):return [json.loads(l) for l in p.open()]
def books():
 specs=json.loads((ROOT/'results/natural_sharing_spectrum_unplanted_20261030/SOURCES.json').read_text()); out=[]
 for x in specs:
  raw=(ROOT/x['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==x['sha256']
  s=raw.decode('utf-8-sig');s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S);s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I)[0].upper();s=re.sub('[^A-Z]+' if x['language']=='en' else '[^A-ZÄÖÅ]+',' ',s).strip();assert hashlib.sha256(s.encode()).hexdigest()==x['normalized_sha256'];out.append((x,s))
 return out
def baseline(book,src,t):
 x,s=book;r=random.Random(558100000+t*100+{'U1':1,'U3':3}[src]+(0 if x['language']=='en' else 10));starts=[r.randrange(len(s)-n+1) for n in L]; b=[s[p:p+n] for p,n in zip(starts,L)]
 if src=='U3':
  for g,n in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20),([0,1,2],24)]:
   p=b[g[0]][:n]
   for i in g[1:]:b[i]=p+b[i][n:]
 return b
def row(x,stream):
 assert len(x['pt'])==9 and list(map(len,x['pt']))==L
 assert hashlib.sha256(json.dumps(x['pt'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==x['source_hash']
 actual=[]
 for i,j in itertools.combinations(range(9),2):
  n=0
  while n<min(len(x['pt'][i]),len(x['pt'][j])) and x['pt'][i][n]==x['pt'][j][n]:n+=1
  assert n>=opening(i,j);actual.append(n)
 return dict(stream=stream,trial=x['trial'],language=x['language'],book=x['book'],source_hash=x['source_hash'],body_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],planned_pair_openings=[opening(i,j) for i,j in itertools.combinations(range(9),2)],actual_pair_openings=actual,full=measure(x['pt']),masked=measure(x['pt'],True))
def quant(v):return [float(x) for x in np.quantile(v,[.025,.5,.975])]
def main():
 clock('before controls'); controls=[]
 def test(name,expected,actual):controls.append(dict(name=name,expected=expected,actual=actual,pass_=canonical(expected)==canonical(actual)))
 identical=[list(range(40)) for _ in range(9)];test('identical',{'8':1.,'16':1.,'32':1.},measure(identical)['coverage'])
 # Nine distinct 40-token bodies; only first pair share 20 tokens; 40/360 positions.
 b=[list(range(i*100,(i+1)*100))[:40] for i in range(9)]; rng=random.Random(56720)
 for body in b:rng.shuffle(body)
 b[1][10:30]=b[0][10:30];test('planted 20 in nine',{'8':40/360,'16':40/360,'32':0.},measure(b)['coverage'])
 rng=random.Random(567);b=[rng.sample(list(range(40)),40) for _ in range(9)];test('shuffled',0.,measure(b)['coverage']['16'])
 test('mask excludes opening',{'8':0.,'16':0.,'32':0.},measure([list(range(24))+list(range(100,140)),list(range(24))+list(range(200,240))],True)['coverage'])
 bs=books(); ref=json.loads((ROOT/'results/natural_sharing_spectrum_unplanted_20261030/SUMMARY.json').read_text()); bas={}
 for lang in ('en','fi'):
  pool=[b for b in bs if b[0]['language']==lang]
  for src in ('U1','U3'):
   vals=[measure(baseline(pool[t%len(pool)],src,t))['coverage'] for t in range(64)]; med={str(k):statistics.median(v[str(k)] for v in vals) for k in K};bas[lang+'/'+src]=med
   for k in K:
    old=ref[lang+'/'+src+'/all']['arms']['natural'][str(k)]; lower=0 if src=='U1' or k==32 else (0.10 if k==16 else 0.10);upper=old['p95'];controls.append(dict(name=f'558 {lang} {src} {k}',expected=f'{lower} <= median <= {upper}',actual=med[str(k)],pass_=lower<=med[str(k)]<=upper))
 save(P/'CONTROLS.json',dict(tests=controls,baseline_64=bas,fixes=['Control fixture corrected to shuffle each distinct-symbol background before planting; numerical expectation unchanged. Entire harness rerun once.']));assert all(t['pass_'] for t in controls);clock('controls passed')
 clock('before pilot');raw=batchread(RAW);assert hashlib.sha256(RAW.read_bytes()).hexdigest()=='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5';assert len(raw)==384 and len({x['trial'] for x in raw})==384
 pilot=[row(x,'K0') for x in raw[:32]];save(P/'PILOT.json',pilot);clock('pilot passed')
 clock('before main'); rows=[row(x,'K0') for x in raw];lf=[]
 for stage in ('pilot','main'):
  packets=batchread(LF/(stage+'_packets.jsonl'))
  lf += [x for x in packets if x['id'] in ('TC5','TC6') and not x['control']]
 for x in lf:rows.append(row(x,'LF4-'+x['id']))
 a={(x['stage'],x['trial']):x['source_hash'] for x in lf if x['id']=='TC5'};b={(x['stage'],x['trial']):x['source_hash'] for x in lf if x['id']=='TC6'};assert a==b and len(a)*2==len(lf)
 scores={x['trial']:x for x in batchread(SCO)};assert len(scores)==384
 for x,r in zip(raw,rows):
  s=scores[x['trial']];r.update(S2=s['S2'],E8=s['E8'],Lmax=runmax(x['S']))
 save(G/'rows.json',rows)
 summary={}
 for stream in ('K0','LF4-TC5','LF4-TC6'):
  for lang in ('en','fi'):
   sub=[r for r in rows if r['stream']==stream and r['language']==lang];assert sub
   summary[stream+'/'+lang]={'n':len(sub),'full':{str(k):quant([r['full']['coverage'][str(k)]*100 for r in sub]) for k in K},'masked':{str(k):quant([r['masked']['coverage'][str(k)]*100 for r in sub]) for k in K},'masked_longest':quant([r['masked']['longest'] for r in sub]),'beyond_fraction':sum(r['masked']['coverage']['16']>ref[lang+'/U2/all']['arms']['natural']['16']['p95'] for r in sub)/len(sub)}
 corr={key:dict(rho=float(spearmanr([r['masked']['coverage']['16'] for r in rows[:384]],[r[key] for r in rows[:384]]).statistic),p=float(spearmanr([r['masked']['coverage']['16'] for r in rows[:384]],[r[key] for r in rows[:384]]).pvalue)) for key in ('S2','E8','Lmax')}
 save(P/'COUNTS.json',dict(summary=summary,correlations=corr,n_K0=384,n_lf4=len(lf),LF4_stages={st:sum(x['stage']==st for x in lf) for st in ('pilot','main')},baseline_558={k:v for k,v in ref.items() if k.endswith('/all')},denominator=1027,mask='For each pair, both starts >= planned shared prefix; all positions remain in denominator',raw_sha256=hashlib.sha256(RAW.read_bytes()).hexdigest()));clock('main complete')
 clock('before rebuild');d=G/'rebuild';d.mkdir(exist_ok=False);rebuilt=[row(raw[i*12],'K0') for i in range(32)];save(d/'rows.json',rebuilt);original=[{k:v for k,v in rows[i*12].items() if k not in ('S2','E8','Lmax')} for i in range(32)];equal=canonical(original)==canonical(rebuilt);save(P/'REBUILD.json',dict(n=32,selection='every twelfth K0 row',empty_destination=True,canonical_equal=equal));assert equal;clock('rebuild passed')
if __name__=='__main__':main()
