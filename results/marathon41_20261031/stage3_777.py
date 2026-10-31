print('777_STAGE3_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from laws777 import *
def summary(v):
 return dict(n=len(v),scalar={f:desc([r[f]for r in v])for f in ['S2','E8','R','J','M','M_graph','largest','n5','merged_windows','X','closures_m','histogram_distance',*FLOORS]},raw_bins=[desc([r['bins'][b]for r in v])for b in range(5)],event_bins=[desc([r['event_bins'][b]for r in v])for b in range(5)],rank_bins=[desc([r['rank_bins'][b]for r in v])for b in range(5)],events={f:ev(r[f]for r in v)for f in ['CM','CMm','MF','CM5','CM5F','CMm5','RUN5','LATE4','LCM','joint']},gates={f:ev(r['gates'][f]for r in v)for f in v[0]['gates']},largest5=ev(r['largest']<=5 for r in v),histogram_distance=desc([r['histogram_distance']for r in v]),whole_histogram_counts=dict(collections.Counter(canon(r['class_histogram'])for r in v)),CMm5_corners=[dict(trial=r['trial'],histogram=r['class_histogram'],bins=r['bins'],R=r['R'],J=r['J'],M=r['M'])for r in v if r['CMm5']],gated_LATE4=ev(r['LATE4']and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 for r in v),map_detected=ev(r['map_detected']for r in v))
def main():
 clock('stage3_before');assert read(D/'STAGE2_CHECKPOINT.json')['laws']>=10;native();kk=keys([dict(trial=777030000+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(64)],G/'menu_keys');audit=[];toy=[]
 # Full-size audits are first, before prime controls or any measured map block.
 for law in BUILT:
  for i in range(2):
   k=make_key(law,kk[777030000+i]['keys']['R_6_3'],777030000+i);z=audit_key(k);pt=[(7*t*t+3*t+1)%len(k['read'])for t in range(160)];ct=W.codec(k,pt);assert python_codec(k,pt)==ct and W.codec(k,ct,True)==pt and python_codec(k,ct,True)==pt;assert all(a!=b for a,b in zip(ct,ct[1:]));audit.append(dict(law=law,**z))
 for N in[7,11,17]:
  for law in BUILT:
   k=make_key(law,{},777031000+N,N,2);z=audit_key(k);ctwords=[]
   for word in itertools.product(range(2),repeat=7):
    ct=python_codec(k,list(word));assert python_codec(k,ct,True)==list(word);assert all(a!=b for a,b in zip(ct,ct[1:]));ctwords.append(ct)
   # Separate action covariance from two arbitrary deck states with synchronized queue.
   count=0
   for shift in range(N):
    other=dict(k,deck=k['deck'][shift:]+k['deck'][:shift]);mapping={a:b for a,b in zip(k['deck'],other['deck'])}
    for a,b in zip(ctwords,[python_codec(other,list(w))for w in itertools.product(range(2),repeat=7)]):assert [mapping[x]for x in a]==b;count+=1
   toy.append(dict(law=law,words=len(ctwords),covariance_words=count,**z))
 save('LEGALITY.json',dict(passed=True,full_size_first=True,full_size=audit,prime_checks=toy,proof='CATALOG.json',no_key_rejection=True))
 folder=G/'menu';folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists();counts=collections.Counter();dropped=[];out=[];objects=[];timer=time.monotonic()
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  i=0
  while min(counts.values(),default=0)<64 or not counts:
   if i>=64:
    kextra=keys([dict(trial=777030000+i,index=i,A=len(S.book_for(i)['alphabet']))],G/('menu_extra_'+str(i)));kk.update(kextra)
   t=777030000+i;s,why=source(t,i,3)
   if s is None:dropped.append(dict(trial=t,index=i,reason=why,all_cells=True));i+=1;continue
   sf.write(canon(s)+'\n')
   for law in BUILT:
    k=make_key(law,kk[t]['keys']['R_6_3'],t);audit_key(k);q=B.packet(s,k,law,'menu');q.update(settling=3,fair_plan_hash=s['fair_plan_hash']);r=measure(q)
    hh=hits(q['S']);r['map_detected']=any(h['i']==i0 and h['j']==j0 and h['offset']==dd and min(h['end'],hi)-max(h['start'],lo)>=24 for h in hh for i0,j0,dd,lo,hi in WINDOWS)
    r['law_seal']=digest([law,read(D/'PROTOCOL.json')['scoreboard_families'][law],3]);r['settling']=3;r['fair_plan_hash']=s['fair_plan_hash'];r['action_orbit']=orbit(k)
    pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');out.append(r);counts[law]+=1;objects.append(dict(trial=t,id=law,hash=digest(q)))
   i+=1
   if i%16==0:clock('stage3_menu_progress',trials=i,counts=dict(counts),elapsed=time.monotonic()-timer)
   if counts and min(counts.values())>=64:break
 assert all(counts[a]==64 for a in BUILT)
 tabs={a+'/'+lang:summary([r for r in out if r['id']==a and(lang=='all'or r['language']==lang)])for a in BUILT for lang in['all','en','fi']};save('MENU_TABLES.json',dict(stage='menu',groups=tabs))
 eligible=[];dec=[]
 for law in BUILT:
  g=tabs[law+'/all'];band=45<=g['scalar']['S2']['median']<=95;early=g['raw_bins'][0]['median']<=6;late=g['events']['LATE4']['k']>=16;legal=g['map_detected']['k']==64 and all(r['doubles']==0 for r in out if r['id']==law)
  tier=1 if band and early and late and legal else 2 if band and(early!=late)and legal else None
  dec.append(dict(id=law,band=band,early=early,LATE4_25pct=late,map_and_no_double=legal,tier=tier))
  if tier:eligible.append(dict(id=law,tier=tier,gated_late=g['gated_LATE4']['k']/64,M=g['scalar']['M']['median'],added_bits=next(x['added_key_bits']['relative_R6_bits_per_letter']for x in read(D/'CATALOG.json')['laws']if x['id']==law)))
 eligible.sort(key=lambda x:(x['tier'],-x['gated_late'],-x['M'],x['added_bits'],BUILT.index(x['id'])))
 st=state();st['eligible']=bool(eligible);seal(st);save('MENU_SELECTION.json',dict(status='ELIGIBLE'if eligible else'NO_ELIGIBLE_ARM',checks=dec,selected=[x['id']for x in eligible],ranking=eligible,seed_namespace=777030000,pilot_main_nulls_status='NOT_RUN'if not eligible else'PENDING_EXTERNAL_GAP_CONTROL',drops=dropped,no_value_draws=[],all_objects=objects,seconds=time.monotonic()-timer))
 checkpoint('stage3',eligible=[x['id']for x in eligible],counts=dict(counts),drops=len(dropped),passed=True)
if __name__=='__main__':main()
