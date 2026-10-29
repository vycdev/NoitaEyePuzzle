import os,sys,json,hashlib,time,datetime,itertools,collections,csv,math,gzip
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
ROOT=Path('/Users/vycdev/code')
SOURCES=[ROOT/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029',ROOT/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029']
PREV=ROOT/'NoitaEyePuzzle-lane7/results/return_run_discriminator_20261029/fork_support_table.csv'
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def clock(s):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic()))+'\n')
def save(n,x): (P/n).write_text(json.dumps(x,sort_keys=True,indent=2,default=lambda v:v.item())+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def inputs():
 expected=json.loads((ROOT/'NoitaEyePuzzle-lane7/results/tc_reader_reachability_census_20261029/INPUTS.json').read_text()); groups=[]; scores={}
 for co,root in zip((121,141),SOURCES):
  man=(root/'GENERATED_MANIFEST.json').read_bytes(); m=json.loads(man); entries={Path(a['path']).name:a for a in m['files']}
  for name in ('confirm_packets.jsonl','confirm_scores.jsonl'):
   raw=(root/'generated'/name).read_bytes(); e=entries[name]; pin=next(z for z in expected if z['cohort']==co and z['file']==name)
   assert len(raw)==e['bytes']==pin['bytes'] and sha(raw)==e['sha256']==pin['sha256'] and sha(man)==pin['manifest_sha256']
  rows=[json.loads(z) for z in (root/'generated/confirm_packets.jsonl').open()]; ss=[json.loads(z) for z in (root/'generated/confirm_scores.jsonl').open()];assert len(rows)==len(ss)
  chosen=[]
  for x,y in zip(rows,ss):
   assert all(x[k]==y[k] for k in ('id','trial','book','language'))
   if x['id']=='TB3' and x['stage']=='confirm':
    for field,h in [('key','key_hash'),('pt','source_hash')]:assert sha(json.dumps(x[field],separators=(',',':'),ensure_ascii=False).encode())==x[h]
    assert x['trial']==x['key']['trial'] and x['book']['language']==x['language'];chosen.append(x);scores[co,x['trial']]=y
  assert len(chosen)==256 and len({x['trial'] for x in chosen})==256 and collections.Counter(x['language'] for x in chosen)=={'en':128,'fi':128};groups.append(chosen)
 return groups,scores
def perm_cycles(d):
 seen=set();cy=[]
 for i in range(len(d)):
  if i not in seen:
   j=i; n=0
   while j not in seen:seen.add(j);n+=1;j=int(d[j])
   if n>1:cy.append(n)
 return '.'.join(map(str,sorted(cy,reverse=True))) or 'identity'
def orbits(acts):
 n=len(acts[0]); adj=[set() for _ in range(n)]
 for a in acts:
  for i,j in enumerate(a):adj[i].add(int(j));adj[int(j)].add(i)
 todo=set(range(n));cs=[]
 while todo:
  q=[min(todo)];todo.remove(q[0]);c=[]
  while q:
   i=q.pop();c.append(i)
   for j in adj[i]&todo:todo.remove(j);q.append(j)
  cs.append(c)
 return cs
def law(delta,acts,read):
 n=len(delta);A=len(read);M=np.zeros((n,n));w=np.bincount(read,minlength=n)/A
 for a in acts:M[np.arange(n),a]+=1/A
 v=(delta==np.arange(n)).astype(float); comp=orbits(acts)
 plat=sum(w[c].sum()*v[c].mean() for c in comp)
 cur=v.copy();out=[]
 for _ in range(64):out.append(float(w@cur));cur=M@cur
 assert abs(sum(map(len,comp))-n)==0 and all(set(a[c])==set(c) for c in comp for a in acts)
 return out,float(plat),[len(c) for c in comp]
def capability():
 cases=0; short=0;shared=0;unequal=0;direction=0
 for n in (2,3,4):
  ps=list(itertools.permutations(range(n))); ident=np.arange(n)
  for aa in ps:
   a=np.array(aa); ia=np.argsort(a)
   for bb in ps:
    b=np.array(bb)
    for dd in ps:
     d=np.array(dd); nd=ia[d[b]]; rev=np.argsort(b)[d[a]]
     direction+=not np.array_equal(nd,rev)
     unequal+=sum(d!=ident)!=sum(nd!=ident)
     same=ia[d[a]];assert perm_cycles(same)==perm_cycles(d);shared+=1;cases+=1
   if n==4: break
 assert direction and unequal and shared
 acts=np.array([[1,2,0,3],[0,2,1,3]]);read=np.array([0,0]);d=np.array([1,0,2,3]);curve,plateau,components=law(d,acts,read)
 assert sorted(components)==[1,3] and abs(curve[0]-(1-2/4))>0.1
 for lag in range(1,6):
  total=0
  for word in itertools.product(range(2),repeat=lag):
   x=int(read[word[-1]])
   for a in reversed(word[:-1]):x=int(acts[a,x])
   total+=d[x]==x
  assert abs(curve[lag-1]-total/2**lag)<1e-12;short+=2**lag
 assert orbits(np.array([[1,2,3,0]]))==[[0,1,3,2]] or sorted(map(len,orbits(np.array([[1,2,3,0]]))))==[4]
 return dict(status='PASS',exhaustive_delta_cases=cases,shared_preserving=shared,unequal_support_changes=unequal,reversed_order_witnesses=direction,short_words=short,biased_curve=curve[:5],biased_plateau=plateau,biased_naive=0.5,components=components)
def physical(x):
 k=x['key'];n=83;A=np.array(k['actions'],dtype=int);read=np.array(k['read'],dtype=int);deck=np.array(k['deck'],dtype=int); base=np.arange(n)
 assert len(read) in (27,30) and len(set(read))==len(read) and sorted(deck)==list(base)
 for i,a in enumerate(A):
  p=k['S'][:]
  for u,v in k['pairs'][i]:p[u],p[v]=p[v],p[u]
  assert len(k['pairs'][i])==16 and list(a)==p and sorted(a)==list(base) and all(a[z]!=read[i] for z in read)
 states=[]
 for word,ct in zip(x['pt'],x['S']):
  d=deck.copy();tracks=[]
  for a,c in zip(word,ct):
   tracks.append(d.copy());assert d[read[a]]==c
   # label-to-site inverse replay, then physically scatter back after pull
   label_to_site=np.argsort(d);assert label_to_site[c]==read[a]
   nxt=np.empty(n,dtype=int)
   for site in range(n):nxt[site]=d[A[a,site]]
   d=nxt
  states.append(np.array(tracks))
 assert sum(map(len,x['pt']))==1027
 return A,read,states
def process(x,co,score,selected,prior):
 A,read,states=physical(x);n=83;ident=np.arange(n); invA=np.argsort(A,axis=1); bins=[0]*64;op=[0]*64; rows=[];curves=[]; first=[]; indchecks=0
 for i,j in itertools.combinations(range(9),2):
  l,r=x['S'][i],x['S'][j];d=next(t for t,(a,b) in enumerate(zip(l,r)) if a!=b);assert d>0
  assert x['pt'][i][:d]==x['pt'][j][:d]
  delta=np.argsort(states[i][d])[states[j][d]];assert np.array_equal(delta,ident)
  a,b=x['pt'][i][d],x['pt'][j][d]; assert a!=b
  delta=invA[a][delta[A[b]]]
  assert np.array_equal(delta,np.argsort(states[i][d+1])[states[j][d+1]])
  firstk=int(np.count_nonzero(delta!=ident));first.append(dict(pair=NAMES[i]+'/'+NAMES[j],mismatch_index=d,k=firstk,cycle=perm_cycles(delta),fixed_readers=int(np.count_nonzero(delta[read]==read)),first_letters_equal=False,first_return=False))
  if co==121:
   z=prior[x['trial'],NAMES[i]+'/'+NAMES[j]];assert int(z['first_mismatch'])==d and int(z['k'])==firstk and int(z['k_F'])==int(np.count_nonzero(delta[x['key']['regionF']]!=ident[x['key']['regionF']]))
  if selected:
   curve,plat,cs=law(delta,A,read);curves.append(dict(pair=NAMES[i]+'/'+NAMES[j],fork_k=firstk,curve=curve,plateau=plat,orbits=cs,naive=1-firstk/83,actual=[],shared_path=[],source_equal=[])); shared_delta=delta.copy()
  for lag in range(1,65):
   t=d+lag
   if t>=min(len(l),len(r)):break
   # independent physical equality; relative trajectory separately propagated
   physical_delta=np.argsort(states[i][t])[states[j][t]]
   assert np.array_equal(delta,physical_delta)
   a,b=x['pt'][i][t],x['pt'][j][t];hit=l[t]==r[t];assert bool(delta[read[b]]==read[a])==hit
   equal=a==b;k=int(np.count_nonzero(delta!=ident));cy=perm_cycles(delta);fixed=int(np.count_nonzero(delta[read]==read)); nd=invA[a][delta[A[b]]];nk=int(np.count_nonzero(nd!=ident))
   if equal: assert k==nk and cy==perm_cycles(nd) and hit==bool(delta[read[a]]==read[a])
   rows.append((NAMES[i]+'/'+NAMES[j],d,lag,k,cy,fixed,int(equal),int(hit),nk-k));bins[lag-1]+=hit;op[lag-1]+=1;delta=nd
   if selected:
    curves[-1]['actual'].append(int(hit));curves[-1]['source_equal'].append(int(equal));curves[-1]['shared_path'].append(int(shared_delta[read[a]]==read[a]));shared_delta=invA[a][shared_delta[A[a]]]
    # alternate composition with explicit inverse scatter and loop
    left=A[a]; right=A[b]; old=physical_delta; inverse=[0]*n
    for site in range(n): inverse[int(left[site])]=site
    check=[inverse[int(old[int(right[site])])] for site in range(n)]
    assert np.array_equal(check,nd);indchecks+=1
 assert bins==score['lag_counts'] and op==score['opportunities']
 return rows,curves,first,indchecks

def main(mode):
 clock(mode+'_start');groups,scores=inputs(); prior={(int(z['trial']),z['pair']):z for z in csv.DictReader(PREV.open())};assert len(prior)==9216
 chosen={(co,x['trial']) for co,group in zip((121,141),groups) for lang in ('en','fi') for x in [q for q in group if q['language']==lang][:4]}
 if mode=='pilot':
  cap=capability();start=time.monotonic();samples=[(co,x) for co,g in zip((121,141),groups) for x in g][:16];counts=[]
  for co,x in samples:
   rows,curves,first,checks=process(x,co,scores[co,x['trial']],True,prior);counts.append([len(rows),len(curves),checks])
  elapsed=time.monotonic()-start;save('CAPABILITY.json',dict(**cap,pilot_packets=16,pilot_seconds=elapsed,pilot_counts=counts,forecast_seconds=elapsed*32,selector='first 16 manifest-order packets; all 36 first-fork laws'))
  assert elapsed*32<8000;clock('pilot_checkpoint');return
 assert mode=='full';position_file=gzip.open(P/'generated/positions.csv.gz','wt',newline='');writer=csv.writer(position_file);writer.writerow(['cohort','language','trial','pair','mismatch_index','lag','support_before','cycle_before','fixed_readers_before','source_equal','return','support_change_after']);fork_file=(P/'generated/forks.jsonl').open('w');agg=collections.defaultdict(lambda:collections.Counter());packet=[];lawrows=[];allfirst=collections.Counter();totalcheck=0
 for co,group in zip((121,141),groups):
  for idx,x in enumerate(group):
   rows,curves,first,checks=process(x,co,scores[co,x['trial']],(co,x['trial']) in chosen,prior);totalcheck+=checks;allfirst.update(z['k'] for z in first)
   for z in first:fork_file.write(json.dumps(dict(cohort=co,language=x['language'],trial=x['trial'],**z))+'\n')
   pc=collections.Counter()
   for pair,d,lag,k,cy,fixed,eq,hit,change in rows:
    writer.writerow((co,x['language'],x['trial'],pair,d,lag,k,cy,fixed,eq,hit,change))
    label='1-4' if lag<=4 else '5-8' if lag<=8 else '9-16' if lag<=16 else '17-32' if lag<=32 else '33-64'
    key=(co,x['language'],label);c=agg[key];c['positions']+=1;c['returns']+=hit;c['equal']+=eq;c['unequal']+=1-eq;c['equal_returns']+=eq*hit;c['unequal_returns']+=(1-eq)*hit;c['unequal_support_changed']+=(1-eq)*(change!=0);c['support_sum']+=k;c['fixed_readers_sum']+=fixed;c['reader_count_sum']+=len(x['key']['read']);c['k:'+str(k)]+=1;c['cycle:'+cy]+=1;c['fixed_readers:'+str(fixed)]+=1;c['change:'+str(change)]+=1;c['equal_change:'+str(change)]+=eq;c['unequal_change:'+str(change)]+=1-eq
    pc['positions']+=1;pc['returns']+=hit;pc['support_sum']+=k;pc['fixed_reader_fraction_sum']+=fixed/len(x['key']['read']);pc['unequal']+=1-eq;pc['unequal_changed']+=(1-eq)*(change!=0)
   packet.append(dict(cohort=co,language=x['language'],trial=x['trial'],**pc))
   if curves:lawrows.append(dict(cohort=co,language=x['language'],trial=x['trial'],pairs=curves))
   if (idx+1)%64==0:clock(f'full_{co}_{idx+1}')
 position_file.close();fork_file.close()
 save('generated/aggregates.json',[dict(cohort=k[0],language=k[1],lag_bin=k[2],**dict(v)) for k,v in sorted(agg.items())]);save('generated/packet.json',packet);save('generated/laws.json',lawrows)
 save('SUMMARY.json',dict(packets=len(packet),characters=512*1027,pairs=512*36,positions=sum(p['positions'] for p in packet),returns=sum(p['returns'] for p in packet),equal=sum(p['positions']-p['unequal'] for p in packet),unequal=sum(p['unequal'] for p in packet),unequal_changed=sum(p['unequal_changed'] for p in packet),selected_packets=len(lawrows),selected_trajectory_checks=totalcheck,first_fork_k=dict(sorted(allfirst.items())),prior_rows_matched=9216,score_reconciliation='all 512, all 64 lags and opportunities',full_physical_replay='512 packets, every character and lag',action_orbits='selected 576 first-fork laws'))
 clock('full_checkpoint')
if __name__=='__main__':main(sys.argv[1])
