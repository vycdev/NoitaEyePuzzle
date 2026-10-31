from base778 import *
import reduce778 as V
import independent778 as I
from cohort778 import keys
def physical(q,lib):
 k=q['key'];A=len(k['read']);deck=R.ints(k['deck']);readers=R.ints(k['read']);actions=R.ints(sum(k['actions'],[]));shuffle=R.ints(k['S'])
 for pt,ct in zip(q['pt'],q['S']):
  code=lib.physical778(R.ints(pt),R.ints(ct),len(pt),deck,readers,actions,shuffle,A,k['d'],k['kind']=='RAIL');assert code==0,(q['trial'],q['id'],code)
def audit(slot):
 clock('validation_before',slot=slot);native();lib=C.CDLL(str(G/'physical778.dylib'));lib.physical778.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int]
 totals={};recount=[];hashes=[]
 for stage in ['pilot','main']:
  folder=G/stage/f'part{slot}';rowmap={(r['trial'],r['id']):r for r in rows(folder/'rows.jsonl')}
  if stage=='main':
   for r in rows(G/'report'/f'part{slot}'/'rows.jsonl'):assert(r['trial'],r['id'])not in rowmap;rowmap[r['trial'],r['id']]=r
  accepted=read(folder/'ADMITTED.json');bytrial={r['trial']:r for r in accepted};assert len(bytrial)==len(accepted)
  dropped=list(rows(folder/'dropped.jsonl'));assert not({d['trial']for d in dropped}&bytrial.keys())
  attempts={r['index']for r in accepted}|{d['index']for d in dropped};assert attempts==set(range(slot,max(attempts)+1,2))
  replay_trials={r['trial']for r in accepted[:4]}if stage=='main'else set()
  savedkeys={r['trial']:r for r in rows(folder/'keys/keys.jsonl')if r['trial']in replay_trials}
  newkeys=keys([{f:r[f]for f in ['trial','index','A']}for r in savedkeys.values()],G/'validation'/f'part{slot}'/'keys')if replay_trials else{}
  for t,k in savedkeys.items():assert canon(k)==canon(newkeys[t])
  regen={};sources=0
  for s in rows(folder/'sources.jsonl'):
   I.check_source(s);assert not global_no24(s['pt'])
   w,d,sh,mode=json.loads(s['source_tag']);p=plan(w,d,sh,mode)
   for i,j,t in p['sites']:assert s['pt'][i][t]==s['pt'][j][t],('selected site',s['trial'],i,j,t)
   sources+=1
   if s['trial']in replay_trials:
    tag=s['source_tag'];arm=next(a for a,(_,w,d,sh,mode)in SPECS.items()if canon([w,d,sh,mode])==tag)
    regenerated=source(s['trial'],s['index'],arm);assert canon(s)==canon(regenerated),('source hash',s['trial'],tag);regen[s['trial'],tag]=regenerated
  balanced=collections.Counter();seen=set();parents={};originals=nulls=0;start=time.monotonic()
  for packetpath in [folder/'packets.jsonl']+([G/'report'/f'part{slot}'/'packets.jsonl']if stage=='main'else[]):
   for q in rows(packetpath):
    keyq=q['trial'],q['id'];assert keyq not in seen;seen.add(keyq);r=rowmap[keyq];entry=bytrial[q['trial']]
    assert(q['index'],q['ordinal'])==(entry['index'],entry['ordinal']);assert q['language']==('en'if slot==0 else'fi');assert q['book']==S.book_for(q['index'])['book']
    if q['control']:
     parent=parents.pop(q['parent_hash']);assert parent['trial']==q['trial'];new=null_packet(parent);new['ordinal']=q['ordinal'];assert canon(new)==canon(q),('null replay',keyq);nulls+=1
    else:
     physical(q,lib);originals+=1
     if q['id']=='R63_W1_BX':parents[q['packet_hash']]=q
     if q['trial']in replay_trials:
      s=regen[q['trial'],q['source_tag']];new=packet(s,key(q['id'],newkeys[q['trial']]['keys'],q['trial']),q['id'],'main');new['ordinal']=q['ordinal'];assert canon(new)==canon(q),('packet hash',keyq);hashes.append(dict(trial=q['trial'],id=q['id'],hash=digest(new)))
    if stage=='main'and(r['CMm5']or(q['id']in PRIMARY and balanced[q['id']]<8)):
     z=I.measure(q['S'])
     # Published largest excludes singleton classes and uses0 for an empty list.
     if not z['component_sizes']:z['largest']=0
     for f in ['S2','bins','R','J','M','merged_windows','closures_m','triangle_agreements','triangle_failures','noncommuting','largest','n5','component_sizes','doubles','passages','extras']:
      assert z[f]==r[f],('independent',keyq,f,z[f],r[f])
     balanced[q['id']]+=1;recount.append(dict(trial=q['trial'],id=q['id'],CMm5=r['CMm5'],hash=digest({f:z[f]for f in z if f not in ['windows','merged']})))
    if(originals+nulls)%512==0:clock('validation_progress',slot=slot,stage_name=stage,originals=originals,nulls=nulls,seconds=time.monotonic()-start)
  assert seen==set(rowmap)
  V.validate(list(rowmap.values()),stage,dict(collections.Counter(r['id']for r in rowmap.values())),set(bytrial))
  totals[stage]=dict(originals=originals,nulls=nulls,physical_characters=originals*1027,all_originals_reencrypt_decode=True,all_nulls_parent_channel_replay=True,all_sources_independent_plan_and_global_no24=True,sources=sources,rows_asserted=len(rowmap),independent_recount=dict(balanced),dropped=len(dropped),exact_admission_roster=True)
 save(f'VALIDATION_PART{slot}.json',dict(totals=totals,recount=recount,object_hashes=hashes,replay_trials=sorted(replay_trials),all_pass=True));checkpoint(f'validation_part{slot}',totals=totals);return dict(all_pass=True,totals=totals)
