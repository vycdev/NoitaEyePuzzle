"""Independent packet recount: no production feature or acceptance imports."""
import os,sys,json,math,hashlib,collections,datetime,time
from pathlib import Path
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[name]='1'
sys.dont_write_bytecode=True
import numpy as np
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/finnish_gate_a30_20261102';G=R/'generated';O=G/'books';START=datetime.datetime.fromisoformat('2026-11-02T17:57:20+00:00')
def read(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600
 with (R/'CLOCK.jsonl').open('a') as out:out.write(json.dumps(dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw),sort_keys=True)+'\n')
def numerals():
 digits=['nolla','yksi','kaksi','kolme','neljä','viisi','kuusi','seitsemän','kahdeksan','yhdeksän']
 def cardinal(n):
  if n<10:return digits[n]
  if n==10:return 'kymmenen'
  if n<20:return digits[n-10]+'toista'
  if n<100:
   d,r=divmod(n,10);return digits[d]+'kymmentä'+(digits[r] if r else '')
  d,r=divmod(n,100);return ('sata' if d==1 else digits[d]+'sataa')+(cardinal(r) if r else '')
 first=['ensimmäinen','toinen','kolmas','neljäs','viides','kuudes','seitsemäs','kahdeksas','yhdeksäs'];stem=['yhdes','kahdes','kolmas','neljäs','viides','kuudes','seitsemäs','kahdeksas','yhdeksäs']
 base=set(map(cardinal,range(1000)))
 for n in range(1,100):
  if n<10:s=first[n-1]
  elif n==10:s='kymmenes'
  elif n<20:s=stem[n-11]+'toista'
  else:
   d,r=divmod(n,10);s=stem[d-1]+'kymmenes'+(first[r-1] if r else '')
  base.add(s)
 base.update('tuhat tuhatta tuhatten tuhannen tuhannes miljoona miljoonaa miljoonan miljoonas yhtä yhtäkin yhden yhdellä yhdelle yhdestä yhdessä yhtenä yhdeksi kahta kahden kahdella kahdelle kahdesta kahdessa kahtena kahdeksi kolmea kolmen kolmella neljää neljän viittä viiden kuutta kuuden seitsemää seitsemän kahdeksaa kahdeksan yhdeksää yhdeksän kymmentä kymmenen ensimmäistä ensimmäisen ensimmäisellä toista toisen toisella kolmatta kolmannen kolmannella'.split())
 endings=['','n','a','ä','ssa','ssä','sta','stä','lla','llä','lta','ltä','lle','na','nä','ksi','tta','ttä','ineen','kin','kaan','kään']
 return set(w+end for w in base for end in endings)
def run():
 clock('stage3_independent_recount_before');start=time.monotonic();cal=read(R/'CALIBRATION.json');rule=cal['closest']['rule'];abc='abcdefghijklmnopqrstuvwxyzäöå ';word=collections.Counter();pair=collections.Counter();tagword=collections.Counter();tagpair=collections.Counter()
 texts=[(O/f'text{b}.txt').read_text().split() for b in [13662,13691]]
 for ws in texts:word.update(ws);pair.update(zip(ws,ws[1:]))
 def tag(w):return ('W:'+w) if word[w]>=20 else ('S:'+w[-3:])
 for ws in texts:
  tags=list(map(tag,ws));tagword.update(tags);tagpair.update(zip(tags,tags[1:]))
 wn=sum(word.values());wv=len(word);tn=sum(tagword.values());tv=len(tagword);lex=numerals();lp=np.load(O/'lm30.npy');counts=collections.Counter();failure=collections.defaultdict(collections.Counter);nats={};nulls={};maxerr=0.;rows=0
 def accept(f,r):return (f['score']>=-1987.1203090223626 and f['word_cost']<=r['word_ceiling'] and f['order']>=r['order_floor'] and f['repeat']<=.07290076335877863 and f['ascending']<=.7201550387596899 and f['numeric']<=.30)
 for line in (G/'calibration.jsonl').open():
  row=json.loads(line);text=row['plaintext'];grams=[];cost=[];wo=[];mo=[];oov=0;nwords=0;numeric=0;npair=0;ascending=0;ntri=0;repeats=0
  assert list(map(len,text))==[98,102,117,101,136,123,118,119,113]
  for body in text:
   for i in range(3,len(body)):
    a,b,c,d=body[i-3:i+1];grams.append(float(lp[((a*30+b)*30+c)*30+d]))
   ws=[s for s in ''.join(abc[i] for i in body).split(' ')[1:-1] if s];nwords+=len(ws);numeric+=sum(s in lex for s in ws)
   triples=[tuple(ws[i:i+3]) for i in range(len(ws)-2)];ntri+=len(triples);repeats+=len(triples)-len(set(triples))
   for w in ws:
    cost.append(-math.log((word[w]+.1)/(wn+.1*(wv+1))));oov+=0 if word[w] else len(w)
   for u,v in zip(ws,ws[1:]):
    npair+=1;ascending+=u<=v;p=(word[v]+.1)/(wn+.1*(wv+1));wo.append(math.log((pair[u,v]+p)/(word[u]+1.)/p));a,b=tag(u),tag(v);p=(tagword[b]+.1)/(tn+.1*(tv+1));mo.append(math.log((tagpair[a,b]+100.*p)/(tagword[a]+100.)/p))
  f=dict(score=math.fsum(grams),word_cost=math.fsum(cost)+2*oov,order=(math.fsum(wo)+4*math.fsum(mo))/max(1,npair),repeat=repeats/max(1,ntri),ascending=ascending/max(1,npair),numeric=numeric/max(1,nwords));x=row['features'];expected=dict(score=x['score'],word_cost=x['unigram_cost']+2*x['oov_chars'],order=x['llr']['1.0']+4*x['morph_llr']['H3:100.0'],repeat=x['repeat_trigram_fraction'],ascending=x['ascending_pair_fraction'],numeric=x['numeric_fraction']);err=max(abs(f[k]-expected[k]) for k in f);maxerr=max(maxerr,err);assert err<1e-7
  assert accept(f,rule)==accept(expected,rule)
  if row['kind']=='NATURAL':
   bid=row['book'];nats.setdefault(bid,[]).append(f)
   if f['score']<-1987.1203090223626:failure[str(bid)]['ngram']+=1
  else:nulls.setdefault(row['kind'],[]).append(f)
  rows+=1
 for grid in cal['grid']:
  q=grid['q'];m=grid['margin'];lobo={}
  for b in nats:
   train=[x for x in nats if x!=b];ceiling=max(sorted(z['word_cost'] for z in nats[x])[int((1-q)*255)] for x in train)+100*m;floor=min(sorted(z['order'] for z in nats[x])[int(q*255)] for x in train)-m;lobo[str(b)]=sum(not accept(f,dict(word_ceiling=ceiling,order_floor=floor)) for f in nats[b])
  accepted={k:sum(accept(f,grid['rule']) for f in fs) for k,fs in nulls.items()};assert lobo==grid['lobo_rejected'] and accepted==grid['C_accepted']
 assert rows==5120
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 result=dict(label='PASS',stage='C reachability audit; H and validation prohibited by failed reachability',rows=rows,grid_points=32,all_C_decisions_match=True,maximum_feature_difference=maxerr,independent_fixed_ngram_rejections={b:dict(c) for b,c in failure.items()},production_feature_or_acceptance_imports=False,numeral_lexicon_entries=len(lex),numeral_lexicon_sha256=hashlib.sha256(json.dumps(sorted(lex),sort_keys=True,separators=(',',':')).encode()).hexdigest(),source_rows_sha256=sha(G/'calibration.jsonl'),seconds=time.monotonic()-start,H_rows=0,validation_rows=0)
 write(R/'RECOUNT.json',result);machine=R/'MACHINE.jsonl';used=sum(json.loads(s)['seconds'] for s in machine.read_text().splitlines());assert used+result['seconds']<=3000
 with machine.open('a') as out:out.write(json.dumps(dict(stage='stage3_C_independent_recount',seconds=result['seconds'],total_seconds=used+result['seconds']))+'\n')
 clock('stage3_C_recount_complete',rows=rows,maxerr=maxerr);print(json.dumps(result),flush=True)
if __name__=='__main__':run()
