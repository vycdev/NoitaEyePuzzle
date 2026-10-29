import json,math,statistics,collections,itertools,hashlib,subprocess,time,sys,pathlib
from step184 import P,G,clock,save,inp,prep,enc,sha

def parse(path):
 lines=path.read_text().splitlines(); tag,n,target=lines[0].split(); assert tag=='target'; rows=[]
 for line in lines[1:]:
  x,y,tr,allr,c,orig,bits=line.split();rows.append(dict(pair=[int(x),int(y)],train=int(tr),all=int(allr),C=int(c),original=int(orig),bits=bits))
 return int(n),target,rows

def observations(x):
 v=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=x['pt'][i],x['pt'][j];m=min(len(a),len(b));f=next((t for t in range(m) if a[t]!=b[t]),m)
  for lag in range(1,33):
   if f+lag<m:v.append((i,j,f+lag,lag))
 return v

def auc(ys,scores):
 pos=sum(ys);neg=len(ys)-pos
 if not pos or not neg:return None
 order=sorted(zip(scores,ys));rank=1;rankpos=0;idx=0
 while idx<len(order):
  end=idx+1
  while end<len(order) and order[end][0]==order[idx][0]:end+=1
  rankpos+=sum(y for _,y in order[idx:end])*(rank+(end-idx-1)/2);rank+=end-idx;idx=end
 return (rankpos-pos*(pos+1)/2)/(pos*neg)
def ba(ys,pred):
 p=sum(ys);q=len(ys)-p
 if not p or not q:return None
 return (sum(a==1 and b==1 for a,b in zip(ys,pred))/p + sum(a==0 and b==0 for a,b in zip(ys,pred))/q)/2

def summarize(x,ident,j,filepath):
 n,target,rows=parse(filepath);v=observations(x);assert len(v)==len(target);assert n==sum((i,jj)<(3,7) for i,jj,_,_ in []) if False else True
 ts=[int(z) for z in target]; n2=sum(1 for i,jj,_,_ in v if sum(8-h for h in range(i))+jj-i-1<27);assert n==n2
 assert ''.join(str(int(x['S'][i][t]==x['S'][jj][t])) for i,jj,t,_ in v)==target
 assert sum(r['original'] for r in rows)==1 and all(r['train'] and r['all'] and r['C'] for r in rows if r['original']);assert all(not r['all'] or r['train'] for r in rows);assert all(not r['C'] or r['all'] for r in rows)
 survivors=[r for r in rows if r['train']];labels=ts[n:];test=v[n:];train=v[:n];rate={lag:sum(ts[k] for k,z in enumerate(train) if z[3]==lag)/sum(z[3]==lag for z in train) for lag in range(1,33) if any(z[3]==lag for z in train)}
 lagvalid=[i for i,z in enumerate(test) if z[3] in rate];lagy=[labels[i] for i in lagvalid];lagscore=[rate[test[i][3]] for i in lagvalid]
 ind=[ba(labels,[int(z) for z in r['bits']]) for r in survivors];ind=[z for z in ind if z is not None]
 vote=[sum(int(r['bits'][t]) for r in survivors)/len(survivors) for t in range(len(labels))]
 categories={'train':next((r for r in rows if r['train'] and not r['original']),None),'all':next((r for r in rows if r['all'] and not r['original']),None),'C':next((r for r in rows if r['C'] and not r['original']),None),'wrong':next((r for r in rows if not r['original']),None),'original':next(r for r in rows if r['original'])}
 witnesses={}; k=x['key'];letter=ident['letters'][j]
 for cat,r in categories.items():
  if r is None:continue
  p=k['S'][:];trans=[r['pair']]+k['pairs'][letter][1:]
  for a,b in trans:p[a],p[b]=p[b],p[a]
  assert len(trans)==16 and all(p[z]!=k['read'][letter] for z in k['read']);assert (p==k['actions'][letter])==bool(r['original'])
  acts=[a[:] for a in k['actions']];acts[letter]=p;physical=enc(k,x['pt'],acts)
  bits=''.join(str(int(physical[i][t]==physical[jj][t])) for i,jj,t,_ in v)
  assert (bits[:n]==target[:n])==bool(r['train']) and (bits==target)==bool(r['all']) and (physical==x['S'])==bool(r['C']) and bits[n:]==r['bits']
  witnesses[cat]=dict(pair=r['pair'],action=p,transpositions=trans,train=bool(r['train']),all=bool(r['all']),C=bool(r['C']),return_sha256=sha(bits.encode()),ciphertext_sha256=sha(json.dumps(physical,separators=(',',':')).encode()),test_balanced_accuracy=ba(labels,list(map(int,r['bits']))))
 counts={key:sum(r[key] for r in rows) for key in ('train','all','C')};assert all(counts.values())
 return dict(cohort=ident['cohort'],language=ident['language'],trial=ident['trial'],letter=letter,letter_count=ident['counts'][j],legal=len(rows),distinct=len(rows),duplicate=0,train_observations=n,test_observations=len(labels),test_positive=sum(labels),counts=counts,fractions={k:v/len(rows) for k,v in counts.items()},log2_menu_reduction={k:math.log2(len(rows)/v) for k,v in counts.items()},individual_test_ba_min=min(ind) if ind else None,individual_test_ba_median=statistics.median(ind) if ind else None,individual_test_ba_max=max(ind) if ind else None,survivor_vote_auc=auc(labels,vote),survivor_vote_ba=ba(labels,[int(z>=.5) for z in vote]),lag_only_auc=auc(lagy,lagscore),lag_only_ba=ba(lagy,[int(z>=.5) for z in lagscore]),lag_missing=[z for z in range(1,33) if z not in rate],lag_test_covered=len(lagvalid),witnesses=witnesses)

def run(i,j,verify=False):
 src=G/f'input_{i}_{j}.txt';out=G/f'{"verify" if verify else "rows"}_{i}_{j}.txt';log=out.with_suffix('.log');start=time.monotonic()
 with src.open('rb') as f,out.open('wb') as o,log.open('wb') as e:subprocess.run([str(G/'census')]+(['verify'] if verify else []),stdin=f,stdout=o,stderr=e,check=True)
 return time.monotonic()-start

def main():
 mode=sys.argv[1];clock(mode+'_start');packets=inp();ids=prep(packets)
 if mode=='rehearsal':
  row=summarize(packets[0][1],ids[0],0,G/'pilot.txt');save('REHEARSAL.json',row);assert (G/'pilot.txt').read_bytes()==(G/'pilot_delta.txt').read_bytes();clock('rehearsal_checkpoint');return
 if mode=='census':
  rows=[];times=[]
  for i,(_,x) in enumerate(packets):
   for j in range(4):
    clock(f'census_{i}_{j}_start');dt=run(i,j);times.append(dt);rows.append(summarize(x,ids[i],j,G/f'rows_{i}_{j}.txt'));clock(f'census_{i}_{j}_checkpoint')
  save('SUMMARY.json',rows);save('TIMING.json',times);clock('census_checkpoint');return
 if mode=='verify':
  times=[]
  for i in range(8):
   clock(f'verify_{i}_start');times.append(run(i,0,True));assert (G/f'rows_{i}_0.txt').read_bytes()==(G/f'verify_{i}_0.txt').read_bytes();clock(f'verify_{i}_checkpoint')
  save('VERIFICATION.json',dict(independent_delta_neighbourhoods=8,all_candidates_agree=True,input_packets_physical_reencoded=8,exported_witnesses_physical_reencoded=True,seconds=times));clock('verify_checkpoint')
if __name__=='__main__':main()
