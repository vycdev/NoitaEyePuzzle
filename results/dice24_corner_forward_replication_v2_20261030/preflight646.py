import copy,json,pathlib,random,subprocess
from unittest.mock import patch
import report646 as prod
import runner646 as runner
from lag646 import lag,decide
from reducer646 import reduce_pairs
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';archive=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl')
old={(r['trial'],r['id']):r for r in json.loads((P.parent/'dice24_five_six_floor_fresh_20261030/ROWS.json').read_text())}
packets=[q for line in archive.open() if (q:=json.loads(line))['trial'] in (616100015,616100009) and q['id'] in ('DICE24','DICE24_NULL')];rows=[]
for q in packets:
    r=prod.measure(q);h=old[q['trial'],q['id']]
    for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','S2','counts','opportunities','occupancy','J5','J6','C5','C6','E8'):assert r[k]==h[k],(q['trial'],q['id'],k)
    rows.append(r)
assert all(next(x for x in rows if x['trial']==t and x['id']=='DICE24')['C5'] for t in (616100015,616100009))
assert all(not next(x for x in rows if x['trial']==t and x['id']=='DICE24_NULL')['C5'] for t in (616100015,616100009))
# The incorrect lag implementation changes the physical counting positions, not a stored score.
q=next(q for q in packets if q['trial']==616100015 and q['id']=='DICE24');assert prod.measure(q,'wrong_lag')['raw_hits']!=prod.measure(q)['raw_hits']
base={'passages':18,'extras':13,'closures':69,'closure_status':'EXACT','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'max_offsets':3,'S2':45,'occupancy':[6/144,8/144]}
for v,want in ((44,False),(45,True),(95,True),(96,False)):assert decide(base|{'S2':v})['C5']==want
for v,want in ((24,False),(25,True)):assert decide(base|{'triangle_agreements':v})['C5']==want
assert not decide(base|{'triangle_failures':1})['C5'];assert not decide(base|{'closures':68})['C5'];assert not decide(base|{'closure_status':'UNKNOWN'})['C5'];assert not decide(base|{'occupancy':[None,None]})['C5'];assert decide(base)['C5'] and not decide(base)['C6']
for distance in (1,4,5,8,9,16,17,32,33,64):
 a=list(range(100));b=[0]+[1000+i for i in range(99)];b[1+distance]=a[1+distance];v=lag([a,b]);bin_idx=next(i for i,(lo,hi) in enumerate(((1,4),(5,8),(9,16),(17,32),(33,64))) if lo<=distance<=hi);assert v['counts'][bin_idx]==1 and sum(v['counts'])==1
assert reduce_pairs([(0,0),(0,1),(1,0),(1,1)])['counts_00_01_10_11']==[1]*4
assert reduce_pairs([(0,0),(1,1)])['p']==1
for t in (616100015,616100009):
 rr=copy.deepcopy([x for x in rows if x['trial']==t]); rr.append(dict(rr[0],id='K0'));a=prod.report(rr); injected=prod.report(rr,'role_swap'); assert injected['comparisons']['pooled/C5']['minus']==1
 for x in rr:
  if x['id']=='DICE24':x['id']='DICE24_NULL'
  elif x['id']=='DICE24_NULL':x['id']='DICE24'
 b=prod.report(rr)
 for metric in ('J5','J6','R','C5','C6'):
  assert a['comparisons']['pooled/'+metric]['difference']==-b['comparisons']['pooled/'+metric]['difference']
 assert a['comparisons']['pooled/C5']['plus']==1 and b['comparisons']['pooled/C5']['minus']==1
# Exercise faulty implementations through real packet measurement, not stored-score changes.
# Offset fixture removes one complete offset from a valid physical span list.
offset_packet=q|{'H':[h for h in q['H'] if not (h['i']==1 and h['j']==2 and h['offset']==-25)]}
assert prod.measure(offset_packet)['C5'] and not prod.measure(offset_packet,'bind_offset')['C5']
# A deliberately corrupted triangle edge map creates a graph-conflict fixture.
options={'corrupt_edge':0};clean=prod.measure(q,graph_options=options);fault=prod.measure(q,'ignore_conflicts',options);assert clean['triangle_failures']>0 and not clean['C5'] and fault['C5']
# A bounded closure traversal forces UNKNOWN after 69 actual closures.
options={'node_cap':102};clean=prod.measure(q,graph_options=options);fault=prod.measure(q,'ignore_unknown',options);assert clean['closures']==69 and clean['closure_status']=='UNKNOWN' and not clean['C5'] and fault['C5']
rr=copy.deepcopy([x for x in rows if x['trial']==616100015]);rr.append(dict(rr[0],id='K0'));random.Random(646).shuffle(rr)
def shuffle_keys(obj):
 if isinstance(obj,dict):
  keys=list(obj); random.Random(646+len(keys)).shuffle(keys);return {k:shuffle_keys(obj[k]) for k in keys}
 if isinstance(obj,list):return [shuffle_keys(x) for x in obj]
 return obj
fixture=G/'fixture.json';fixture.write_text(json.dumps(shuffle_keys(rr)));sandbox=G/'runner_sandbox'; sandbox.mkdir(exist_ok=True)
calls=[]
with patch.object(runner,'generate',side_effect=lambda *a,**k:calls.append(1)):
 for flag,status in (('--calibration-fail','FAILED_CONTROL'),('--budget-exhausted','BUDGET_STOP')):
  directory=sandbox/flag[2:];assert runner.main(['--fixture',str(fixture),'--fixture-dir',str(directory),flag])==status;assert not calls and not list(directory.glob('*main*'))
 assert runner.main(['--fixture',str(fixture),'--fixture-dir',str(sandbox/'positive')])=='FIXTURE_PASS'; assert not calls
assert json.loads((sandbox/'positive/REPORT.json').read_text())==prod.report(rr)
try:prod.report(rr[:-1]);raise AssertionError('missing arm accepted')
except ValueError:pass
failed=copy.deepcopy(rr);ix=next(i for i,x in enumerate(failed) if x['id']=='DICE24_NULL');failed[ix]={'id':'DICE24_NULL','trial':616100015,'language':rr[ix]['language'],'FAIL':True};assert prod.report(failed)['verdict']=='INCOMPLETE_NULL'
assert prod.report([])['verdict']=='EMPTY'
(P/'PREFLIGHT_PARTIAL.json').write_text(json.dumps({'status':'INCOMPLETE','passed':['archived physical and independent graph/lag','4096 short cases and four full passage rediscoveries','all numeric boundary fixtures','actual wrong lag counter','role reversal through consumer','actual entry stop paths and production writer fixtures'],'remaining':['full production main implementation, validation and runtime pilot gate','serialized power through final verdict path'],'qualification':'Fixture-only corrupted triangle edge and traversal cap exercise real graph computation and consumer faults; the archived valid packet itself has no conflict.'},indent=2)+'\n')
print('partial preflight controls passed; no gate PASS issued')
