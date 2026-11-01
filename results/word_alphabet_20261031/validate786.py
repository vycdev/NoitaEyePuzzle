print('786_VALIDATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
from census786 import separate_source_check
import cipher786 as C,reduce786 as V

def independent_module():
 m=load_module('independent778_786',ROOT/'results/dial_fair_bx_20261031/independent778.py')
 def strict(windows):
  out=[]
  for i,j,d,s,e in sorted(windows):
   if out and out[-1][:3]==(i,j,d) and s<out[-1][4]:out[-1]=(i,j,d,out[-1][3],max(e,out[-1][4]))
   else:out.append((i,j,d,s,e))
  return out
 m.merged=strict
 # Independent dynamic programming counts both cycle orientations, then halves
 # the result. Production enumerates paths and selects one orientation.
 import ctypes as CT
 dll=CT.CDLL(str(G/'verify_cycles786.dylib'));dll.verify_cycles786.argtypes=[CT.c_void_p,CT.c_int,CT.POINTER(CT.c_int)];dll.verify_cycles786.restype=CT.c_ulonglong
 old_cycles=m.cycles
 def independent_cycles(windows,limit=None):
  if limit:return old_cycles(windows,limit)
  flat=[x for w in windows for x in w];data=(CT.c_int*len(flat))(*flat);error=CT.c_int();result=int(dll.verify_cycles786(data,len(windows),CT.byref(error)));assert not error.value;return result
 m.cycles=independent_cycles
 return m

def source_rebuilder():
 p=ROOT/'results/marathon42_20261031/independent_source781.py';m=types.ModuleType('independent_source786');m.__file__=str(D/'independent_source786.py');code=p.read_text().replace("[781000000,'source',law,trial]","[SOURCE_NS,'source',law,trial]").replace('def words(n):return','def words(n):n*=b.get("token_scale",1);return').replace('def passage(n):\n  at=','def passage(n):\n  n*=b.get("token_scale",1)\n  at=');exec(compile(code,str(p),'exec'),m.__dict__);return m

def run():
 clock('validation_before',delivery=True);C.init();I=independent_module();S=source_rebuilder();books=read(G/'books.jsonl');book_maps={0:{b['book']:dict(text=b['text'],alphabet=b['alphabet'],words=[m.group(0) for m in __import__('re').finditer(r'[^ ]+ *',b['text'])]) for b in books['books']}}
 for Vs,bs in books['word_books'].items():book_maps[int(Vs)]={b['book']:dict(text=b['text'],alphabet=b['alphabet'],words=list(b['text']),token_scale=b['token_scale']) for b in bs}
 physical=collections.Counter();nulls=collections.Counter();source_n=collections.Counter();source_hashes={};objects=[];balanced=collections.Counter();observers=[];killed=[]
 # Every final accepted source is checked directly; each new field suffix is
 # reconstructed independently from the source law and per-book token cache.
 for stage in ['pilot','main','report']:
  for frame in rows(G/stage/'sources.jsonl'):
   for id,s in frame['sources'].items():
    assert separate_source_check(s);Vs=s.get('V') or 0;S.SOURCE_NS=786000000 if Vs else 781000000;S.books=lambda Vs=Vs:book_maps[Vs]
    pt,plan=S.rebuild(s);assert pt==s['pt'],('source rebuild',stage,id,s['trial']);assert plan is None or canon(plan)==canon(s['plan']);source_n[stage+'/'+id]+=1;source_hashes[stage,frame['trial'],id]=digest(s['pt'])
   if stage=='main' and len(objects)<8:objects.append(frame)
 # Full source census separate check as well; do not reconstruct the entire
 # parent factory for every source, which the original eight byte controls pin.
 for obj in rows(G/'source_census.jsonl'):
  s=obj['source'];assert digest(s)==obj['object_hash'];assert separate_source_check(s);source_n['census/'+obj['cell']]+=1
 for stage in ['pilot','main','report']:
  rr=list(rows(G/stage/'rows.jsonl'));expected={(r['trial'],r['id']):r for r in rr};seen=set();parents={}
  if stage in ['pilot','main']:V.guard(rr,stage,read(D/(stage.upper()+'_COUNTS.json'))['expected'])
  for q in rows(G/stage/'packets.jsonl'):
   key=q['trial'],q['id'];assert key in expected and key not in seen;seen.add(key);r=expected[key];assert q['packet_hash']==r['packet_hash']
   if not q['control']:
    if 'key' in q:
     physical[stage]+=C.physical(q);assert [C.codec(q['key'],p) for p in q['pt']]==q['S'];assert [C.codec(q['key'],p,True) for p in q['S']]==q['pt']
     k=q['key'];assert sorted(k['deck'])==list(range(83)) and all(sorted(u)==list(range(83)) for u in k['actions'])
    else:assert q['S']==q['pt'];physical[stage+'_codebook_units']+=1027
    parents[q['id']]=q
   else:
    p=parents[q['parent_id']];assert p['trial']==q['trial'];n,err=C.null_packet(p);assert err is None and canon(n)==canon(q);nulls[stage]+=1
   take=r['CMm5'] or (stage=='main' and q['id'] in BUILT and balanced[q['id'],q['language']]<8)
   if take:
    m=I.measure(q['S'])
    for f in ['R','J','graph_M','M','merged_windows','closures_m','component_sizes','largest','n5','doubles','noncommuting','triangle_agreements','triangle_failures','passages','extras','closures','lag','S2','bins']:assert canon(m[f])==canon(r[f]),('independent',key,f,m[f],r[f])
    raw=[sum(ct[t]==ct[t+g] for ct in q['S'] for t in range(len(ct)-g)) for g in range(2,13)];assert raw==r['raw_short'];O=sum(raw[1::2]);W=sum(raw[::2]);assert (O,W)==(r['O'],r['V']);assert r['Omega']==(O/(O+W) if O+W else None)
    # All event and rank counters are rederived below, independently of the score.
    eventsets=[set() for _ in range(5)];nodeid={};ns=[]
    for ct in q['S']:
     parent=-1;ids=[]
     for c in ct:
      k=(parent,c)
      if k not in nodeid:nodeid[k]=len(nodeid)
      parent=nodeid[k];ids.append(parent)
     ns.append(ids)
    rank=[0]*5
    for binidx,(lo,hi) in enumerate([(1,4),(5,8),(9,16),(17,32),(33,64)]):
     for t in range(max(L)):
      adj=collections.defaultdict(set)
      for i,j in itertools.combinations(range(9),2):
       f=next(z for z,(a,b) in enumerate(zip(q['S'][i],q['S'][j])) if a!=b)
       if lo<=t-f<=hi and t<min(L[i],L[j]) and q['S'][i][t]==q['S'][j][t]:eventsets[binidx].add(tuple(sorted((ns[i][t],ns[j][t]))));adj[i].add(j);adj[j].add(i)
      seen2=set();components=0
      for x in adj:
       if x in seen2:continue
       components+=1;todo=[x];seen2.add(x)
       while todo:
        for y in adj[todo.pop()]:
         if y not in seen2:seen2.add(y);todo.append(y)
      rank[binidx]+=len(adj)-components
    assert list(map(len,eventsets))==r['event_bins'] and rank==r['rank_bins']
    observers.append(dict(trial=q['trial'],id=q['id'],language=q['language'],corner=r['CMm5'],hash=digest(m),Omega_recount=True,event_rank_recount=True));
    if stage=='main' and q['id'] in BUILT and balanced[q['id'],q['language']]<8:balanced[q['id'],q['language']]+=1
   if len(seen)%1024==0:clock('validation_progress',delivery=True,stage_name=stage,rows=len(seen))
  assert seen==set(expected)
 for q in rows(G/'h83_packets.jsonl'):assert separate_source_check(dict(pt=q['pt'],A=83));physical['H83']+=C.physical(q)
 for q in rows(G/'instrument_packets.jsonl'):assert separate_source_check(dict(pt=q['pt'],A=len(q['key']['read'])));physical['instrument']+=C.physical(q)
 for q in rows(D/'generated/legality_packets.jsonl'):physical['legality']+=C.physical(q)
 assert set(balanced.values())=={8} and len(balanced)==8
 # Regenerate eight balanced complete main trials, including keys and source
 # objects, then compare each original/null object and hash.
 from cohort786 import SOURCES,SPEC
 jobs=[dict(trial=o['trial'],index=o['index'],sources=SOURCES,alphabets=[41,o['sources']['LP']['A']]) for o in objects];path=node('legality',jobs,'validation_objects');replay=[];oq={o['trial']:o for o in objects};packets={(q['trial'],q['id']):q for q in rows(G/'main/packets.jsonl') if q['trial'] in oq}
 for o in rows(path):
  saved=oq[o['trial']];assert canon(o['sources'])==canon(saved['sources']);
  for a,(sid,machine) in SPEC.items():
   q=C.packet(o['sources'][sid],o['keys'][str(o['sources'][sid]['A'])][machine],a,o['trial'],o['index'],'main');assert digest(q)==digest(packets[q['trial'],a]);replay.append(dict(trial=q['trial'],id=a,object_hash=digest(q)))
   if (q['trial'],a+'_NULL') in packets:
    nn,e=C.null_packet(q);assert e is None and digest(nn)==digest(packets[q['trial'],a+'_NULL'])
 save('PHYSICAL_AND_SOURCE_VALIDATION.json',dict(passed=True,physical_units=dict(physical),source_counts=dict(source_n),null_replays=dict(nulls),balanced_detector_counts={str(k):v for k,v in balanced.items()},independent_detectors=observers,every_main_corner=True,source_law_rebuild='Independent Python field suffixes; all source alphabets, full prefix tree, direct no24 slices, pinned baseline byte controls, and8complete balanced seed replays.'))
 save('OBJECT_REPLAY.json',dict(passed=True,trials=len(objects),objects=replay));checkpoint('validation_physical',status='PASS')
if __name__=='__main__':run()
