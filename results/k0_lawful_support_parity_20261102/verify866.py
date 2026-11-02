"""Independent recount and full serialized provenance checks on each slot."""
from adapter866 import *
from decoder866 import decode
from law866 import audit
from decision866 import validate,packetcheck
from controls866 import recount
from tables866 import expected
def run(slot,stage):
 checkpoint('verify_'+stage+f'_before_part{slot}');folder=G/stage/f'part{slot}';rs=list(map(json.loads,(folder/'rows.jsonl').open()));counts={a:n//2 for a,n in expected(stage).items()};plans=read(D/'PLANS.json');validate(rs,counts,stage,plans)
 by={(r['trial'],r['id']):r for r in rs};sources={};sourcen=0;bookn=Counter()
 for line in(folder/'sources.jsonl').open():
  s=json.loads(line);book=T.S.book_for(s['index']);assert s['book']==book['book'] and s['language']==book['language']
  name=next(name for name,h in plans.items() if h==s['plan_hash']);a='I_ARC' if name=='SB3L' else 'K0_'+name
  B782.check_source(s,sourcearm(a));assert T.no24(s['pt']) is None
  plan=B782.plan782(sourcearm(a));flat=sum(s['pt'],[])
  for c in plan['clauses']:assert any(flat[plan['groups'][c[j]][0]]!=flat[plan['groups'][c[j+1]][0]] for j in range(0,len(c),2))
  sources[s['trial'],name]=s['source_hash'];sourcen+=1;bookn[str(s['book'])]+=1
 sample=defaultdict(int);corners=Counter();checks=[];seen=set();parents={};chars=0;nulln=0
 for line in(folder/'packets.jsonl').open():
  p=json.loads(line);r=by[p['trial'],p['id']];packetcheck(p,r);seen.add((p['trial'],p['id']))
  assert sources[p['trial'],p['text_kind']]==p['source_hash']
  selected=sample[p['id']]<8 or (p['id'].startswith('K0P') and r['CMm5'])
  if p['control']:
   parent=parents[p['trial'],p['id'][:-5]];assert digest(null(parent))==digest(p), 'own null replay';nulln+=1
  else:
   parents[p['trial'],p['id']]=p;chars+=sum(map(len,p['S']))
   if selected:
    for b,c in zip(p['pt'],p['S']):assert decode(c,p['key'])[0]==b
  if selected:
   recount(p,r);sample[p['id']]+=1;corners[p['id']]+=int(r['CMm5']);checks.append(dict(trial=p['trial'],id=p['id'],language=p['language'],corner=r['CMm5'],packet_hash=p['packet_hash']))
  # Keep at most the current trial's parents; no full packet cohort in memory.
  if len(parents)>10:
   parents={k:v for k,v in parents.items() if k[0]==p['trial']}
 assert seen==set(by)
 write(D/(stage.upper()+f'_VALIDATION_PART{slot}.json'),dict(passed=True,rows=len(rs),sources=sourcen,book_source_counts=dict(bookn),characters=chars,null_replays=nulln,recount_counts=dict(sample),corner_recount_counts=dict(corners),independent_checks=checks,all_rows_hash=filehash(folder/'rows.jsonl'),all_packets_hash=filehash(folder/'packets.jsonl'),all_sources_hash=filehash(folder/'sources.jsonl')))
 checkpoint('verify_'+stage+f'_complete_part{slot}',rows=len(rs),recounts=len(checks),nulls=nulln)
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2])
