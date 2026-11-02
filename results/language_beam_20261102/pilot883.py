"""No-search drift pilot using PI fixed points and physical counterfactual keys."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import subprocess,importlib.util,itertools,collections,copy
import numpy as np
HIST=ROOT/'results/solver_learning_20261102'
sys.path.insert(0,str(HIST))
from source880 import draw,BOOKFILE
from common880 import build_key,L,OFF
localenv()
spec=importlib.util.spec_from_file_location('physical883',ROOT/'results/arc_solver_ladder_20261102/physical867.py');PH=importlib.util.module_from_spec(spec);spec.loader.exec_module(PH)
ALPHABET='abcdefghijklmnopqrstuvwxyz '
BOOKS=read(BOOKFILE)
def mapped(key):
 rows=[]
 for swaps in key['swaps']:
  row=list(range(key['N']))
  for x,y in swaps:row[x],row[y]=row[y],row[x]
  rows.append(row)
 return rows
def norm(b):return b['text'].lower().translate(str.maketrans({'ä':'a','ö':'o','å':'a'}))
def model(p):
 selected=[b for b in BOOKS if b['language']==p['language'] and b['book']!=p['book']]
 assert selected and all(b['book']!=p['book'] for b in selected)
 counts=[np.zeros((27,)*n,dtype=np.int64) for n in range(1,5)]
 for b in selected:
  seq=np.fromiter((ALPHABET.index(c) for c in norm(b)),np.int32)
  for n in range(1,5):
   code=np.zeros(len(seq)-n+1,np.int64)
   for j in range(n):code=code*27+seq[j:j+len(code)]
   counts[n-1]+=np.bincount(code,minlength=27**n).reshape((27,)*n)
 prob=(counts[0]+.1)/(counts[0].sum()+.1*27)
 for n in range(2,5):prob=(counts[n-1]+10*np.expand_dims(prob,0))/(counts[n-1].sum(axis=-1,keepdims=True)+10)
 return np.log2(prob),dict(training_books=[b['book'] for b in selected],plant_book=p['book'],excluded=True,order=3,units='bits',smoothing='recursive10/unigram.1')
def scorebody(v,lm):return [-math.log2(27)]*min(3,len(v))+[float(lm[tuple(v[t-3:t+1])]) for t in range(3,len(v))]
def decoder(p,key):
 # Separately written inverse decoder: move card labels in a full deque-like list.
 # No encoder positions, U maps, or PI state is used.
 n=key['N'];ans=[];bad=None
 for b,ct in enumerate(p['cipher']):
  deck=key['D'][:];out=[]
  for t,c in enumerate(ct):
   site=deck.index(c)
   if site not in key['read']:bad=(b,t);break
   a=(key['read'].index(site)-sum(v+1 for v in out[max(0,t-3):]))%key['A'];out.append(a)
   deck=deck[1:]+deck[:1]
   if t>=3:
    for x,y in key['swaps'][out[t-3]]:deck[x],deck[y]=deck[y],deck[x]
  ans.append(out)
 return ans

def make(j):
 trial=883100000+j;index=j%4;kind='GIBBS' if j<4 else 'PLAIN'
 if kind=='GIBBS':s=draw(trial,index);pt=s['pt'];book=s['book'];lang=s['language'];sourceinfo={k:v for k,v in s.items() if k!='pt'}
 else:
  lang='en' if index%2==0 else 'fi';b=[b for b in BOOKS if b['language']==lang][index//2];book=b['book'];text=norm(b)
  rr=random.Random(883190000+trial);cut=rr.randrange(len(text)-sum(L));flat=[ALPHABET.index(c) for c in text[cut:cut+sum(L)]];pt=[flat[o:o+n] for o,n in zip(OFF,L)];sourceinfo=dict(cut=cut,literal=True)
 key=build_key(883000000000+trial);PH.legal(key);ct=[PH.encrypt(key,v) for v in pt]
 order=list(range(27));random.Random(883777000+trial).shuffle(order)
 p=dict(id=f'pilot{j}',trial=trial,kind=kind,language=lang,book=book,cipher=ct,unknown_order=order,pt=pt,key=key,source=sourceinfo)
 assert decoder(p,key)==pt
 write(G/'plants'/(p['id']+'.json'),p);return p

def trace(p,k):
 key=p['key'];n=83;T=mapped(key);unknown=set(p['unknown_order'][:k]);support=set(key['X']+key['Y'])
 rows=[[(-1 if x in support else x) for x in range(n)] if a in unknown else row for a,row in enumerate(T)]
 base=G/'traces'/f'{p["id"]}_k{k}';base.parent.mkdir(parents=True,exist_ok=True)
 lines=[f'83 27 9 600 {p["trial"]}',' '.join(map(str,key['read'])),' '.join(map(str,key['D'])),' '.join(map(str,sum(rows,[])))]
 lines += [str(len(v))+' '+' '.join(map(str,v)) for v in p['cipher']];lines+=['0 0 0 0 0']
 base.with_suffix('.txt').write_text('\n'.join(lines)+'\n');base.with_suffix('.truth').write_text(' '.join(map(str,sum(T,[])))+'\n')
 z=subprocess.run([str(G/'TRACE'),str(base.with_suffix('.txt')),str(base.with_suffix('.truth')),str(base.with_suffix('.json')),'unused'],capture_output=True,text=True,timeout=120)
 if z.returncode:raise RuntimeError((p['id'],k,z.stderr))
 tr=read(base.with_suffix('.json'));assert tr['plaintext']==p['pt'];assert len(tr['event_order'])==1027
 lens=[0]*9;sc=[];events=[]
 body_scores=[scorebody(v,p['lm']) for v in p['pt']]
 for b in tr['event_order']:
  t=lens[b];events.append([b,t]);sc.append(body_scores[b][t]);lens[b]+=1
 assert lens==L
 for q in tr['decisions']:
  tally=collections.Counter(tr['event_order'][:q['events']]);assert [tally[b] for b in range(9)]==q['lengths']
 tr['scores']=sc;tr['event_positions']=events
 cost=np.zeros(1028)
 for q in tr['decisions']:cost[q['events']]+=math.log2(len(q['values']))
 tr['branch_curve']=np.cumsum(cost).tolist()
 return tr

def matchings(pool):
 def pairs(v):
  if not v:yield [];return
  for j in range(1,len(v)):
   for tail in pairs(v[1:j]+v[j+1:]):yield [[v[0],v[j]]]+tail
 out=[]
 for six in itertools.combinations(pool,6):
  for ps in pairs(list(six)):
   row=list(pool)
   for x,y in ps:row[pool.index(x)],row[pool.index(y)]=y,x
   out.append(row)
 return np.array(out,dtype=np.int16)
CAT={}
def complete_wrong(p,q,value,rng):
 key=copy.deepcopy(p['key']);a=q['a'];pool=key['X'] if q['p'] in key['X'] else key['Y'];catkey=tuple(pool)
 if catkey not in CAT:CAT[catkey]=matchings(pool)
 cat=CAT[catkey];keep=np.ones(len(cat),bool)
 for j,x in enumerate(pool):
  if q['row'][x]>=0:keep&=cat[:,j]==q['row'][x]
  else:keep&=np.isin(cat[:,j],q['domains'][x])
 keep&=cat[:,pool.index(q['p'])]==value
 choices=np.flatnonzero(keep)
 if not len(choices):return None
 chosen=cat[int(choices[rng.randrange(len(choices))])];side=[[x,int(y)] for x,y in zip(pool,chosen) if x<int(y)]
 key['swaps'][a]=(side+key['swaps'][a][3:]) if pool==key['X'] else (key['swaps'][a][:3]+side)
 PH.legal(key)
 return key

def replay(p,tr,q,key):
 # Full-key wrong machine, independent of solver propagation; no searching.
 decoded=decoder(p,key);prefix=q['lengths'];start=q['events'];seq=tr['scores'][:start];positions=[];illegal=False
 # A legal completion of PI's true-prefix constraints must reproduce all traced prefix letters.
 for b in range(9):assert decoded[b][:prefix[b]]==p['pt'][b][:prefix[b]] and len(decoded[b])>=prefix[b]
 lens=prefix[:];bs=[scorebody(v,p['lm']) for v in decoded]
 while True:
  changed=False
  for b in range(9):
   t=lens[b]
   if t==L[b]:continue
   if t==len(decoded[b]):illegal=True;return seq,positions,illegal
   seq.append(bs[b][t]);positions.append([b,t]);lens[b]+=1;changed=True
  if not changed:return seq,positions,illegal

def margins(p,tr,q,seq,positions):
 # Compare both prefixes in the SAME continuation event order; reset LM by body.
 ts=tr['scores'][:q['events']];bs=[scorebody(v,p['lm']) for v in p['pt']]
 ts+= [bs[b][t] for b,t in positions]
 return (np.cumsum(ts)-np.cumsum(seq)).tolist()
def window_sums(seq,w):
 s=np.r_[0.,np.cumsum(seq)];return s[w:]-s[:-w]

def run():
 clock('pilot_before',stage_limit_s=2400)
 write(D/'START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),protocol=pin(D/'PROTOCOL.md'),worker_limit=2,serial_solver_children=True,child_memory_limit_gb=12))
 plants=[];traces={}
 for j in range(8):
  clock('pilot_plant_before',plant=j)
  p=make(j);p['lm'],p['model']=model(p);plants.append(p)
  for k in (8,12,16,27):
   tr=trace(p,k);traces[(j,k)]=tr
   write(G/'traces'/f'pilot{j}_k{k}_annotated.json',tr)
  checkpoint(f'pilot_plant{j}_complete',model=p['model'],kind=p['kind'],language=p['language'])
 # All plants/traces fixed before any floor, branch sampling or gate calculation.
 write(D/'PILOT_INPUTS.json',dict(plants=[dict(id=p['id'],kind=p['kind'],language=p['language'],book=p['book'],model=p['model'],pin=pin(G/'plants'/(p['id']+'.json'))) for p in plants],source_books=pin(BOOKFILE)))
 rows=[]
 for j,p in enumerate(plants):
  for k in (8,12,16,27):
   clock('pilot_cell_before',plant=j,k=k)
   tr=traces[(j,k)];rng=random.Random(883199000+j*100+k)
   floors={};truepass={};floorstats={}
   for w in (32,64,128):
    train=np.concatenate([window_sums(traces[(h,k)]['scores'],w) for h in range(8) if h!=j and plants[h]['language']==p['language']])
    floor=float(np.quantile(train,.01,method='lower'));floors[w]=floor;v=window_sums(tr['scores'],w);truepass[w]=bool(np.all(v>=floor));floorstats[w]=dict(floor_bits=floor,training_windows=len(train),training_below_fraction=float(np.mean(train<floor)),true_below=int(np.sum(v<floor)),true_min_bits=float(np.min(v)))
   options=[(i,v) for i,q in enumerate(tr['decisions']) for v in q['values'] if v!=mapped(p['key'])[q['a']][q['p']]]
   assert options
   samples=[];sums=np.zeros(1028);counts=np.zeros(1028,dtype=int)
   for sample in range(200):
    i,v=options[rng.randrange(len(options))];q=tr['decisions'][i];key=complete_wrong(p,q,v,rng)
    if key is None:
     # Local PI candidates need not have a complete matching. This is immediate legality death, no resampling.
     record=dict(sample=sample,decision=i,value=v,start=q['events'],no_matching_completion=True,legality_lag=0,windows={str(w):dict(lag=0,died=True,cause='matching') for w in floors})
     samples.append(record);continue
    seq,pos,illegal=replay(p,tr,q,key);margin=margins(p,tr,q,seq,pos);start=q['events'];lag=len(pos);wins={}
    for w,floor in floors.items():
     bad=[int(t+w) for t in np.flatnonzero(window_sums(seq,w)<floor) if int(t+w)>start]
     lmdeath=bad[0]-start if bad else None
     if lmdeath is not None and (not illegal or lmdeath<=lag):died=True;dl=lmdeath;cause='language'
     elif illegal:died=True;dl=lag;cause='legality'
     else:died=False;dl=lag;cause='censored_end'
     wins[str(w)]=dict(lag=dl,died=died,cause=cause)
    for t in range(start+1,len(seq)+1):sums[t]+=margin[t-1];counts[t]+=1
    record=dict(sample=sample,decision=i,value=v,start=start,no_matching_completion=False,legality_lag=lag,illegal=illegal,windows=wins,modified_key_hash=digest(key),margin_last_bits=margin[-1] if margin else 0.)
    samples.append(record)
    # Compact regeneration: sample RNG and trace identify completions; store detailed decoded arrays only in ignored bulk.
    write(G/'wrong'/f'{p["id"]}_k{k}_s{sample}.json',dict(record=record,key=key,scores=seq,positions=pos,margin=margin))
   ws={}
   for w in floors:
    rr=[s['windows'][str(w)] for s in samples];lags=[x['lag'] for x in rr];by200=sum(x['died'] and x['lag']<=200 for x in rr)/200
    med=float(np.median([x['lag'] if x['died'] else float('inf') for x in rr]));med=None if math.isinf(med) else med
    ws[str(w)]=dict(**floorstats[w],true_pass=truepass[w],median_lag=med,p90_lag=float(np.quantile(lags,.9)),died_by200_fraction=by200,censored=sum(not x['died'] for x in rr),language_deaths=sum(x['cause']=='language' for x in rr),legality_deaths=sum(x['cause'] in ('legality','matching') for x in rr),pass_gate=(med is not None and med<=64 and by200>=.9 and truepass[w]))
   live=np.flatnonzero(counts);means=np.divide(sums,counts,out=np.zeros(1028),where=counts>0);net=means-np.array(tr['branch_curve']);
   curve=[dict(position=t,live_samples=int(counts[t]),margin_bits=float(means[t]) if counts[t] else None,branch_bits=tr['branch_curve'][t],net_bits=float(net[t]) if counts[t] else None) for t in range(1028)]
   write(G/'curves'/f'{p["id"]}_k{k}.json',dict(curve=curve,samples=samples))
   row=dict(id=p['id'],kind=p['kind'],language=p['language'],book=p['book'],k=k,unknown_occurring=len(set(sum(p['pt'],[]))&set(p['unknown_order'][:k])),decisions=len(tr['decisions']),branch_bits=tr['branch_curve'][-1],windows=ws,live_min=int(live[0]) if len(live) else None,live_max=int(live[-1]) if len(live) else None,net_first=float(net[live[0]]) if len(live) else None,net_last=float(net[live[-1]]) if len(live) else None,net_min=float(np.min(net[live])) if len(live) else None,stays_positive=bool(len(live) and np.all(net[live]>0)),sample_count=200,curve_pin=pin(G/'curves'/f'{p["id"]}_k{k}.json'))
   rows.append(row);write(D/'PILOT.json',dict(rows=rows));print(canonical(row),flush=True)
   assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<2400,'Stage1 40minute cap'
  checkpoint(f'pilot_samples{j}_complete')
 counts={str(w):sum(r['windows'][str(w)]['pass_gate'] for r in rows if r['k']==8) for w in (32,64,128)}
 eligible=[int(w) for w,n in counts.items() if n>=6];chosen=sorted(eligible,key=lambda w:(-counts[str(w)],w))[0] if eligible else None
 decision=dict(passed=bool(eligible),eligible_windows=eligible,chosen_window=chosen,plant_pass_counts_k8=counts,candidate_label=None if eligible else 'BLIND',main_started=False,source_unlock=dict(BM=dict(GIBBS=None,PLAIN=None),PIL=dict(GIBBS=None,PLAIN=None)),null_stage_started=False)
 write(D/'PILOT_DECISION.json',decision);checkpoint('pilot_complete',**decision)
if __name__=='__main__':run()
