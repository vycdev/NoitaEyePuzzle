from engrt949_native import *
from engrt949_domains import *
from collections import Counter

def packed(s):
 texts={};hits=[]
 for key,plain in s['hits']:
  h=digest(plain);texts[h]=plain;hits.append(key+[h])
 return dict(**{k:v for k,v in s.items()if k!='hits'},key_text=sorted(hits),texts=texts)

def native_profiles(lib,A,rule,ct,keys):
 lib.init932(A,RULES.index(rule));lib.profile949.argtypes=[P,P,C.c_uint64,P];out=(C.c_int*(9*len(keys)))();lib.profile949(arr(sum(ct,[])),arr([v for k in keys for v in k]),len(keys),out);raw=list(out);depths=[raw[i*9:(i+1)*9]for i in range(len(keys))];profiles=[]
 def visit(d,begin,end):
  longest=[0]*9
  if d==6:
   for i in range(begin,end):
    dd=depths[i];profiles.append([8,list(keys[i]),dd]);longest=[max(a,b)for a,b in zip(longest,dd)]
  else:
   i=begin
   while i<end:
    j=i+1
    while j<end and keys[j][d]==keys[i][d]:j+=1
    dd=visit(d+1,i,j);longest=[max(a,b)for a,b in zip(longest,dd)];i=j
  if begin<end:profiles.append([d,list(keys[begin][:d]),longest])
  return longest
 visit(0,0,len(keys));return profiles,depths

def run(supplement=False):
 main_start=time.monotonic()
 suffix='_SUPPLEMENT'if supplement else'';fp=R/('SUPPLEMENT_PACKETS.json'if supplement else'PACKETS.json');cp=R/f'COMPARE{suffix}.json';dp=R/f'DEPTH_COMPARE{suffix}.json';vp=R/f'VERDICT{suffix}.json'
 assert read(R/'MUTANTS.json')['label']=='POWER_PASS';freeze=read(fp);ind=Independent();engines={A:Engine(G/f'engine{A}.dylib')for A in [27,30]};dl=C.CDLL(str(G/'depth.dylib'));dl.init932.argtypes=[C.c_int,C.c_int]
 previous=read(cp)if cp.exists()else{};rows=previous.get('rows',[]);depthrows=read(dp)['rows']if dp.exists()else[];done={r['id']for r in rows};packets={r['id']:r for r in freeze['rows']};misses=previous.get('misses',[]);extras=previous.get('extras',[])
 for di,d in enumerate(freeze['domains']):
  if d['id']in done:continue
  assert used()+time.monotonic()-main_start<5600,'MAIN_BUDGET_RESERVE';clock('compare_'+d['id'],domain_index=di,total=len(freeze['domains']))
  p=packets[d['packet']];assert sha(R/p['path'])==p['sha256'];inp=read(R/p['path']);ct=inp['ciphertext'];A=d['A'];rule=d['rule'];kp=R/d['key_file'];assert sha(kp)==d['key_sha256'];keys=[tuple(k)for k in read(kp)]
  if d['kind']=='supplied2_full_alphabet_selected_labels':assert keys==domainkeys(A,d['labels'],d['fixed'])
  else:
   r,m,o=d['labels'][0];assert keys==sorted(unrank(A,r,i)+(m,o)for i in range(d['lo'],d['hi']))
  a=ind.search(A,rule,ct,keys);b=engines[A].search(A,rule,ct,d['labels'],d['fixed'],d['domain'],d['lo'],d['hi']);assert b['stats'][0]==len(keys),('LOGICAL_COUNT',d['id'])
  asig=signature(a['hits']);bsig=signature(b['hits']);missing=sorted(set(asig)-set(bsig));extra=sorted(set(bsig)-set(asig));setequal=asig==bsig
  missing_receipts=[]
  for key,ph in missing:
   text=next(pp for kk,pp in a['hits']if tuple(kk)==key);assert ind.encrypt(A,rule,split(text),key)==ct
   rr=dict(A=A,rule=rule,packet=p['id'],domain=d['id'],key=list(key),plaintext=text,independent_reencrypt_exact=True);misses.append(rr);missing_receipts.append(rr)
  for key,ph in extra:extras.append(dict(A=A,rule=rule,packet=p['id'],domain=d['id'],key=list(key),plaintext_sha256=ph))
  physical_checks=0
  for key,plain in b['hits']:
   assert ind.encrypt(A,rule,split(plain),key)==ct,('ENGINE_HIT_REENCRYPT',d['id'],key)
   physical_checks+=1
  t=time.monotonic();np,depths=native_profiles(dl,A,rule,ct,keys);profile_equal=np==a['profiles'];dt=time.monotonic()-t
  hist=[dict(sorted(Counter(dd[i]for dd in depths).items()))for i in range(9)]
  depthpath=G/f'depths/{d["id"]}.json';write(depthpath,dict(depths=depths,keys_sha256=d['key_sha256'],profiles_sha256=digest(np),prefix_records=len(np),histograms=hist))
  ap=G/f'outputs/{d["id"]}_independent.json';bp=G/f'outputs/{d["id"]}_engine.json';write(ap,packed(a));write(bp,packed(b))
  dr=dict(id=d['id'],A=A,rule=rule,packet=p['id'],zero_keys=not a['hits']and not b['hits'],keys=len(keys),per_key_per_body_depths=len(keys)*9,visited_prefix_records=len(np),all_profiles_equal=profile_equal,profile_sha256=digest(np),depth_output=str(depthpath.relative_to(R)),depth_sha256=sha(depthpath),seconds=dt)
  depthrows.append(dr)
  row=dict(id=d['id'],A=A,rule=rule,packet=p['id'],packet_kind=p['kind'],domain_kind=d['kind'],keys=len(keys),independent_legal=len(a['hits']),engine_legal=len(b['hits']),distinct_texts=len({h for k,h in asig}),exact_key_text_sets_equal=setequal,missing=len(missing),extra=len(extra),physical_reencryptions=physical_checks,independent_seconds=a['seconds'],engine_seconds=b['seconds'],independent_output=str(ap.relative_to(R)),engine_output=str(bp.relative_to(R)),independent_sha256=sha(ap),engine_sha256=sha(bp));rows.append(row)
  write(cp,dict(label='ENGINE_MISSES'if misses else'ENGINE_OVERACCEPTS'if extras else'RUNNING',rows=rows,misses=misses,extras=extras,packets_sha256=sha(fp)));write(dp,dict(label='PASS'if all(r['all_profiles_equal']for r in depthrows)else'DEPTH_MISMATCH',rows=depthrows,interface='diagnostic copy calls unmodified frozen decoder separately for each body at complete keywords; counters from lazy search are not compared'))
  print(d['id'],len(keys),len(a['hits']),len(b['hits']),'PASS'if setequal and profile_equal else'DISAGREES',flush=True)
  if not setequal or not profile_equal:
   write(R/'FIRST_DISAGREEMENT.json',dict(domain=d,packet=p,missing=missing_receipts,extra=extras[-len(extra):]if extra else[],profile_equal=profile_equal));break
 label='ENGINE_MISSES'if misses else'ENGINE_OVERACCEPTS'if extras else'ENGINE_SOUND'if len(rows)==len(freeze['domains'])and all(r['all_profiles_equal']for r in depthrows)and all(r['exact_key_text_sets_equal']for r in rows)else'INCOMPLETE'
 write(vp,dict(label=label,compared_domains=len(rows),planned_domains=len(freeze['domains']),packets=len({r['packet']for r in rows}),missed_keys=len(misses),extra_keys=len(extras),finite_domain_evidence_only=True,universal_never_misses_claim=False,source_exposure='historical builder prototype before implementation; final search read after independent source seal',owner_gate_credit=False,eye_access=False))
 result=read(cp);result['label']=label;write(cp,result)

if __name__=='__main__':stage('stage3_compare'+('_supplement'if len(sys.argv)>1 else''),lambda:run(len(sys.argv)>1))
