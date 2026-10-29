#!/usr/bin/env python3
"""Step 314; prediction stage never reads S, values or score records."""
import argparse,collections,datetime,fractions,hashlib,itertools,json,pathlib,time
ROOT=pathlib.Path(__file__).parent
G=ROOT/'generated'
LENS=[98,102,117,101,136,123,118,119,113]; OPEN=[24,24,24,5,9,5,20,20,20]
PINS={'main_v2_packets.jsonl':(19134241,'2c1d154f1c4a9c69b5547f16e62ce9b3b977cffc3aeb6ac55b3d8a11b1a2a370'),'main_v2_scores.jsonl':(780851,'12a23155e68b434c5f4d15be8a6ba646d73bb431b479d87b8529d9e7cc64695d')}
def dump(path,x): pathlib.Path(path).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def pin():
 for name,(size,h) in PINS.items():
  p=G/name; assert p.stat().st_size==size and sha(p)==h,name
def identity(x):
 b=x['book'];return (x['id'],x['trial'],x['language'],b['id'],b['language'],b['start'])
def load_packets(limit=64):
 out=[]; seen=set()
 for line in (G/'main_v2_packets.jsonl').open():
  p=json.loads(line)
  if p['id']!='TB3':continue
  key=identity(p);assert key not in seen;seen.add(key)
  # Copy only explicitly allowed fields into prediction objects.
  out.append({k:p[k] for k in ('id','trial','language','book','pt','key','source_trial','key_trial','key_hash','source_hash')})
  if len(out)==limit:break
 assert len(out)==limit and collections.Counter(x['language'] for x in out)=={'en':limit//2,'fi':limit//2}
 return out
def checkkey(k,pt):
 n=len(k['deck']); expected=list(range(n)); r=k['read']; acts=k['actions']
 assert sorted(k['deck'])==expected and sorted(k['S'])==expected and len(set(r))==len(r) and len(r)==len(acts)
 assert all(0<=x<n for x in r) and all(sorted(a)==expected for a in acts)
 assert all(all(a[x]!=r[i] for x in r) for i,a in enumerate(acts))
 assert all(all(0<=v<len(r) for v in body) for body in pt)
def inv(a):
 out=[0]*len(a)
 for i,x in enumerate(a):out[x]=i
 return out
def mul(a,b):return [a[x] for x in b]
def frac(n,d):
 f=fractions.Fraction(n,d);return [f.numerator,f.denominator]
def relative(k,pt,opens=OPEN,maxlag=64):
 checkkey(k,pt);r=k['read'];u=k['actions'];ui=[inv(x) for x in u];n=len(k['deck'])
 # W maps sites to initial sites. Reset each body.
 sites=[]
 for word in pt:
  w=list(range(n));path=[]
  for a in word:
   path.append(w[r[a]]);w=mul(w,u[a])
  sites.append(path)
 counts=[0]*maxlag; opportunities=[0]*maxlag; first=[]
 for i,j in itertools.combinations(range(len(pt)),2):
  stop=min(len(pt[i]),len(pt[j]));d=next((t for t in range(stop) if pt[i][t]!=pt[j][t]),None);first.append(d)
  if d is None:continue
  delta=mul(ui[pt[i][d]],u[pt[j][d]])
  for lag in range(1,min(maxlag,stop-d-1)+1):
   t=d+lag;a=pt[i][t];b=pt[j][t];opportunities[lag-1]+=1;counts[lag-1]+=delta[r[b]]==r[a]
   delta=mul(ui[a],mul(delta,u[b]))
 M=sum(len(x)-o for x,o in zip(pt,opens));assert M>0
 hist=[collections.Counter(path[o:]) for path,o in zip(sites,opens)]
 total=sum(hist,collections.Counter());sumsq=sum(v*v for v in total.values());cross=sum(sum(h1[x]*h2[x] for x in h1) for h1,h2 in itertools.combinations(hist,2));ns=[len(x)-o for x,o in zip(pt,opens)]
 return {'identity':list(identity_from_parts(k,pt)) if False else None,'counts':counts,'opportunities':opportunities,'first':first,'M':M,'b':frac(n*sumsq-M*M,M),'C6':frac(2*(n*cross-sum(a*b for a,b in itertools.combinations(ns,2))),M)}
def physical(k,pt):
 # Label locations are advanced by scatter, without composition helpers.
 n=len(k['deck']);reads=k['read'];acts=k['actions'];initial=k['deck'];outputs=[];decoded=[]
 for word in pt:
  at=[0]*n
  for site,label in enumerate(initial):at[label]=site
  out=[];back=[]
  for a in word:
   label=next(label for label,site in enumerate(at) if site==reads[a]);out.append(label)
   site=at[label];back.append(reads.index(site))
   action=acts[a];new=[0]*n
   for label,site in enumerate(at):new[label]=action.index(site)
   at=new
  outputs.append(out);decoded.append(back)
 assert decoded==pt
 return outputs
def physical_summary(out,opens=OPEN,maxlag=64,pt=None):
 n=83 if max(max(x) for x in out)>=6 else max(max(x) for x in out)+1
 counts=[0]*maxlag;opp=[0]*maxlag
 for i,j in itertools.combinations(range(len(out)),2):
  stop=min(len(out[i]),len(out[j]));d=next((t for t in range(stop) if pt[i][t]!=pt[j][t]),None)
  if d is None:continue
  for lag in range(1,min(maxlag,stop-d-1)+1):opp[lag-1]+=1;counts[lag-1]+=out[i][d+lag]==out[j][d+lag]
 hist=[collections.Counter(body[o:]) for body,o in zip(out,opens)];M=sum(map(sum,(h.values() for h in hist)));total=sum(hist,collections.Counter());cross=sum(sum(h1[x]*h2[x] for x in h1) for h1,h2 in itertools.combinations(hist,2));ns=list(map(lambda h:sum(h.values()),hist))
 return counts,opp,frac(n*sum(x*x for x in total.values())-M*M,M),frac(2*(n*cross-sum(a*b for a,b in itertools.combinations(ns,2))),M)
def predict(p):
 pt=p['pt'];assert list(map(len,pt))==LENS
 x=relative(p['key'],pt);x['identity']=list(identity(p));x['source_trial']=p['source_trial'];x['key_trial']=p['key_trial'];x['source_hash']=p['source_hash'];x['key_hash']=p['key_hash'];return x
def aggregate(pred):
 slices=[(0,4),(4,8),(8,16),(16,32),(32,64)]
 return {'packets':len(pred),'counts':[sum(sum(p['counts'][a:b]) for p in pred) for a,b in slices],'opportunities':[sum(sum(p['opportunities'][a:b]) for p in pred) for a,b in slices],'M':sorted(set(p['M'] for p in pred))}
def compare(pred,actual):
 pmap={tuple(p['identity']):p for p in pred}; amap={tuple(x['identity']):x for x in actual}
 assert len(pmap)==len(pred) and len(amap)==len(actual) and set(pmap)==set(amap),'missing or duplicate identities'
 errors=[]
 for ident,p in pmap.items():
  a=amap[ident]
  for k in ('counts','opportunities','b','C6'):
   if p[k]!=a[k]:errors.append([ident,k])
 return errors
def pilot():
 # Real path inputs and artificial outcomes. Independent physical replay only.
 ps=load_packets(8);pred=[predict(p) for p in ps];actual=[]
 for p,x in zip(ps,pred):
  out=physical(p['key'],p['pt']);c,o,b,c6=physical_summary(out,pt=p['pt']);actual.append({'identity':x['identity'],'counts':c,'opportunities':o,'b':b,'C6':c6})
 tmp=G/'pilot';tmp.mkdir(exist_ok=True);dump(tmp/'prediction.json',pred);dump(tmp/'outcomes.json',actual)
 pred=json.loads((tmp/'prediction.json').read_text());actual=json.loads((tmp/'outcomes.json').read_text());assert not compare(pred,actual)
 faults={}
 for kind in ('missing','duplicate','denominator','count','semantic'):
  bad=json.loads(json.dumps(actual))
  if kind=='missing':bad.pop()
  elif kind=='duplicate':bad[-1]=bad[0]
  elif kind=='denominator':bad[0]['b'][1]+=1
  elif kind=='count':bad[0]['counts'][0]+=1
  else:bad[0]['C6'][0]+=1
  dump(tmp/'corrupt.json',bad); reloaded=json.loads((tmp/'corrupt.json').read_text());_=sha(tmp/'corrupt.json')
  try:faults[kind]=bool(compare(pred,reloaded))
  except AssertionError:faults[kind]=True
 assert all(faults.values());dump(tmp/'summary.json',{'summary':aggregate(pred),'faults':faults,'zero_discrepancies':True})
 print(json.dumps({'pilot':aggregate(pred),'faults':faults}))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['pilot','predict']);ap.add_argument('--out',default=str(G/'sealed'));args=ap.parse_args();pin()
 if args.mode=='pilot':pilot();return
 out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True);p=[predict(x) for x in load_packets()];dump(out/'predictions.json',p);dump(out/'summary.json',aggregate(p));print(json.dumps(aggregate(p)))
if __name__=='__main__':main()
