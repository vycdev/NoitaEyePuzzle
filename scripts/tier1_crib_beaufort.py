#!/usr/bin/env python3
"""Fixed reciprocal periodic/plaintext-autokey83 crib screen. No old imports."""
import argparse, collections, datetime, gzip, hashlib, json, random, re, unicodedata
from pathlib import Path
MOD=83
FAMILIES=('reciprocal_periodic','reciprocal_plaintext_autokey')
ORDER=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS=(99,103,118,102,137,124,119,120,114)
GROUPS={'G24':{'names':('east1','west1','east2'),'capacity':24},'G20':{'names':('east4','west4','east5'),'capacity':20}}
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
EYE='data/derived/messages.json'
EXPECTED={REG:'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 SOC:'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 KOC:'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34',
 EYE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
META=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/DECRYPTION_ASSUMPTIONS.md','notes/CRIB_ATTACK_PLAN.md','notes/PLAINTEXT_ALPHABETS.md','notes/SOURCED_OPENING_CRIBS.md',REG,
 SOC,'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json','results/sourced_opening_cribs_20261011/INPUTS.json','results/sourced_opening_cribs_20261011/RESULT.json',
 KOC,'results/kalevala_opening_cribs_20261011/SOURCE_INSTANCES.json','results/kalevala_opening_cribs_20261011/INPUTS.json','results/kalevala_opening_cribs_20261011/RESULT.json',
 'scripts/tier1_sourced_crib_periodic.py','scripts/tier1_crib_periodic_affine.py',
 'results/tier1_sourced_crib_periodic_20261011/RESULT.json','results/tier1_crib_known_plaintext_20261011/RESULT.json')
RULE={'reciprocal_periodic':'c[t]=(k[t mod L]-p[t]) mod83; first L sums c+p derive complete key',
 'reciprocal_plaintext_autokey':'c[t]=(primer[t]-p[t]) mod83 for t<L, thereafter (p[t-L]-p[t]) mod83; first L sums derive complete primer',
 'framing':'c0metadata,c1event0,header15/bodyc16 clock15 and plaintext feedback carry; common key/reset per original message',
 'key_menu':'L1..10 only; canonical labels0..82; periodic primitive DIVISOR reduction only; PA retains full primer+lag even if repeating',
 'source_menu':'29 fixed P83 x38SOC+8GEN each in G24/G20, plus288 KOC in their declared group only; no case/space/punctuation repair or trimming',
 'alias':'c=p-k unrestricted periodic is Vigenere key negation alias,0 trials; c=k-p aliases old Vigenere only under a whole same-membership cyclic reflection ordinal relation',
 'success':'coherent substantive uncribbed FI/EN with ordinary from-text full/context-body reencryption; imposed crib and valid alphabet output are not SIGNAL',
 'limits':'All9 exposed; no universal no-repeat/isomorph/mod101/Noita authoring/novelty claim;0 historical supplied-word credit; no scorer,null,p-value,fitted solver or new source.'}
SEED=2026101141

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p,rel=None):
 b=Path(p).read_bytes();return {'path':rel or str(p),'bytes':len(b),'sha256':sha(b)}
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,a):Path(p).write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def gzsave(p,a):
 with Path(p).open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:z.write((json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n').encode())
def primitive(k):
 for d in range(1,len(k)+1):
  if len(k)%d==0 and all(k[t]==k[t%d] for t in range(len(k))):return k[:d]
 raise AssertionError('nonempty key')
def encode(family,p,k):
 assert k and all(type(v)is int and 0<=v<MOD for v in k)
 L=len(k)
 return [((k[t%L] if family==FAMILIES[0] else k[t] if t<L else p[t-L])-v)%MOD for t,v in enumerate(p)]
def decode(family,c,k):
 out=[];L=len(k)
 for t,v in enumerate(c):
  step=k[t%L] if family==FAMILIES[0] else k[t] if t<L else out[t-L]
  out.append((step-v)%MOD)
 return out

def oracle(family,values,k,inverse=False):
 """Independent L-cell queue; reciprocal periodic operation is self inverse."""
 q=list(k);out=[]
 for v in values:
  key=q.pop(0);p=(key-v)%MOD
  out.append(p)
  q.append(key if family==FAMILIES[0] else p if inverse else v)
 return out

def recover(family,p,c,L):
 key=[(c[t]+p[t])%MOD if t<len(p) else None for t in range(L)]
 holes=[t for t,v in enumerate(key) if v is None]
 checks=[]
 for t in range(L,len(p)):
  step=key[t%L] if family==FAMILIES[0] else p[t-L]
  wanted=(step-p[t])%MOD
  if wanted!=c[t]:checks.append({'text_event':t,'cipher_raw_index':t+1,'phase':t%L,'expected':wanted,'observed':c[t],
   'current_plain_index':p[t],'prior_plain_index':None if family==FAMILIES[0] else p[t-L], 'key_or_prior_plain':step})
 return {'key':key,'phase_holes':holes,'status':'CONTRADICTION' if checks else 'UNIDENTIFIED' if holes else 'CRIB_HIT',
  'primitive_key':primitive(key) if not holes and family==FAMILIES[0] else key if not holes else None,
  'first_witness':checks[0] if checks else None,'contradiction_slots':[v['text_event'] for v in checks],
  'identification_slots_available':min(L,len(p)),'identification_slots_evaluated':min(L,len(p)),
  'post_identification_checks_available':max(0,len(p)-L),'post_identification_checks_evaluated':max(0,len(p)-L),
  'phase_observation_counts':[len(range(j,len(p),L)) for j in range(L)],'two_full_periods_observed':len(p)>=2*L}

def reflection_pairs(alphas):
 pairs=[]
 for a in alphas:
  for b in alphas:
   if set(a['characters'])!=set(b['characters']):continue
   ai={c:i for i,c in enumerate(a['characters'])};bi={c:i for i,c in enumerate(b['characters'])}
   constants={(ai[c]+bi[c])%MOD for c in ai}
   if len(constants)==1:pairs.append({'P':a['id'],'Q':b['id'],'sum_constant':next(iter(constants))})
 return pairs

def controls(alphas):
 rng=random.Random(SEED);counts=collections.Counter();fixtures=[]
 text='HEADER123456789 HELLO TRAVELLER! HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4. TUNNETTU VIESTI.'
 a=next(a for a in alphas if set(text)<=set(a['characters']));chars=a['characters'];seen=set()
 for family in FAMILIES:
  for ci,L in enumerate((1,3,7,10)):
   while True:
    key=[rng.randrange(MOD) for _ in range(L)]
    if (family,tuple(key)) not in seen and (L==1 or len(primitive(key))==L):break
   seen.add((family,tuple(key)))
   p=[chars.index(ch) for ch in text]+[ci,rng.randrange(MOD)]
   c=encode(family,p,key);q=decode(family,c,key)
   assert c==oracle(family,p,key) and q==oracle(family,c,key,True)==p
   trial=recover(family,p[:24],c[:24],L)
   assert trial['status']=='CRIB_HIT' and trial['key']==key
   parsed=[chars.index(ch) for ch in ''.join(chars[v] for v in q)]
   assert encode(family,parsed,key)==c
   assert encode(family,parsed[:15]+parsed[15:],key)[15:]==c[15:]
   bodyq=oracle(family,c[:15],key,True)+oracle(family,c,key,True)[15:]
   assert bodyq==p
   for n in (0,1,2,14,15,16,17,31,82,83,84):
    x=[rng.randrange(MOD) for _ in range(n)]
    assert decode(family,encode(family,x,key),key)==x
    assert encode(family,x,key)==oracle(family,x,key)
    counts['empty_short_header_end_roundtrips']+=1
   bad=list(c);bad[L]=(bad[L]+1)%MOD
   assert recover(family,p[:24],bad[:24],L)['status']=='CONTRADICTION'
   assert decode(family,bad,key)!=p
   counts['corruption_rejected']+=1;counts[family+'_complete_key_recoveries']+=1
   counts['ordinary_full_context_body_checks']+=2
   fixtures.append({'family':family,'L':L,'key':key,'alphabet_id':a['id'],'plaintext':text+''.join(chars[v] for v in p[len(text):]),
    'ciphertext':c,'complete_key_exact':True,'full_plaintext_exact':True,'header15_body_carry':True})
  for p in range(MOD):
   for k in range(MOD):
    c=(k-p)%MOD;assert (k-c)%MOD==p
    counts['all83_plain_and_key_rank_inverse_pairs']+=1
 # Repeating primers with different PA lag are different transducers.
 p=list(range(12));assert encode(FAMILIES[1],p,[5,5])!=encode(FAMILIES[1],p,[5])
 assert primitive([1,2,1])==[1,2,1] and primitive([1,2,1,2])==[1,2]
 assert encode(FAMILIES[0],p,[1,2,1,2])==encode(FAMILIES[0],p,[1,2])
 assert recover(FAMILIES[0],[1,2],[5,6],3)['status']=='UNIDENTIFIED'
 assert recover(FAMILIES[1],[1,2],[5,6],3)['status']=='UNIDENTIFIED'
 # Key-negation variant and whole cyclic-reflection algebra, independent of packet.
 for j in range(MOD):
  key=[7,19,0];plain=[j,(j+1)%MOD,(j+11)%MOD,(j+3)%MOD]
  variant=[(p-key[t%3])%MOD for t,p in enumerate(plain)]
  assert variant==[(p+((-key[t%3])%MOD))%MOD for t,p in enumerate(plain)]
  h=29;reflected=[(h-p)%MOD for p in plain]
  new=encode(FAMILIES[0],plain,key)
  assert new==[(reflected[t]+key[t%3]-h)%MOD for t in range(4)]
 assert encode(FAMILIES[0],[2,2],[7])==[5,5]
 counts['alias_boundary_fixtures']=6;counts['no_repeat_not_guaranteed_witness']=1
 return {'status':'PASS','seed':SEED,'fresh_keys_per_model':4,'counters':dict(counts),'fixtures':fixtures,
  'scope':'Known supplied exact key/fulltext controls, not fitted-key recovery or blind validation; metadata c0 excluded and15 decoded headers carried.'}

def sources(root):
 pins=[]
 for rel in META:
  item=pin(root/rel,rel)
  if rel in EXPECTED:assert item['sha256']==EXPECTED[rel],rel
  pins.append(item)
 alphas=load(root/REG)['alphabets'];assert len(alphas)==29
 for a in alphas:assert len(a['characters'])==len(set(a['characters']))==MOD and sha(a['characters'].encode())==a['UTF8_sha256']
 specs=[]
 soc=load(root/SOC)['cribs'];assert len(soc)==38
 for c in soc:
  assert len(c['text'])==c['length_codepoints'] and sha(c['text'].encode())==c['UTF8_sha256']
  for g in GROUPS:specs.append({'id':c['id'],'group':g,'text':c['text'],'kind':'SOC','case_provenance':'unchanged packet original/uppercase hypothesis',
   'source_instance_ids':c['source_instance_ids'],'UTF8_sha256':c['UTF8_sha256'],'source_packet':SOC})
 gen=[]
 for no,line in enumerate((root/'notes/CRIB_ATTACK_PLAN.md').read_text(encoding='utf-8-sig').splitlines(),1):
  m=re.match(r'^\| (G\d{2}) \| ([^|]+) \| ([^|]+) \| (\d+) \| GENERATED GUESS \|$',line)
  if m:
   cid,kind,text,n=m.groups();assert len(text)==int(n)
   assert ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper()).split())==text
   gen.append({'id':cid,'text':text,'kind':'GEN','case_provenance':'unchanged NFC-uppercase-NFC collapsed whitespace generated guess',
    'source_line':no,'source_note':'notes/CRIB_ATTACK_PLAN.md','language_type':kind,'UTF8_sha256':sha(text.encode())})
 assert len(gen)==8
 for c in gen:
  for g in GROUPS:specs.append(dict(c,group=g))
 koc=load(root/KOC)['cribs'];assert len(koc)==288
 for c in koc:
  assert c['group'] in GROUPS and c['capacity']==GROUPS[c['group']]['capacity']
  assert len(c['text'])==c['length_codepoints'] and sha(c['text'].encode())==c['UTF8_sha256']
  specs.append({'id':c['id'],'group':c['group'],'text':c['text'],'kind':'KOC','case_provenance':c['case_aliases'],
   'source_instance_ids':c['source_instance_ids'],'UTF8_sha256':c['UTF8_sha256'],'source_packet':KOC,
   'declared_eligible_alphabet_ids':c['eligible_alphabet_ids'],'prior_exact_group_text_aliases':c['prior_exact_group_text_aliases']})
 assert len(specs)==380
 seen={}
 for c in specs:
  stamp=(c['group'],c['text']);c['source_alias_of']=seen.get(stamp)
  if stamp not in seen:seen[stamp]=c['id']+'-'+c['group']
 return alphas,specs,pins

PRIOR_PA='results/tier1_crib_periodic_affine_20261011/'
PRIOR_FB='results/tier1_crib_affine_feedback_20261011/'
META+=tuple(PRIOR_PA+x for x in ('RESULT.json','KEY_TRIAL_ROWS.md','generated/COMPLETE_CONSISTENT_KEYS.json','READ_COVERAGE.json'))+tuple(PRIOR_FB+x for x in ('RESULT.json','KEY_TRIAL_ROWS.md'))
EXPECTED.update({PRIOR_PA+'KEY_TRIAL_ROWS.md':'195e55a8a039429610754acbe20e3d2b3358259c9205ca5a9ccd1834d58ee4aa',
 PRIOR_PA+'generated/COMPLETE_CONSISTENT_KEYS.json':'ae517492ef7725fe11650a0acea47580512d681543ffdeaa5866e5a828b2858f'})

def body_encode(family,body,key,header):
 queue=list(key)
 for p in header:
  k=queue.pop(0);queue.append(k if family==FAMILIES[0] else p)
 out=[]
 for p in body:
  k=queue.pop(0);out.append((k-p)%MOD);queue.append(k if family==FAMILIES[0] else p)
 return out

def preclusions(root):
 pa={};fb={};keys={}
 for line in (root/(PRIOR_PA+'KEY_TRIAL_ROWS.md')).read_text(encoding='utf-8-sig').splitlines():
  m=re.match(r'^\| (P83-\d{3}/[^/|]+/G(?:24|20)) \| ([NUHST]{10}) \|',line)
  if m:pa[m[1]]=m[2]
 assert len(pa)==2668
 prior_keys=load(root/(PRIOR_PA+'generated/COMPLETE_CONSISTENT_KEYS.json'))
 for item in prior_keys:
  for origin in item['origins']:
   coefficients=origin['actual_key']
   keys[origin['tuple_id']]={'old_key_id':item['id'],'coefficient_key':coefficients,
    'all_a82':all(a==82 for a,b in coefficients),'old_key_read':True}
 assert len(keys)==104
 coverage=load(root/(PRIOR_PA+'READ_COVERAGE.json'));assert coverage['reading']['unread']==0
 for line in (root/(PRIOR_FB+'KEY_TRIAL_ROWS.md')).read_text(encoding='utf-8-sig').splitlines():
  x=line.split('|')
  if len(x)>=11 and re.fullmatch(r'T\d+',x[1]):
   group={'A':'G24','B':'G20'}[x[4]]
   fb[x[2]+'/'+x[3]+'/'+group]={'status':x[6],'old_attempt_id':x[1]}
 assert len(fb)==2668 and sum(v['status']=='CONTRADICTION_FULL_RANK' for v in fb.values())==1234
 result=load(root/(PRIOR_FB+'RESULT.json'))
 assert result['execution']['counts']['CONTRADICTION_FULL_RANK']==1234
 return {'periodic_statuses':pa,'periodic_complete_origins':keys,'feedback_statuses':fb,
  'scope':'Same P/unchanged SOC or GEN/group/frame only. KOC not imported/precluded. N rejects every phase coefficient including82; H with any uniquely fixed non82 coefficient rejects reciprocal specialization. U remains open. Reciprocal PA L1 specializes two-tap a82,b1,d0,e0,q=primer.',
  'old_all_a82_complete_keys':sum(v['all_a82'] for v in keys.values()),'old_read_coverage_pin':pin(root/(PRIOR_PA+'READ_COVERAGE.json'))}

def eligibility(a,s):
 missing=sorted(set(s['text'])-set(a['characters']));too_long=len(s['text'])>GROUPS[s['group']]['capacity']
 if s['kind']=='KOC':assert (not missing)==(a['id'] in s['declared_eligible_alphabet_ids'])
 return missing,too_long

def prior_disposition(a,s,family,L,audit):
 if s['kind']=='KOC':return None
 wid=a['id']+'/'+s['id']+'/'+s['group']
 if family==FAMILIES[0]:
  old=audit['periodic_statuses'][wid][L-1]
  if old=='N':return {'status':'PRIOR_PRECLUDED','reason':'GENERAL_PERIODIC_AFFINE_CONTRADICTION','old_tuple':wid+'/L'+str(L)}
  if old=='H':
   record=audit['periodic_complete_origins'][wid+'/L'+str(L)]
   return {'status':'PRIOR_EXACT_READ' if record['all_a82'] else 'PRIOR_PRECLUDED',
    'reason':'ALL_A82_OLD_COMPLETE_KEY' if record['all_a82'] else 'UNIQUE_PHASE_MULTIPLIER_NOT82',
    'old_tuple':wid+'/L'+str(L),'old_key_record':record}
  assert old=='U',('eligible capacity or old status disagreement',wid,L,old)
 elif L==1:
  record=audit['feedback_statuses'][wid];assert record['status']=='CONTRADICTION_FULL_RANK'
  return {'status':'PRIOR_PRECLUDED','reason':'TWO_TAP_FEEDBACK_SUPERFAMILY_CONTRADICTION','old_tuple':record['old_attempt_id']}
 return None

def prepare(root,out):
 alphas,specs,pins=sources(root);audit=preclusions(root);reflections=reflection_pairs(alphas)
 assert not reflections,'An actual registry reflection alias needs explicit prior disposition before execution'
 control=controls(alphas)
 # Independent queue state/carry checks for all four lengths and both models.
 for f in control['fixtures']:
  chars=next(a['characters'] for a in alphas if a['id']==f['alphabet_id'])
  p=[chars.index(ch) for ch in f['plaintext']]
  assert body_encode(f['family'],p[15:],f['key'],p[:15])==f['ciphertext'][15:]
  if f['L'] in (7,10):assert encode(f['family'],p[15:],f['key'])!=f['ciphertext'][15:]
 control['counters']['independent_queue_carried_body_controls']=8
 if out.exists() and any(out.iterdir()):raise ValueError('Use a fresh output directory')
 out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir()
 snapshot=Path(__file__).read_bytes();(out/'generated/EXECUTED_SOURCE.py').write_bytes(snapshot)
 source=pin(Path(__file__),'scripts/tier1_crib_beaufort.py');source['canonical_LF_sha256']=sha(snapshot.replace(b'\r\n',b'\n'))
 save(out/'CONTROLS.json',control)
 save(out/'generated/SOURCE_MENU.json',{'rule':RULE,'alphabets':alphas,'specs':specs})
 save(out/'generated/PRIOR_PRECLUSIONS.json',audit)
 counts=collections.Counter();bykind=collections.defaultdict(collections.Counter)
 for a in alphas:
  for s in specs:
   missing,too_long=eligibility(a,s)
   for family in FAMILIES:
    for L in range(1,11):
     counts['nominal']+=1;bykind[s['kind']]['nominal']+=1
     if missing or too_long:status='CAPACITY_SKIP'
     elif s['source_alias_of']:status='SOURCE_ALIAS'
     else:
      disposition=prior_disposition(a,s,family,L,audit)
      status=disposition['status'] if disposition else 'READY_ACTUAL'
     counts[status]+=1;bykind[s['kind']][status]+=1
 audit_summary={'cyclic_reflection_pairs':reflections,'p_minus_k_negation_alias_trials':0,
  'periodic_a82_general_affine_subfamily':True,'reciprocal_PA_L1_two_tap_subfamily':True,
  'old_all_a82_complete_keys':audit['old_all_a82_complete_keys'],'prior_negatives_not_counted_as_new_trials':True,
  'shorter_prefix_preclusions':'Whole same-P/group/frame exact SOC/GEN prior tuples imported as above; no negative transfers to merely similar/different KOC text.'}
 inputs={'schema':'reciprocal83_crib_screen_v1','status':'CONTROLS_PASS_BEFORE_EYE_ACCESS','date':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'rule':RULE,'source':source,'executed_snapshot':pin(out/'generated/EXECUTED_SOURCE.py','generated/EXECUTED_SOURCE.py'),
  'metadata_inputs':pins,'conditional_eye_input':{'path':EYE,'sha256':EXPECTED[EYE],'guard':'run only after controls/source pinned'},
  'control_pin':pin(out/'CONTROLS.json','CONTROLS.json'),'synthetic_seed':SEED,'alias_preclusion_audit':audit_summary,
  'preinput_counts':dict(counts),'preinput_by_source':{k:dict(v) for k,v in bykind.items()},
  'scope':'No old imports/execution; exact compact prior receipts only. All9 previously exposed. Own scripts/tier1_crib_beaufort.py and results/tier1_crib_beaufort_20261011/** only.',
  'dependencies':'Python standard library; exact named local cached JSON/Markdown packets, no book payload or external source.'}
 save(out/'INPUTS.json',inputs)
 print(json.dumps({'stage':'prepare','source':source,'controls':control['counters'],'audit':audit_summary,'counts':dict(counts),'by_source':inputs['preinput_by_source']}))

def guard(out):
 inputs=load(out/'INPUTS.json');assert inputs['status']=='CONTROLS_PASS_BEFORE_EYE_ACCESS'
 assert Path(__file__).read_bytes()==(out/'generated/EXECUTED_SOURCE.py').read_bytes()
 assert sha(Path(__file__).read_bytes())==inputs['source']['sha256']
 assert pin(out/'CONTROLS.json')['sha256']==inputs['control_pin']['sha256'] and load(out/'CONTROLS.json')['status']=='PASS'
 return inputs

def eye(root,out):
 eye_pin=pin(root/EYE,EYE);assert eye_pin['sha256']==EXPECTED[EYE]
 data=load(root/EYE);assert isinstance(data,dict) and isinstance(data['messages'],dict) and list(data['messages'])==list(ORDER)
 result={}
 for name,n in zip(ORDER,LENGTHS):
  x=data['messages'][name];assert isinstance(x,dict) and isinstance(x['values'],list)
  values=x['values'];assert len(values)==n and all(type(v)is int and 0<=v<MOD for v in values)
  result[name]=values
 assert set(sum(result.values(),[]))==set(range(MOD))
 for g in GROUPS.values():assert all(result[n][1:1+g['capacity']]==result[g['names'][0]][1:1+g['capacity']] for n in g['names'])
 save(out/'generated/INPUT_ACCESS.json',{'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Eye_pin':eye_pin,
  'source_before_candidate_decode':pin(Path(__file__)),'controls':'PASS','canonical_literal_order':ORDER,'no_recoding':True})
 return result,eye_pin

def run(root,out):
 inputs=guard(out);path=out/'generated/ATTEMPTS.jsonl.gz'
 if path.exists():raise ValueError('Actual output exists; never rerun historical package')
 menu=load(out/'generated/SOURCE_MENU.json');audit=load(out/'generated/PRIOR_PRECLUSIONS.json')
 messages,eye_pin=eye(root,out);counts=collections.Counter();byfamily=collections.defaultdict(collections.Counter);bykind=collections.defaultdict(collections.Counter)
 hits={};windows=[]
 def add(f,s,k,n=1):
  counts[k]+=n;byfamily[f][k]+=n;bykind[s][k]+=n
 with path.open('wb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as z:
   for a in menu['alphabets']:
    chars=a['characters']
    for s in menu['specs']:
     gid=s['group'];g=GROUPS[gid];wid=a['id']+'/'+s['id']+'/'+gid
     missing,too_long=eligibility(a,s)
     eligible=not(missing or too_long)
     plain=[chars.index(ch) for ch in s['text']] if eligible else None
     window={'window_id':wid,'alphabet_id':a['id'],'alphabet_UTF8_sha256':a['UTF8_sha256'],'source':s,
      'length':len(s['text']),'group':gid,'capacity':g['capacity'],'messages':g['names'],
      'unsupported_symbols':missing,'unsupported_codepoints':['U+%04X'%ord(ch) for ch in missing],
      'overlength':too_long,'plaintext_indices':plain,'source_alias_of':s['source_alias_of']}
     if eligible:window['literal_crib_cipher_by_message']={n:messages[n][1:1+len(plain)] for n in g['names']}
     windows.append(window)
     for family in FAMILIES:
      for L in range(1,11):
       add(family,s['kind'],'nominal_attempts')
       row={'tuple_id':family+'/'+wid+'/L'+str(L),'window_id':wid,'family':family,'alphabet_id':a['id'],
        'source_id':s['id'],'source_kind':s['kind'],'case_provenance':s['case_provenance'],'group':gid,'L':L,
        'framing_reference':'INPUTS.json.rule.framing','assumptions_reference':'INPUTS.json.rule and generated/WINDOWS.json',
        'cipher_key_entries':None,'execution_count':0}
       if not eligible:
        row.update(status='CAPACITY_SKIP',unsupported_symbols=missing,overlength=too_long)
       elif s['source_alias_of']:
        row.update(status='SOURCE_ALIAS',alias_of=family+'/'+a['id']+'/'+s['source_alias_of']+'/L'+str(L))
       else:
        previous=prior_disposition(a,s,family,L,audit)
        if previous:row.update(previous)
        else:
         recoveries={n:recover(family,plain,messages[n][1:1+len(plain)],L) for n in g['names']}
         leader=recoveries[g['names'][0]];row.update(leader,member_derivations=recoveries,execution_count=1)
         assert all(v['key']==leader['key'] for v in recoveries.values())
         add(family,s['kind'],'actual_executed_tuples');add(family,s['kind'],'message_key_derivations',3)
         row['cipher_key_entries']=leader['key']
         add(family,s['kind'],'post_identification_checks_available',3*leader['post_identification_checks_available'])
         add(family,s['kind'],'post_identification_checks_evaluated',3*leader['post_identification_checks_evaluated'])
         add(family,s['kind'],'identification_slots_evaluated',3*leader['identification_slots_evaluated'])
         add(family,s['kind'],'available_whole_crib_scalar_coordinates',3*len(plain))
         add(family,s['kind'],'shorter_than_two_periods',int(len(plain)<2*L))
         if leader['status']=='CRIB_HIT':
          canonical=leader['primitive_key']
          stamp=(family,chars,tuple(canonical))
          if stamp not in hits:
           hits[stamp]={'candidate_id':'BEA%04d'%(len(hits)+1),'family':family,'alphabet_id':a['id'],
            'alphabet_characters':chars,'key':canonical,'lag_or_primitive_period':len(canonical),'origins':[]}
          hits[stamp]['origins'].append({'tuple_id':row['tuple_id'],'source_id':s['id'],'kind':s['kind'],'group':gid,'L':L,'actual_key':leader['key']})
          row['candidate_id']=hits[stamp]['candidate_id']
       add(family,s['kind'],row['status'])
       z.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode())
 save(out/'generated/WINDOWS.json',{'rule':RULE,'windows':windows})
 candidates=[]
 for key in hits.values():
  outputs=[];family=key['family'];chars=key['alphabet_characters'];k=key['key']
  for n in ORDER:
   c=messages[n][1:];p=decode(family,c,k);assert len(p)==len(c)
   text=''.join(chars[v] for v in p);parsed=[chars.index(ch) for ch in text]
   full=encode(family,parsed,k)==c
   header=encode(family,parsed[:15],k)==c[:15]
   body=body_encode(family,parsed[15:],k,parsed[:15])==c[15:]
   wire=encode(family,p,k)==c
   assert full and header and body and wire
   outputs.append({'message':n,'metadata_c0':messages[n][0],'full':text,'header15':text[:15],'body':text[15:],
    'plain_indices':p,'ordinary_full':full,'ordinary_header':header,'ordinary_context_body':body,'numerical_wire_replay':wire,
    'unknown_slots':0,'reading_status':'COMPUTED_UNREAD'})
  candidates.append(dict(key,outputs=outputs,reading_status='COMPUTED_UNREAD'))
 counts['unique_complete_keys']=len(candidates);counts['all9_full_message_decodings']=9*len(candidates)
 counts['decoded_full_slots']=sum(len(v['full']) for c in candidates for v in c['outputs'])
 counts['ordinary_full_checks']=9*len(candidates);counts['ordinary_header_checks']=9*len(candidates)
 counts['ordinary_context_body_checks']=9*len(candidates);counts['numerical_wire_replays']=9*len(candidates)
 counts['historical_supplied_word_credit']=0
 save(out/'generated/CANDIDATES.json',{'status':'COMPUTED_UNREAD' if candidates else 'NO COMPLETE CANDIDATES','candidates':candidates})
 save(out/'generated/RUN_COUNTS.json',{'counts':dict(counts),'family_counts':{f:dict(v) for f,v in byfamily.items()},
  'source_counts':{f:dict(v) for f,v in bykind.items()},'Eye_pin':eye_pin})
 save(out/'generated/INSPECTION.json',{'read_ids':[],'read_outputs':0,'unread_ids':[v['candidate_id'] for v in candidates],
  'status':'COMPUTED_UNREAD' if candidates else 'NO CANDIDATE TEXT','coherent_passages':0})
 guard(out)
 print(json.dumps({'stage':'run','counts':dict(counts),'family_counts':{f:dict(v) for f,v in byfamily.items()},'source_counts':{f:dict(v) for f,v in bykind.items()}}))

def read(out,start,stop):
 guard(out);cs=load(out/'generated/CANDIDATES.json')['candidates'];assert 0<=start<=stop<=len(cs)
 for c in cs[start:stop]:
  print(c['candidate_id'],c['family'],c['alphabet_id'],'KEY',c['key'],'ORIGINS',json.dumps(c['origins'],ensure_ascii=False))
  for v in c['outputs']:
   print(v['message'],'FULL',json.dumps(v['full'],ensure_ascii=False))
   print('HEADER15',json.dumps(v['header15'],ensure_ascii=False),'BODY',json.dumps(v['body'],ensure_ascii=False))

def mark(out,ids):
 guard(out);cs=load(out/'generated/CANDIDATES.json')['candidates'];known={c['candidate_id'] for c in cs}
 assert set(ids)<=known
 d=load(out/'generated/INSPECTION.json');d['read_ids']=sorted(set(d['read_ids'])|set(ids));d['read_outputs']=9*len(d['read_ids'])
 d['unread_ids']=sorted(known-set(d['read_ids']));d['status']='ALL READ' if not d['unread_ids'] else 'PARTIALLY READ'
 d['claim']='Only marked after actual full/header15/body inspection; no unread output credited as NOTHING.'
 save(out/'generated/INSPECTION.json',d)

def finalize(out):
 inputs=guard(out);summary=load(out/'generated/RUN_COUNTS.json');inspection=load(out/'generated/INSPECTION.json')
 status='UNCLEAR' if inspection['unread_ids'] or summary['counts'].get('UNIDENTIFIED',0) else 'NOTHING'
 files=[pin(p,'generated/'+p.name) for p in sorted((out/'generated').iterdir()) if p.is_file()]
 result={'schema':'reciprocal83_crib_result_v1','status':status,'rule':RULE,'counts':summary['counts'],
  'family_counts':summary['family_counts'],'source_counts':summary['source_counts'],'inspection':inspection,
  'source':inputs['source'],'source_snapshot_unchanged':True,'post_Eye_source_changes':0,
  'controls':'PASS,4 fresh exact complete key/fulltexts each of2 models','alias_preclusion_audit':inputs['alias_preclusion_audit'],
  'prior_precluded_counts_are_not_new_executions':True,'prior_complete_read_aliases_are_not_new_reading_credit':True,
  'Eye_pin':summary['Eye_pin'],'limits':[RULE['limits'],'Only exact declared ordered P/source/group/model/L/key/framing tested.',
   'Shared group openings duplicate supplied constraints; CRIB HIT is compatibility, not independent plaintext evidence.',
   'Sourced current-English literals not authenticated October2020 wording; Kalevala editions/first-runoline selection not developer evidence.',
   'Periodic only true divisor reduction; full primer/lag retained for PA. Unidentified holes are never filled.',
   'Computed-unread candidates remain UNCLEAR; numerical replay separate from ordinary from-text context checks.'],
  'generated_manifest':files,'FRESH_REGEN':'SCOPE_REGEN.md','dependencies':'Python standard library only, synthetic seed2026101141; no external code/source or null'}
 save(out/'RESULT.json',result)
 table=['# Reciprocal83 fixed crib batch','',
  'Full tuple rows are in manifest-pinned generated/ATTEMPTS.jsonl.gz. Every row links its source/ordered alphabet/group/window in generated/WINDOWS.json and exact equations/framing in INPUTS.json. Prior logical preclusions and source aliases have execution_count0.',
  '', '| Model | Nominal | Capacity | Prior precluded | Source alias | New executed | Contradiction | Unidentified | Crib hits |',
  '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
 for f,v in summary['family_counts'].items():
  table.append('| '+f+' | '+' | '.join(str(v.get(k,0)) for k in ('nominal_attempts','CAPACITY_SKIP','PRIOR_PRECLUDED','SOURCE_ALIAS','actual_executed_tuples','CONTRADICTION','UNIDENTIFIED','CRIB_HIT'))+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(table)+'\n',encoding='utf-8',newline='\n')
 save(out/'READING.json',inspection)
 cmds=['python scripts/tier1_crib_beaufort.py --root . --out results/FRESH_REGEN_BEAUFORT --stage '+s for s in ('prepare','run')]
 note='''# Scope and portable regeneration\n\nTwo explicit reciprocal83 models only. FirstL sums derive a periodic key or PA primer; no free phase completion. c0metadata,c1event0,header15/bodyc16 carries same key clock and PA plaintext history. Periodic keys reduce only by exact divisor repetition; PA lag/primer never reduces.\n\nExact metadata inputs/source/controls are pinned in INPUTS.json. The prior compact periodic-affine rows and complete coefficients preclude only same SOC/GEN/group/order/L tuples: N contradiction or uniquely identified H with a multiplier different from82. U remains open. The two-tap feedback contradiction precludes same SOC/GEN reciprocal PA lag1. KOC different source text is not covered. These are0 new executions. c=p-k is a Vigenere negation alias with0 trials. Complete cyclic reflection relations were checked across same-membership registry orders; no invented reflected alphabet.\n\nFresh portable commands; never overwrite historical outputs:\n\n```\n'''+ '\n'.join(cmds)+'''\n```\n\nFor any complete candidates: set PYTHONIOENCODING=utf-8 in the console, use `--stage read --start I --stop J` in bounded batches, and actually read all9 full/header15/body strings before `--stage mark --ids BEA0001 ...`. Finalize with:\n\n```\npython scripts/tier1_crib_beaufort.py --root . --out results/FRESH_REGEN_BEAUFORT --stage finalize\n```\n\nDo not automatically mark unread text. A crib fit/printability/roundtrip is not SIGNAL; require sustained coherent uncribbed FI/EN. Contextual body reencryption uses parsed15-character header plaintext and the carried key queue, not reset state. Numerical wire replay is separately recorded. All9 exposed, no held-out claim.\n\nRESULT.generated_manifest lists package-relative raw byte SHA256/size pins; gzip has deterministic mtime0 and raw-only hashes. Preserve generated/EXECUTED_SOURCE.py exact bytes. Generated rows retain actual complete keys/primers, available/evaluated counts, all first contradiction witnesses, source/GEN/Kalevala provenance and capacity/alias scope. Source text/characters are never repaired. No old module imports/CLIs, source fetch, game code, private/truth/scratch data, scorer/null/p-value/reviewer/freeze/map or historical word-pair credit.\n'''
 (out/'SCOPE_REGEN.md').write_text(note,encoding='utf-8',newline='\n')
 print(json.dumps({'stage':'finalize','status':status,'counts':summary['counts'],'inspection':inspection,'source':inputs['source']}))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
 p.add_argument('--stage',choices=('prepare','run','read','mark','finalize'),required=True);p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int,default=0);p.add_argument('--ids',nargs='*',default=[])
 a=p.parse_args();root=a.root.resolve();out=a.out.resolve()
 if a.stage=='prepare':prepare(root,out)
 elif a.stage=='run':run(root,out)
 elif a.stage=='read':read(out,a.start,a.stop)
 elif a.stage=='mark':mark(out,a.ids)
 else:finalize(out)
if __name__=='__main__':main()
