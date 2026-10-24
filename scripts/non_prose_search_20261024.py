"""Bounded non-prose literal searches; preserves historical programs and receipts."""
from __future__ import annotations
import argparse,collections,csv,gzip,hashlib,itertools,json,math,pickle,random,statistics,sys,time,platform,ctypes
from pathlib import Path
from datetime import datetime,timezone
import non_prose_scorers_20261024 as sc
import magician_procedures_20261024 as mag
import elmsley_and_classic_20261024 as elm
import non_prose_keyword_20261024 as kw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/non_prose_search_20261024';GEN=OUT/'generated'
START='2026-10-24T16:44:40Z'
DEADLINE=datetime(2026,10,24,20,14,40,tzinfo=timezone.utc).timestamp()
mag.DEADLINE=elm.DEADLINE=DEADLINE
INPUT='data/derived/messages.json';INPUT_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
SOURCE_PATHS=['scripts/non_prose_keyword_20261024.py','scripts/non_prose_search_20261024.py','scripts/non_prose_scorers_20261024.py','scripts/magician_procedures_20261024.py','scripts/elmsley_and_classic_20261024.py','scripts/dictionary_cipher_core.py','scripts/card_trick_key_sweep.py','scripts/tier1_keyword_deck.py','scripts/tier1_keyword_xgak.py','scripts/tier1_keyword_chaocipher.py','scripts/tier1_solitaire83_cyclic.py']
NAMES=mag.NAMES
def utc():return datetime.now(timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf8',newline='\n') as f:json.dump(obj,f,ensure_ascii=True,indent=2);f.write('\n')
def load(name):return json.loads((OUT/name).read_bytes())
def guard(end=None):
 if time.time()>=DEADLINE or (end is not None and time.perf_counter()>=end):raise TimeoutError('declared stage/bank/deadline cap')
def versions():
 return {p:dict(sha256=sha((ROOT/p).read_bytes()),bytes=(ROOT/p).stat().st_size) for p in SOURCE_PATHS}
def material():
 identity=bytes(range(83));decks=[('ascending',identity),('descending',identity[::-1])]
 for s in ['in42','out42','in41','out41']:
  for k in range(1,5):decks.append((f'{s}^{k}',mag.power(bytes(mag.shuffle(identity,s)),k)))
 # Historical signatures permit exact EN27 skips, without reading old generated plaintext.
 historical,_,_,_=mag.material()
 eh,_,_,_=elm.material()
 hist={('EN27',tuple(b['qs'])) for b in historical+eh if b['alphabet']=='EN27'}
 # No historical comparable forced prefix reached MINLEN.
 old_summaries={}
 for family in ['magician_procedures_20261024','elmsley_and_classic_20261024']:
  p=ROOT/'results'/family/'SUMMARY.json';o=json.loads(p.read_bytes())
  assert o['totals']['max_decoded']<sc.MINLEN and o['totals'].get('capped_messages',0)==0
  old_summaries[family]={'sha256':sha(p.read_bytes()),'max_decoded':o['totals']['max_decoded']}
 perms={}
 for family,module in [('magician',mag),('classic',elm)]:
  for recipe in module.RECIPES:
   guard();table={}
   for k in range(28):
    try:table[k]=bytes(module.operation(identity,recipe,k))
    except ValueError:table[k]=None
   perms[(family,recipe)]=table
 banks=[];aliases=[];unsupported=[];seen={}
 for an,A in sc.ALPHABETS.items():
  assert len(set(A))==len(A)
  for base in (0,1):
   ks=list(range(base,len(A)+base))
   for family,module in [('magician',mag),('classic',elm)]:
    for recipe in module.RECIPES:
     qs=tuple(perms[(family,recipe)][k] for k in ks)
     decl=dict(alphabet=an,map=f'index_plus_{base}',family=family,recipe=recipe)
     if None in qs:unsupported.append(decl);continue
     sig=(an,qs)
     if sig not in seen:
      bid=f'B{len(banks)+1:04d}';seen[sig]=bid
      banks.append(dict(id=bid,chars=A,qs=qs,k=ks,prior=(an,qs) in hist,**decl))
     aliases.append(dict(**decl,bank=seen[sig]))
 return banks,decks,aliases,unsupported,old_summaries
def keyword_variants():
 rows=[]
 def add(family,op,dm,pal,x=0,y=0,z=0,variant=None):
  rows.append(dict(id=f'K{len(rows)+1:03d}',family=family,cfg=[op,dm,pal,x,y,z,27,0],variant=variant or {}))
 for dm,pal,x in itertools.product(range(2),range(2),(1,-1)):
  add('cyclic_gak',0,dm,pal,x,variant=dict(deck=['numericmix','columnar'][dm],palette=['dense','spread'][pal],sign=x))
 for dm,pal,x in itertools.product(range(2),range(2),(0,82)):
  add('fixed_insertion',1,dm,pal,x,variant=dict(deck=['numericmix','columnar'][dm],palette=['dense','spread'][pal],depth=x))
 for dm,pal,x in itertools.product(range(2),range(2),range(2)):
  add('keyword_xgak',2,dm,pal,x,variant=dict(deck=['numericmix','columnar'][dm],palette=['dense','spread'][pal],bank=['unicode_sort','sha256_sort'][x]))
 for left,right,z in itertools.product(range(2),range(2),(41,42)):
  add('chaocipher83',3,0,0,left,right,z,variant=dict(left=['numericmix','columnar'][left],right=['numericmix','columnar'][right],nadir=z))
 for x,y in itertools.product(range(2),range(2)):
  add('solitaire83',4,0,0,x,y,variant=dict(deck=['schedule','numericmix_initial'][x],channel=['direct82','gap82'][y]))
 for op,family in [(9,'faro_out_hold'),(10,'faro_in_hold'),(11,'gilbreath_hold')]:
  for dm,pal,x in itertools.product(range(2),range(2),range(2)):
   add(family,op,dm,pal,x,variant=dict(deck=['numericmix','columnar'][dm],palette=['dense','spread'][pal],drive=['cyclic_letter','sum'][x]))
 for dm,pal in itertools.product(range(2),range(2)):
  add('inverse_pull',12,dm,pal,variant=dict(deck=['numericmix','columnar'][dm],palette=['dense','spread'][pal]))
 return rows
def kw_crypt(text,A,word,v,previous=0,decrypt=False):
 p=kw.prepared(word,v)
 data=text if decrypt else [A.index(ch) for ch in text]
 return kw.crypt(data,len(A),p,previous,decrypt,False)
def forced(result):
 return result['forced'] or ''
def decode_packet(bank,decks,texts,r,timing,wrongbank=None,wrongdecks=None,seconds=.05):
 out=[];counts=collections.Counter()
 for deck,text in zip(decks,texts):
  wire=mag.encrypt_prefix(bank,deck,text,r,timing,include_next=timing=='before')
  b=wrongbank or bank;d=deck if wrongdecks is None else wrongdecks[len(out)]
  got=mag.decode_core(mag.inverse(d)[:83],wire,mag.bank_groups(b,r),b['chars'],r,timing,seconds=seconds,max_states=2000,max_nodes=20000)
  out.append(forced(got));counts[got['status']]+=1
  if wrongbank is None and wrongdecks is None:
   assert text.startswith(forced(got))
   if got['unique'] and got['status']=='COMPLETE':
    assert forced(got)==text
 return out,counts
def prepare():
 end=time.perf_counter()+900;guard(end)
 banks,decks,aliases,unsupported,historical=material()
 with (GEN/'MATERIAL.pkl').open('xb') as f:pickle.dump((banks,decks),f)
 save('generated/ALIASES.json',aliases);save('generated/UNSUPPORTED.json',unsupported)
 stats={an:dict(raw_declarations=2*(len(mag.RECIPES)+len(elm.RECIPES)),banks=sum(b['alphabet']==an for b in banks),historical_banks=sum(b['alphabet']==an and b['prior'] for b in banks),unsupported=sum(b['alphabet']==an for b in unsupported)) for an in sc.ALPHABETS}
 keypaths=[f'results/dictionary_key_sweep_20261023/generated/frequent_{lang}.json' for lang in ('en','fi')]
 lists=[json.loads((ROOT/p).read_bytes()) for p in keypaths];keys=[]
 for pair in zip(*lists):
  for word in pair:
   if word not in keys:keys.append(word)
   if len(keys)==3000:break
  if len(keys)==3000:break
 assert len(keys)==3000
 save('generated/KEYS.json',keys)
 # Exact-source reference uses only named pure definitions from four allowlisted scripts.
 import card_trick_key_sweep as ref
 ref.GEN=GEN/'reference';ref.CORE={
 'deck':ref.core('tier1_keyword_deck.py',['initial_deck']),
 'xgak':ref.core('tier1_keyword_xgak.py',['q_bank','action_bank']),
 'chao':ref.core('tier1_keyword_chaocipher.py',['update_discs','encipher','decipher','direct_update_oracle']),
 'sol':ref.core('tier1_solitaire83_cyclic.py',['GeneratorCap','Solitaire'])}
 rng=random.Random(202610245001);comparisons=0
 for an,A in sc.ALPHABETS.items():
  for v in keyword_variants():
   guard(end);text=sc.source(A,61,rng,'records');previous=37
   eng=ref.Engine(dict(family=v['family'],variant=v['variant'],key='AMBIDEXTROUSLY',alphabet=A))
   want=eng.crypt([A.index(ch) for ch in text],False,previous)
   got,ok=kw_crypt(text,A,'AMBIDEXTROUSLY',v,previous)
   assert ok and want==got,(an,v,'encrypt',want,got)
   back,ok=kw_crypt(got,A,'AMBIDEXTROUSLY',v,previous,True);assert ok and back==[A.index(ch) for ch in text]
   raw=[rng.randrange(83) for _ in range(31)]
   want=eng.crypt(raw,True,previous);got,ok=kw_crypt(raw,A,'AMBIDEXTROUSLY',v,previous,True)
   assert ok and [x if x is not None and 0<=x<len(A) else -1 for x in want]==got,(an,v,'invalid')
   comparisons+=3
 # Every generated action is compared with the existing independent physical oracle
 # where available; magician operations retain their already verified implementation.
 physical=0
 for b in banks:
  guard(end)
  if b['family']=='classic':
   for k,q in zip(b['k'],b['qs']):
    want=elm.physical([(i,0) for i in range(83)],b['recipe'],k)
    assert bytes(i for i,face in want)==q;physical+=1
 roundtrips=0;ambiguous=0;caps=0
 for b in banks:
  guard(end);A=b['chars'];r=rng.randrange(83);text=sc.source(A,61,rng,'records');timing=rng.choice(['before','after'])
  got,ct=decode_packet(b,[decks[roundtrips%len(decks)][1]],[text],r,timing)
  ambiguous+=len(got[0])<len(text);caps+=ct['UNKNOWN_CAP'];roundtrips+=1
 save('CONTROLS.json',dict(utc=utc(),keyword_source_comparisons=comparisons,classic_physical_actions=physical,known_procedure_cases=roundtrips,nonunique_or_short_forced_cases=ambiguous,capped_control_decodes=caps,tiny_decoder_controls=mag.tiny_controls(),actual_input_reads=0,gate_credit=0))
 save('PROTOCOL.json',dict(utc=utc(),start=START,deadline=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat(),alphabets=sc.ALPHABETS,eye_directions='U up; D down; L left; R right; C center; local symbol names, no authenticated direction alphabet',command_roles='M move; T turn; U use; W wait; S set; R read; digits operands; semicolon/SPACE separators; absent roles omitted exactly in smaller alphabets',scorers=sc.FEATURES,min_forced_symbols=sc.MINLEN,packet_rule='At least three messages independently exceed frozen alphabet-specific max-feature threshold; ambiguous representative text never scored; before-read unobserved final symbol never scored',calibration='Exact-length 48..136 uniform baselines; independent training and test seeds; null packets uniform, skew and histogram-shuffled structured source; wrong parameter/keyword decryptions from the same encoders and alphabets; thresholds max training third-highest message score, floor5; no post-test or post-Eye threshold changes',statistics='Exploratory Tier1. Finite held-out empirical false-positive rates are not a millions-of-configurations familywise guarantee. A complete structured result needs re-encryption and human review. Controls are public seed-reproducible, not original-key recovery.',maps=['index','index+1'],recipes=dict(magician=mag.RECIPES,classic=elm.RECIPES),material=stats,decks=[n for n,d in decks],slots=list(range(83)),timing=['after','before'],frames=['c0_metadata','c0_initial_left_cut'],historical_prefix_bound=historical,keyword=dict(keys=3000,order='Alternate English/Finnish frequency lists, deduplicate, stop at3000',key_sources={p:dict(sha256=sha((ROOT/p).read_bytes()),bytes=(ROOT/p).stat().st_size) for p in keypaths},variants=keyword_variants(),usage='passphrase only, literal Unicode unchanged',frames=['c0_metadata','body16_cold_reset'],palette='dense rank=index+1; spread=1+floor(81*index/(m-1)); same83-card carrier; no modulo folding of invalid slots',omitted='Letter-specific class and LC4/Mirdek/Gromark constructors omitted rather than silently inventing a small-alphabet rule'),sources=versions(),actual_input_reads=0))
 print(json.dumps(dict(stage='prepare_complete',stats=stats,controls=load('CONTROLS.json'))),flush=True)

def get_material():
 with (GEN/'MATERIAL.pkl').open('rb') as f:return pickle.load(f)
def prefixes(vals,A):
 out=[]
 for v in vals:
  if v<0 or v>=len(A):break
  out.append(A[v])
 return ''.join(out)
def wrong_packet(an,group,seed):
 rng=random.Random(seed);A=sc.ALPHABETS[an];kind=rng.choice(['periodic','codewords','counter','records']+(['coordinates','key_value'] if an=='D17' else []))
 texts=sc.packet(A,rng,kind);counts=collections.Counter()
 if group in ('magician','classic'):
  banks,decks=get_material()
  pool=[b for b in banks if b['alphabet']==an and b['family']==group]
  if not pool:return ['']*9,dict(status='NO_BANKS'),texts
  b=rng.choice(pool);r=rng.randrange(83);timing=rng.choice(['before','after'])
  ds=[rng.choice(decks)[1] for _ in range(9)]
  # One common literal initial deck in a packet, with optional c0-like independent cuts.
  ds=[ds[0]]*9
  if rng.randrange(2):
   wb=rng.choice(pool)
   while wb['qs']==b['qs'] and len(pool)>1:wb=rng.choice(pool)
   wd=ds
  else:
   wb=b;d=rng.choice(decks)[1]
   while d==ds[0]:d=rng.choice(decks)[1]
   wd=[d]*9
  wrong,counts=decode_packet(b,ds,texts,r,timing,wb,wd,seconds=.02)
  return wrong,dict(group=group,bank=b['id'],wrong_bank=wb['id'],counts=dict(counts)),texts
 variants=keyword_variants();v=rng.choice(variants)
 key=''.join(rng.choice(mag.AZ) for _ in range(10));bad=''.join(rng.choice(mag.AZ) for _ in range(11))
 got=[]
 for text in texts:
  wire,ok=kw_crypt(text,A,key,v,0,False);assert ok
  vals,ok=kw_crypt(wire,A,bad,v,0,True)
  got.append(prefixes(vals,A) if ok else '')
 return got,dict(group=group,variant=v['id']),texts
def calibration():
 end=time.perf_counter()+2700;guard(end)
 protocol=load('PROTOCOL.json');assert load('SOURCE_AMENDMENT.json')['sources']==versions()
 baselines={};train_scores={};test_results={};power_results={};encoder_power={};raw=[]
 for ai,(an,A) in enumerate(sc.ALPHABETS.items()):
  guard(end);rng=random.Random(202610246000+ai);baseline={}
  for n in range(sc.MINLEN,max(sc.LENGTHS)+1):
   guard(end);values=[]
   for j in range(96):
    if j%4==0:text=sc.source(A,n,rng,'iid')
    elif j%4==1:text=sc.source(A,n,rng,'skew')
    else:
     text=sc.source(A,n,rng,['counter','codewords'][j%2]);c=list(text);rng.shuffle(c);text=''.join(c)
    values.append(sc.features(text,A))
   cols=list(zip(*values))
   baseline[str(n)]=dict(mean=[statistics.mean(v) for v in cols],sd=[max(.01,statistics.pstdev(v)) for v in cols],controls=96)
  baselines[an]=baseline
  training=[];tests=[]
  for split,seed0,container in [('train',202610257000,training),('test',202610258000,tests)]:
   rng=random.Random(seed0+ai)
   for j in range(256):
    guard(end);kind=['iid','skew','bag'][j%3]
    texts=sc.packet(A,rng,'codewords' if kind=='bag' else kind)
    if kind=='bag':texts=sc.bag_shuffle(texts,rng)
    score,scores=sc.packet_score(texts,A,baseline)
    container.append(dict(origin=kind,score=score,eligible=9))
   for gi,group in enumerate(['magician','classic','keyword']):
    for j in range(96):
     guard(end);texts,meta,src=wrong_packet(an,group,seed0*100+ai*10000+gi*1000+j)
     score,scores=sc.packet_score(texts,A,baseline)
     container.append(dict(origin='wrong_'+group,score=score,eligible=sum(s is not None for s in scores),**meta))
  threshold=max(5.,max(x['score'] for x in training)+1e-8)
  train_scores[an]=dict(threshold=threshold,packets=len(training),by_origin={k:dict(n=sum(x['origin']==k for x in training),eligible_three=sum(x['origin']==k and x['eligible']>=3 for x in training),max_score=max(x['score'] for x in training if x['origin']==k)) for k in sorted({x['origin'] for x in training})})
  test_results[an]={}
  for origin in sorted({x['origin'] for x in tests}):
   rows=[x for x in tests if x['origin']==origin];hits=sum(x['score']>threshold for x in rows);n=len(rows)
   test_results[an][origin]=dict(n=n,false_positives=hits,rate=hits/n,eligible_three=sum(x['eligible']>=3 for x in rows),zero_hit_one_sided_95_upper=(1-.05**(1/n) if hits==0 else None))
  power_results[an]={}
  kinds=['periodic','codewords','counter','records']+(['coordinates','key_value'] if an=='D17' else [])
  rng=random.Random(202610259000+ai)
  for kind in kinds:
   hits=0
   for j in range(48):
    guard(end);texts=sc.packet(A,rng,kind);score,scores=sc.packet_score(texts,A,baseline);hits+=score>threshold
    raw.append(dict(alphabet=an,split='power',origin=kind,score=score))
   power_results[an][kind]=dict(n=48,detected=hits,power=hits/48)
  encoder_power[an]={}
  banks,decks=get_material()
  for group in ['magician','classic','keyword']:
   hits=eligible=0;ct=collections.Counter();cases=48
   pool=[b for b in banks if b['alphabet']==an and b['family']==group]
   for j in range(cases):
    guard(end);texts=sc.packet(A,rng,kinds[j%len(kinds)])
    if group=='keyword':
     v=keyword_variants()[j%len(keyword_variants())];word='PUBLICCONTROL';got=[]
     for text in texts:
      wire,ok=kw_crypt(text,A,word,v);assert ok
      vals,ok=kw_crypt(wire,A,word,v,decrypt=True);assert ok
      got.append(prefixes(vals,A));assert got[-1]==text
     ct['exact_message_roundtrips']+=9
    else:
     if not pool:continue
     b=pool[j%len(pool)];sites=[r for r in range(83) if len({q[r] for q in b['qs']})==len(A)]
     r=rng.choice(sites or list(range(83)));timing=['after','before'][j%2];ds=[decks[j%len(decks)][1]]*9
     got,c=decode_packet(b,ds,texts,r,timing);ct.update(c)
    score,scores=sc.packet_score(got,A,baseline);eligible+=sum(s is not None for s in scores)>=3;hits+=score>threshold
   encoder_power[an][group]=dict(n=cases,eligible_three=eligible,detected=hits,power=hits/cases,decoder_counts=dict(ct))
  raw.extend(dict(alphabet=an,split='train',**x) for x in training);raw.extend(dict(alphabet=an,split='test',**x) for x in tests)
  print(json.dumps(dict(stage='calibration',alphabet=an,threshold=threshold,test=test_results[an],power=power_results[an],encoder_power=encoder_power[an])),flush=True)
  sc.features.cache_clear()
 with (GEN/'BASELINES.pkl').open('xb') as f:pickle.dump(baselines,f)
 save('generated/CALIBRATION_ROWS.json',raw)
 save('CALIBRATION.json',dict(utc=utc(),actual_input_reads=0,baseline_draws_per_exact_length=96,exact_lengths=list(range(sc.MINLEN,137)),features=sc.FEATURES,training=train_scores,heldout_false_positive=test_results,heldout_plaintext_power=power_results,heldout_encoder_power=encoder_power,train_seed_base=202610257000,test_seed_base=202610258000,power_seed_base=202610259000,limits='Wrong-key non-survival is reported, not a strong conditional false-positive guarantee. Balanced full-length random and histogram-matched controls separately exercise scorers. Modest per-origin held-out sample sizes cannot certify familywise accuracy for millions of searches. Sampled encoder power includes ambiguity/non-survival. No original-key gate credit.'))
 save('SCORER_LOCK.json',dict(utc=utc(),actual_input_reads=0,protocol_sha256=sha((OUT/'PROTOCOL.json').read_bytes()),calibration_sha256=sha((OUT/'CALIBRATION.json').read_bytes()),baseline_sha256=sha((GEN/'BASELINES.pkl').read_bytes()),sources=versions(),thresholds={an:x['threshold'] for an,x in train_scores.items()},rule='Strictly greater than threshold in >=3 messages; score only forced prefix length>=48; retain/read every individual above threshold; no target-based tuning'))
def release():
 guard();lock=load('SCORER_LOCK.json')
 assert lock['sources']==versions()
 assert lock['protocol_sha256']==sha((OUT/'PROTOCOL.json').read_bytes())
 assert lock['calibration_sha256']==sha((OUT/'CALIBRATION.json').read_bytes())
 assert lock['baseline_sha256']==sha((GEN/'BASELINES.pkl').read_bytes())
 raw=(ROOT/INPUT).read_bytes();assert sha(raw)==INPUT_SHA
 obj=json.loads(raw)['messages'];messages=[obj[n]['values'] for n in NAMES]
 assert [len(x)-1 for x in messages]==sc.LENGTHS
 with (GEN/'BASELINES.pkl').open('rb') as f:baseline=pickle.load(f)
 return messages,baseline,lock
def inspect_candidate(text,A,an,baseline,threshold,meta):
 s=sc.standardized(text,A,baseline[an])
 if s and s['score']>threshold:return dict(**meta,alphabet=an,text=text,scorer=s)
 return None

def quick_structure(bank):
 qs=bank['qs'];parent=list(range(83))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for q in set(qs):
  for j,p in enumerate(q):parent[find(j)]=find(p)
 sizes=collections.Counter(find(i) for i in range(83))
 return [sizes[find(r)]==83 and all(q[r]!=r for q in qs) for r in range(83)]
def procedure_search():
 end=time.perf_counter()+3300;guard(end);messages,baseline,lock=release();banks,decks=get_material()
 save('PROCEDURES_STARTED.json',dict(utc=utc(),input=INPUT,input_sha256=INPUT_SHA,lock_sha256=sha((OUT/'SCORER_LOCK.json').read_bytes()),stage_timeout=3300,bank_timeout=60,decode_timeout=.05))
 groups={}
 for b in banks:groups.setdefault(b['qs'],[]).append(b)
 totals={an:collections.Counter() for an in sc.ALPHABETS};bybank=[];candidates=[];top={an:[] for an in sc.ALPHABETS}
 status='COMPLETE';where=None;physical_replays=0;unique_numerical_configs=0
 try:
  for gi,(qs,bs) in enumerate(groups.items()):
   guard(end);bankend=time.perf_counter()+60
   active=[b for b in bs if not b['prior']]
   for b in bs:
    if b['prior']:totals[b['alphabet']]['historical_configs_skipped']+=83*2*18*2
   if not active:continue
   b=active[0];A=b['chars'];passing=quick_structure(b)
   stats={x['id']:collections.Counter() for x in active};hist={x['id']:collections.Counter() for x in active}
   for r in range(83):
    lookup=mag.bank_groups(b,r)
    for timing,di,frame in itertools.product(['after','before'],range(18),['c0_metadata','c0_initial_left_cut']):
     guard(end);guard(bankend);where=dict(group=gi,bank=b['id'],slot=r,timing=timing,deck=di,frame=frame)
     numerical=[];base_rows=[]
     for name,whole in zip(NAMES,messages):
      d=decks[di][1];d=d if frame=='c0_metadata' else d[whole[0]:]+d[:whole[0]]
      got=mag.decode_core(mag.inverse(d)[:83],whole[1:],lookup,A,r,timing,seconds=.05,max_states=2000,max_nodes=20000)
      text=forced(got);indices=[A.index(ch) for ch in text]
      numerical.append(indices);base_rows.append(dict(message=name,forced_len=len(text),decoded=got['decoded'],matched=got['matched'],unique=got['unique'],status=got['status'],count=str(got['count'])))
     unique_numerical_configs+=1
     for x in active:
      an=x['alphabet'];chars=x['chars'];texts=[''.join(chars[i] for i in inds) for inds in numerical];st=stats[x['id']]
      st['configurations']+=1;st['message_trials']+=9;st['predicate_passing_configurations']+=passing[r]
      st['shared_numerical_configs']+=len(active)>1
      st['complete_messages']+=sum(v['status']=='COMPLETE' for v in base_rows)
      st['capped_messages']+=sum(v['status']=='UNKNOWN_CAP' for v in base_rows)
      st['eligible_messages']+=sum(len(t)>=sc.MINLEN for t in texts)
      st['eligible_three_configs']+=sum(len(t)>=sc.MINLEN for t in texts)>=3
      st['max_forced']=max(st['max_forced'],max(map(len,texts)))
      st['max_decoded']=max(st['max_decoded'],max(v['decoded'] for v in base_rows))
      hist[x['id']].update(len(t) for t in texts)
      ps,scores=sc.packet_score(texts,chars,baseline[an])
      st['above_threshold_configs']+=ps>lock['thresholds'][an]
      meta=dict(bank=x['id'],recipe=x['recipe'],family=x['family'],map=x['map'],slot=r,timing=timing,deck=decks[di][0],frame=frame,predicate_pass=passing[r],packet_score=ps)
      for mi,(text,v) in enumerate(zip(texts,base_rows)):
       candidate=inspect_candidate(text,chars,an,baseline,lock['thresholds'][an],dict(**meta,message=v['message'],decode=v))
       if candidate:
        d=decks[di][1];whole=messages[mi];d=d if frame=='c0_metadata' else d[whole[0]:]+d[:whole[0]]
        want=mag.encrypt_prefix(x,d,text,r,timing,include_next=timing=='before')
        assert want==whole[1:1+len(want)];physical_replays+=1;candidates.append(candidate);st['above_threshold_messages']+=1
      longest=max(map(len,texts))
      item=dict(alphabet=an,**meta,texts=texts,decode=base_rows,longest=longest)
      top[an].append(item);top[an].sort(key=lambda v:(v['longest'],sum(len(t) for t in v['texts'])),reverse=True)
      del top[an][5:]
   for x in active:
    st=stats[x['id']];an=x['alphabet']
    row=dict(bank=x['id'],alphabet=an,recipe=x['recipe'],family=x['family'],map=x['map'],seconds=round(60-(bankend-time.perf_counter()),4),forced_length_histogram=dict(sorted(hist[x['id']].items())),**st);bybank.append(row)
    for k,v in st.items():
     if k.startswith('max_'):totals[an][k]=max(totals[an][k],v)
     else:totals[an][k]+=v
   if gi%10==0:print(json.dumps(dict(stage='procedure',group=gi,total_groups=len(groups),numeric_configurations=unique_numerical_configs,by_alphabet={a:dict(t) for a,t in totals.items()})),flush=True)
 except TimeoutError as e:status='UNKNOWN_CAP';save('PROCEDURES_CAP.json',dict(utc=utc(),error=str(e),where=where))
 save('generated/PROCEDURE_CANDIDATES.json',candidates);save('generated/PROCEDURE_TOP.json',top)
 save('PROCEDURE_BANK_RESULTS.json',bybank)
 save('PROCEDURE_SUMMARY.json',dict(utc=utc(),status=status,unique_numerical_configs=unique_numerical_configs,by_alphabet={a:dict(t) for a,t in totals.items()},individual_above_threshold=len(candidates),physical_replays=physical_replays,top_diagnostics_per_alphabet=5,limits='Historical exact banks skipped by certified max-prefix<48. Same16-symbol numerical decodes shared between HEX16 and CMD16 and scored separately. Prefix length alone is never a hit. Capped decodes are UNKNOWN, not exclusions.'))
 print(json.dumps(dict(stage='procedure_complete',summary=load('PROCEDURE_SUMMARY.json'))),flush=True)
def kw_signature(v,p,m,frame):return kw.signature(p,m,frame)
def dictionary_search():
 end=time.perf_counter()+2700;guard(end);messages,baseline,lock=release();keys=load('generated/KEYS.json')
 save('DICTIONARY_STARTED.json',dict(utc=utc(),input=INPUT,input_sha256=INPUT_SHA,lock_sha256=sha((OUT/'SCORER_LOCK.json').read_bytes()),stage_timeout=2700,variant_timeout=120,keys=len(keys)))
 totals={an:collections.Counter() for an in sc.ALPHABETS};seen={an:set() for an in sc.ALPHABETS};candidates=[];top={an:[] for an in sc.ALPHABETS};byvariant=[];status='COMPLETE';where=None;numeric_configs=0
 try:
  for v in keyword_variants():
   guard(end);vend=time.perf_counter()+120;vt={an:collections.Counter() for an in sc.ALPHABETS}
   for ki,word in enumerate(keys):
    guard(end);guard(vend);where=dict(variant=v['id'],key_index=ki)
    basep=kw.prepared(word,v)
    for an,A in sc.ALPHABETS.items():
     p=basep
     for frame,start in [('c0_metadata',1),('body16_cold_reset',16)]:
      st=vt[an];st['declared_key_configs']+=1
      if not p['supported']:st['unsupported_key_configs']+=1;continue
      sig=kw_signature(v,p,len(A),frame)
      if sig in seen[an]:st['exact_key_config_aliases_skipped']+=1;continue
      seen[an].add(sig);texts=[];allvals=[];complete=0
      for whole in messages:
       vals,ok=kw.crypt(whole[start:],len(A),p,whole[start-1],True,True)
       if not ok:st['generator_caps']+=1
       text=prefixes(vals,A) if ok else '';texts.append(text);allvals.append(vals)
       complete+=len(text)==len(whole)-start
      st['configurations']+=1;st['message_trials']+=9;st['complete_messages']+=complete;st['all_nine_complete_configs']+=complete==9
      st['max_forced']=max(st['max_forced'],max(map(len,texts)))
      st['eligible_messages']+=sum(len(t)>=sc.MINLEN for t in texts);st['eligible_three_configs']+=sum(len(t)>=sc.MINLEN for t in texts)>=3
      ps,scores=sc.packet_score(texts,A,baseline[an]);st['above_threshold_configs']+=ps>lock['thresholds'][an]
      meta=dict(variant=v['id'],family=v['family'],key_index=ki,key=word,frame=frame,packet_score=ps)
      for mi,text in enumerate(texts):
       cand=inspect_candidate(text,A,an,baseline,lock['thresholds'][an],dict(**meta,message=NAMES[mi]))
       if cand:
        vals,ok=kw.crypt([A.index(ch) for ch in text],len(A),p,messages[mi][start-1],False,False)
        assert ok and vals==messages[mi][start:start+len(text)]
        candidates.append(cand);st['above_threshold_messages']+=1
      longest=max(map(len,texts));item=dict(alphabet=an,**meta,texts=texts,longest=longest)
      top[an].append(item);top[an].sort(key=lambda row:(row['longest'],sum(map(len,row['texts']))),reverse=True);del top[an][5:]
   for an,st in vt.items():
    byvariant.append(dict(variant=v['id'],family=v['family'],alphabet=an,**st))
    for k,x in st.items():
     if k.startswith('max_'):totals[an][k]=max(totals[an][k],x)
     else:totals[an][k]+=x
   print(json.dumps(dict(stage='dictionary',variant=v['id'],variants=len(keyword_variants()),by_alphabet={a:dict(t) for a,t in totals.items()})),flush=True)
 except TimeoutError as e:status='UNKNOWN_CAP';save('DICTIONARY_CAP.json',dict(utc=utc(),error=str(e),where=where))
 save('generated/DICTIONARY_CANDIDATES.json',candidates);save('generated/DICTIONARY_TOP.json',top);save('DICTIONARY_VARIANT_RESULTS.json',byvariant)
 save('DICTIONARY_SUMMARY.json',dict(utc=utc(),status=status,keys=len(keys),declared_variants=len(keyword_variants()),by_alphabet={a:dict(t) for a,t in totals.items()},individual_above_threshold=len(candidates),source='Historical pure keyword definitions and source-matched stdlib adapter; custom alphabet book and dense/spread palettes; early stop at first invalid slot. Full bodies decoded until first invalid symbol; invalid suffix never folded, repaired or scored.',limits='Passphrase usage only; finite64-variant subset, no universal family exclusion; empirical scorer thresholds are exploratory, not proof of plaintext.'))
 print(json.dumps(dict(stage='dictionary_complete',summary=load('DICTIONARY_SUMMARY.json'))),flush=True)
def manifest():
 files=sorted(p for p in GEN.rglob('*') if p.is_file())
 rows=[dict(path=str(p.relative_to(OUT)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in files]
 save('MANIFEST.json',dict(utc=utc(),python=sys.version,platform=platform.platform(),sources=versions(),generated=rows,generated_bytes=sum(r['bytes'] for r in rows),commands=['python -X utf8 scripts/non_prose_search_20261024.py '+s for s in ['prepare','calibrate','procedures','dictionary','manifest']],reproduction='Use a fresh output directory, identical cached public inputs and dependencies, and an authorized new future deadline; do not overwrite this run or bypass its expired deadline. All source versions and receipts are preserved. No public input download needed.'))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['prepare','calibrate','procedures','dictionary','manifest']);args=parser.parse_args()
 begin=time.perf_counter();cpu=time.process_time();guard()
 inhibit=False
 try:
  if sys.platform=='win32':ctypes.windll.kernel32.SetThreadExecutionState(0x80000001);inhibit=True
  {'prepare':prepare,'calibrate':calibration,'procedures':procedure_search,'dictionary':dictionary_search,'manifest':manifest}[args.stage]()
 finally:
  if inhibit:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
  save('TIMING_'+args.stage.upper()+'.json',dict(started_utc=datetime.fromtimestamp(time.time()-(time.perf_counter()-begin),timezone.utc).isoformat(),finished_utc=utc(),wall_seconds=time.perf_counter()-begin,cpu_seconds=time.process_time()-cpu,hard_deadline_utc=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat(),temporary_idle_sleep_inhibition=inhibit,persistent_power_settings_changed=False))
