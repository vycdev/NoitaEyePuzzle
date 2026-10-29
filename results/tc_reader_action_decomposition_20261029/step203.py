import os,sys,json,hashlib,time,datetime,itertools,collections
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; ROOT=Path('/Users/vycdev/code'); OLD=ROOT/'NoitaEyePuzzle-lane7/results/tc_support_path_census_20261029'
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def save(name,obj): (P/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def digest(b):return hashlib.sha256(b).hexdigest()
def inputs():
 pins=json.loads((ROOT/'NoitaEyePuzzle-lane7/results/tc_reader_reachability_census_20261029/INPUTS.json').read_text());out=[]
 for co,rel in [(121,'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'),(141,'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029')]:
  root=ROOT/rel;raw=(root/'GENERATED_MANIFEST.json').read_bytes(); entries={Path(e['path']).name:e for e in json.loads(raw)['files']}
  for name in ('confirm_packets.jsonl','confirm_scores.jsonl'):
   pin=next(p for p in pins if p['cohort']==co and p['file']==name);b=(root/'generated'/name).read_bytes();e=entries[name];assert digest(raw)==pin['manifest_sha256'] and digest(b)==pin['sha256']==e['sha256'] and len(b)==pin['bytes']==e['bytes']
  packets=[json.loads(s) for s in (root/'generated/confirm_packets.jsonl').open()];scores=[json.loads(s) for s in (root/'generated/confirm_scores.jsonl').open()];assert len(packets)==len(scores)
  selected=[]
  for x,y in zip(packets,scores):
   assert all(x[k]==y[k] for k in ('id','trial','book','language'))
   if x['id']=='TB3' and x['stage']=='confirm':
    for f,h in [('key','key_hash'),('pt','source_hash')]:assert digest(json.dumps(x[f],separators=(',',':'),ensure_ascii=False).encode())==x[h]
    assert x['trial']==x['key']['trial'] and x['book']['language']==x['language'];selected.append((x,y))
  assert len(selected)==256 and len({x['trial'] for x,y in selected})==256 and collections.Counter(x['language'] for x,y in selected)=={'en':128,'fi':128}
  out.extend((co,x,y) for x,y in selected)
 return out
def cells(d,e,ra,rb):return (int(d[ra]==ra),int(d[rb]==ra),int(e[ra]==ra),int(e[rb]==ra))
def contrib(y):
 a,b,c,d=y;return b-a+d-c,c-a+d-b,d-c-b+a
def update(delta,left,right,inv):return inv[left][delta[right]]
def add(c,y):
 r,h,i=contrib(y);diff=y[3]-y[0];assert r+h==2*diff
 c['n']+=1;c['pattern_'+''.join(map(str,y))]+=1;c['r2']+=r;c['h2']+=h;c['abs_r2']+=abs(r);c['abs_h2']+=abs(h);c['interaction']+=i;c['abs_interaction']+=abs(i);c['discordance']+=bool(diff);c['opposing']+=r*h<0;c['cancel2']+=abs(r)+abs(h)-abs(r+h);c['net_change']+=diff

def capability():
 # Independent decks D_right and D_left, arbitrary initial permutations/actions/readers.
 patterns=set();opposing=interact=direction=order=double=drop=checks=0
 for n in (2,3):
  ps=list(itertools.permutations(range(n)))
  for dl,dr,al,ar in itertools.product(ps,repeat=4):
   dl=np.array(dl);dr=np.array(dr);al=np.array(al);ar=np.array(ar);inv=np.argsort(np.array([al,ar]),axis=1);delta=np.argsort(dl)[dr]
   nxt=update(delta,0,ar,inv); physical=np.argsort(dl[al])[dr[ar]];assert np.array_equal(nxt,physical)
   direction+=not np.array_equal(nxt,np.argsort(dr[ar])[dl[al]])
   order+=not np.array_equal(nxt,update(delta,1,al,inv));double+=not np.array_equal(nxt,update(nxt,0,ar,inv))
   for ra,rb in itertools.product(range(n),repeat=2):
    for d,e in ((delta,nxt),(np.argsort(delta),np.argsort(nxt))):
     y=cells(d,e,ra,rb);r,h,i=contrib(y);assert r+h==2*(y[3]-y[0]);patterns.add(y);interact+=i!=0;opposing+=r*h<0;drop+=y[1]!=y[0];checks+=1
 assert direction and order and double and drop and interact and opposing
 # Exhaust short two-symbol paths on every three-site pair of actions and fork decks.
 # Compare direct physical labels to relative cells at every tick, both orientations.
 ps=list(itertools.permutations(range(3))); pathchecks=0; plants={}
 for al,ar in itertools.product(ps,repeat=2):
  acts=np.array([al,ar]); inverses=np.argsort(acts,axis=1)
  for dl,dr in itertools.product(ps,repeat=2):
   dl=np.array(dl);dr=np.array(dr)
   for word in itertools.product(range(2),repeat=4):
    l=dl.copy();r=dr.copy();ll=dl.copy();lr=dr.copy();rl=dl.copy();rr=dr.copy();da=np.argsort(l)[r];ds=da.copy();db=np.argsort(da);dt=db.copy()
    for a,b in (word[:2],word[2:]):
     for ra,rb in itertools.product(range(3),repeat=2):
      y=cells(ds,da,ra,rb);z=cells(dt,db,rb,ra)
      py=(int(ll[ra]==lr[ra]),int(ll[ra]==lr[rb]),int(l[ra]==r[ra]),int(l[ra]==r[rb]))
      pz=(int(rr[rb]==rl[rb]),int(rr[rb]==rl[ra]),int(r[rb]==l[rb]),int(r[rb]==l[ra]))
      assert y==py and z==pz;pathchecks+=2
      R,H,I=contrib(y)
      if R and not H:plants.setdefault('reader',y)
      if H and not R:plants.setdefault('action',y)
     l=l[acts[a]];r=r[acts[b]];ll=ll[acts[a]];lr=lr[acts[a]];rl=rl[acts[b]];rr=rr[acts[b]]
     da=update(da,a,acts[b],inverses);ds=update(ds,a,acts[a],inverses);db=update(db,b,acts[a],inverses);dt=update(dt,b,acts[b],inverses)
 assert len(plants)==2
 # Explicit mutation tests must fail against independent physical checks.
 def must_reject(ok):
  try:
   assert ok
  except AssertionError:return
  raise RuntimeError('mutation accepted')
 must_reject(order==0);must_reject(double==0);must_reject(drop==0)
 # Planned 8-packet aggregation: isolated components and explicit finalizer corruption.
 reader=plants['reader'];action=plants['action'];c=collections.Counter()
 for _ in range(8*36*64):add(c,reader)
 assert abs(c['r2'])>0 and c['h2']==0
 c=collections.Counter()
 for _ in range(8*36*64):add(c,action)
 assert abs(c['h2'])>0 and c['r2']==0
 assert finalize(collections.Counter())['signed_share_r'] is None
 good=collections.Counter();add(good,(0,1,0,1));finalize(good)
 bad=good.copy();bad['r2']+=1
 try:finalize(bad);raise RuntimeError('corruption accepted')
 except AssertionError:pass
 return {'status':'PASS','physical_cells_checked':checks,'short_path_physical_cell_checks':pathchecks,'planted_cell_patterns':plants,'observed_patterns':len(patterns),'nonzero_interaction':interact,'opposing':opposing,'inverse_direction_witnesses':direction,'update_order_mutation_witnesses':order,'double_fork_mutation_witnesses':double,'dropped_y01_witnesses':drop,'planted_reader_and_action_8_packet_aggregation':'PASS','zero_serialization_and_corruption':'PASS'}
def finalize(c):
 assert c['r2']+c['h2']==2*c['net_change'] and sum(c['pattern_'+format(j,'04b')] for j in range(16))==c['n'] and c['cancel2']==c['abs_r2']+c['abs_h2']-2*c['discordance']
 return {**{k:int(v) for k,v in c.items()},'patterns':{format(j,'04b'):int(c['pattern_'+format(j,'04b')]) for j in range(16)},'signed_share_r':c['r2']/(2*c['net_change']) if c['net_change'] else None,'signed_share_h':c['h2']/(2*c['net_change']) if c['net_change'] else None}
def process(co,x,score,selected,old):
 k=x['key'];A=np.array(k['actions'],dtype=int);read=np.array(k['read'],dtype=int);deck=np.array(k['deck'],dtype=int);inv=np.argsort(A,axis=1);n=len(deck);assert n==83 and sorted(deck)==list(range(n)) and len(set(read))==len(read)
 for i,act in enumerate(A):
  p=k['S'][:]
  for u,v in k['pairs'][i]:p[u],p[v]=p[v],p[u]
  assert len(k['pairs'][i])==16 and list(act)==p and sorted(act)==list(range(n)) and all(act[z]!=read[i] for z in read)
 states=[]
 for word,ct in zip(x['pt'],x['S']):
  d=deck.copy();s=[]
  for a,c in zip(word,ct):
   s.append(d.copy());assert d[read[a]]==c;d=d[A[a]]
  states.append(s)
 assert sum(map(len,x['pt']))==1027
 out=[];counts=[0]*64;ops=[0]*64;physchecks=0;old_discord=0
 for i,j in itertools.combinations(range(9),2):
  lc,rc=x['S'][i],x['S'][j];fork=next(t for t,(a,b) in enumerate(zip(lc,rc)) if a!=b);assert fork>0 and x['pt'][i][:fork]==x['pt'][j][:fork]
  a,b=x['pt'][i][fork],x['pt'][j][fork];assert a!=b
  left=states[i][fork+1].copy();right=states[j][fork+1].copy();actual=np.argsort(left)[right];shared=actual.copy();rev=np.argsort(actual);sharedr=rev.copy()
  # Physical counterfactuals retain the same post-fork decks; both sides get the reference update.
  pl=left.copy();pr=right.copy();ql=left.copy();qr=right.copy()
  for lag in range(1,65):
   t=fork+lag;assert t<min(len(lc),len(rc));a,b=x['pt'][i][t],x['pt'][j][t];ra,rb=read[a],read[b]
   y=cells(shared,actual,ra,rb);z=cells(sharedr,rev,rb,ra);hit=int(lc[t]==rc[t]);assert y[3]==z[3]==hit
   for row in (y,z):
    r,h,_=contrib(row);assert r+h==2*(row[3]-row[0]);assert lag!=1 or h==0;assert a!=b or r==0
   if selected:
    # Independent physical site-to-label decks, direct label equality for all cells.
    py=(int(pl[ra]==pr[ra]),int(pl[ra]==pr[rb]),int(states[i][t][ra]==states[j][t][ra]),int(states[i][t][ra]==states[j][t][rb]))
    pz=(int(qr[rb]==ql[rb]),int(qr[rb]==ql[ra]),int(states[j][t][rb]==states[i][t][rb]),int(states[j][t][rb]==states[i][t][ra]))
    assert py==y and pz==z and np.array_equal(actual,np.argsort(states[i][t])[states[j][t]]);physchecks+=2
    assert y[0]==old[(co,x['trial'],NAMES[i]+'/'+NAMES[j])][lag-1];old_discord+=y[0]!=hit
   counts[lag-1]+=hit;ops[lag-1]+=1;out.append((lag,y,z))
   actual=update(actual,a,A[b],inv);shared=update(shared,a,A[a],inv);rev=update(rev,b,A[a],inv);sharedr=update(sharedr,b,A[b],inv)
   if selected:pl=pl[A[a]];pr=pr[A[a]];ql=ql[A[b]];qr=qr[A[b]]
 assert counts==score['lag_counts'] and ops==score['opportunities']
 return out,physchecks,old_discord

def main(mode):
 clock(mode+'_start');start=time.monotonic();data=inputs();man=json.loads((OLD/'GENERATED_MANIFEST.json').read_text());e=next(a for a in man['files'] if a['path'].endswith('/laws.json'));raw=(OLD/'generated/laws.json').read_bytes();assert len(raw)==e['bytes'] and digest(raw)==e['sha256'];laws=json.loads(raw);old={(p['cohort'],p['trial'],q['pair']):q['shared_path'] for p in laws for q in p['pairs']}
 by=collections.defaultdict(list)
 for co,x,s in data:by[co,x['language']].append((co,x,s))
 chosen={(co,x['trial']) for group in by.values() for co,x,s in group[:4]}; pilot={(co,x['trial']) for group in by.values() for co,x,s in group[:2]}
 if mode=='pilot':
  cap=capability();packets=[q for q in data if (q[0],q[1]['trial']) in pilot];assert len(packets)==8
 else:assert mode=='full';packets=data
 totals=collections.defaultdict(collections.Counter);packet=[];physical=discord=0
 for idx,(co,x,s) in enumerate(packets):
  rows,pc,od=process(co,x,s,(co,x['trial']) in chosen,old);physical+=pc;discord+=od
  per={r:collections.Counter() for r in ('left','right')}
  for lag,y,z in rows:
   label='1-4' if lag<=4 else '5-8' if lag<=8 else '9-16' if lag<=16 else '17-32' if lag<=32 else '33-64'
   for ref,v in [('left',y),('right',z)]:add(per[ref],v);add(totals[(ref,co,x['language'],label)],v);add(totals[(ref,'all','all','all')],v)
  packet.append({'cohort':co,'language':x['language'],'trial':x['trial'],'book':x['book'],'key_hash':x['key_hash'],'source_hash':x['source_hash'],'left':finalize(per['left']),'right':finalize(per['right'])})
  if (idx+1)%64==0:clock(mode+'_'+str(idx+1))
 elapsed=time.monotonic()-start
 result={'packets':len(packet),'positions':len(packet)*36*64,'physical_cell_comparisons':physical*4,'prior_subset_discordance':discord,'elapsed_seconds':elapsed,'tables':[{'reference':k[0],'cohort':k[1],'language':k[2],'lag_bin':k[3],**finalize(v)} for k,v in sorted(totals.items(),key=lambda z:str(z[0]))]}
 if mode=='pilot':
  cap.update({'pilot':result,'forecast_full_seconds':elapsed*64,'forecast_physical_validation_included':True});save('CAPABILITY.json',cap);assert elapsed*64<9000
 else:
  assert len(packet)==512 and physical==16*36*64*2 and discord==16989;save('generated/packets.json',packet);save('TABLES.json',result)
 clock(mode+'_checkpoint')
if __name__=='__main__':main(sys.argv[1])
