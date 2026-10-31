from common781 import *
import subprocess
def desc(v):
 from scipy.stats import binom
 if not v:return dict(n=0,median=None,exact_median95=None)
 v=sorted(v);n=len(v);k=int(binom.ppf(.025,n,.5));return dict(n=n,median=statistics.median(v),exact_median95=[v[max(0,k-1)],v[min(n-1,n-k)]],range95=[v[int(.025*(n-1))],v[int(.975*(n-1))]])
def sample(p,ids,limit=256):
 counts=collections.Counter();out=[]
 for q in rows(p):
  if q.get('control') or q['id'] not in ids:continue
  lang=q.get('language','en' if q['trial']%9<3 else 'fi');k=q['id'],lang
  if counts[k]>=limit//2:continue
  counts[k]+=1;out.append(q)
  if sum(counts.values())==len(ids)*limit:break
 return out
def cycles(hs):
 # Literal copy of the pinned770 independent path definition (no ciphertext).
 adj=collections.defaultdict(list)
 for z,h in enumerate(hs):
  i,j,s,t,d=[h[k] for k in ['i','j','start','end','offset']];adj[i].append((j,s,t,d,2*z));adj[j].append((i,s+d,t+d,-d,2*z+1))
 seen=set()
 for root in range(9):
  stack=[(root,(root,),(),0,-10**6,10**6)]
  while stack:
   at,bodies,codes,d,lo,hi=stack.pop()
   for b,s,t,dd,code in adj[at]:
    if codes and code==(codes[-1]^1):continue
    left,right=max(lo,s-d),min(hi,t-d)
    if left>=right:continue
    seq=codes+(code,)
    if b==root and len(seq)<=8 and d+dd==0:seen.add(min(seq,tuple(c^1 for c in reversed(seq))))
    elif b>root and b not in bodies and len(seq)<8:stack.append((b,bodies+(b,),seq,d+dd,left,right))
 return len(seen)
def joinrow(p):return {(r['trial'],r['id']):r for r in rows(p)}
def summarize(v):
 from scipy.stats import spearmanr
 for r in v:
  if isinstance(r['book'],dict):r['book']=str(r['book'].get('id',canon(r['book'])))
 out={}
 for cell in sorted({r['cell'] for r in v}):
  x=[r for r in v if r['cell']==cell];fit=[];test=[];z={}
  for language in ['en','fi']:
   xx=sorted([r for r in x if r['language']==language],key=lambda r:digest(['781_saved_holdout',cell,r['trial']]))
   fit.extend(xx[:len(xx)//2]);test.extend(xx[len(xx)//2:])
  for k in ['R','J','M','largest']:
   shift=statistics.median(r['detected'][k]-r['plain'][k] for r in fit);err=[abs(r['detected'][k]-r['plain'][k]-shift) for r in test]
   z[k]=dict(shift_from_train=shift,heldout_abs_error=desc(err),heldout_within_2=sum(e<=2 for e in err),heldout_n=len(err),spearman=float(spearmanr([r['plain'][k] for r in x],[r['detected'][k] for r in x]).statistic) if len({r['plain'][k] for r in x})>1 and len({r['detected'][k] for r in x})>1 else None,all_median_detected_minus_plain=statistics.median(r['detected'][k]-r['plain'][k] for r in x),plain=desc([r['plain'][k] for r in x]),detected=desc([r['detected'][k] for r in x]))
  eligible=[r for r in x if r['plain']['largest']<=5]
  out[cell]=dict(n=len(x),settle=x[0]['settle'],prediction=z,detected_small_given_plain_small=dict(n=len(eligible),k=sum(r['detected']['largest']<=5 for r in eligible)),source_failures=sum(not r['ties']['no24'] for r in x),books={str(b):dict(n=sum(r['book']==b for r in x),M_p=desc([r['plain']['M'] for r in x if r['book']==b]),largest_p=desc([r['plain']['largest'] for r in x if r['book']==b]),confinement=desc([r['plain']['confinement'] for r in x if r['book']==b and r['plain']['confinement'] is not None])) for b in sorted({r['book'] for r in x},key=str)})
 return out
def finish_saved(slot):
 v=list(rows(G/f'saved_census{slot}.jsonl'));save(f'SAVED_TABLES_PART{slot}.json',summarize(v));checkpoint('stage1',slot,status='DONE',rows=len(v));return len(v)
def replay():
 jobs=read(LANE3/'results/flat_arm_redteam_20261030/generated/main_bases.jobs.json')[:8];save('generated/replay_jobs.json',jobs)
 tag='stage1_replay_node';log=(G/(tag+'.log')).open('wb')
 r=subprocess.run([str(G/'watch781'),tag,'300',str(D/'nodebridge781.py'),tag,str(D/'savedreplay781.cjs'),str(G/'replay_jobs.json'),str(G/'replay_objects.jsonl')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT);log.close();assert r.returncode==0
 old={r['trial']:r['object_hash'] for r in read(LANE3/'results/flat_arm_redteam_20261030/generated/main_hashes.json')};checks=[]
 for b in rows(G/'replay_objects.jsonl'):
  if digest(b)!=old[b['trial']]:
   historical=next(x for x in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main_bases.jsonl') if x['trial']==b['trial'])
   save('OBJECT_REPLAY_DIAGNOSTIC.json',dict(trial=b['trial'],different_top_fields=[k for k in set(b)|set(historical) if canon(b.get(k))!=canon(historical.get(k))],source_different_fields=[k for k in set(b['source'])|set(historical['source']) if canon(b['source'].get(k))!=canon(historical['source'].get(k))]))
   assert digest(b)==old[b['trial']]
  checks.append(dict(trial=b['trial'],object_hash=digest(b),arms=list(b['keys'])))
 assert len(checks)==8;save('OBJECT_HASH_REPLAY.json',dict(status='DONE',complete_base_objects=checks,K0_and_R63_per_object=True))
def run(slot):
 clock('stage1_before',slot=slot);out=[]
 if slot==0:
  replay()
  specs=[('751',LANE3/'results/flat_arm_redteam_20261030/generated/main',['K0','R_6_3']),('743',ROOT/'results/marathon37_20261030/generated/pilot',['RECORD_SLOTS__K0','RECORD_SLOTS__IRREG_R6_3'])]
 else:
  existing=list(rows(G/'saved_census1.jsonl')) if (G/'saved_census1.jsonl').exists() else []
  cached=[r for r in existing if r['cell'].startswith('771/')]
  if len(cached)==1024:
   out.extend(cached);save('SAVED_771_CACHE_REUSE.json',dict(rows=1024,hash=digest(cached),source='Same full-body census epoch; only778 quota and descriptive train/test split change. No source or cipher values changed.'));specs=[]
  else:specs=[('771',LANE3/'results/tie_kernel_source_20261031/generated/main',['WHOLE_L36_B210__K0','WHOLE_L36_B210__R_6_3','TILE_WHOLE_L36_B210_K6_T22_H1__K0','TILE_WHOLE_L36_B210_K6_T22_H1__R_6_3'])]
  for part in [0,1]:specs.append(('778',G.parents[1]/'dial_fair_bx_20261031/generated/main'/f'part{part}',['K0_W1','R63_W1_BX']))
 for prefix,base,ids in specs:
  p=base/'packets.jsonl'
  if not p.exists():save(f'SAVED_MISSING_{prefix}_{slot}.json',dict(path=str(p),status='MISSING_PUBLIC_REGENERABLE'));continue
  old=joinrow(base/'rows.jsonl');qs=sample(p,ids,256)
  print(prefix,'selected',len(qs),flush=True)
  for q in qs:
   pt=q.get('pt',q.get('source',{}).get('pt'));assert pt is not None,(prefix,q.keys())
   r=old[q['trial'],q['id']];hs=q.get('H')
   if hs is None:hs=module751().detect(q['S'])
   mm=len(merged(hs));ss=r.get('component_sizes',r.get('sizes'));det=dict(R=r['R'],J=r['J'],M=mm,largest=max(ss,default=1))
   settle=3 if ('R_6_3' in q['id'] or 'IRREG' in q['id'] or q['id'].startswith('R63')) else 0
   plain=census(pt,settle);out.append(dict(cell=prefix+'/'+q['id'],trial=q['trial'],language=q['language'],book=q.get('book'),settle=settle,plain=plain,detected=det,ties=ties(pt),source_hash=digest(pt),packet_hash=digest(q)))
  print(prefix,'census complete',flush=True)
 if slot==0:
  # All five original751 prose arms: the owner's M/large-class claims.
  rr=joinrow(LANE3/'results/flat_arm_redteam_20261030/generated/main/rows.jsonl');cs=collections.defaultdict(list);qual=[]
  for q in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
   if q.get('control'):continue
   r=rr[q['trial'],q['id']];hs=q['H'];mm=len(merged(hs));ss=r.get('sizes',r.get('component_sizes'));small=max(ss,default=1)<=5;cm=cycles(merged(hs)) if small and mm>=12 else None
   mf=mm>=12 and cm is not None and cm>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
   cs[q['id']].append(dict(M=mm,J=r['J'],small=small,twelve_small=small and mm>=12,MF_small=mf))
   if small and mm>=12:
    pc=census(q['pt'],0 if q['id']!='R_6_3' else 3);qual.append(dict(trial=q['trial'],id=q['id'],book=q['book'],M=mm,J=r['J'],plain=pc,source_hash=digest(q['pt'])))
  save('OWNER_PROSE_RECOUNT.json',dict(total=sum(map(len,cs.values())),cells={a:dict(n=len(v),M_median=statistics.median(r['M'] for r in v),J_median=statistics.median(r['J'] for r in v),M12_largest5=sum(r['twelve_small'] for r in v),MF_largest5=sum(r['MF_small'] for r in v)) for a,v in cs.items()},qualifying=qual))
 with (G/f'saved_census{slot}.jsonl').open('w') as f:
  for r in out:f.write(canon(r)+'\n')
 save(f'SAVED_TABLES_PART{slot}.json',summarize(out));checkpoint('stage1',slot,status='DONE',rows=len(out))
