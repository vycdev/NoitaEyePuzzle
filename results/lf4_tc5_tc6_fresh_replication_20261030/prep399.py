from driver import *
from report399 import render
import itertools, hashlib
clock('extended preparation before')
qs=rows(GEN/'development_packets.jsonl');ss=rows(GEN/'development_scores.jsonl');trials=balanced(BASES['development'],2)
def rejected(q,s):
 try: validate(q,s,CANDIDATES,trials)
 except (AssertionError,ValueError,IndexError,KeyError): return
 raise AssertionError('mutation accepted')
for mode in ('parent','rehash_key','rehash_ciphertext','swapped_floors'):
 q=copy.deepcopy(qs);s=copy.deepcopy(ss)
 if mode=='parent':q[1]['parent_id']='K0'
 if mode=='rehash_key':
  q[0]['key']['deck'][0],q[0]['key']['deck'][1]=q[0]['key']['deck'][1],q[0]['key']['deck'][0]
  q[0]['key_hash']=hashlib.sha256(json.dumps(q[0]['key'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
 if mode=='rehash_ciphertext':q[0]['S'][0][30]=(q[0]['S'][0][30]+1)%83
 if mode=='swapped_floors':s[0]['hits']['closures'],s[0]['hits']['noncommuting']=not s[0]['hits']['closures'],not s[0]['hits']['noncommuting']
 rejected(q,s)
fake=[]
for i in range(32):
 for a in ALL:
  for null in (False,True):
   s=copy.deepcopy(ss[0]);s.update(id=a+('_NULL' if null else ''),trial=399020000+i,control=null,language='en' if i<16 else 'fi',S2=40 if a=='LF4' else 66,E8=.2,hits={k:True for k in FLOORS},joint=True,doubles=0);fake.append(s)
seen=[]
for flags in itertools.product((False,True), repeat=5):
 x=copy.deepcopy(fake)
 for s in x:
  if s['id']=='TC5':
   s['S2']=66 if flags[0] else 54;s['E8']=.2 if flags[1] else .3;s['joint']=s['trial']-399020000<(4 if flags[2] else 3);s['hits']['passages']=flags[3];s['doubles']=0 if flags[4] else 1
 z=finalizer(json.loads(json.dumps(x)),CANDIDATES,True);g=z['gates']['TC5'];assert list(g.values())==list(flags),(flags,g)
 doc=render('fixture',json.loads(json.dumps(z)));assert str(g['floors_vs_LF4']) in doc;seen.append(flags)
historical=json.loads((ROOT/'results/lf4_core_strength_dose_curve_20261030/MAIN_FINAL.json').read_text());doc=render('labelled fixture',z,historical)
for a in ('TC5','TC6','TC7'):
 c=historical['cells'][a];assert f"|{a}|{c['S2']['median']}|{c['E8']['median']}|{c['joint']}|{c['six_floors']['triangle_agreements']}|" in doc
for status in ('PILOT_STOP','RUNTIME_STOP','FAILED_CONTROL','BOTH_REPLICATE','ONE_REPLICATES','NEITHER_REPLICATES'):assert status in render(status,z,historical)
(GEN/'fixture_full_report.md').write_text(doc)
save('EXTENDED_REHEARSAL.json',dict(status='PASS',gate_combinations=len(seen),faults=['wrong null parent','rehashed key','changed ciphertext','swapped canonical floor flags'],report_statuses=['PILOT_STOP','RUNTIME_STOP','FAILED_CONTROL','BOTH_REPLICATE','ONE_REPLICATES','NEITHER_REPLICATES'],historical='labelled keyed fixture',note='Fixtures flow through serialized finalizer and task report renderer; score export and bootstrap exercised by development rehearsal.'))
clock('extended preparation checkpoint')
