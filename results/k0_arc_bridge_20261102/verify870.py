from study870 import *
def run(slot,stage):
 checkpoint(f'verify_{stage}_before_part{slot}');folder=G/stage/f'part{slot}';rs=list(map(json.loads,(folder/'rows.jsonl').open()));by={(r['trial'],r['id']):r for r in rs};plans=read(D/'PLANS.json');counts=dict(Counter(r['id'] for r in rs));validate(rs,counts,stage,plans)
 sources={};bookcounts=Counter()
 for s in map(json.loads,(folder/'sources.jsonl').open()):
  book=T.S.book_for(s['index']);assert s['book']==book['book'] and s['language']==book['language']
  text=next(t for t,h in plans.items() if h==s['plan_hash']);B782.check_source(s,textarm(text));assert T.no24(s['pt']) is None
  sources[s['trial'],text]=s['source_hash'];bookcounts[str(s['book'])]+=1
 sample=Counter();corners=Counter();checked=[];seen=set();parents={};nulls=0
 for p in map(json.loads,(folder/'packets.jsonl').open()):
  r=by[p['trial'],p['id']];seen.add((p['trial'],p['id']));assert p['source_hash']==sources[p['trial'],p['text_kind']]
  chosen=sample[p['id']]<8 or (p['support']=='K0Q' and r['CMm5'])
  if p['control']:
   parent=parents[p['trial'],p['id'][:-5]];assert digest(null870(parent))==digest(p);nulls+=1
  else:parents[p['trial'],p['id']]=p
  if chosen:
   packetcheck(p,r);recount(p,r)
   if not p['control']:
    for body,cipher in zip(p['pt'],p['S']):assert decode(cipher,p['key'])[0]==body
   sample[p['id']]+=1;corners[p['id']]+=r['CMm5'];checked.append(dict(trial=p['trial'],id=p['id'],language=p['language'],corner=r['CMm5'],packet_hash=p['packet_hash']))
  if len(parents)>26:parents={k:v for k,v in parents.items() if k[0]==p['trial']}
 assert seen==set(by)
 write(D/f'{stage.upper()}_VALIDATION_PART{slot}.json',dict(passed=True,counts=dict(sample),corner_counts=dict(corners),null_replays=nulls,book_source_counts=dict(bookcounts),rows=len(rs),checks=checked,hashes={name:filehash(folder/(name+'.jsonl')) for name in ['rows','packets','sources']}));checkpoint(f'verify_{stage}_complete_part{slot}',recounted=len(checked),nulls=nulls)
def nulls(slot):
 checkpoint(f'nulls_before_part{slot}');selection=read(D/'MAIN_SELECTION.json');arms=[selection['selected'],selection['best_other']];folder=G/'nulls'/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);counts=Counter();checks=[]
 with(folder/'rows.jsonl').open('x') as rf,(folder/'packets.jsonl').open('x') as pf:
  for p in map(json.loads,(G/'main'/f'part{slot}/packets.jsonl').open()):
   if p['id'] not in arms or counts[p['id']]>=256:continue
   pn=null870(p);rn=measure870(pn);rowcheck(rn,'main',read(D/'PLANS.json'));assert pn['parent_hash']==p['packet_hash']
   if counts[p['id']]<8 or (pn['support']=='K0Q' and rn['CMm5']):recount(pn,rn);checks.append(dict(trial=p['trial'],id=pn['id'],corner=rn['CMm5']))
   pf.write(canonical(pn)+'\n');rf.write(canonical(rn)+'\n');counts[p['id']]+=1
 assert all(counts[a]==256 for a in arms)
 write(D/f'NULLS_PART{slot}.json',dict(passed=True,counts=dict(counts),checks=checks,hashes={n:filehash(folder/(n+'.jsonl')) for n in ['rows','packets']}));checkpoint(f'nulls_complete_part{slot}',counts=dict(counts))
if __name__=='__main__':nulls(int(sys.argv[1])) if sys.argv[2]=='nulls' else run(int(sys.argv[1]),sys.argv[2])
