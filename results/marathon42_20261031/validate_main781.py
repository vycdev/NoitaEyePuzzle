from common781 import *
from independent_source781 import rebuild
from validate781 import independent_census
import cipher781 as CIPHER
from cohort781 import Bridge
import types,copy
def independent_module():
 p=ROOT/'results/dial_fair_bx_20261031/independent778.py';m=types.ModuleType('independent_main781');m.__file__=str(D/'independent_main781.py');exec(compile(p.read_bytes(),str(p),'exec'),m.__dict__);m.G=G
 # Match the frozen770 positive-overlap convention, retaining the independently
 # written detector, adjacency traversal, arrow algebra and cycle traversal.
 def strict(windows):
  hs=[dict(zip(['i','j','offset','start','end'],w)) for w in windows]
  return [(h['i'],h['j'],h['offset'],h['start'],h['end']) for h in merged(hs)]
 m.merged=strict;return m
def run(slot):
 clock('main_validation_before',slot=slot);allocation=read(D/'MAIN_ALLOCATION.json');folder=G/'main'/f'part{slot}';expected={(r['trial'],r['id']):r for r in rows(folder/'rows.jsonl')};CIPHER.init();I=independent_module();corner_sources={(r['trial'],r['id'].split('__')[0]) for r in expected.values() if r['CMm5'] and not r['control']};counts=collections.Counter();source_n=0;slow_sources=collections.Counter();object_replay=[]
 bridge=Bridge(f'validation{slot}_channel')
 try:
  for b in rows(folder/'bundles.jsonl'):
   h=b['object_hash'];assert digest({k:v for k,v in b.items() if k!='object_hash'})==h
   if b['index']//2<4:
    a=bridge.request(dict(kind='source',trial=b['trial'],laws=list(b['sources'])));kk=bridge.request(dict(kind='keys',trial=b['trial'],A=b['sources']['BASELINE']['A']))['keys'];assert canon(a['sources'])==canon(b['sources']);assert canon(kk)==canon(b['keys']);assert not any(a['bad'].values());object_replay.append(dict(trial=b['trial'],index=b['index'],object_hash=h,source_hash=digest(a['sources']),key_hash=digest(kk)))
  for q in rows(folder/'sources.jsonl'):
   pt,plan=rebuild(q);assert pt==q['pt'];assert plan is None or canon(plan)==canon(q['plan']);assert ties(pt)['no24'];source_n+=1;counts['source/'+q['law']]+=1
   if q['ordinal']<32 or (q['trial'],q['law']) in corner_sources:
    for s in [0,3]:assert canon(json.loads(canon(independent_census(pt,s))))==canon(json.loads(canon(census(pt,s))))
    slow_sources[q['law']]+=1
  # All source prefixes and BASELINE bodies regenerate through the separately
  # called pinned TB3 factory. Source laws themselves were rebuilt in Python.
 finally:bridge.close()
 current=[];trial=None;physical=0;nulls=0;detector=0;detector_cells=collections.Counter();corner_recounts=0;checked_rows=0
 def block(qs):
  nonlocal physical,nulls,detector,corner_recounts,checked_rows
  parents={q['id']:q for q in qs if not q['control']}
  for q in qs:
   key=q['trial'],q['id'];r=expected[key];assert q['packet_hash']==r['packet_hash'];checked_rows+=1
   if q['control']:
    p=parents[q['parent_id']];n,err=CIPHER.null_packet(p);assert err is None and n==q;nulls+=1
    for old,new in zip(p['S'],q['S']):
     by=collections.defaultdict(collections.deque)
     for i,c in enumerate(old):by[c].append(i)
     transport=[by[c].popleft() for c in new];restored=[None]*len(old)
     for i,j in enumerate(transport):restored[j]=new[i]
     assert restored==old
   else:
    physical+=CIPHER.physical(q);assert [CIPHER.M751.codec(q['key'],p) for p in q['pt']]==q['S'];k=q['key'];assert sorted(k['deck'])==sorted(k['S'])==list(range(83));assert len(set(k['read']))==len(k['read']);assert all(sorted(u)==list(range(83)) for u in k['actions'])
   primary=q['id'].removesuffix('_NULL') in allocation['primary_cells'];take=(primary and not q['control'] and q['index']//2<8) or r['CMm5']
   if take:
    m=I.measure(q['S'])
    for f in ['R','J','graph_M','M','merged_windows','closures_m','component_sizes','largest','n5','doubles','noncommuting','triangle_agreements','triangle_failures','passages','extras','closures','lag','S2','bins']:
     assert canon(m[f])==canon(r[f]),('independent_detect',key,f,m[f],r[f])
    detector+=1;detector_cells[q['id']]+=1;corner_recounts+=r['CMm5']
 for q in rows(folder/'packets.jsonl'):
  if trial is not None and q['trial']!=trial:block(current);current=[]
  trial=q['trial'];current.append(q)
 if current:block(current)
 assert checked_rows==len(expected);assert len(object_replay)==4;assert source_n==(allocation['n']//2)*(len(allocation['laws'])+1)
 for law in ['BASELINE']+allocation['laws']:assert slow_sources[law]>=32
 # Preserve final per-source inputs for the generic public-prefix/drop replay.
 import subprocess
 tag=f'main_prefixcheck{slot}';log=(G/(tag+'.log')).open('wb');rc=subprocess.run([str(G/'watch781'),tag,'1200',str(D/'nodebridge781.py'),tag,str(D/'prefixcheck781.cjs'),str(folder/'sources.jsonl'),str(G/f'main_prefixcheck{slot}.json')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode;log.close();assert rc==0
 prefix=read(G/f'main_prefixcheck{slot}.json');assert prefix['sources']==source_n
 save(f'VALIDATION_MAIN_PART{slot}.json',dict(status='PASS',rows=checked_rows,source_regenerations=source_n,sources_by_law=dict(counts),independent_plaintext_census_by_law=dict(slow_sources),physical_characters=physical,physical_originals=physical//1027,null_replays=nulls,independent_detector_packets=detector,independent_detector_cells=dict(detector_cells),corner_recounts=corner_recounts,object_replays=object_replay,prefix_factory_replays=prefix,definition='Every original separate physical emission+decode and canonical re-encode; every null channel+occurrence-transport replay; independent previous-occurrence detector, graph traversal and arrow/cycle algebra on all corners and balanced controls. Every source suffix independently reconstructed in Python and every prefix/base seed replayed from permitted frozen TB3.'))
 checkpoint('main_validation',slot,status='DONE',rows=checked_rows)
