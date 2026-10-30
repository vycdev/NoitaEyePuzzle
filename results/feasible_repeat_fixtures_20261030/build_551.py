import sys,random,math,json,subprocess,statistics,collections,pathlib
from count_551 import count,multi,eq,norm
ROOT=pathlib.Path(__file__).resolve().parent
L=[98,102,117,101,136,123,118,119,113]
O=[24,24,24,5,9,5,20,20,20]
KEYS=['coverage97','coverage300','coverage32','top1','top8','cross_same','long_fraction','long_short']
def nodouble(a):return all(x!=y for x,y in zip(a,a[1:]))
def shuffle(body,idx,rng,cap=10000):
 head=body[:idx]; tail=body[idx:]
 for attempt in range(1,cap+1):
  t=tail[:];rng.shuffle(t)
  if nodouble(head[-1:]+t):return head+t,attempt
 raise RuntimeError('NULL_CAP')
def body_free(n,excluded,r):
 out=[]
 while len(out)<n:
  x=[i for i in range(83) if i not in excluded];r.shuffle(x)
  if out and out[-1]==x[0]:x[0],x[1]=x[1],x[0]
  out.extend(x[:n-len(out)])
 return out
def packet(seed,length):
 r=random.Random(seed);out=[]
 for i,n in enumerate(L):
  # Three equal openings per declared groups and a protected distinct fork.
  group=[0,0,0,1,2,1,3,3,3][i]; head=[(t+group*25)%83 for t in range(O[i])]+[(60+i)%83]
  if len(head)>1 and head[-1]==head[-2]:head[-1]=(head[-1]+1)%83
  if i<2:
   labels=list(range(i*16,i*16+8)); planted=[labels[t%8] for t in range(length)]; tail=planted+body_free(n-len(head)-length,set(labels),r)
  else:tail=body_free(n-len(head),set(),r)
  if tail and head[-1]==tail[0]:
   if i<2: raise RuntimeError('plant boundary')
   tail[0],tail[1]=tail[1],tail[0]
  a=head+tail
  if not nodouble(a):raise RuntimeError('double')
  out.append(a)
 return out
def do_measure(packets):
 s=''.join('9\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in p) for p in packets)
 proc=subprocess.run([str(ROOT/'generated/measure')],input=s,text=True,capture_output=True,check=True)
 rows=[[float(x) for x in line.split()] for line in proc.stdout.splitlines()]
 eq(len(rows),len(packets));return [dict(zip(KEYS,row)) for row in rows]
def probs(p):
 out=[]
 for i,b in enumerate(p):
  c=collections.Counter(b[O[i]+1:]);a=count(c,left=b[O[i]]);den=multi(c)
  out.append({'numerator':str(a),'denominator':str(den),'p':a/den,'tail_counts':sorted(c.values(),reverse=True),'left_count':c.get(b[O[i]],0)})
 return out
def one(p,seed):
 r=random.Random(seed);out=[];ats=[]
 for i,b in enumerate(p):
  a,n=shuffle(b,O[i]+1,r);out.append(a);ats.append(n)
  eq(a[:O[i]+1],b[:O[i]+1]);eq(sorted(a[O[i]+1:]),sorted(b[O[i]+1:]))
  if not nodouble(a):raise AssertionError('double')
 return out,ats
def build(dst):
 dst.mkdir(parents=True,exist_ok=True); library=[]; pts=[]; records=[]
 for j,length in enumerate([32,36,40,44,48,52]):
  p=packet(55100+j,length);base,at=one(p,551100+j);pr=probs(p)
  if min(x['p'] for x in pr)<.001:raise AssertionError('infeasible')
  eq([len(x) for x in p],L);eq(sum(L),1027);eq(sum(L)-sum(x+1 for x in O),867)
  pts.extend([base,p]);library.append({'id':f'positive_{length}','length':length,'baseline':base,'positive':p,'probabilities':pr,'baseline_attempts':at})
 # Expected no rise: identical null and baseline.
 pts.extend([library[0]['baseline'],library[0]['baseline']])
 # Shuffle each independently with predeclared seeds; measurements cover every replicate.
 starts=len(pts); attempts=[]
 for j,item in enumerate(library):
  rr=[]
  for k in range(16):
   p,a=one(item['positive'],551300+j*16+k);pts.append(p);rr.append(a)
  attempts.append(rr)
 # null also normalised
 nullattempts=[]
 for k in range(16):
  p,a=one(library[0]['baseline'],551900+k);pts.append(p);nullattempts.append(a)
 scores=do_measure(pts)
 for j,item in enumerate(library):
  base,pos=scores[2*j:2*j+2]; stats=scores[starts+j*16:starts+(j+1)*16]
  def z(key):
   vals=[s[key] for s in stats];return (pos[key]-statistics.mean(vals))/max(1,statistics.stdev(vals))
  rise=pos['top1']-base['top1']
  if rise<=0:raise AssertionError((item['id'],base,pos))
  # cyclic 8-label witness has L-8 strength, with no literal matches.
  if pos['top1']<item['length']*(item['length']-8):raise AssertionError('witness')
  item['baseline_scores']=base;item['positive_scores']=pos;item['guaranteed_top1_rise']=rise
  item['positive_normalization']={'replicates':stats,'top8_z':z('top8'),'contrast_z':z('cross_same'),'attempts':attempts[j]}
 eq(scores[12],scores[13]);null={'expected':'no rise','baseline':scores[12],'value':scores[13],'normalization_scores':scores[-16:],'attempts':nullattempts}
 # Expected NULL_CAP on two-symbol profile, deterministic 10,000 trials.
 p=[2]+[0,1]*36+[0];r=random.Random(551541)
 try:shuffle(p,1,r)
 except RuntimeError as e:eq(str(e),'NULL_CAP');infeasible='NULL_CAP'
 else:raise AssertionError('infeasible unexpectedly succeeded')
 for item in library:(dst/(item['id']+'.json')).write_text(json.dumps(item,sort_keys=True,indent=2)+'\n')
 (dst/'controls.json').write_text(json.dumps({'null':null,'infeasible_expected':'NULL_CAP','infeasible_observed':infeasible},sort_keys=True,indent=2)+'\n')
 (dst/'probabilities.json').write_text(json.dumps({x['id']:x['probabilities'] for x in library},sort_keys=True,indent=2)+'\n')
 print(json.dumps({'fixtures':[{ 'id':x['id'],'rise':x['guaranteed_top1_rise'],'base':x['baseline_scores']['top1'],'positive':x['positive_scores']['top1'],'min_p':min(q['p'] for q in x['probabilities'])} for x in library], 'max_attempts':max(max(a) for group in attempts for a in group),'control':infeasible},indent=2))
if __name__=='__main__':build(pathlib.Path(sys.argv[1]))
