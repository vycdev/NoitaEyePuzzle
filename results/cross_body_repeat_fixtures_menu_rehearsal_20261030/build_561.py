import sys,random,math,json,subprocess,statistics,collections,pathlib
from count_561 import count,multi,eq,norm
ROOT=pathlib.Path(__file__).resolve().parent
L=[98,102,117,101,136,123,118,119,113]
O=[24,24,24,5,9,5,20,20,20]
KEYS=['coverage97','coverage300','coverage32','top1','top8','cross_same','long_fraction','long_short','same8','opportunity_ratio']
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
 eq(len(packets),len(rows));return [dict(zip(KEYS,row)) for row in rows]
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
  eq(b[:O[i]+1],a[:O[i]+1]);eq(sorted(b[O[i]+1:]),sorted(a[O[i]+1:]))
  if not nodouble(a):raise AssertionError('double')
 return out,ats

# Expected values precede observed values in every control; eq round-trips both.
def check(expected, observed): eq(expected, observed)

def make_packet(seed, length, pairs):
 r=random.Random(seed); p=packet(seed,0)
 for pairno,(i,j) in enumerate(pairs):
  n=max(24,length)
  # Three repeated symbols; their earlier and later positions are all distinct.
  labels=list(range(83)); r.shuffle(labels)
  word=labels[:length-3]+labels[:3]
  if length<24: word+=labels[length-3:24-3]
  mapped=[(x+37)%83 for x in word]
  check(len(word)-3,len(set(word))); check(True,len({tuple(word[t:t+4]) for t in range(len(word)-3)})==len(word)-3)
  for body,seq in ((i,word),(j,mapped)):
   start=O[body]+1+pairno*0
   p[body][start:start+n]=seq
   # Swap a background entry if a boundary double is introduced.
   if start and p[body][start-1]==p[body][start]: raise ValueError('start boundary')
   if start+n<len(p[body]) and p[body][start+n-1]==p[body][start+n]:
    for k in range(start+n+1,len(p[body])):
     p[body][start+n],p[body][k]=p[body][k],p[body][start+n]
     if nodouble(p[body]):break
     p[body][start+n],p[body][k]=p[body][k],p[body][start+n]
   check(True,nodouble(p[body])); check(1,sum(p[body][t:t+length]==seq[:length] for t in range(len(p[body])-length+1)))
 return p

def make_within(seed):
 p=packet(seed,0); r=random.Random(seed); labels=list(range(83));r.shuffle(labels)
 word=labels[:21]+labels[:3]; mapped=[(x+37)%83 for x in word]; i=4; start=O[i]+1
 p[i][start:start+48]=word+mapped
 if not nodouble(p[i]):raise ValueError('within boundary')
 return p

def normrows(raw, refs):
 out={}
 for key in KEYS[:8]:
  vals=[x[key] for x in refs]; out[key]=(raw[key]-statistics.mean(vals))/max(1,statistics.stdev(vals))
 out['top8_z']=out['top8'];out['top8_z_contrast']=out['cross_same']
 return out

def build(dst):
 dst.mkdir(parents=True,exist_ok=True)
 specs=[('cross16',16,[(0,1)]),('cross24',24,[(2,3)]),('cross32',32,[(4,5)]),('cross40',40,[(6,7)]),('cross48',48,[(1,8)]),('cross_two_pairs',32,[(0,3),(5,8)])]
 items=[]
 for k,(name,length,pairs) in enumerate(specs):
  p=make_packet(561000+k,length,pairs);base,att=one(p,561100+k)
  items.append(dict(id=name,kind='positive',length=length,pairs=pairs,positive=p,baseline=base,baseline_attempts=att))
 p=make_within(561210);base,att=one(p,561211)
 items.append(dict(id='within_only',kind='negative',positive=p,baseline=base,baseline_attempts=att))
 p=packet(561220,0);items.append(dict(id='identity',kind='identity',positive=p,baseline=p,baseline_attempts=[0]*9))
 old=pathlib.Path(__file__).resolve().parent.parent/'feasible_repeat_fixtures_20261030'
 for length in [32,36,40,44,48,52]:
  x=json.loads((old/f'positive_{length}.json').read_text());items.append(dict(id=f'551_{length}',kind='551',length=length,positive=x['positive'],baseline=x['baseline']))
 oldnull=items[8]['baseline'];items.append(dict(id='551_identity',kind='identity',positive=oldnull,baseline=oldnull,baseline_attempts=[0]*9))
 packets=[]
 for idx,item in enumerate(items):
  p=item['positive'];b=item['baseline'];check(L,[len(a) for a in p]);check(True,all(nodouble(a) for a in p))
  for i in range(9):
   check(p[i][:O[i]+1],b[i][:O[i]+1]);check(sorted(p[i][O[i]+1:]),sorted(b[i][O[i]+1:]))
  pr=probs(p);check(True,all(1000*int(x['numerator'])>=int(x['denominator']) for x in pr));item['probabilities']=pr
  packets.extend([b,p]);item['shuffle_attempts']=[[],[]]
  for arm,source in enumerate([b,p]):
   for k in range(16):
    q,a=one(source,561500+idx*100+(0 if item['kind']=='identity' else arm*16)+k);packets.append(q);item['shuffle_attempts'][arm].append(a)
 print('measuring packets',len(packets),flush=True)
 scores=do_measure(packets)
 for idx,item in enumerate(items):
  rows=scores[idx*34:(idx+1)*34];base,pos=rows[:2];bz=normrows(base,rows[2:18]);pz=normrows(pos,rows[18:34]);table={}
  for key in KEYS[:8]: table[key]=dict(raw_rise=pos[key]-base[key],z=pz[key],detect=pz[key]>=2)
  for key,raw in [('top8_z','top8'),('top8_z_contrast','cross_same')]: table[key]=dict(raw_rise=pz[key]-bz[key],z=pz[key],detect=pz[key]>=2)
  item['baseline_scores']=base;item['positive_scores']=pos;item['baseline_shuffle_scores']=rows[2:18];item['positive_shuffle_scores']=rows[18:34];item['baseline_z']=bz;item['positive_z']=pz;item['table']=table
  if item['kind']=='positive':
   n=max(24,item['length']);witness=n*3
   # The scanner exhaustively enumerates same-body scores and baseline contrast.
   bound=witness-pos['opportunity_ratio']*pos['same8']-base['cross_same']
   item['proof']={'witness_length':n,'witness_strength_min':3,'witness_score':witness,'same8_exact':pos['same8'],'ratio':pos['opportunity_ratio'],'baseline_contrast_exact':base['cross_same'],'lower_bound':bound,'measured_rise':table['cross_same']['raw_rise']}
   check(True,bound>0);check(True,table['cross_same']['raw_rise']+1e-9>=bound)
  if item['kind']=='negative':check(True,table['cross_same']['raw_rise']<=0)
  if item['kind']=='identity':
   for key in table:check(0.0,table[key]['raw_rise'])
   # Identical packet under different shuffle seeds need not have identical z.
  for key,v in table.items():check(True,math.isfinite(v['raw_rise']) and math.isfinite(v['z']))
  (dst/(item['id']+'.json')).write_text(json.dumps(item,sort_keys=True,indent=2,allow_nan=False)+'\n')
 summary={'fixtures':{x['id']:{'kind':x['kind'],'proof':x.get('proof'),'table':x['table'],'min_p':min(y['p'] for y in x['probabilities']),'max_attempts':max(max(z) for y in x['shuffle_attempts'] for z in y)} for x in items},'keys':list(items[0]['table'])}
 (dst/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':build(pathlib.Path(sys.argv[1]))
