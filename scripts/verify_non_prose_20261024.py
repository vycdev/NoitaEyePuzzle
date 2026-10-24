"""Independent feature, coverage and selected-plaintext physical replay audit."""
from __future__ import annotations
import collections,csv,hashlib,json,lzma,math,pickle,random,re,time,zlib
from pathlib import Path
from datetime import datetime,timezone
import non_prose_scorers_20261024 as sc
import non_prose_search_20261024 as run
import non_prose_keyword_20261024 as kw
import verify_magician_procedures_20261024 as physical
ROOT=Path(__file__).resolve().parents[1];OUT=run.OUT;GEN=run.GEN
def H(items):
 c=collections.Counter(items);n=sum(c.values())
 return math.log2(n)-sum(v*math.log2(v) for v in c.values())/n
def independent_numeric_features(text,A):
 n=len(text);d=[A.index(ch) for ch in text];b=bytes(d)
 h1=H(d);h2=H(tuple(d[i:i+2]) for i in range(n-1));h3=H(tuple(d[i:i+3]) for i in range(n-2))
 r3=1-len({tuple(d[i:i+3]) for i in range(n-2)})/(n-2)
 r6=1-len({tuple(d[i:i+6]) for i in range(n-5)})/(n-5)
 longest=0
 for i in range(n):
  for j in range(i+1,n):
   k=0
   while k<min(32,j-i,n-j) and d[i+k]==d[j+k]:k+=1
   longest=max(longest,k if k>=3 else 0)
 marginal=sum(v*v for v in collections.Counter(d).values())/n**2
 period=max(sum(d[i]==d[i+lag] for i in range(n-lag))/(n-lag)-marginal for lag in range(1,min(32,n//3)+1))
 return [1-len(zlib.compress(b,6))/n,1-len(lzma.compress(b,format=lzma.FORMAT_XZ,preset=0))/n,math.log2(len(A))-h1,math.log2(len(A))-(h2-h1),math.log2(len(A))-(h3-h2),r3,r6,longest/n,period]
def audit():
 end=time.perf_counter()+600;run.guard(end)
 lock=run.load('SCORER_LOCK.json');assert lock['sources']==run.versions()
 rng=random.Random(202610245300);features=0
 for an,A in sc.ALPHABETS.items():
  for n in (48,64,98,113,136):
   for kind in ('iid','skew','periodic','codewords','counter','records'):
    text=sc.source(A,n,rng,kind);got=sc.features(text,A)[:9];want=independent_numeric_features(text,A)
    assert max(abs(x-y) for x,y in zip(got,want))<1e-10,(an,n,kind,got,want);features+=9
 # Exact independently countable grammar fixtures; repeat to satisfy minimum length.
 fixtures=[
 ('D11',('001 002 003 '*5),9,.75),
 ('D17',('001,002;003,004;005,006;'*3),10,7/8),
 ('D17',('1=001;2=002;3=003;'*3),11,5/6),
 ('CMD16',('M01;T10;U11;'*5),12,.75)]
 for an,text,index,want in fixtures:assert abs(sc.features(text,sc.ALPHABETS[an])[index]-want)<1e-12
 cal=run.load('CALIBRATION.json');rows=run.load('generated/CALIBRATION_ROWS.json')
 for an in sc.ALPHABETS:
  train=[r for r in rows if r['alphabet']==an and r['split']=='train']
  assert len(train)==544
  threshold=max(5.,max(x['score'] for x in train)+1e-8);assert threshold==lock['thresholds'][an]
  for origin,receipt in cal['heldout_false_positive'][an].items():
   test=[r for r in rows if r['alphabet']==an and r['split']=='test' and r['origin']==origin]
   assert len(test)==receipt['n'] and sum(x['score']>threshold for x in test)==receipt['false_positives']
 proc=run.load('PROCEDURE_SUMMARY.json');dic=run.load('DICTIONARY_SUMMARY.json')
 banks,decks=run.get_material();byid={b['id']:b for b in banks}
 if proc['status']=='COMPLETE':
  for an,receipt in proc['by_alphabet'].items():
   assert receipt['configurations']==sum(not b['prior'] and b['alphabet']==an for b in banks)*5976
   assert receipt.get('historical_configs_skipped',0)==sum(b['prior'] and b['alphabet']==an for b in banks)*5976
   assert receipt['message_trials']==receipt['configurations']*9
 for an,receipt in dic['by_alphabet'].items():
  if dic['status']=='COMPLETE':assert receipt['declared_key_configs']==len(run.keyword_variants())*3000*2
  assert receipt['declared_key_configs']==receipt['configurations']+receipt.get('unsupported_key_configs',0)+receipt.get('exact_key_config_aliases_skipped',0)
  assert receipt['message_trials']==receipt['configurations']*9
 bpath=OUT/'PROCEDURE_BANK_RESULTS.json'
 if not bpath.exists():bpath=GEN/bpath.name
 bresults=json.loads(bpath.read_bytes());dresults=run.load('DICTIONARY_VARIANT_RESULTS.json')
 if (OUT/'PROCEDURE_BANK_RESULTS.csv').exists():
  with (OUT/'PROCEDURE_BANK_RESULTS.csv').open(encoding='utf8',newline='') as f:compact=list(csv.DictReader(f))
  assert len(compact)==len(bresults)
  for old,new in zip(bresults,compact):
   for k,value in old.items():
    if k=='forced_length_histogram':assert json.loads(new[k])==value
    else:assert new[k]==str(value)

 for an,receipt in proc['by_alphabet'].items():
  assert receipt['configurations']==sum(b['configurations'] for b in bresults if b['alphabet']==an)
  assert receipt['message_trials']==sum(b['message_trials'] for b in bresults if b['alphabet']==an)
 for an,receipt in dic['by_alphabet'].items():
  assert receipt['configurations']==sum(b['configurations'] for b in dresults if b['alphabet']==an)
 raw=(ROOT/run.INPUT).read_bytes();assert run.sha(raw)==run.INPUT_SHA
 data=json.loads(raw)['messages'];messages={n:data[n]['values'] for n in run.NAMES};dm=dict(decks)
 replays=0;slots=0
 for items in run.load('generated/PROCEDURE_TOP.json').values():
  for item in items:
   run.guard(end);bank=byid[item['bank']];r=item['slot'];timing=item['timing'];ks=dict(zip(bank['chars'],bank['k']))
   for name,text,v in zip(run.NAMES,item['texts'],item['decode']):
    whole=messages[name];deck=list(dm[item['deck']])
    if item['frame']=='c0_initial_left_cut':deck=deck[whole[0]:]+deck[:whole[0]]
    if not v['matched']:assert not text;continue
    out=[]
    for ch in text:
     if timing=='before':out.append(deck[r])
     if bank['family']=='magician':deck=physical.move(deck,bank['recipe'],ks[ch])
     else:deck=[i for i,face in run.elm.physical([(x,0) for x in deck],bank['recipe'],ks[ch])]
     if timing=='after':out.append(deck[r])
    if timing=='before':out.append(deck[r])
    assert out==whole[1:1+len(out)],(item,name,text,out)
    replays+=1;slots+=len(out)
 kwreplays=0
 variants={v['id']:v for v in run.keyword_variants()}
 for items in run.load('generated/DICTIONARY_TOP.json').values():
  for item in items:
   A=sc.ALPHABETS[item['alphabet']];v=variants[item['variant']]
   # Full existing Engine is a separate path from early-stopping adapter.
   eng=kw.ref.Engine(dict(family=v['family'],variant=v['variant'],key=item['key'],alphabet=A))
   start=1 if item['frame']=='c0_metadata' else 16
   for name,text in zip(run.NAMES,item['texts']):
    want=eng.crypt([A.index(c) for c in text],False,messages[name][start-1])
    assert want==messages[name][start:start+len(text)];kwreplays+=1
 candidates=run.load('generated/PROCEDURE_CANDIDATES.json')+run.load('generated/DICTIONARY_CANDIDATES.json')
 assert len(candidates)==proc['individual_above_threshold']+dic['individual_above_threshold']
 result=dict(utc=run.utc(),independent_numeric_feature_values=features,grammar_fixtures=4,calibration_rows_checked=len(rows),source_lock_unchanged=True,all_completed_bank_configuration_counts_checked=True,all_completed_dictionary_accounting_checked=True,selected_procedure_physical_replays=replays,procedure_output_slots=slots,selected_keyword_reference_replays=kwreplays,above_threshold_candidates=len(candidates),private_inputs_read=0,original_key_gate_credit=0,seconds=time.perf_counter()-(end-600))
 run.save('VERIFICATION_AFTER_COMPACTION.json' if (OUT/'VERIFICATION.json').exists() else 'VERIFICATION.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':audit()
