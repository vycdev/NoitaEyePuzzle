print('767_AUDIT',flush=True)
import faulthandler;faulthandler.enable()
from common767 import *
def source_check(s,books=None):
 assert list(map(len,s['pt']))==L
 for i,j,f in S.TREE:assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f]
 if s['law']=='BASELINE':return True
 # Check actual copies against the immutable contiguous donor and exact edit log.
 occupied=set()
 for q in s['plan']['windows']:
  assert len(q['tokens'])==q['length']and len(q['provenance'])==q['length']
  if books is not None:
   b=books[q['book']];assert q['tokens']==[b['alphabet'].index(c)for c in b['text'][q['at']:q['at']+q['length']]]
  if q['kind']=='quotation':copies=q['copies']
  else:copies=[dict(body=i,start=t,tokens=q['tokens'],provenance=q['provenance'],edits=[])for i,t in zip(q['members'],q['starts'])]
  for cp in copies:
   expected=q['tokens'][:]
   for e in cp['edits']:
    at=e['at'];assert math.ceil(q['length']/4)<=at<math.floor(3*q['length']/4)
    if e['kind']=='substitution':assert expected[at]==e['old']and e['value']!=e['old'];expected[at]=e['value']
    else:assert e['kind']=='insertion';expected.insert(at,e['value'])
    assert expected[at]!=expected[at-1]and expected[at]!=expected[at+1],'edit makes a double'
   assert cp['tokens']==expected
   i,t=cp['body'],cp['start'];assert t>OPEN[i]and t+len(expected)<=L[i]
   assert s['pt'][i][t:t+len(expected)]==expected,'final quote cut'
   assert s['provenance'][i][t:t+len(expected)]==cp['provenance']
   for k in range(len(expected)):assert(i,t+k)not in occupied;occupied.add((i,t+k))
  if q['kind']=='same_clock':
   for t in(q['starts'][0]-1,q['separator']):
    assert len({s['pt'][i][t]for i in q['members']})==len(q['members']),'tied separator'
 assert sum(q['length']*len(q['members'])*(len(q['members'])-1)//2 for q in s['plan']['windows']if q['kind']=='same_clock')==s['plan']['dial']['B']
 assert s['plan']['retained_inherited_postfork_coordinates']==0
 return True
def independent_plain(pt):
 # Suffix-slice scan, independent of the production character-run scanner.
 edges=set()
 for i in range(9):
  for j in range(i,9):
   ix=collections.defaultdict(list)
   for u in range(OPEN[j]+1,L[j]-23):ix[tuple(pt[j][u:u+24])].append(u)
   for t in range(OPEN[i]+1,L[i]-23):
    for u in ix.get(tuple(pt[i][t:t+24]),[]):
     if i==j and u<=t:continue
     for z in range(24):edges.add(((i,t+z),(j,u+z)))
 adj=collections.defaultdict(list)
 for a,b in edges:adj[a].append(b);adj[b].append(a)
 seen=set();sizes=[]
 for x in adj:
  if x in seen:continue
  todo=[x];seen.add(x);n=0
  while todo:
   a=todo.pop();n+=1
   for b in adj[a]:
    if b not in seen:seen.add(b);todo.append(b)
  sizes.append(n)
 return dict(R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),largest=max(sizes,default=0),histogram=dict(sorted(collections.Counter(sizes).items())))
def startup_pins():
 files=[ROOT/'results/key_selected_return_20261031/boot754.py',ROOT/'results/first_bin_fence_20261031/watch762.cpp',ROOT/'results/flat_arm_redteam_20261030/core751.cpp']
 for folder,names in [('whole_window_source_20261031',['source757.cjs','laws757.cjs','common757.py','stage2757.py']),('map_corner_redteam_20261031',['run759.py','source759.py','stages759.py','decision759.py','core759.cpp'])]:files.extend(ROOT/'results'/folder/n for n in names)
 auth=load(ROOT/'results/whole_window_source_20261031/INPUT_PINS.json')['files'];inherited=[]
 for q in auth:
  p=ROOT/q.get('copy',q['path']);assert p.exists()and sha(p)==q['sha256'],str(p);inherited.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
 save('INPUT_PINS.json',dict(status='PASS',direct=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in files],inherited=inherited))
 return files
def receipt_eye():
 path=ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json';hh=load(path)['passages'];u=closures(hh);m=closures(merged(hh));assert u==closures_slow(hh)and m==closures_slow(merged(hh))
 out=(C.c_int64*8)();R.lib.algebra(R.ints([0]*1027),hits(hh),len(hh),out)
 assert out[2]==69 and out[3]==1
 groups=collections.defaultdict(list)
 for h in hh:groups[h['i'],h['j'],h['other_start']-h['start']].append(h)
 extra=[dict(pair=[NAMES[i],NAMES[j]],offset=d,windows=len(v),merged=[h['length']for h in merged(v)])for(i,j,d),v in groups.items()if len(v)>1]
 z=dict(status='PASS',receipt=str(path.relative_to(ROOT)),receipt_sha256=sha(path),passages=len(hh),merged_passages=len(merged(hh)),closures_u=u,closures_m=m,capped_real_algebra=dict(closures=int(out[2]),status=['EXACT','AT_LEAST','UNKNOWN'][out[3]]),extra_same_offset=extra,owner_counts_confirmed=u['total']==69 and u['depth']=={'2':10,'3':33,'4':26}and m['total']==7,scope='Coordinate algebra only; identity maps and dummy zero labels for unchanged core751 closure walk. No Eye labels, noncommutation or triangle-label values recounted.')
 assert z['owner_counts_confirmed'];save('EYE_RECOUNT.json',z)
def saved_replay():
 base=ROOT/'results/branch_key_card_20261031/generated/main';selected=[];counts=collections.Counter()
 for q in stream(base/'packets.jsonl'):
  if q['id']not in('K0','R_6_3')or q['control']:continue
  if counts[q['id']]>=16:continue
  counts[q['id']]+=1;selected.append(q)
  if len(selected)==32:break
 assert counts=={'K0':16,'R_6_3':16}
 receipts=[]
 with Node()as node:
  for q in selected:
   _,hs,n=R.detect(q['S']);hh=hslist(hs,n)
   for h in(hh,merged(hh)):assert closures(h)==closures_slow(h)
   if len(receipts)<8:
    k=node.call(dict(mode='keys',A=len(q['key']['read']),trial=q['trial']))[q['id']];assert digest(k)==digest(q['key'])
    s=S.generate(q['trial'],q['index'],q['w']);assert digest(s['pt'])==q['source_hash']
    regen=W.packet(s,k,q['id'],q['stage']);assert digest(regen)==digest(q),'saved packet hash'
    receipts.append(dict(trial=q['trial'],arm=q['id'],source_hash=digest(s),packet_hash=digest(regen),key_hash=digest(k)))
 save('SAVED_REPLAY.json',dict(status='PASS',blocks_by_object_hash=len(receipts),blocks=receipts,recounts=32,each_routines=['native uncapped edge walk','independent Python body-path / edge-product enumeration'],both_counters=['closures_u','closures_m']))
