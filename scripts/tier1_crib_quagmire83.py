#!/usr/bin/env python3
"""Fixed keyword-output-book periodic83 known-plaintext attack; stdlib only."""
import argparse,collections,datetime,gzip,hashlib,json,re,unicodedata
from pathlib import Path
N=83
WORDS=('LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI')
ORDER=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS=(99,103,118,102,137,124,119,120,114)
GROUPS={'G24':{'names':('east1','west1','east2'),'capacity':24},'G20':{'names':('east4','west4','east5'),'capacity':20}}
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
EYE='data/derived/messages.json'
PA='results/tier1_crib_periodic_affine_20261011/'
BF='results/tier1_crib_beaufort_20261011/'
EXPECTED={REG:'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 SOC:'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 KOC:'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34',
 EYE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
 PA+'KEY_TRIAL_ROWS.md':'195e55a8a039429610754acbe20e3d2b3358259c9205ca5a9ccd1834d58ee4aa',
 PA+'generated/COMPLETE_CONSISTENT_KEYS.json':'ae517492ef7725fe11650a0acea47580512d681543ffdeaa5866e5a828b2858f'}
META=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','notes/CRIB_ATTACK_PLAN.md','data/research-map.json',REG,
 SOC,'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json','results/sourced_opening_cribs_20261011/INPUTS.json','results/sourced_opening_cribs_20261011/RESULT.json',
 KOC,'results/kalevala_opening_cribs_20261011/SOURCE_INSTANCES.json','results/kalevala_opening_cribs_20261011/INPUTS.json','results/kalevala_opening_cribs_20261011/RESULT.json',
 'scripts/tier1_crib_periodic_affine.py','scripts/tier1_crib_beaufort.py',PA+'RESULT.json',PA+'KEY_TRIAL_ROWS.md',PA+'generated/COMPLETE_CONSISTENT_KEYS.json',PA+'READ_COVERAGE.json',BF+'RESULT.json',BF+'KEY_TRIAL_ROWS.md')
RULE={'equation':'C=stableunique(word+P); y[t]=index_P(C[(index_P(p[t])+K[t modL]) mod83]); canonical observed y is literal label0..82',
 'key':'h[t]=index_C(P[y[t]])-index_P(p[t]) mod83; firstL residuals identify complete recurring K,then every remaining known position in every group member is checked;L1..10',
 'word':'exact8 unchanged NFC-uppercase words; unsupported word/crib characters or overlength are ineligible,never dropped/repaired',
 'framing':'c0metadata,c1event0,header15/bodyc16 clock15 carries; shared complete word/book/mask reset per original message',
 'aliases':'only complete83-map/frame same-P semantic equivalence; primitive DIVISOR period,not finite-prefix repeat; complete affine map allows exact prior superset preclusions',
 'reading':'only complete hits get all9 full/header15/body from-text reencryption and actual UTF8 reading; uncribbed substantive FI/EN is SIGNAL,fit/printability not evidence',
 'limits':'fixed Quagmire-II-style83 adaptation,no authoring/novelty/global-no-repeat/isomorph/mod101 claim; all9 exposed;0 historical supplied-word credit; no fit/scorer/null/pvalue/reviewer/freeze/map'}

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p,rel=None):
 b=Path(p).read_bytes();return {'path':rel or str(p),'bytes':len(b),'sha256':sha(b)}
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def gzsave(p,v):
 with Path(p).open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:z.write((json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n').encode())
def unique(s):return ''.join(dict.fromkeys(s))
def inverse(g):
 assert sorted(g)==list(range(N));out=[None]*N
 for i,y in enumerate(g):out[y]=i
 return out

def primitive(k):
 for d in range(1,len(k)+1):
  if len(k)%d==0 and all(k[i]==k[i%d] for i in range(len(k))):return list(k[:d])
 raise AssertionError('nonempty mask')
def affine_map(g):
 b=g[0];a=(g[1]-b)%N
 return {'a':a,'b':b} if a and all(g[x]==(a*x+b)%N for x in range(N)) else None

def book(chars,word):
 missing=sorted(set(word)-set(chars));cid='W%02d'%(WORDS.index(word)+1)
 row={'word_id':cid,'word':word,'word_UTF8_sha256':sha(word.encode()),'unsupported_word':missing}
 if missing:return dict(row,status='UNSUPPORTED_WORD',C=None,g=None,g_inverse=None,affine=None)
 c=unique(word+chars);assert len(c)==len(set(c))==N and set(c)==set(chars)
 g=[chars.index(ch) for ch in c]
 return dict(row,status='SUPPORTED',C=c,g=g,g_inverse=inverse(g),affine=affine_map(g))

def encode(p,g,key,start=0):return [g[(v+key[(start+t)%len(key)])%N] for t,v in enumerate(p)]
def decode(c,gi,key,start=0):return [(gi[v]-key[(start+t)%len(key)])%N for t,v in enumerate(c)]
def oracle_encode(text,chars,c,key,start=0):
 rows=[c[k:]+c[:k] for k in key]
 return [chars.index(rows[(start+t)%len(key)][chars.index(ch)]) for t,ch in enumerate(text)]
def recover(p,c,gi,L):
 residual=[(gi[y]-x)%N for x,y in zip(p,c)]
 key=[residual[t] if t<len(residual) else None for t in range(L)]
 holes=[t for t,v in enumerate(key) if v is None]
 bad=[t for t in range(L,len(p)) if residual[t]!=key[t%L]]
 witness=None if not bad else {'text_event':bad[0],'cipher_raw_index':bad[0]+1,'phase':bad[0]%L,
  'observed_residual':residual[bad[0]],'expected_mask':key[bad[0]%L],
  'observed_cipher':c[bad[0]],'known_plain_index':p[bad[0]]}
 return {'status':'CONTRADICTION' if bad else 'UNIDENTIFIED' if holes else 'CRIB_HIT','key':key,
  'primitive_key':primitive(key) if not holes else None,'phase_holes':holes,'first_witness':witness,'contradiction_events':bad,
  'identifying_count':min(L,len(p)),'post_checks_available':max(0,len(p)-L),'post_checks_evaluated':max(0,len(p)-L),
  'phase_observation_counts':[len(range(i,len(p),L)) for i in range(L)],'two_cycles':len(p)>=2*L}

def controls(alphas,specs):
 index={a['id']:a for a in alphas};gen={c['id']:c['text'] for c in specs if c['kind']=='GEN'}
 cases=(('P83-015','NOITA',[82],'G05'),('P83-016','V\u00c4IN\u00c4M\u00d6INEN',[0,27,82],'G02'),
  ('P83-025','KALEVALA',[2,19,0,82,7,31,45,3,70,11],'G05'),('P83-011','LOUHI',[0,82,13,13,5,27,8],'G02'))
 fixtures=[];counts=collections.Counter()
 for aid,word,key,cribid in cases:
  chars=index[aid]['characters'];b=book(chars,word);assert b['status']=='SUPPORTED'
  tail=' This is a Known control. \u00c5\u00c4\u00d6\u00e5\u00e4\u00f6.'
  if set('0123456789')<=set(chars):tail+=' 0123456789.'
  text=gen[cribid]+tail;assert set(text)<=set(chars)
  p=[chars.index(ch) for ch in text];c=encode(p,b['g'],key)
  assert c==oracle_encode(text,chars,b['C'],key)
  assert decode(c,b['g_inverse'],key)==p
  derived=recover(p[:len(gen[cribid])],c[:len(gen[cribid])],b['g_inverse'],len(key))
  assert derived['status']=='CRIB_HIT' and derived['key']==key
  output=''.join(chars[v] for v in decode(c,b['g_inverse'],derived['key']))
  parsed=[chars.index(ch) for ch in output];assert output==text and encode(parsed,b['g'],key)==c
  assert encode(parsed[15:],b['g'],key,15)==c[15:] and decode(c[15:],b['g_inverse'],key,15)==p[15:]
  assert oracle_encode(text[15:],chars,b['C'],key,15)==c[15:]
  corrupt=list(c);t=len(key);corrupt[t]=(corrupt[t]+1)%N
  assert recover(p[:len(gen[cribid])],corrupt[:len(gen[cribid])],b['g_inverse'],len(key))['status']=='CONTRADICTION'
  for n in (0,1,2,14,15,16,17,20,21,31,82,83,84):
   x=[(19*i+7)%N for i in range(n)];y=encode(x,b['g'],key)
   assert decode(y,b['g_inverse'],key)==x
   literal=''.join(chars[v] for v in x);assert y==oracle_encode(literal,chars,b['C'],key)
   counts['empty_short_header_end_roundtrips']+=1
  for r in range(N):
   y=encode([r],b['g'],key);assert decode(y,b['g_inverse'],key)==[r]
   counts['all83_lookup_inverse_choices']+=1
  fixtures.append({'alphabet_id':aid,'word':word,'key':key,'crib_id':cribid,'known_crib':gen[cribid],
   'plaintext':text,'ciphertext':c,'C':b['C'],'key_exact':True,'full_plaintext_exact':True,'ordinary_full_body':True})
  counts['fresh_exact_complete_key_and_fulltext_controls']+=1;counts['corruption_controls']+=1;counts['ordinary_full_body_checks']+=2
 # Complete substitution semantics/periods, unknown phase boundary, affine detection.
 assert primitive([1,2,1])==[1,2,1] and primitive([1,2,1,2])==[1,2]
 g=list(range(N));gi=inverse(g);x=list(range(40))
 assert encode(x,g,[1,2,1,2])==encode(x,g,[1,2])
 rotated=g[11:]+g[:11]
 assert encode(x,g,[5,8])==encode(x,rotated,[(5-11)%N,(8-11)%N])
 assert recover([0,1],[2,3],gi,3)['status']=='UNIDENTIFIED'
 assert recover([0]*13,[5]*13,gi,10)['status']=='CRIB_HIT' # fewer than2 cycles, all phases identified
 assert affine_map([(7*i+19)%N for i in range(N)])=={'a':7,'b':19}
 nonlinear=list(g);nonlinear[1],nonlinear[2]=nonlinear[2],nonlinear[1];assert affine_map(nonlinear)is None
 assert encode([1,1],g,[2])==[3,3]
 counts['semantic_alias_divisor_affine_boundary_fixtures']=7
 counts['no_repeat_not_guaranteed_witness']=1
 return {'status':'PASS','fresh_exact_keys_fulltexts':4,'counters':dict(counts),'fixtures':fixtures,
  'scope':'Supplied synthetic complete keys,independent table encoder and inverse; no fitted solver/blind claim. c0excluded;header15 clock carried.'}

def sources(root):
 pins=[]
 for rel in META:
  item=pin(root/rel,rel)
  if rel in EXPECTED:assert item['sha256']==EXPECTED[rel],rel
  pins.append(item)
 alphas=load(root/REG)['alphabets'];assert isinstance(alphas,list) and len(alphas)==29
 for a in alphas:
  assert isinstance(a['characters'],str) and len(a['characters'])==len(set(a['characters']))==N
  assert a['codepoints']==['U+%04X'%ord(ch) for ch in a['characters']]
  assert sha(a['characters'].encode())==a['UTF8_sha256']
 specs=[];soc=load(root/SOC)['cribs'];assert isinstance(soc,list) and len(soc)==38
 for s in soc:
  assert len(s['text'])==s['length_codepoints'] and sha(s['text'].encode())==s['UTF8_sha256']
  for gid in GROUPS:specs.append(dict(id=s['id'],kind='SOC',group=gid,text=s['text'],source_instances=s['source_instance_ids'],packet=SOC,UTF8_sha256=s['UTF8_sha256']))
 gen=[]
 for no,line in enumerate((root/'notes/CRIB_ATTACK_PLAN.md').read_text(encoding='utf-8-sig').splitlines(),1):
  m=re.match(r'^\| (G\d{2}) \| ([^|]+) \| ([^|]+) \| (\d+) \| GENERATED GUESS \|$',line)
  if m:
   cid,kind,text,n=m.groups();assert len(text)==int(n) and ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper()).split())==text
   gen.append(dict(id=cid,kind='GEN',text=text,source_note='notes/CRIB_ATTACK_PLAN.md',source_line=no,case='unchanged GENERATED GUESS',UTF8_sha256=sha(text.encode())))
 assert len(gen)==8
 for s in gen:
  for gid in GROUPS:specs.append(dict(s,group=gid))
 koc=load(root/KOC)['cribs'];assert isinstance(koc,list) and len(koc)==288
 for s in koc:
  assert s['group'] in GROUPS and s['capacity']==GROUPS[s['group']]['capacity']
  assert len(s['text'])==s['length_codepoints'] and sha(s['text'].encode())==s['UTF8_sha256']
  specs.append(dict(id=s['id'],kind='KOC',group=s['group'],text=s['text'],source_instances=s['source_instance_ids'],case=s['case_aliases'],packet=KOC,
   UTF8_sha256=s['UTF8_sha256'],declared_eligible=s['eligible_alphabet_ids']))
 assert len(specs)==380 and min(len(s['text']) for s in specs)==13
 seen={}
 for s in specs:
  identity=s['group'],s['text'];s['source_alias_of']=seen.get(identity)
  if identity not in seen:seen[identity]=s['id']+'/'+s['group']
 return alphas,specs,pins

def old_audit(root):
 statuses={};keys={}
 for line in (root/(PA+'KEY_TRIAL_ROWS.md')).read_text(encoding='utf-8-sig').splitlines():
  m=re.match(r'^\| (P83-\d{3}/[^/|]+/G(?:24|20)) \| ([NUHST]{10}) \|',line)
  if m:statuses[m[1]]=m[2]
 assert len(statuses)==2668
 for key in load(root/(PA+'generated/COMPLETE_CONSISTENT_KEYS.json')):
  for origin in key['origins']:keys[origin['tuple_id']]={'old_key_id':key['id'],'key':origin['actual_key']}
 assert len(keys)==104
 assert load(root/(PA+'READ_COVERAGE.json'))['reading']['unread']==0
 bf=load(root/(BF+'RESULT.json'))['family_counts']['reciprocal_periodic']
 assert bf['actual_executed_tuples']==bf['CONTRADICTION'] and bf.get('CRIB_HIT',0)==0
 assert bf['nominal_attempts']==bf['CAPACITY_SKIP']+bf['PRIOR_PRECLUDED']+bf['CONTRADICTION']
 return {'affine_statuses':statuses,'affine_complete_keys':keys,'reciprocal_periodic_all_eligible_closed':True,
  'scope':'Exact same P/source/group/L/frame only; affine proof used only if complete83 book map is affine. H keys were read historically,not new trials.'}

def prior(a,s,b,L,audit):
 if b['affine'] is None:return None
 af=b['affine'];wid=a['id']+'/'+s['id']+'/'+s['group'];tid=wid+'/L'+str(L)
 if s['kind']=='KOC':
  if af['a']==82:return {'status':'PRIOR_PRECLUDED','reason':'AFFINE_BOOK_RECIPROCAL_PERIODIC_ALIAS','old_summary':BF+'RESULT.json/family_counts/reciprocal_periodic'}
  return None
 status=audit['affine_statuses'][wid][L-1]
 if status=='N':return {'status':'PRIOR_PRECLUDED','reason':'COMPLETE_AFFINE_BOOK_SUPERFAMILY_CONTRADICTION','old_tuple':tid}
 if status=='H':
  old=audit['affine_complete_keys'][tid]
  if any(v[0]!=af['a'] for v in old['key']):return {'status':'PRIOR_PRECLUDED','reason':'UNIQUE_AFFINE_MULTIPLIER_MISMATCH','old_tuple':tid,'old_key':old}
  k=[((offset-af['b'])*pow(af['a'],-1,N))%N for slope,offset in old['key']]
  return {'status':'PRIOR_EXACT_READ','reason':'COMPLETE_AFFINE_TRANSDUCER_OLD_READ','old_tuple':tid,'old_key':old,'equivalent_quagmire_key':k}
 assert status=='U',(wid,L,status)
 if af['a']==82:return {'status':'PRIOR_PRECLUDED','reason':'AFFINE_BOOK_RECIPROCAL_PERIODIC_ALIAS','old_summary':BF+'RESULT.json/family_counts/reciprocal_periodic'}
 return None

def columnar(chars,word):
 w=unique(word);t=unique(word+chars);width=len(w)
 return ''.join(t[i] for col in sorted(range(width),key=lambda i:chars.index(w[i])) for i in range(col,len(t),width))

def books(alphas):
 rows=[];audit={'supported_books':0,'unsupported_books':0,'affine_books':[],'word_book_rotation_aliases':[],
  'gromark_book_rotation_only_matches':[],'gromark_scope':'Book rotation alone is NOT a model alias. If a complete hit has such a relation, the entire periodic mask plus rotation must satisfy k[t]=k[t-5]+k[t-4] for EVERY phase,not only the crib prefix. No unexecuted Gromark negative imported.'}
 for a in alphas:
  representatives=[];local=[]
  for word in WORDS:
   assert unicodedata.normalize('NFC',word.upper())==word
   b=dict(book(a['characters'],word),alphabet_id=a['id']);b['book_id']=a['id']+'/'+b['word_id'];b['book_alias_of']=None
   if b['status']=='UNSUPPORTED_WORD':audit['unsupported_books']+=1;rows.append(b);continue
   audit['supported_books']+=1
   if b['affine']:audit['affine_books'].append({'book_id':b['book_id'],'affine':b['affine']})
   for rep in representatives:
    h=rep['g'].index(b['g'][0])
    if all(b['g'][x]==rep['g'][(x+h)%N] for x in range(N)):
     b['book_alias_of']=rep['book_id'];b['book_rotation']=h
     audit['word_book_rotation_aliases'].append({'book_id':b['book_id'],'representative':rep['book_id'],'rotation':h,'mask_relation':'K_alias=K_rep-rotation mod83'})
     break
   if b['book_alias_of'] is None:representatives.append(b)
   rows.append(b);local.append(b)
  # Same fixed P and same8-word columnar constructions; metadata only,not new ciphertext trials.
  for b in local:
   for word in WORDS:
    if set(word)-set(a['characters']):continue
    c=columnar(a['characters'],word);h=c.index(b['C'][0])
    if all(b['C'][i]==c[(i+h)%N] for i in range(N)):
     audit['gromark_book_rotation_only_matches'].append({'quagmire_book':b['book_id'],'gromark_word':word,'rotation':h})
 return rows,audit

def capacity(a,s,b):
 missing=sorted(set(s['text'])-set(a['characters']));too_long=len(s['text'])>GROUPS[s['group']]['capacity']
 if s['kind']=='KOC':assert (not missing)==(a['id'] in s['declared_eligible'])
 return b['status']=='UNSUPPORTED_WORD' or bool(missing) or too_long,missing,too_long

def prepare(root,out):
 alphas,specs,pins=sources(root);bk,book_audit=books(alphas);previous=old_audit(root);control=controls(alphas,specs)
 if out.exists() and any(out.iterdir()):raise ValueError('Use a fresh --out; historical outputs protected')
 out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir()
 snapshot=Path(__file__).read_bytes();(out/'generated/EXECUTED_SOURCE.py').write_bytes(snapshot)
 source=pin(Path(__file__),'scripts/tier1_crib_quagmire83.py');source['canonical_LF_sha256']=sha(snapshot.replace(b'\r\n',b'\n'))
 save(out/'CONTROLS.json',control);save(out/'generated/SOURCE_MENU.json',{'rule':RULE,'alphabets':alphas,'specs':specs,'books':bk})
 save(out/'generated/PRIOR_AUDIT.json',previous)
 counts=collections.Counter();byword=collections.defaultdict(collections.Counter);bykind=collections.defaultdict(collections.Counter);byalpha=collections.defaultdict(collections.Counter)
 for a in alphas:
  for b in (v for v in bk if v['alphabet_id']==a['id']):
   for s in specs:
    ineligible,missing,over=capacity(a,s,b)
    for L in range(1,11):
     counts['nominal']+=1
     if ineligible:status='CAPACITY_SKIP'
     elif b['book_alias_of']:status='BOOK_ALIAS'
     elif s['source_alias_of']:status='SOURCE_ALIAS'
     else:
      p=prior(a,s,b,L,previous);status=p['status'] if p else 'READY_ACTUAL'
     counts[status]+=1;byword[b['word']][status]+=1;bykind[s['kind']][status]+=1;byalpha[a['id']][status]+=1
 inputs={'schema':'quagmire83_crib_screen_v1','status':'CONTROLS_PASS_BEFORE_EYE_ACCESS','date':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'rule':RULE,'literal_words':list(WORDS),'source':source,'executed_snapshot':pin(out/'generated/EXECUTED_SOURCE.py','generated/EXECUTED_SOURCE.py'),
  'metadata_inputs':pins,'conditional_eye':{'path':EYE,'sha256':EXPECTED[EYE],'guard':'run stage only after own controls/source snapshot PASS'},
  'control_pin':pin(out/'CONTROLS.json','CONTROLS.json'),'book_alias_affine_audit':book_audit,'preinput_counts':dict(counts),
  'preinput_by_word':{k:dict(v) for k,v in byword.items()},'preinput_by_source':{k:dict(v) for k,v in bykind.items()},'preinput_by_alphabet':{k:dict(v) for k,v in byalpha.items()},
  'whole_crib_minimum':min(len(s['text']) for s in specs),'mask_lengths':list(range(1,11)),'actual_post_checks':'At least3 beyond identification for eligible shortest13/L10; every phase observed. Fewer than2cycles is not UNIDENTIFIED.',
  'dependencies':'Python standard library; exact cached metadata packets; no source fetch/download/game/old code execution',
  'scope':'All9 already exposed,no blind claim. No new supplied-word inventory or private/protected files. Only owned script and results/tier1_crib_quagmire83_20261011/** writes.'}
 save(out/'INPUTS.json',inputs)
 print(json.dumps({'stage':'prepare','source':source,'controls':control['counters'],'book_audit':book_audit,'counts':dict(counts),'by_source':inputs['preinput_by_source']},ensure_ascii=False))

def guard(out):
 inputs=load(out/'INPUTS.json');assert inputs['status']=='CONTROLS_PASS_BEFORE_EYE_ACCESS'
 assert Path(__file__).read_bytes()==(out/'generated/EXECUTED_SOURCE.py').read_bytes()
 assert sha(Path(__file__).read_bytes())==inputs['source']['sha256']
 assert pin(out/'CONTROLS.json')['sha256']==inputs['control_pin']['sha256'] and load(out/'CONTROLS.json')['status']=='PASS'
 return inputs

def eye(root,out):
 p=pin(root/EYE,EYE);assert p['sha256']==EXPECTED[EYE]
 data=load(root/EYE);assert isinstance(data,dict) and isinstance(data['messages'],dict) and list(data['messages'])==list(ORDER)
 msgs={}
 for name,length in zip(ORDER,LENGTHS):
  x=data['messages'][name];assert isinstance(x,dict) and isinstance(x['values'],list)
  values=x['values'];assert len(values)==length and all(type(v)is int and 0<=v<N for v in values)
  msgs[name]=values
 assert set(sum(msgs.values(),[]))==set(range(N))
 for g in GROUPS.values():assert all(msgs[n][1:1+g['capacity']]==msgs[g['names'][0]][1:1+g['capacity']] for n in g['names'])
 save(out/'generated/INPUT_ACCESS.json',{'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Eye_pin':p,
  'source_before_candidates':pin(Path(__file__)),'controls':'PASS','literal_order':ORDER,'identity_support':list(range(N))})
 return msgs,p

def run(root,out):
 inputs=guard(out);path=out/'generated/ATTEMPTS.jsonl.gz'
 if path.exists():raise ValueError('Actual run already exists; historical overwrite refused')
 menu=load(out/'generated/SOURCE_MENU.json');previous=load(out/'generated/PRIOR_AUDIT.json');messages,eye_pin=eye(root,out)
 counts=collections.Counter();byword=collections.defaultdict(collections.Counter);bykind=collections.defaultdict(collections.Counter);byalpha=collections.defaultdict(collections.Counter)
 def add(b,s,k,v=1):
  counts[k]+=v;byword[b['word']][k]+=v;bykind[s['kind']][k]+=v;byalpha[b['alphabet_id']][k]+=v
 windows={};hits={}
 with path.open('wb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as z:
   for a in menu['alphabets']:
    chars=a['characters']
    for b in (v for v in menu['books'] if v['alphabet_id']==a['id']):
     for s in menu['specs']:
      gid=s['group'];g=GROUPS[gid];wid=a['id']+'/'+s['id']+'/'+gid
      ineligible,missing,too_long=capacity(a,s,b)
      if wid not in windows:
       plain=[chars.index(ch) for ch in s['text']] if not missing and not too_long else None
       windows[wid]={'id':wid,'alphabet_id':a['id'],'source':s,'plain_indices':plain,'missing_crib':missing,'overlength':too_long,
        'capacity':g['capacity'],'members':g['names'],'literal_cipher_by_member':None if plain is None else {n:messages[n][1:1+len(plain)] for n in g['names']}}
      w=windows[wid]
      for L in range(1,11):
       add(b,s,'nominal_attempts')
       row={'tuple_id':b['book_id']+'/'+s['id']+'/'+gid+'/L'+str(L),'alphabet_id':a['id'],'word_id':b['word_id'],'word':b['word'],
        'book_id':b['book_id'],'window_id':wid,'source_id':s['id'],'source_kind':s['kind'],'group':gid,'L':L,
        'assumptions':'INPUTS.json.rule + generated/SOURCE_MENU.json books/source + generated/WINDOWS.json',
        'execution_count':0,'key':None,'first_witness':None}
       if ineligible:
        row.update(status='CAPACITY_SKIP',missing_word=b['unsupported_word'],missing_crib=missing,overlength=too_long)
       elif b['book_alias_of']:
        row.update(status='BOOK_ALIAS',alias_of=b['book_alias_of']+'/'+s['id']+'/'+gid+'/L'+str(L),book_rotation=b['book_rotation'])
       elif s['source_alias_of']:
        row.update(status='SOURCE_ALIAS',alias_of=b['book_id']+'/'+s['source_alias_of']+'/L'+str(L))
       else:
        disposition=prior(a,s,b,L,previous)
        if disposition:row.update(disposition)
        else:
         derived={n:recover(w['plain_indices'],w['literal_cipher_by_member'][n],b['g_inverse'],L) for n in g['names']}
         first=derived[g['names'][0]];assert all(v['key']==first['key'] for v in derived.values())
         row.update(first,member_derivations=derived,execution_count=1)
         add(b,s,'actual_executed_tuples');add(b,s,'member_key_derivations',3)
         add(b,s,'post_checks_available',3*first['post_checks_available']);add(b,s,'post_checks_evaluated',3*first['post_checks_evaluated'])
         add(b,s,'identifying_slots_evaluated',3*first['identifying_count']);add(b,s,'available_whole_crib_coordinates',3*len(w['plain_indices']))
         add(b,s,'fewer_than_two_cycles',int(not first['two_cycles']))
         if first['status']=='CRIB_HIT':
          k=first['primitive_key']
          semantic=primitive([tuple(b['g'][(p+shift)%N] for p in range(N)) for shift in k])
          stamp=(chars,tuple(semantic))
          if stamp not in hits:
           hits[stamp]={'candidate_id':'Q83KEY%04d'%(len(hits)+1),'alphabet_id':a['id'],'P':chars,'word':b['word'],'book_id':b['book_id'],
            'C':b['C'],'g':b['g'],'g_inverse':b['g_inverse'],'key':k,'primitive_period':len(semantic),'semantic_phase_maps':semantic,'origins':[]}
          hits[stamp]['origins'].append({'tuple_id':row['tuple_id'],'word':b['word'],'L':L,'key':first['key'],'source_id':s['id'],'kind':s['kind'],'group':gid})
          row['candidate_id']=hits[stamp]['candidate_id']
       add(b,s,row['status']);z.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode())
 save(out/'generated/WINDOWS.json',{'rule':RULE,'windows':list(windows.values())})
 candidates=[]
 for hit in hits.values():
  outputs=[];chars=hit['P'];key=hit['key'];g=hit['g'];gi=hit['g_inverse']
  for name in ORDER:
   c=messages[name][1:];p=decode(c,gi,key);text=''.join(chars[v] for v in p);parsed=[chars.index(ch) for ch in text]
   full=encode(parsed,g,key)==c;header=encode(parsed[:15],g,key)==c[:15];body=encode(parsed[15:],g,key,15)==c[15:]
   wire=encode(p,g,key)==c;assert full and header and body and wire
   assert oracle_encode(text,chars,hit['C'],key)==c and decode(c[15:],gi,key,15)==p[15:]
   outputs.append({'message':name,'metadata_c0':messages[name][0],'full':text,'header15':text[:15],'body':text[15:],
    'plain_indices':p,'ordinary_full':full,'ordinary_header':header,'ordinary_context_body':body,'numerical_wire':wire,
    'unknown_slots':0,'reading_status':'COMPUTED_UNREAD'})
  hit['gromark_complete_transducer_matches']=[]
  for relation in inputs['book_alias_affine_audit']['gromark_book_rotation_only_matches']:
   if relation['quagmire_book']!=hit['book_id']:continue
   kg=[(v+relation['rotation'])%N for v in key];L=len(kg)
   if all(kg[t]==(kg[(t-5)%L]+kg[(t-4)%L])%N for t in range(L)):
    hit['gromark_complete_transducer_matches'].append(dict(relation,entire_periodic_mask=kg))
  candidates.append(dict(hit,outputs=outputs,reading_status='COMPUTED_UNREAD'))
 counts['unique_complete_semantic_keys']=len(candidates);counts['all9_decodings']=9*len(candidates)
 counts['ordinary_full_checks']=counts['ordinary_header_checks']=counts['ordinary_context_body_checks']=counts['wire_checks']=9*len(candidates)
 counts['decoded_full_slots']=sum(len(v['full']) for c in candidates for v in c['outputs']);counts['historical_supplied_word_credit']=0
 save(out/'generated/CANDIDATES.json',{'status':'COMPUTED_UNREAD' if candidates else 'NO COMPLETE CANDIDATES','candidates':candidates})
 save(out/'generated/RUN_COUNTS.json',{'counts':dict(counts),'by_word':{k:dict(v) for k,v in byword.items()},'by_source':{k:dict(v) for k,v in bykind.items()},
  'by_alphabet':{k:dict(v) for k,v in byalpha.items()},'Eye_pin':eye_pin})
 save(out/'generated/INSPECTION.json',{'status':'COMPUTED_UNREAD' if candidates else 'NO CANDIDATE TEXT','read_ids':[],'read_outputs':0,
  'unread_ids':[v['candidate_id'] for v in candidates],'coherent_passages':0})
 guard(out);print(json.dumps({'stage':'run','counts':dict(counts),'by_word':{k:dict(v) for k,v in byword.items()},'by_source':{k:dict(v) for k,v in bykind.items()}},ensure_ascii=False))

def read(out,start,stop):
 guard(out);cs=load(out/'generated/CANDIDATES.json')['candidates'];assert 0<=start<=stop<=len(cs)
 for c in cs[start:stop]:
  print(c['candidate_id'],c['alphabet_id'],c['word'],'KEY',c['key'],'ORIGINS',json.dumps(c['origins'],ensure_ascii=False))
  for v in c['outputs']:
   print(v['message'],'FULL',json.dumps(v['full'],ensure_ascii=False))
   print('HEADER15',json.dumps(v['header15'],ensure_ascii=False),'BODY',json.dumps(v['body'],ensure_ascii=False))
def mark(out,ids):
 guard(out);cs=load(out/'generated/CANDIDATES.json')['candidates'];known={v['candidate_id'] for v in cs};assert set(ids)<=known
 d=load(out/'generated/INSPECTION.json');d['read_ids']=sorted(set(d['read_ids'])|set(ids));d['read_outputs']=9*len(d['read_ids']);d['unread_ids']=sorted(known-set(d['read_ids']))
 d['status']='ALL ACTUALLY READ' if not d['unread_ids'] else 'PARTIALLY READ';d['claim']='Marked only after actual full/header15/body reading with all characters retained.'
 save(out/'generated/INSPECTION.json',d)

def finalize(out):
 inputs=guard(out);summary=load(out/'generated/RUN_COUNTS.json');inspection=load(out/'generated/INSPECTION.json')
 status='UNCLEAR' if inspection['unread_ids'] or summary['counts'].get('UNIDENTIFIED',0) else 'NOTHING'
 result={'schema':'quagmire83_crib_result_v1','status':status,'rule':RULE,'counts':summary['counts'],'by_word':summary['by_word'],
  'by_source':summary['by_source'],'by_alphabet':summary['by_alphabet'],'inspection':inspection,'book_alias_affine_audit':inputs['book_alias_affine_audit'],
  'source':inputs['source'],'source_snapshot_unchanged':True,'post_Eye_source_changes':0,'controls':'PASS,four exact complete masks/fulltexts recovered from cribs',
  'Eye_pin':summary['Eye_pin'],'generated_manifest':[pin(p,'generated/'+p.name) for p in sorted((out/'generated').iterdir()) if p.is_file()],
  'regeneration':'SCOPE_REGEN.md','limits':[RULE['limits'],'Exact ordinal P/book/mask/frame only,not general Quagmire or cipher-family exclusion.',
   'Shared openings duplicate supplied constraints. Crib compatibility is not independent plaintext confirmation.',
   'All phases observed identifies a complete mask even with fewer than2cycles. Phase holes never guessed.',
   'Current English source not authenticated October2020 wording; Kalevala selected editions/openings not developer evidence.',
   'Only full83 same-P semantic maps/frame are aliases; different P orders never inferred equivalent from finite crib text.',
   'Prior capacity/preclusions/aliases have zero execution. Computed unread candidates remain UNCLEAR.']}
 save(out/'RESULT.json',result);save(out/'READING.json',inspection)
 lines=['# Fixed-book Quagmire83 exact trial summary','',
  'All literal words retained. Detailed tuple/book/phase-key/first-witness/member check counts are in manifest-pinned generated/ATTEMPTS.jsonl.gz; source and literal constraints link through generated/SOURCE_MENU.json and generated/WINDOWS.json. Prior dispositions/aliases execute0.',
  '', '| Word | Nominal | Capacity | Prior precluded | Book/source aliases | New executed | Contradiction | Unidentified | Crib hits |',
  '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
 for word,v in summary['by_word'].items():
  vals=[v.get('nominal_attempts',0),v.get('CAPACITY_SKIP',0),v.get('PRIOR_PRECLUDED',0),v.get('BOOK_ALIAS',0)+v.get('SOURCE_ALIAS',0),v.get('actual_executed_tuples',0),v.get('CONTRADICTION',0),v.get('UNIDENTIFIED',0),v.get('CRIB_HIT',0)]
  lines.append('| '+word+' | '+' | '.join(map(str,vals))+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 cmds=['python scripts/tier1_crib_quagmire83.py --root . --out results/FRESH_REGEN_QUAGMIRE83 --stage '+s for s in ('prepare','run','finalize')]
 note='''# Scope and portable regeneration\n\nFixed P83 registry/8 unchanged NFC-uppercase words only. C=stableunique(word+P), canonical y=index_P(C[(p+K[t modL])mod83]). FirstL inverse-book residuals identify every recurring K phase; every remaining known slot in all3members is checked. L1..10. Unsupported word/crib or overlong whole prefix is ineligible; nothing stripped/repaired. c0metadata,c1event0,header15/bodyc16 clock15 carries common mask/reset.\n\nFresh portable commands (never overwrite historical package):\n\n```\n'''+ '\n'.join(cmds)+'''\n```\n\nIf complete hits exist, after run actually inspect all9 full/header15/body strings in bounded batches with `--stage read --start I --stop J`, explicit UTF8 console, then mark only read IDs with `--stage mark --ids Q83KEY0001 ...`, and finalize. Do not automatically credit unseen outputs.\n\nPrimitive DIVISOR period of complete83 semantic phase maps and the exact ordered P/framing define candidate aliases. Keyword/book identities are retained even if aliases. Whole-book affine detection checks all83 g(x)=index_P(C[x]); only then can old periodic-affine contradiction/key coefficients preclude this restriction. A complete a82 book is a reciprocal-periodic key-renaming alias. Never transfer a negative across different P/source/frame. Gromark columnar books are constructed only from same8words/P for metadata comparison: rotation alone is not a cipher alias; the entire shifted periodic mask must satisfy its lag5/4 recurrence in every phase,not just a short prefix. No unexecuted Gromark exclusion is imported.\n\nRESULT.generated_manifest pins package-relative RAW SHA256/bytes; gzip uses mtime0 and raw-only hashes. INPUTS pins exact dependencies and executed source snapshot. No old CLI/module import/execution, source fetch, corpus/private/truth/scratch, broad search, fitted key, scoring/null/pvalue/freeze/reviewer/map or historical word credit. All9 already exposed. A fit, printability or ordinary from-text re-encryption alone is not readable plaintext or Noita authoring evidence. Source is unchanged after Eye access.\n'''
 (out/'SCOPE_REGEN.md').write_text(note,encoding='utf-8',newline='\n')
 print(json.dumps({'stage':'finalize','status':status,'counts':summary['counts'],'inspection':inspection,'source':inputs['source']},ensure_ascii=False))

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
