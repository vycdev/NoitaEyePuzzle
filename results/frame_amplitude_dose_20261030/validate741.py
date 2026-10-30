from analysis741 import *
from second741 import verify,independent_split
from slow739 import slow_detect,slow_floors,slow_lags
from reducers644 import repeat_map

def audit(stage):
 clock('validation_'+stage+'_before');rs=list(rows(G/stage/'rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};jobs=load(G/stage/'jobs.json');trials=list(dict.fromkeys(q['trial'] for q in jobs));slow=trials[:16];seeds=trials[:8]
 assert len(slow)==16 and collections.Counter(by['K0',t]['language'] for t in slow)==dict(en=8,fi=8)
 samples={};zero=collections.Counter();originals=collections.Counter();nulls=0;parents={};last=None
 for p in rows(G/stage/'packets.jsonl'):
  t=p['trial']
  if t!=last:parents={};last=t
  if p['control']:S.null_verify(p,parents[p['parent_id']]);nulls+=1
  else:parents[p['id']]=p;originals[p['id']]+=1
  if t in slow:samples[p['id'],t]=p
 audits=[]
 for t in slow:
  for id in ORDER:
   if (id,t) not in samples:continue
   p=samples[id,t];r=by[id,t];H=slow_detect(p['S']);assert H==p['H'],('detector',stage,id,t);f=slow_floors(p['S'],H)
   for k,v in f.items():assert r[k]==v,('floor',stage,id,t,k,r[k],v)
   R,J,M=repeat_map(p['S'],H);assert [r[k] for k in ('R','J','M')]==[R,J,M]
   hit,opp=slow_lags(p['S']);assert r['lag_counts']==hit and r['opportunities']==opp
   cnt=[0]*11
   for s in p['S']:
    for i in range(len(s)):
     for j in range(i+2,min(len(s),i+13)):cnt[j-i-2]+=int(s[i]==s[j])
   O=sum(x for g,x in zip(range(2,13),cnt) if g%2);V=sum(cnt)-O;assert r['gap_counts']==cnt and r['O']==O and r['V']==V and r['Omega']==(O/(O+V) if O+V else None)
   s2=sum(hit[:32]);corner=f['joint'] and 45<=s2<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144
   assert r['group_corner']==corner and r['E']==(corner and R>=363 and J>=111 and M>=252)
   assert r['E8']==(sum(hit[:8])/s2 if s2 else None)
   for b,(lo,hi) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):assert r['occupancy_'+b]==sum(hit[lo:hi])/sum(opp[lo:hi])
   run13=False
   for a,b in itertools.combinations(p['S'],2):
    d=C.lcp(a,b)
    if 0<d<min(len(a),len(b)):run13|=any(yes and len(list(g))>=13 for yes,g in itertools.groupby(a[i]==b[i] for i in range(d+1,min(d+65,len(a),len(b)))))
   assert r['run13']==run13;mask=''.join('1' if x==y else '0' for x,y in zip(p['S'][0][:49],p['S'][1][:49]));assert r['exact_mask']==(mask=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13)
   if p.get('anatomy'):
    parent=samples.get((p.get('parent_id'),t)) if p['control'] else None
    assert independent_split(p,parent)==r['preclose_categories'],('preclose',stage,id,t)
   audits.append(dict(id=id,trial=t,language=p['language'],book=p['book']['id'],R=R,J=J,M=M,passages=len(H),Omega=r['Omega'],corner=bool(corner),E=bool(r['E'])))
  clock('validation_'+stage+'_slow_'+str(t))
 replay=G/(stage+'_regenerated');replay.mkdir(exist_ok=False);save('jobs.json',[q for q in jobs if q['trial'] in seeds],replay);node('worker741.cjs',replay/'jobs.json',replay/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock(stage+'_seed_replay_before'))
 regen=list(rows(replay/'packets.jsonl'));original=[p for p in rows(G/stage/'packets.jsonl') if p['trial'] in seeds];assert regen==original
 for p in regen:assert score(p)==by[p['id'],p['trial']],('score regen',stage,p['id'],p['trial'])
 receipt=dict(status='PASS',stage=stage,all_originals_physical_receipt=stage.upper()+'_CHECKPOINT.json',originals=dict(originals),all_nulls_checked=nulls,slow_distinct_balanced_blocks=slow,slow_carriers=len(audits),audits=audits,regenerated_seed_blocks=seeds,regenerated_packets=len(regen));save('VALIDATION_'+stage.upper()+'.json',receipt);clock('validation_'+stage+'_checkpoint');return receipt

def rebuild(stage,kept,status=None,prefix='',kills=None,instrument=False):
 out=G/('empty_rebuild_'+stage);out.mkdir(exist_ok=False);rr=list(rows(G/stage/'rows.jsonl'));write_tables(rr,kept,out,prefix,status,kills,instrument);comp=[]
 for p in sorted(out.iterdir()):
  q=D/p.name
  if p.suffix=='.json':assert load(p)==load(q),p.name
  else:assert p.read_bytes()==q.read_bytes(),p.name
  comp.append(p.name)
 return comp

if __name__=='__main__':
 stage=sys.argv[1];audit(stage)
