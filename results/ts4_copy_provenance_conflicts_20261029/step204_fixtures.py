import json,sys,copy,collections
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated';sys.path.insert(0,str(P))
from step204_grade import grade,verify,ancestor
rows=list(map(json.loads,open(G/'historical_trace.jsonl')));hits=list(map(json.loads,open(G/'historical_detected.jsonl')))
saved=list(map(json.loads,open(G/'historical.jsonl')))
fields=['pt','S','key','source_hash','key_hash','book','edits','structural_attempts','rejections','trace','values','H']
assert all(all(a[k]==b['packet'][k] for k in fields) for a,b in zip(saved,rows))
rs=[grade(x['packet'],x['provenance'],h) for x,h in zip(rows,hits)]
events=[(r['trial'],x) for r in rs for x in r['pairs'] if x['both_equal']]
assert len(events)==7
# The actual grading paths must reject deliberate corruption.
d=rows[0];h=copy.deepcopy(hits[0]);assert h['H'];h['H'][0]['arrows'][0][1]=(h['H'][0]['arrows'][0][1]+1)%83
try:grade(d['packet'],d['provenance'],h);raise RuntimeError('arrow survived')
except AssertionError:pass
p=copy.deepcopy(d['provenance']);idx=next(i for i,n in enumerate(p['nodes']) if n.get('parent') is not None and n['value']!=p['nodes'][0]['value']);p['nodes'][idx]['parent']=0
try:verify(p,d['packet']);raise RuntimeError('pointer survived')
except AssertionError:pass
nodes=d['provenance']['nodes'];state=d['provenance']['state'];byval=collections.defaultdict(list)
for a in sum(state,[]):byval[nodes[a]['value']].append(a)
shared=[];distinct=[]
for v,ids in byval.items():
 byroot=collections.defaultdict(list)
 for x in ids:byroot[ancestor(nodes,x)].append(x)
 for v2 in byroot.values():
  if len(v2)>=2:shared.append((v2[0],v2[1]))
 keys=list(byroot)
 if len(keys)>=2:distinct.append((byroot[keys[0]][0],byroot[keys[1]][0]))
assert len(shared)>=16 and len(distinct)>=16
fixture=shared[:16]+distinct[:16]
assert all((ancestor(nodes,a)==ancestor(nodes,b))==(i<16) and nodes[a]['value']==nodes[b]['value'] for i,(a,b) in enumerate(fixture))
# Same packet and ciphertext, only the selected positions differ.
print(json.dumps({'historical_semantic_packets':8,'saved_both_equal_events':len(events),'wrong_arrow_caught':True,'wrong_pointer_caught':True,'equal_content_origin_fixture':{'copy':16,'different_origin':16,'correct':32},'saved_trials':[x['packet']['trial'] for x in rows]}))
# Real grade implementation exercises compatible, inverse-only and non-overlap maps.
x=[0,1,2,3,0,1,4,5];y=[10,11,12,13,10,11,14,15];fake={'S':[x,y],'pt':[x,x],'trial':0,'language':'fixture'}
def hit(s,e):return {'i':0,'j':1,'offset':0,'start':s,'end':e,'other_start':s,'other_end':e,'arrows':sorted(dict(zip(x[s:e],y[s:e])).items())}
fakep={'nodes':[],'state':[]}
a=grade(fake,fakep,{'H':[hit(0,6),hit(2,8)]})['pairs'][0];assert not a['conflict'] and a['forced']==[0,1,2,3]
a=grade(fake,fakep,{'H':[hit(0,4),hit(4,8)]})['pairs'][0];assert not a['conflict'] and a['geometry']=='touching' and a['off_overlap']==[0,1]
assert not grade(fake,fakep,{'H':[]})['pairs']
x[:]=[0,1,2,3];y[:]=[7,8,7,9]
a=grade(fake,fakep,{'H':[hit(0,2),hit(2,4)]})['pairs'][0];assert a['inverse'] and a['conflict'] and not a['event']
print(json.dumps({'compatible_overlap':'pass','compatible_touching':'pass','inverse_only':'pass','no_event':'pass'}))
