"""One cached Eye read after pushed freeze, then ranked exact-column crib menus."""
from cb1183_filter import *
from cb1183_stage2 import run_beam
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
BOUNDARY=11700

def packet():
 p=G/'inputs/eye_once.json'
 if not p.exists():
  freeze=read(R/'FREEZE1183.json')
  for x in freeze['code']:assert pin(ROOT/x['path'])==x,('FREEZE_DRIFT',x['path'])
  head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True)
  assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
  src=ROOT/'generated/fg1179/inputs/eye_once.json';raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
  p.write_bytes(raw);x=read(p);ct=x['ciphertext'];assert list(map(len,ct))==L
  write(R/'EYE_IMPORT1183.json',dict(cache=pin(p),source='1179 cached packet only; no original-source read',freeze_commit=head,utc=dt.datetime.now(dt.timezone.utc).isoformat(),reads=1,packet_sha256=PACKET_SHA))
 return read(p)['ciphertext']

def parent(ct,seed):
 ip=G/f'inputs/parent_{seed}.request.json';op=G/f'outputs/parent_{seed}.json'
 if not op.exists():
  write(ip,dict(parent=ct,seed=seed));m=child(['scripts/cb1183_nulls.py',ip,op],120,f'parent_{seed}');assert m['reason']=='EXIT',m
 x=read(op);assert x['status']=='PASS'and x['seed_replayed']and x['certificate']['changes']>=30
 return x['ciphertext'],dict(seed=seed,artifact=pin(op),certificate=x['certificate'],seed_replayed=True)

def score_rows(rows):
 import numpy as np
 tri=np.load(G/'trigram1183.npz')['tri'];total=0.
 for row in rows:
  a=[ABC.index(c)for c in row];h1=h2=27
  for v in a:total+=float(tri[h1,h2,v]);h1,h2=h2,v
 return total

def make_menu(ct,tag,seed):
 from cb1183_beam import full_relation
 from cb1183_geometry import tree_check
 op=G/f'menu/{tag}.json'
 if op.exists():return read(op)
 if remaining(BOUNDARY)<1210:
  write(op,[]);write(G/f'menu/{tag}.receipt.json',dict(entries=0,missing=1024,status='UNRUN_TIME_BEFORE_WHOLE_BEAM_CAP',menu=pin(op)));return []
 b=run_beam(dict(ct=ct,seed=seed),'eye_'+tag)
 raw=list(b['raw_beam']);auth=read(G/'menu/authored.json');accepted=[]
 for e in auth:
  rows=e['prefixes']
  if tree_check(rows)and full_relation(rows,ct):accepted.append(dict(e,score=score_rows(rows)))
 candidates={}
 for e in raw+accepted:
  sig=tuple(e['prefixes'])
  if sig not in candidates:candidates[sig]=dict(e)
 authored_signatures={tuple(e['prefixes'])for e in accepted}
 entries=sorted(candidates.values(),key=lambda e:(0 if tuple(e['prefixes'])in authored_signatures else 1,-e['score'],e['prefixes']))[:1024]
 for i,e in enumerate(entries):e.update(id=f'{tag}_{i:05d}',rank=i+1);assert full_relation(e['prefixes'],ct)
 write(op,entries)
 write(G/f'menu/{tag}.receipt.json',dict(entries=len(entries),missing=max(0,1024-len(entries)),authored_proposed=len(auth),authored_column_tree_accepted=len(accepted),authored_selected=sum(tuple(e['prefixes'])in authored_signatures for e in entries),unique_C12=len({tuple(tuple(row)for row in crib(e,12))for e in entries}),unique_C8=len({tuple(tuple(row)for row in crib(e,8))for e in entries}),complete12_column_relation=True,beam=pin(G/f'outputs/eye_{tag}.beam.json'),menu=pin(op)))
 return entries

def review(tag,out,ct):
 if out['status']!='SAT':return None
 assert out['independent_reencryption']
 ip=G/f'outputs/{tag}.json';op=G/f'outputs/{tag}.review.json';m=child(['scripts/cb1183_review.py',ip,op],120,tag+'_review');assert m['reason']=='EXIT'
 x=read(op);print('SAT_TEXT_REVIEW',canon(dict(tag=tag,**x)),flush=True)
 if x['features']['accepted_v3']:print('REPORT_ONLY_READABILITY_ACCEPT',tag,flush=True)
 return dict(artifact=pin(op),verdict=x['readability_verdict'],features=x['features'],exact_reencryption=True)

def summarize(name,rows,totals):
 counts={}
 for b,n in totals.items():
  c=collections.Counter(r['status']for r in rows if r['bank']==b);c['UNRUN']+=n-sum(c.values());counts[b]={s:c[s]for s in ['SAT','UNSAT','CAPPED','UNRUN']}
 r=counts['real'];d=counts['decoy'];complete=not(r['CAPPED']+r['UNRUN']+d['CAPPED']+d['UNRUN'])
 verdict=('MENU_EXCESS'if r['SAT']>=d['SAT']+4 else'NO_MENU_EXCESS')if complete else'UNRESOLVED'
 readability={b:dict(accepted=sum(bool(r.get('review',{}).get('features',{}).get('accepted_v3'))for r in rows if r['bank']==b),SAT_returned=c['SAT'],requested=totals[b],unresolved=c['CAPPED']+c['UNRUN'])for b,c in counts.items()}
 write(G/f'{name}_ROWS.json',rows);write(R/f'{name}_1183.json',dict(readability=readability,counts=counts,MENU_EXCESS=verdict,rows=pin(G/f'{name}_ROWS.json'),finite_menu_only=True,ranked_same_prefix=True))
 return counts

def order(banks):
 rng=random.Random(1183606000);jobs=[]
 for i in range(max(map(lambda z:len(z[1]),banks.values()))):
  pair=['real','decoy'];rng.shuffle(pair)
  for bank in pair+['parent0','parent1']:
   if i<len(banks[bank][1]):jobs.append((bank,i))
 return jobs

def toff(banks,jobs):
 rows=[];fs={};totals={b:1024 for b in banks};cache={b:{}for b in banks}
 for bank,(ct,entries)in banks.items():
  fs[bank]=[]
  for st in range(0,len(entries),64):
   if remaining(BOUNDARY)<140:break
   part=toff_filter(ct,[dict(id=e['id'],crib=crib(e,12))for e in entries[st:st+64]],f'eye_toff_{bank}_{st:04d}')
   fs[bank].extend(part)
  print('TOFF_PREFILTER',bank,dict(collections.Counter(x['status']for x in fs[bank])),flush=True)
 for bank,i in jobs:
  ct,entries=banks[bank];e=entries[i];row=dict(bank=bank,index=i,id=e['id']);sig=canon(crib(e,12))
  if i>=len(fs[bank]):row.update(status='UNRUN',source='TIME_BEFORE_PREFILTER')
  else:
   f=fs[bank][i];row['filter']=f
   if f['status']=='UNSAT':row.update(status='UNSAT',source='PREFILTER1172')
   elif sig in cache[bank]:row.update(cache[bank][sig]);row['source']='IDENTICAL_C12_REPLAY'
   elif remaining(BOUNDARY)<730:row.update(status='UNRUN',source='TIME_BEFORE_FULL600')
   else:
    tag=f'eye_TOFFOLI19_{bank}_{i:04d}';z=call('TOFFOLI19',ct,crib(e,12),tag,600);row.update(status=z['status'],source='C12',output=pin(G/f'outputs/{tag}.json'))
    if z['status']=='SAT':row['review']=review(tag,z,ct)
    cache[bank][sig]={k:row[k]for k in ('status','output','review')if k in row}
  rows.append(row)
  if len(rows)%64==0 or row['source']=='C12':print('TOFF_PROGRESS',len(rows),summarize('TOFFOLI19',rows,totals),flush=True)
 summarize('TOFFOLI19',rows,totals);return rows

def pole(banks,jobs):
 rows=[];totals={b:1024 for b in banks};bases={};cache={b:{}for b in banks};pf_cache={b:{}for b in banks}
 # Same prefix order for both arms and both parent controls. Batches contain
 # up to8 entries, with the full15s filter cap reserved per entry.
 for st in range(0,len(jobs),8):
  batch=jobs[st:st+8]
  if remaining(BOUNDARY)<160:break
  filters={}
  for bank in dict.fromkeys(b for b,_ in batch):
   ct,entries=banks[bank]
   if bank not in bases:
    if remaining(BOUNDARY)<160:break
    bases[bank]=pole_prepare(ct,'eye_pole_'+bank)
   indices=[i for b,i in batch if b==bank];need=[];seen=set()
   for i in indices:
    sig=canon(crib(entries[i],8))
    if sig not in pf_cache[bank]and sig not in seen:need.append(i);seen.add(sig)
   if need:
    es=[entries[i]for i in need]
    if remaining(BOUNDARY)>=15*len(es)+30:
     pf=pole_filter(ct,es,f'eye_pole_{bank}_{st:04d}',bases[bank])
     for i,f in zip(need,pf):pf_cache[bank][canon(crib(entries[i],8))]=dict(f,first_menu_index=i)
   for i in indices:
    sig=canon(crib(entries[i],8))
    if sig in pf_cache[bank]:filters[bank,i]=pf_cache[bank][sig]
  for bank,i in batch:
   ct,entries=banks[bank];e=entries[i];row=dict(bank=bank,index=i,id=e['id']);sig=canon(crib(e,12));key=canon(crib(e,8));f=filters.get((bank,i))
   if f is None:row.update(status='UNRUN',source='TIME_BEFORE_PREFILTER')
   elif f['status']=='UNSAT':row.update(status='UNSAT',source='POLE_PREFILTER',filter=f)
   elif key in cache[bank]:row.update(cache[bank][key]);row['source']='IDENTICAL_C8_REPLAY';row['filter']=f
   elif remaining(BOUNDARY)<745:row.update(status='UNRUN',source='TIME_BEFORE_FULL615',filter=f)
   else:
    tag=f'eye_POLEFIX17_{bank}_{i:04d}';z=call('POLEFIX17',ct,crib(e,8),tag,600);row.update(status=z['status'],source='C8',filter=f,output=pin(G/f'outputs/{tag}.json'))
    if z['status']=='SAT':row['review']=review(tag,z,ct)
    cache[bank][key]={k:row[k]for k in ['status','output','review']if k in row}
   rows.append(row)
  if len(rows)%64==0:print('POLE_PROGRESS',len(rows),summarize('POLEFIX17',rows,totals),flush=True)
 summarize('POLEFIX17',rows,totals);return rows

def main():
 clock('stage4_eye_before');ct=packet()
 # Conditional ciphertext-only call must precede all other Eye work.
 gate=read(R/'GATE1183.json')if(R/'GATE1183.json').exists()else dict(status='NOT_RUN_BEAM_UNPOWERED')
 if gate['status']=='PASS':
  from cb1183_gate import single_eye
  single_eye(ct)
 from cb1183_column import evaluate
 if not(R/'COLUMN_EYE1183.json').exists():print('EYE_COLUMN',canon(evaluate(ct)),flush=True)
 parents=[];banks={'real':(ct,make_menu(ct,'real',1183606100))}
 for i,seed in enumerate([1183300000,1183300001]):
  pc,receipt=parent(ct,seed);parents.append(receipt);banks[f'parent{i}']=(pc,make_menu(pc,f'parent{i}',1183606200+i))
 write(R/'PARENTS1183.json',dict(rows=parents))
 from cb1183_beam import decoys
 dp=G/'menu/decoy.json'
 if not dp.exists():write(dp,decoys(ct,len(banks['real'][1]),1183606300))
 banks['decoy']=(ct,read(dp))
 write(R/'MENU1183.json',dict(banks={b:pin(G/f'menu/{b}.json')for b in banks},receipts=[read(G/f'menu/{b}.receipt.json')for b in ['real','parent0','parent1']],counts={b:len(e)for b,(_,e)in banks.items()},equal_decoys=len(banks['real'][1])==len(banks['decoy'][1]),ranks_sealed_before_full_calls=True))
 jobs=order(banks);write(G/'menu/order.json',jobs);checkpoint('stage4 Eye column statistic and all ranked column-exact menu literals sealed')
 toff(banks,jobs);clock('stage4_toff_complete');checkpoint('stage4 frozen TOFFOLI19 column-exact menu complete or bounded')
 pole(banks,jobs);clock('stage4_pole_complete');checkpoint('stage4 same ranked-prefix POLEFIX17 menu bounded')
if __name__=='__main__':main()
