import os,json,hashlib,sys,math,collections,statistics,datetime
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu
R=Path('results/return_window_redteam_20261029'); BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); GEN=R/'generated'
WINS=(16,32,64); EYE={16:32,32:66,64:83}; B=110.9041095890411; C=32.50913242009129
L=[98,102,117,101,136,123,118,119,113]; P=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]; MASK=[24,24,24,5,9,5,20,20,20]
def clock(label):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def dump(name,x): (R/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pair(a,b,w):
 n=min(len(a),len(b)); d=0
 while d<n and a[d]==b[d]:d+=1
 if d==0 or d==n:return [d,0,0]
 end=min(n,d+w+1);return [d,sum(a[t]==b[t] for t in range(d+1,end)),end-d-1]
def score(S,w):
 rows=[]
 for i in range(9):
  for j in range(i+1,9): rows.append([i,j]+pair(S[i],S[j],w))
 return rows
def direct(a,b,w):
 a=np.asarray(a);b=np.asarray(b); n=min(len(a),len(b)); dif=np.flatnonzero(a[:n]!=b[:n]);
 if not len(dif) or dif[0]==0:return [int(dif[0]) if len(dif) else n,0,0]
 d=int(dif[0]);return [d,int(np.count_nonzero(a[d+1:min(n,d+w+1)]==b[d+1:min(n,d+w+1)])),min(w,n-d-1)]
def bc(S):
 cs=[]
 for s,m in zip(S,MASK):cs.append(collections.Counter(s[m:]))
 N=sum(sum(x.values()) for x in cs); total=collections.Counter()
 for x in cs:total.update(x)
 b=(83*sum(v*v for v in total.values())-N*N)/N
 # integer formulation of cross-message covariance
 cross=sum(sum(cs[i][a]*cs[j][a] for a in range(83))-sum(cs[i].values())*sum(cs[j].values())/83 for i in range(9) for j in range(i+1,9))*166/N
 return b,cross
def getpaths():
 paths=[]
 for sub in ('finite_m_redteam_20261029','finite_m_card_s2_20261029','finite_m_refine_20261029'):
  mp=BASE/'results'/sub/'GENERATED_MANIFEST.json'; m=json.loads(mp.read_text())
  names=['main_m8.jsonl','main_m12.jsonl','main_m16.jsonl','main_m20.jsonl'] if 'redteam' in sub else ['main_packets.jsonl','main_scores.jsonl']
  for name in names:
   entry=next(z for z in m['files'] if z['path'].endswith('/generated/'+name)); p=BASE/'results'/sub/'generated'/name
   paths.append((str(p),entry['sha256'],entry['bytes']))
 return paths
def lines(p):
 with open(p) as f:
  for line in f:yield json.loads(line)
def stage1():
 clock('stage1 start'); paths=getpaths(); pin=[]
 for p,h,n in paths:
  if not Path(p).exists():pin.append({'path':p,'status':'MISSING'});continue
  actual=sha(Path(p));pin.append({'path':p,'sha256':actual,'expected':h,'bytes':Path(p).stat().st_size,'ok':actual==h and Path(p).stat().st_size==n})
 dump('PROVENANCE.json',pin)
 if any(not x.get('ok') for x in pin):raise RuntimeError('missing or unauthenticated inputs')
 pairs=[(i,j,P[k]) for k,(i,j) in enumerate((i,j) for i in range(9) for j in range(i+1,9))]
 geom={str(w):{'opportunities':sum(min(w,min(L[i],L[j])-d-1) for i,j,d in pairs),'deficits':[max(0,w-(min(L[i],L[j])-d-1)) for i,j,d in pairs]} for w in WINS}
 assert [geom[str(w)]['opportunities'] for w in WINS]==[576,1152,2304] and all(not any(geom[str(w)]['deficits']) for w in WINS)
 # Endpoint, all-identical, zero-prefix, unequal length and returns 1,W,W+1.
 assert pair([1,2],[1,3],16)==[1,0,0]
 assert pair([1,2],[1,2],16)==[2,0,0]
 assert pair([1,2],[3,2],16)==[0,0,0]
 assert pair([1,2],[1,2,3],16)==[2,0,0]
 boundary=[]
 for w in WINS:
  a=[0,1]+list(range(10,10+w+1));b=[0,2]+list(range(1000,1000+w+1))
  for k in (1,w,w+1):
   b[1+k]=a[1+k]; hit=pair(a,b,w);b[1+k]=1000+k-1; removed=pair(a,b,w)
   assert hit[1]-removed[1]==(k<=w)
   boundary.append([w,k,hit,removed])
  for cut in (1,w//2,w):
   shortened=a[:len(a)-cut]; x=pair(shortened,b,w); expected=max(0,w-(len(shortened)-2));assert w-x[2]==expected
   boundary.append([w,'cut',cut,x,expected])
 checked=0
 for m in (8,12,16,20):
  for x in list(lines(BASE/f'results/finite_m_redteam_20261029/generated/main_m{m}.jsonl'))[:8]:
   rows=score(x['S'],32); old=x['scores']; assert rows==old['rows'] and sum(r[3] for r in rows)==old['S2'] and sum(r[4] for r in rows)==old['opportunities']
   for w in (16,64):
    for i,j,d,s,o in score(x['S'],w):assert [d,s,o]==direct(x['S'][i],x['S'][j],w)
   checked+=1
 dump('ORACLES.json',{'geometry':geom,'boundary':boundary,'saved_packets':checked,'saved_per_pair_32':'PASS','independent_array_16_64':'PASS'});clock('stage1 complete')
def stage2():
 clock('stage2 start'); v=[]
 for m in (8,20):
  xs=[]; counts=collections.Counter()
  for x in lines(BASE/f'results/finite_m_redteam_20261029/generated/main_m{m}.jsonl'):
   if counts[x['language']]<32: xs.append(x); counts[x['language']]+=1
   if len(xs)==64: break
  assert counts=={'en':32,'fi':32}
  v.append([sum(r[3] for r in score(x['S'],64)) for x in xs])
 res=mannwhitneyu(*v,alternative='greater',method='asymptotic',use_continuity=True);auc=res.statistic/4096
 out={'n_each':64,'selection':'first 32 per language in manifest order, no score selection; calibration included in main','U':res.statistic,'p':res.pvalue,'auc':auc,'medians':[statistics.median(x) for x in v],'pass':res.pvalue<.01 and auc>=.75 and statistics.median(v[0])>statistics.median(v[1])}
 dump('PILOT.json',out);clock('stage2 complete');assert out['pass']
def summary(xs,w):
 ss=sorted(x['s'][str(w)] for x in xs); n=len(ss); eye=EYE[w]; lo=ss[math.ceil(.025*n)-1];hi=ss[math.ceil(.975*n)-1]
 return {'n':n,'median':statistics.median(ss),'central95':[lo,hi],'eye_inside':lo<=eye<=hi,'eye_lower_add_one':[1+sum(v<=eye for v in ss),n+1],'eye_upper_add_one':[1+sum(v>=eye for v in ss),n+1], 'b_tail':sum(x['b']>=B for x in xs),'corner':sum(x['b']>=B and x['s'][str(w)]<=eye for x in xs),'triple':sum(x['b']>=B and x['s'][str(w)]<=eye and x['c6']>=C for x in xs),'opportunities':sorted(set(x['o'][str(w)] for x in xs))}
def stage3():
 clock('stage3 start'); out={}; allrows=[]
 for cohort in ('step98','step92','step94'):
  if cohort=='step98': records=(x for m in (8,12,16,20) for x in lines(BASE/f'results/finite_m_redteam_20261029/generated/main_m{m}.jsonl'))
  else:
   folder='finite_m_card_s2_20261029' if cohort=='step92' else 'finite_m_refine_20261029';records=lines(BASE/f'results/{folder}/generated/main_packets.jsonl')
  groups=collections.defaultdict(list)
  for x in records:
   if x.get('arm','A')!='A' or x['law'] not in (('m8','m12','m16','m20') if cohort=='step98' else ('m8','m12','m16','m20','m24','m32')):continue
   b,c=bc(x['S']); scores={};op={}
   for w in WINS:
    rows=score(x['S'],w);scores[str(w)]=sum(r[3] for r in rows);op[str(w)]=sum(r[4] for r in rows)
   if cohort=='step98':assert scores['32']==x['scores']['S2'] and abs(b-x['scores']['b'])<1e-10
   y={'law':x['law'],'language':x['language'],'book':x['book'],'trial':x['trial'],'b':b,'c6':c,'s':scores,'o':op};groups[x['law']].append(y);allrows.append({'cohort':cohort,**y})
  out[cohort]={}
  for law,xs in sorted(groups.items()):
   row={'windows':{str(w):summary(xs,w) for w in WINS},'strata':{}}
   for field in ('language','book'):
    for value in sorted(set(str(x[field]) for x in xs)):
     ys=[x for x in xs if str(x[field])==value];row['strata'][field+':'+value]={str(w):summary(ys,w) for w in WINS}
   assert all(v['corner']<=v['b_tail'] for v in row['windows'].values());out[cohort][law]=row
 for law in ('m8','m12','m16','m20'):assert len(groups) or len(out['step98'][law])
 assert [out['step98'][f'm{m}']['windows']['32']['corner'] for m in (8,12,16,20)]==[0,0,0,3]
 stable=all(out['step98'][law]['windows'][str(w)]['corner']<=5 for law in out['step98'] for w in (16,64))
 sensitive=any(v['corner']>=13 and v['triple']>=5 and v['eye_inside'] for law in out['step98'].values() for w,v in law['windows'].items() if w in ('16','64'))
 out['reading']='WINDOW-STABLE' if stable else 'WINDOW-SENSITIVE' if sensitive else 'MIXED'
 dump('TABLES.json',out); (GEN/'rows.json').write_text(json.dumps(allrows)+'\n');dump('GENERATED_MANIFEST.json',{'files':[{'path':str(GEN/'rows.json'),'sha256':sha(GEN/'rows.json'),'bytes':(GEN/'rows.json').stat().st_size}]});clock('stage3 complete')
if __name__=='__main__': {'stage1':stage1,'stage2':stage2,'stage3':stage3}[sys.argv[1]]()
