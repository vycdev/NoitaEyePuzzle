#!/usr/bin/env python3
"""Fixed cubic coordinate wheel83. Deterministic Tier1 crib attack, exact allowlists.
No historical-code imports/execution, fitted solver, scorer or source fetch.
"""
import argparse, ast, gzip, hashlib, json, math, platform, time
from collections import Counter, defaultdict
from pathlib import Path

SOURCE='scripts/tier1_crib_cubic_wheel83.py'
OWN='results/tier1_crib_cubic_wheel83_20261012'
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
ADD='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
CASE='results/sentence_case_opening_cribs_20261011/GUESSES.json'
GRM='results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json'
OLD='scripts/tier1_crib_keyword_affine_wheel.py'
OLD_RESULT='results/tier1_crib_keyword_affine_wheel_20261011/RESULT.json'
OLD_ROWS='results/tier1_crib_keyword_affine_wheel_20261011/KEY_TRIAL_ROWS.md'
PARENT_RESULT='results/tier1_crib_coordinate_cycles_20261011/RESULT.json'
PARENT_ROWS='results/tier1_crib_coordinate_cycles_20261011/KEY_TRIAL_ROWS.md'
EYE='data/derived/messages.json'
SOURCES=[REG,ADD,SOC,KOC,CASE,GRM,OLD,OLD_RESULT,OLD_ROWS,PARENT_RESULT,PARENT_ROWS]
CONTEXT=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md']
IDS=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
EYE_PIN={'bytes':834847,'sha256':'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
GROUPS={'G24':{'members':['east1','west1','east2'],'cap':23,'old':'A'},
 'G20':{'members':['east4','west4','east5'],'cap':19,'old':'B'}}
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYVÄÄ PÄIVÄÄ, ETSIJÄ'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILMÄN SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
FRAME={'direction':'canonical forward','c0':'preserved metadata','c1':'observed initial state, not text',
 'first_text':'c2 event0','header':'c2..c15,14 text slots','body':'c16 onward, carried observed c15, no reset',
 'reset':'same complete a,b at each message observed c1','tail':'one character per edge, no padding/drop'}
RULE='p[t]=a*(R(c[t+2])-R(c[t+1]))+b mod83; R(c)=c^3, inverse q^55; a1..82,b0..82.'

def pin(path):
 b=path.read_bytes(); return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def text(path,value): path.write_bytes(value.replace('\r\n','\n').encode('utf-8'))
def dump(path,value): text(path,json.dumps(value,ensure_ascii=True,indent=2)+'\n')
def load(path): return json.loads(path.read_text(encoding='utf-8'))
def R(c): return pow(c,3,83)
def RI(q): return pow(q,55,83)
def labels(xs):
 if any(type(x) is not int or not 0<=x<83 for x in xs): raise ValueError('rank/label out of0..82')
def key(a,b):
 if type(a) is not int or type(b) is not int or not 1<=a<83 or not 0<=b<83: raise ValueError('key out of range')
def encode(p,a,b,initial):
 key(a,b); labels(p+[initial]); state=R(initial); out=[initial]; ai=pow(a,-1,83)
 for x in p:
  state=(state+(x-b)*ai)%83; out.append(RI(state))
 return out
def decode(trace,a,b):
 key(a,b); labels(trace)
 if not trace: raise ValueError('initial state required')
 return [(a*(R(v)-R(u))+b)%83 for u,v in zip(trace,trace[1:])]
def gaps(trace):
 labels(trace); assert trace
 return [(R(v)-R(u))%83 for u,v in zip(trace,trace[1:])]
def derive(p,trace):
 labels(p); assert len(trace)==len(p)+1 and trace; d=gaps(trace)
 row={'rank':0 if not p else 1,'a':None,'b':None,'gaps':d,'basis':[],
 'events_available':len(p),'events_evaluated':len(p),'first_failure':None}
 pivot=next((j for j in range(1,len(d)) if d[j]!=d[0]),None) if d else None
 if pivot is None:
  bad=next((j for j in range(1,len(p)) if p[j]!=p[0]),None) if p else None
  if bad is None: row.update(state='UNIDENTIFIED',free_a=1,free_b=0 if p else 1,
   constraint='b=p0-a*d0,a1..82' if p else 'a1..82,b0..82 unconstrained',p0=p[0] if p else None,d0=d[0] if p else None)
  else: row.update(state='CONTRADICTION_CONSTANT_GAP',first_failure={'phase':bad,'same_gap':d[0],'required_p':p[0],'observed_p':p[bad]})
  return row
 a=(p[pivot]-p[0])*pow((d[pivot]-d[0])%83,-1,83)%83; b=(p[0]-a*d[0])%83
 bad=[{'phase':i,'gap':g,'predicted_p':(a*g+b)%83,'observed_p':x} for i,(x,g) in enumerate(zip(p,d)) if (a*g+b)%83!=x]
 row.update(rank=2,a=a,b=b,basis=[0,pivot],basis_gaps=[d[0],d[pivot]],basis_p=[p[0],p[pivot]],
 a_zero=not bool(a),constraints_matching=len(p)-len(bad),postbasis_available=len(p)-2,postbasis_evaluated=len(p)-2,
 first_failure=bad[0] if bad else None)
 row['state']='A_ZERO_NONINVERTIBLE' if not a else 'CONTRADICTION' if bad else 'CRIB_HIT'
 return row
def body(p,a,b,initial):
 header=encode(p[:14],a,b,initial); return encode(p[14:],a,b,header[-1])[1:]
def oracle(p,a,b,initial):
 cubes=[(c*c*c)%83 for c in range(83)]; inverse={q:c for c,q in enumerate(cubes)}
 return [initial]+[inverse[(cubes[initial]+pow(a,81,83)*(sum(p[:k])-k*b))%83] for k in range(1,len(p)+1)]
def gap_equivalence(new,old):
 assert len(new)==len(old)
 if not new: return None
 pivot=next((j for j in range(1,len(old)) if old[j]!=old[0]),None)
 if pivot is None:
  return {'scale':1,'shift':(new[0]-old[0])%83,'basis':[],'constant_vectors':True} if len(set(new))==1 else None
 s=(new[pivot]-new[0])*pow((old[pivot]-old[0])%83,-1,83)%83
 if not s: return None
 k=(new[0]-s*old[0])%83
 return {'scale':s,'shift':k,'basis':[0,pivot],'constant_vectors':False} if all(n==(s*o+k)%83 for n,o in zip(new,old)) else None

def controls(P):
 checks=[]; fixtures=[]
 def ok(name,cond,details=None):
  assert cond,name; checks.append({'name':name,'PASS':True,'details':details})
 cubes=[c*c*c%83 for c in range(83)]
 ok('fixed exponent inverse',math.gcd(3,82)==1 and 3*55%82==1)
 ok('all83 independent cube/inverse',len(set(cubes))==83 and all(R(c)==cubes[c] and RI(cubes[c])==c and R(RI(c))==c and RI(c)==cubes.index(c) for c in range(83)))
 ok('all82 scalar inverses',all(pow(a,-1,83)==pow(a,81,83) for a in range(1,83)))
 cases=[(7,82,0,'Welcome, traveller. This fresh control carries its header.'),
 (82,81,66,'TERVETULOA MATKAAJA. TAMA KONTROLLI SAILYTTAA OTSIKON.'),
 (3,2,82,'Hyvää päivää, etsijä! Tämä kontrolli kantaa otsikon.'),
 (23,1,17,'A MESSAGE FOR YOU: exact body carry and final symbols survive.')]
 for j,(a,b,initial,plaintext) in enumerate(cases):
  assert set(plaintext)<=set(P); p=[P.index(ch) for ch in plaintext]; trace=oracle(p,a,b,initial)
  result=derive(p[:19],trace[:20]); recovered=''.join(P[x] for x in decode(trace,a,b)); parsed=[P.index(ch) for ch in recovered]
  ok('fresh exact key %d'%j,result['state']=='CRIB_HIT' and (result['a'],result['b'])==(a,b),{'a':a,'b':b})
  ok('fresh exact fulltext %d'%j,recovered==plaintext and encode(parsed,a,b,initial)==trace)
  ok('independent encoder %d'%j,encode(p,a,b,initial)==trace)
  ok('header14/bodycarry %d'%j,encode(parsed[:14],a,b,initial)==trace[:15] and body(parsed,a,b,initial)==trace[15:])
  wrong=p[:19];wrong[-1]=(wrong[-1]+1)%83
  ok('postbasis corruption %d'%j,derive(wrong,trace[:20])['state']!='CRIB_HIT')
  ok('message reset %d'%j,encode(p,a,b,initial)==oracle(p,a,b,initial))
  fixtures.append({'a':a,'b':b,'initial':initial,'plaintext':plaintext,'trace':trace,'exact_key':True,'exact_fulltext':True})
 for initial in range(83):
  for x in range(83):
   trace=encode([x],7,82,initial)
   assert trace==oracle([x],7,82,initial) and decode(trace,7,82)==[x]
   assert (trace[0]==trace[1])==(x==82)
 ok('6889 one-event inverse/bounds/repeat controls',True,'Repeats exactly at P[b], retained inventory.')
 for offset in range(83):
  for c in range(83):
   shifted=RI((R(c)+offset)%83); nxt=encode([17],7,82,c)[1]
   assert RI((R(nxt)+offset)%83)==encode([17],7,82,shifted)[1]
 ok('6889 conjugated translations',True)
 p=[3,7,11,17,23];first=encode(p,7,82,0);second=encode(p,7,82,13);offset=R(13)
 ok('full trace conditional isomorph',second==[RI((R(c)+offset)%83) for c in first] and decode(first,7,82)==decode(second,7,82)==p)
 for n in [0,1,2,3,13,14,15,16,17]:
  p=[(11*j+7)%83 for j in range(n)];trace=oracle(p,31,0,82)
  ok('empty/singleton/boundary%d'%n,encode(p,31,0,82)==trace and decode(trace,31,0)==p and body(p,31,0,82)==trace[15:])
 def from_gaps(ds):
  qs=[0]
  for d in ds:qs.append((qs[-1]+d)%83)
  return [RI(q) for q in qs]
 row=derive([26,26,26],from_gaps([5,5,5]));ok('constant gap unidentified',row['state']=='UNIDENTIFIED' and row['a'] is None,row)
 row=derive([26,27,26],from_gaps([5,5,5]));ok('constant gap incompatible crib',row['state']=='CONTRADICTION_CONSTANT_GAP',row)
 row=derive([26,26,34,42],from_gaps([5,5,7,9]));ok('earliest distinct basis',row['state']=='CRIB_HIT' and row['basis']==[0,2] and (row['a'],row['b'])==(4,6),row)
 row=derive([7,7,7],from_gaps([1,2,3]));ok('a0 outside family',row['state']=='A_ZERO_NONINVERTIBLE' and row['a']==0,row)
 ok('rank0/singleton unidentified',derive([],[0])['state']=='UNIDENTIFIED' and derive([7],from_gaps([2]))['state']=='UNIDENTIFIED')
 for f in [lambda:encode([1],0,0,0),lambda:encode([1],83,0,0),lambda:encode([1],1,83,0),lambda:encode([83],1,0,0),lambda:encode([-1],1,0,0),lambda:encode([1],1,0,83),lambda:decode([],1,0),lambda:decode([0,83],1,0)]:
  try:f()
  except ValueError:continue
  raise AssertionError('invalid key/rank/state accepted')
 ok('eight invalid key/rank/state guards',True)
 ok('whole-gap equivalence controls',gap_equivalence([4,7,10],[1,2,3])['scale']==3 and gap_equivalence([4,7,11],[1,2,3]) is None and gap_equivalence([4,4,4],[1,2,3]) is None and gap_equivalence([4,4,4],[2,2,2])['scale']!=0)
 return {'PASS':True,'fresh_keys_exact':4,'fresh_fulltexts_exact':4,'checks':checks,'fixtures':fixtures,'alphabet':'P83-015','canonical_accesses':0,'blindness_or_recovery_calibration_claim':False}

def menu(root):
 alphas=load(root/REG)['alphabets']+load(root/ADD)['alphabets'];assert [a['id'] for a in alphas]==['P83-%03d'%i for i in range(1,31)]
 for a in alphas:
  assert len(a['characters'])==len(set(a['characters']))==83
  assert hashlib.sha256(a['characters'].encode()).hexdigest()==a['UTF8_sha256']
 cribs=[]
 def put(f,r,g):
  s=r['text'];cribs.append({'family':f,'id':r['id'],'group':g,'text':s,'length':len(s),'cap':GROUPS[g]['cap'],
  'origins':r.get('source_instance_ids',[]),'source_capacity':r.get('capacity'),
  'provenance':'GENERATED GUESS' if f in ['GEN','CASE'] else f+' unchanged sourced packet','UTF8_sha256':hashlib.sha256(s.encode()).hexdigest()})
 for r in load(root/SOC)['cribs']:
  for g in GROUPS:put('SOC',r,g)
 for ident,s in GEN:
  for g in GROUPS:put('GEN',{'id':ident,'text':s},g)
 for r in load(root/KOC)['cribs']:put('KOC',r,r['group'])
 for r in load(root/CASE)['guesses']:
  for g in GROUPS:put('CASE',r,g)
 for r in load(root/GRM)['cribs']:put('GRM',r,r['group'])
 assert len(cribs)==598 and len(set((c['group'],c['text']) for c in cribs))==598
 assert Counter(c['family'] for c in cribs)=={'SOC':76,'GEN':16,'KOC':288,'CASE':32,'GRM':186}
 module=ast.parse((root/OLD).read_text(encoding='utf-8'))
 const={t.id:ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign) for t in n.targets if isinstance(t,ast.Name) and t.id in ['WORDS','RULE','FRAME','GROUPS']}
 assert const['RULE']=='p[t]=a*(Q(c[t+2])-Q(c[t+1]))+b mod83; a nonzero; fixed keyword Q'
 assert load(root/OLD_RESULT)['status']=='NOTHING'
 table={}
 for line in (root/OLD_ROWS).read_text(encoding='utf-8').splitlines():
  cells=[v.strip() for v in line.split('|')[1:-1]]
  if len(cells)==12 and cells[0].startswith('P83-'):
   nums=list(map(int,cells[4:]));assert nums[-1]==nums[-2]==0
   table[(cells[0],cells[3])]=dict(zip(['nominal','ineligible','prior_precluded','new_executed','contradiction','a0','unidentified','hits'],nums))
 assert len(table)==696
 old_maps=[]
 for alpha in alphas[:29]:
  P=alpha['characters']
  for n,word in enumerate(const['WORDS'],1):
   if set(word)-set(P):continue
   order=list(dict.fromkeys(P.index(ch) for ch in word));order += [c for c in range(83) if c not in order];Q=[0]*83
   for i,c in enumerate(order):Q[c]=i
   slope=(R(1)-R(0))*pow((Q[1]-Q[0])%83,-1,83)%83;intercept=(R(0)-slope*Q[0])%83
   fail=next((c for c in range(83) if R(c)!=(slope*Q[c]+intercept)%83),None);cid=alpha['id']+'-W%02d'%n
   old_maps.append({'config':cid,'alphabet_id':alpha['id'],'word':word,'Q':Q,
   'complete_map_audit':{'slope':slope,'intercept':intercept,'first_failure_label':fail},
   'prior_rows':{f:table[(cid,f)] for f in ['SOC','GEN','KOC']}})
 assert len(old_maps)==214 and all(x['complete_map_audit']['first_failure_label'] is not None for x in old_maps)
 parent=load(root/PARENT_RESULT)
 assert parent['equation']=='p[t]=R(c[t+2])-R(c[t+1])+B mod83; arbitrary bijection R:labels0..82->F83; common B0..82'
 assert parent['frame']['first_plaintext_cipher_index']==2 and parent['frame']['header_plaintext_slots']=='0..13'
 parents=[]
 for line in (root/PARENT_ROWS).read_text(encoding='utf-8').splitlines():
  c=[v.strip() for v in line.split('|')[1:-1]]
  if len(c)==9 and c[0].startswith('P83-'):
   parents.append(dict(zip(['attempt_id','alphabet_id','old_group','crib_id','state','B','visited_k','missing_R','first_mismatch_c_index'],c)))
 assert len(parents)==464
 assert sum(p['state']=='NOTHING:coordinate_contradiction' for p in parents)==124
 assert {(p['alphabet_id'],p['old_group'],p['crib_id']) for p in parents if p['state']=='PARTIAL COORDINATE COMPATIBILITY'}=={(p,'B','G07') for p in ['P83-012','P83-014','P83-025','P83-026']}
 return {'alphabets':alphas,'cribs':cribs,'old_maps':old_maps,'old_frame':const['FRAME'],'parent_rows':parents,'parent_frame':parent['frame'],'R_all83':[R(c) for c in range(83)],'inverse_all83':[RI(c) for c in range(83)]}

def assumptions():
 return {'tier':'1 deterministic crib derivation','rule':RULE,'frame':FRAME,'groups':GROUPS,
 'derivation':'Earliest two distinct transformed gaps identify complete a,b. Check every known character. a0 rejects. Constant gaps plus constant p leave a unidentified and b=p0-a*d0; incompatible p contradicts. No free completion.',
 'plaintext':'Globally fixed P83-001..030/14 memberships; full orders/codepoints/provenance in generated/MENU.json. No repair, clipping or selected inventory.',
 'cribs':'598 unchanged SOC76/GEN16/KOC288/CASE32/GRM186 hypotheses; caps23/19 because c2 starts text. Longer strings stay ineligible.',
 'inverse':'nextR=previousR+(p-b)/a mod83,nextlabel=pow(nextR,55,83); gcd(3,82)=1.',
 'ordinary_reencryption':'Parse chars through fixed P. Reencode from observed c1, preserve c0. Header14 from ordinary full encoding; body from first14 reencoded chars/carried c15, no body reset.',
 'repeats':'Exactly at plaintext P[b]; retained in83 inventory. No universal no-repeat guarantee.',
 'conditional_isomorph':'T_offset(c)=R_inverse(R(c)+offset), conjugated translations.',
 'parent_embedding':'For any a!=0, R_parent(c)=a*(c^3-66^3) mod83 is a bijection with R_parent(66)=0,B=b. Exact same P/GEN/group/c2/header14 parent contradictions preclude cubic restriction with0 new credit. Four partial parent maps do not preclude cubic keys.',
 'fixed_book_overlap':'All83 old keyword Q maps compared for affine equivalence; zero map aliases. Entire crib gap vectors may justify reuse only for same P/text/group/start/frame and nonzero scale dR=s*dQ+k. No partial-prefix or unsupported CASE/GRM/P030 inference.',
 'source':'Own fixed exponent hypothesis; no author/developer/historical/thematic-source claim. No exponent, coordinate, keyword, alphabet or framing menu.',
 'limits':'No flatness/mod101/no-repeat guarantee, blind/all-nine holdout, independent shared-opening confirmation, optimizer/scorer/null/statistics/freeze/review/map or stopped solver.',
 'success':'CRIB_HIT means imposed-crib compatibility. SIGNAL requires actually read coherent uncribbed FI/EN and ordinary reencryption. Zero hits yields zero reading credit.',
 'owned_paths':[SOURCE,OWN+'/'],'source_policy':'Unchanged raw LF bytes after successful controls/canonical.',
 'source_allowlist':SOURCES,'context_allowlist':CONTEXT,'canonical_after_controls':EYE}
def parent_ref(m,aid,c):
 if c['family']!='GEN':return None
 return next((p for p in m['parent_rows'] if p['alphabet_id']==aid and p['old_group']==GROUPS[c['group']]['old'] and p['crib_id']==c['id']),None)
def manifest(out):
 names=['CONTROLS.json','OVERLAP.json','ASSUMPTIONS.json','INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md','FRESH_REGEN.md','generated/SOURCE.py','generated/MENU.json','generated/ATTEMPTS.jsonl.gz','generated/TRANSCRIPTS.json']
 dump(out/'MANIFEST.json',{'files':{n:pin(out/n) for n in names if (out/n).exists()},'hash_mode':'raw bytes SHA256+size','generated_ignored':True,'explicit_LF_writes':True})
def prepare(root,out):
 assert not out.exists(),'fresh output directory required';m=menu(root)
 ctrl=controls(next(a['characters'] for a in m['alphabets'] if a['id']=='P83-015'))
 source=Path(__file__).resolve();ctrl['source_pin']=pin(source)
 out.mkdir(parents=True);(out/'generated').mkdir();(out/'generated/SOURCE.py').write_bytes(source.read_bytes())
 dump(out/'CONTROLS.json',ctrl);dump(out/'ASSUMPTIONS.json',assumptions());dump(out/'generated/MENU.json',m)
 count=Counter();refs=[]
 for a in m['alphabets']:
  P=a['characters']
  for c in m['cribs']:
   missing=any(ch not in P for ch in c['text']);longer=c['length']>c['cap'];prior=parent_ref(m,a['id'],c)
   precluded=prior and prior['state']=='NOTHING:coordinate_contradiction'
   count['nominal']+=1;count['flag_unsupported']+=int(missing);count['flag_overlength']+=int(longer)
   if missing or longer:count['ineligible']+=1
   elif precluded:count['prior_parent_preclusions']+=1;refs.append(prior)
   else:count['eligible_before_fixed_book_overlap']+=1
 assert count['prior_parent_preclusions']==124
 dump(out/'OVERLAP.json',{'stage':'PRE_CANONICAL','complete_old_supported_maps':214,'complete_map_aliases':0,'prior_parent_preclusions':124,
 'parent_embedding':'R_parent(c)=a*(c^3-66^3),B=b,any a!=0','parent_refs':refs,'old_partial_maps_preclude':False,
 'whole_crib_fixed_book_aliases':'AUDIT_IN_SINGLE_RUN','old_code_access':'read/AST-only; never import or execute'})
 dump(out/'INPUTS.json',{'source_pins':{p:pin(root/p) for p in SOURCES},'context_pins':{p:pin(root/p) for p in CONTEXT},
 'source_pin':pin(source),'canonical_accesses':0,'expected_canonical_pin':EYE_PIN,'preparation_counts':dict(count),
 'all_nine_preexposed':True,'old_code_access':'read/AST-only; never import or execute','owned_paths':[SOURCE,OWN+'/']})
 print(json.dumps({'stage':'prepare','PASS':True,'checks':len(ctrl['checks']),'fresh_keys_exact':4,'fresh_fulltexts_exact':4,'canonical_accesses':0,'counts':dict(count),'source_pin':pin(source)}))
def run(root,out):
 started=time.perf_counter();assert not (out/'RESULT.json').exists(),'one actual run; fresh --out required'
 ctrl=load(out/'CONTROLS.json');inputs=load(out/'INPUTS.json');source=Path(__file__).resolve()
 assert ctrl['PASS'] and ctrl['fresh_keys_exact']==ctrl['fresh_fulltexts_exact']==4
 assert pin(source)==ctrl['source_pin']==inputs['source_pin']==pin(out/'generated/SOURCE.py')
 for path,want in inputs['source_pins'].items():assert pin(root/path)==want,path
 m=load(out/'generated/MENU.json');assert pin(root/EYE)==EYE_PIN
 records=load(root/EYE)['messages'];assert set(records)==set(IDS);messages={n:records[n]['values'] for n in IDS}
 assert [len(messages[n]) for n in IDS]==LENGTHS
 for ys in messages.values():labels(ys)
 assert all(messages[n][1]==66 for n in IDS)
 for g in GROUPS.values():assert all(messages[n][1:g['cap']+2]==messages[g['members'][0]][1:g['cap']+2] for n in g['members'])
 old_by=defaultdict(list)
 for cfg in m['old_maps']:old_by[cfg['alphabet_id']].append(cfg)
 counts=Counter({k:0 for k in ['nominal','ineligible','new_eligible_checks','prior_parent_preclusions','prior_whole_crib_preclusions','complete_map_aliases','current_run_aliases','CONTRADICTION','CONTRADICTION_CONSTANT_GAP','A_ZERO_NONINVERTIBLE','UNIDENTIFIED','CRIB_HIT','overlap_comparisons','whole_gap_alias_references','decoded_full_outputs','decoded_full_characters','ordinary_full','ordinary_header14','ordinary_body']})
 table=defaultdict(Counter);hits=[];whole_refs=[];parent_refs=[];by_source=defaultdict(Counter)
 with (out/'generated/ATTEMPTS.jsonl.gz').open('wb') as stream:
  with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0) as zipped:
   for alpha in m['alphabets']:
    P=alpha['characters']
    for c in m['cribs']:
     counts['nominal']+=1;tally=table[(alpha['id'],c['family'])];tally['nominal']+=1
     row={'alphabet_id':alpha['id'],'alphabet_order_sha256':alpha['UTF8_sha256'],'crib_id':c['id'],'family':c['family'],'group':c['group'],
     'text':c['text'],'crib_sha256':c['UTF8_sha256'],'length':c['length'],'origins':c['origins'],'cap':c['cap'],'frame':FRAME,'new_hypothesis_credit':0}
     missing=[{'position':i,'character':ch} for i,ch in enumerate(c['text']) if ch not in P];over=c['length']>c['cap'];prior=parent_ref(m,alpha['id'],c)
     if missing or over:
      state='INELIGIBLE';counts['ineligible']+=1;row.update(unsupported=missing,overlength=over,parent_tuple_reference=prior)
     elif prior and prior['state']=='NOTHING:coordinate_contradiction':
      state='PRECLUDED_PRIOR_PARENT';counts['prior_parent_preclusions']+=1;row['parent_tuple_reference']=prior
      row['embedding']='R_parent(c)=a*(c^3-66^3),B=b';parent_refs.append(prior)
     else:
      p=[P.index(ch) for ch in c['text']];trace=messages[GROUPS[c['group']]['members'][0]][1:len(p)+2];ds=gaps(trace);aliases=[]
      if c['family'] in ['SOC','GEN','KOC']:
       for old in old_by[alpha['id']]:
        counts['overlap_comparisons']+=1;Q=old['Q'];od=[(Q[v]-Q[u])%83 for u,v in zip(trace,trace[1:])];rel=gap_equivalence(ds,od)
        if rel:
         proof=old['prior_rows'][c['family']];assert proof['hits']==proof['unidentified']==0
         aliases.append({'old_config':old['config'],'word':old['word'],'same_P':alpha['id'],'exact_text':c['text'],'same_group':c['group'],
          'same_c2_header14_frame':True,'old_gaps':od,'relation_dR_equals_scale_dQ_plus_shift':rel,'full_vector_length':len(ds),'old_table':proof,'old_result':OLD_RESULT,
          'key_bijection':'a_old=a_new*scale,b_old=b_new+a_new*shift;scale!=0'})
      if aliases:
       state='PRECLUDED_EXACT_WHOLE_CRIB';counts['prior_whole_crib_preclusions']+=1;counts['whole_gap_alias_references']+=len(aliases)
       row.update(gaps=ds,prior_whole_crib_aliases=aliases);whole_refs.append({'P':alpha['id'],'crib':c['id'],'family':c['family'],'group':c['group'],'aliases':aliases})
      else:
       counts['new_eligible_checks']+=1;result=derive(p,trace);state=result['state'];counts[state]+=1
       row.update(new_hypothesis_credit=1,plaintext_crib_indices=p,trace=trace,derivation=result,parent_tuple_reference=prior)
       if result['a'] is not None:row['repeat_character']={'index':result['b'],'character':P[result['b']],'retained_in_inventory':True}
       if state=='CRIB_HIT':
        a,b=result['a'],result['b'];assert all(derive(p,messages[n][1:len(p)+2])['state']=='CRIB_HIT' for n in GROUPS[c['group']]['members'])
        hits.append({'alphabet_id':alpha['id'],'a':a,'b':b,'crib_id':c['id'],'family':c['family'],'group':c['group'],'crib_text':c['text']})
     row['state']=state;tally[state]+=1;by_source[c['family']][state]+=1
     zipped.write((json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n').encode('utf-8'))

 transcripts=[];candidate_aliases=[];seen={}
 for h in hits:
  ident=(h['alphabet_id'],h['a'],h['b'])
  if ident in seen:candidate_aliases.append({'representative_hit':seen[ident],'alias':h});continue
  seen[ident]=len(transcripts);P=next(a['characters'] for a in m['alphabets'] if a['id']==h['alphabet_id']);texts=[]
  for name,c in messages.items():
   p=decode(c[1:],h['a'],h['b']);plaintext=''.join(P[x] for x in p);parsed=[P.index(ch) for ch in plaintext]
   full=[c[0]]+encode(parsed,h['a'],h['b'],c[1]);ordinary=full==c;header=full[2:16]==c[2:16];carried=body(parsed,h['a'],h['b'],c[1])==c[16:]
   assert ordinary and header and carried;counts['decoded_full_outputs']+=1;counts['decoded_full_characters']+=len(plaintext)
   counts['ordinary_full']+=int(ordinary);counts['ordinary_header14']+=int(header);counts['ordinary_body']+=int(carried)
   texts.append({'message':name,'full':plaintext,'header14':plaintext[:14],'body':plaintext[14:],'ordinary_full':ordinary,'ordinary_header14':header,'ordinary_body':carried,'read':False})
  transcripts.append({'key':h,'messages':texts})
 dump(out/'generated/TRANSCRIPTS.json',{'candidates':transcripts,'candidate_aliases':candidate_aliases,'reading':'PENDING_ROOT_READING' if transcripts else 'NO_HITS_ZERO_READING_CREDIT'})
 state='CRIB_HIT_READING_PENDING' if hits else 'UNCLEAR' if counts['UNIDENTIFIED'] else 'NOTHING'
 assert counts['nominal']==17940
 assert counts['nominal']==counts['ineligible']+counts['prior_parent_preclusions']+counts['prior_whole_crib_preclusions']+counts['new_eligible_checks']
 assert counts['prior_parent_preclusions']==124
 assert counts['new_eligible_checks']==sum(counts[k] for k in ['CONTRADICTION','CONTRADICTION_CONSTANT_GAP','A_ZERO_NONINVERTIBLE','UNIDENTIFIED','CRIB_HIT'])
 dump(out/'OVERLAP.json',{'stage':'COMPLETE','complete_old_supported_maps':214,'complete_map_aliases':0,
 'prior_parent_preclusions':len(parent_refs),'parent_embedding':'R_parent(c)=a*(c^3-66^3),B=b,any a!=0','parent_refs':parent_refs,
 'whole_crib_comparisons':counts['overlap_comparisons'],'prior_whole_crib_precluded_tuples':counts['prior_whole_crib_preclusions'],
 'whole_gap_alias_references':counts['whole_gap_alias_references'],'whole_crib_refs':whole_refs,'partial_prefix_reuse':0,'arbitrary_partial_map_preclusions':0,
 'old_source_import_or_execution':False,'exact_old_paths':[OLD,OLD_RESULT,OLD_ROWS,PARENT_RESULT,PARENT_ROWS]})
 result={'schema':'cubic_wheel83_result_v1','date':'2026-10-12','state':state,'counts':dict(counts),'fixed_orders':30,'memberships':14,'group_hypotheses':598,
 'source_pin':pin(source),'source_unchanged_after_controls':pin(source)==ctrl['source_pin'],
 'controls':{'PASS':True,'fresh_keys_exact':4,'fresh_fulltexts_exact':4,'checks':len(ctrl['checks'])},'runtime_seconds':time.perf_counter()-started,
 'complete_crib_hits':hits,'distinct_complete_keys':len(transcripts),'candidate_aliases':candidate_aliases,'unidentified_key_tuples':counts['UNIDENTIFIED'],
 'reading':{'credit':0,'full_outputs_read':0,'unread_full_outputs':counts['decoded_full_outputs'],'uncribbed_readable':0},'all_nine_preexposed':True,'SIGNAL':False,'Tier2':False,
 'rule':RULE,'frame':FRAME,'scope':'Only fixed exponent/P-order/exact unchanged crib/group/key rule/frame tuples, not family exclusion.',
 'python':platform.python_version(),'dependencies':'stdlib only','raw_pins':'MANIFEST.json / INPUTS.json','source_snapshot':'generated/SOURCE.py',
 'by_source':{k:dict(v) for k,v in by_source.items()},'fresh_commands':'FRESH_REGEN.md'}
 dump(out/'RESULT.json',result)
 lines=['# Fixed cubic-coordinate wheel83 exact tuple summary','',
 'All tuple literals, P order hashes, gaps, complete a/b, rank gaps, witnesses, unsupported texts and exact prior preclusions are in manifest-pinned ignored generated/ATTEMPTS.jsonl.gz. Full alphabet orders/provenance/coordinates and exact old rows are in generated/MENU.json. Shared openings repeat constraints.',
 '', '| P | Packet | Nominal | Ineligible | Parent reuse | Whole-crib reuse | New checks | Contradiction | a0 rejection | Unidentified | Crib hit |',
 '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
 for (aid,family),t in table.items():
  new=sum(t[k] for k in ['CONTRADICTION','CONTRADICTION_CONSTANT_GAP','A_ZERO_NONINVERTIBLE','UNIDENTIFIED','CRIB_HIT'])
  lines.append('| %s | %s | %d | %d | %d | %d | %d | %d | %d | %d | %d |' % (aid,family,t['nominal'],t['INELIGIBLE'],t['PRECLUDED_PRIOR_PARENT'],t['PRECLUDED_EXACT_WHOLE_CRIB'],new,t['CONTRADICTION']+t['CONTRADICTION_CONSTANT_GAP'],t['A_ZERO_NONINVERTIBLE'],t['UNIDENTIFIED'],t['CRIB_HIT']))
 text(out/'KEY_TRIAL_ROWS.md','\n'.join(lines)+'\n')
 cmd='python scripts/tier1_crib_cubic_wheel83.py --root . --out results/tier1_crib_cubic_wheel83_REGEN'
 text(out/'FRESH_REGEN.md','# Fresh offline regeneration\n\nPython '+platform.python_version()+'; standard library only. Run from repository root.\nChoose a fresh output directory. Historical receipts stay immutable. No download/login.\n\n```text\n'+cmd+' --stage prepare\n'+cmd+' --stage run\n'+cmd+' --stage verify\n```\n\nPreparation reads exact allowlisted context/registry/crib/old source and compact result rows. It computes full-map aliases and exact arbitrary-coordinate parent preclusions, passes four fresh implementation controls and independent component/state checks, then snapshots/pins the held LF source. Run opens canonical input only after guards, audits whole-crib gap equivalence, and writes one receipt. All files use explicit LF bytes; raw SHA/size pins have no newline substitution. Full P orders/provenance, cribs, gaps, complete a/b, aliases, rank gaps and witnesses are retained in ignored generated/. Full/header14/body reencryption is ordinary from plaintext characters, not numeric trace replay. Complete hits await actual reading; no hits grants zero reading credit. No fitted recovery, fresh blindness, statistical significance, author-use or family-wide exclusion claim.\n')
 inputs['canonical_pin']=EYE_PIN;inputs['canonical_access_after_controls']=True;dump(out/'INPUTS.json',inputs)
 assert pin(source)==ctrl['source_pin'];manifest(out)
 print(json.dumps({'stage':'run','state':state,'counts':dict(counts),'source_pin':pin(source),'runtime_seconds':result['runtime_seconds']}))
def verify(out):
 receipt=load(out/'MANIFEST.json')
 for path,want in receipt['files'].items():assert pin(out/path)==want,path
 assert pin(Path(__file__).resolve())==load(out/'CONTROLS.json')['source_pin']
 print(json.dumps({'manifest_verified':True,'files':len(receipt['files']),'bytes':sum(v['bytes'] for v in receipt['files'].values()),'source_unchanged':True}))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,required=True);ap.add_argument('--stage',choices=['prepare','run','verify'],required=True);args=ap.parse_args()
 if args.stage=='prepare':prepare(args.root,args.out)
 elif args.stage=='run':run(args.root,args.out)
 else:verify(args.out)
if __name__=='__main__':main()
