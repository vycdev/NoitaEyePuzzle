#!/usr/bin/env python3
"""Fixed83/LUMIKKI rotate-selected-to-zero then full-reverse Tier1 screen.
One actual run; no historical module execution, solver, scoring or source fetch.
"""
import argparse,gzip,hashlib,json,platform,time
from collections import Counter,defaultdict
from pathlib import Path
SOURCE='scripts/tier1_crib_rotate_reverse83.py'
OWN='results/tier1_crib_rotate_reverse83_20261012'
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
ADD='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
CASE='results/sentence_case_opening_cribs_20261011/GUESSES.json'
GRM='results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json'
INPUTS=[REG,ADD,SOC,KOC,CASE,GRM]
CONTEXT=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json','notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md','notes/AFFINE_SHUFFLE_FOUR.md','notes/MODULAR_SHUFFLE_EDGES.md']
EYE='data/derived/messages.json'
EYE_PIN={'bytes':834847,'sha256':'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
IDS=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
GROUPS={'G24':{'members':['east1','west1','east2'],'cap':24},'G20':{'members':['east4','west4','east5'],'cap':20}}
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYVÄÄ PÄIVÄÄ, ETSIJÄ'),('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILMÄN SALAISUUS'),('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
FRAME={'direction':'canonical forward','c0':'preserved metadata','first_text':'c1,event0','header':'c1..c15,15 text slots','body':'c16 onward,event15,deck/parity carry','reset':'same B/rho at each message event0','tail':'one character per emitted label,no padding/drop'}
RULE='Emit D[p]; rotate left by p so emitted card is0; reverse entire83 deck.'
def pin(path):
 b=path.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def text(path,s):path.write_bytes(s.replace('\r\n','\n').encode('utf-8'))
def dump(path,obj):text(path,json.dumps(obj,ensure_ascii=True,indent=2)+'\n')
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def labels(xs):
 if any(type(x) is not int or not 0<=x<83 for x in xs):raise ValueError('rank/label outside0..82')
def book(P):
 assert len(P)==len(set(P))==83 and set('LUMIKKI')<=set(P)
 C=''.join(dict.fromkeys('LUMIKKI'+P));B=[P.index(ch) for ch in C];Q=[0]*83
 for j,label in enumerate(B):Q[label]=j
 return {'literal':'LUMIKKI','characters':C,'B':B,'Q':Q,'recipe':'stableunique(LUMIKKI+P), B[j]=index_P(C[j])'}
def initial(B,rho):
 labels([rho]);return B[rho:]+B[:rho]
def update(D,r):return (D[r:]+D[:r])[::-1]
def literal_encode(p,B,rho):
 labels(p);D=initial(B,rho);out=[]
 for r in p:out.append(D[r]);D=update(D,r)
 return out
def literal_decode(y,B,rho):
 labels(y);D=initial(B,rho);p=[]
 for label in y:r=D.index(label);p.append(r);D=update(D,r)
 return p
def encode(p,B,rho):
 labels(p+[rho]);out=[];q=rho
 for t,r in enumerate(p):
  q=(rho+r)%83 if t==0 else (q+(-1 if t%2 else 1)*(r+1))%83
  out.append(B[q])
 return out
def suffix(y,Q):
 labels(y);return [None]+[((-1 if t%2 else 1)*(Q[y[t]]-Q[y[t-1]])-1)%83 for t in range(1,len(y))] if y else []
def decode(y,Q,rho):
 labels([rho]);p=suffix(y,Q)
 if p:p[0]=(Q[y[0]]-rho)%83
 return p
def derive(p,y,cfg):
 labels(p);assert len(p)<=len(y)
 if not p:return {'state':'UNIDENTIFIED','rho':None,'first_failure':None}
 rho=(cfg['Q'][y[0]]-p[0])%83;known=decode(y[:len(p)],cfg['Q'],rho)
 bad=[{'phase':i,'required_rank':x,'decoded_rank':z} for i,(x,z) in enumerate(zip(p,known)) if x!=z]
 return {'state':'CONTRADICTION' if bad else 'CRIB_HIT','rho':rho,'events_available':len(p),'events_evaluated':len(p),'postfirst_available':len(p)-1,'postfirst_evaluated':len(p)-1,'first_failure':bad[0] if bad else None}
def body_literal(p,B,Q,previous_label):
 # Event15 has orientation -1; its deck follows from emitted event14/c15.
 q=Q[previous_label];D=[B[(q-1-j)%83] for j in range(83)];out=[]
 for r in p:out.append(D[r]);D=update(D,r)
 return out
def controls(P):
 cfg=book(P);B,Q=cfg['B'],cfg['Q'];checks=[];fixtures=[]
 def ok(name,condition,details=None):
  assert condition,name;checks.append({'name':name,'PASS':True,'details':details})
 for rho in range(83):
  for r in range(83):
   D=initial(B,rho);y=D[r]
   assert (Q[y]-r)%83==rho
   assert literal_encode([r],B,rho)==encode([r],B,rho)==[y]
   assert literal_decode([y],B,rho)==decode([y],Q,rho)==[r]
   assert update(D,r)==[B[(Q[y]-1-j)%83] for j in range(83)]
 ok('6889 rank/rotation/first-symbol/inverse/state checks',True)
 reference=None
 for rho in range(83):
  r=(19-rho)%83;D=update(initial(B,rho),r)
  assert D[82]==B[19]
  if reference is None:reference=D
  assert D==reference
 ok('rho disappears after same first emission',True)
 cases=[(0,'Welcome, traveller. This fresh deck control carries a header.'),(1,'TERVETULOA MATKAAJA. TAMA KONTROLLI SAILYTTAA OTSIKON.'),(41,'Hyvää päivää, etsijä! Tämä kontrolli kantaa otsikon.'),(82,'A MESSAGE FOR YOU: the final character and every space survive.')]
 for j,(rho,plaintext) in enumerate(cases):
  assert set(plaintext)<=set(P);p=[P.index(ch) for ch in plaintext];y=literal_encode(p,B,rho);row=derive(p[:20],y,cfg)
  ok('fresh exact rho%d'%j,row['state']=='CRIB_HIT' and row['rho']==rho)
  recovered=''.join(P[r] for r in decode(y,Q,rho));parsed=[P.index(ch) for ch in recovered]
  ok('fresh exact fulltext%d'%j,recovered==plaintext and literal_encode(parsed,B,rho)==encode(parsed,B,rho)==y)
  ok('literal inverse/analytic parity%d'%j,literal_decode(y,B,rho)==p and suffix(y,Q)[1:]==p[1:])
  head=literal_encode(parsed[:15],B,rho)
  ok('header15/bodycarry%d'%j,head==y[:15] and body_literal(parsed[15:],B,Q,head[-1])==y[15:])
  wrong=p[:20];wrong[-1]=(wrong[-1]+1)%83
  ok('postfirst corruption%d'%j,derive(wrong,y,cfg)['state']=='CONTRADICTION')
  ok('common reset%d'%j,literal_encode(p,B,rho)==y)
  fixtures.append({'rho':rho,'plaintext':plaintext,'ciphertext':y,'exact_key':True,'exact_fulltext':True})
 for n in [0,1,2,3,14,15,16,17,82,83,84]:
  p=[(7+13*t)%83 for t in range(n)];y=literal_encode(p,B,17)
  ok('empty/singleton/boundary%d'%n,y==encode(p,B,17) and literal_decode(y,B,17)==decode(y,Q,17)==p)
  if n>=15:ok('carried body boundary%d'%n,body_literal(p[15:],B,Q,y[14])==y[15:])
 for rho in range(83):
  for r in range(83):
   y=literal_encode([r,82],B,rho);assert y[0]==y[1]
   for later in [0,1,41,81]:
    z=literal_encode([r,later],B,rho);assert z[0]!=z[1]
 ok('rank82 repeats at interior/all rotations/ranks',True,'Rank82 remains in P; first-event rank82 not precluded.')
 p=[3,3,3,0,82,82,17];y=literal_encode(p,B,17)
 ok('repeated selector/parity/inverse',literal_decode(y,B,17)==decode(y,Q,17)==p and encode(p,B,17)==y)
 p=[11,19,19];y=literal_encode(p,B,0);ok('ABA double-plaintext identity',y[0]==y[2])
 ok('rank0/82 and full reversal bounds',len(update(initial(B,0),0))==83 and update(initial(B,0),82)==[B[(81-j)%83] for j in range(83)])
 ok('empty key unidentified/singleton identified',derive([],[],cfg)['state']=='UNIDENTIFIED' and derive([9],literal_encode([9],B,41),cfg)['rho']==41)
 return {'PASS':True,'fresh_exact_rho':4,'fresh_exact_fulltexts':4,'checks':checks,'fixtures':fixtures,'P':'P83-015','canonical_accesses':0,'blindness_or_fitted_recovery_calibration_claim':False}

def menu(root):
 alphas=load(root/REG)['alphabets']+load(root/ADD)['alphabets'];assert [a['id'] for a in alphas]==['P83-%03d'%i for i in range(1,31)]
 for a in alphas:
  P=a['characters'];assert len(P)==len(set(P))==83 and hashlib.sha256(P.encode()).hexdigest()==a['UTF8_sha256']
 cribs=[]
 def put(f,r,g):
  s=r['text'];cribs.append({'family':f,'id':r['id'],'group':g,'text':s,'length':len(s),'cap':GROUPS[g]['cap'],
  'origins':r.get('source_instance_ids',[]),'source_capacity':r.get('capacity'),'provenance':'GENERATED GUESS' if f in ['GEN','CASE'] else f+' unchanged sourced packet','sha256':hashlib.sha256(s.encode()).hexdigest()})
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
 configurations=[];dispositions=[];counts=Counter()
 for a in alphas:
  P=a['characters'];cfg={'alphabet_id':a['id'],**book(P)};configurations.append(cfg)
  for c in cribs:
   unsupported=[{'phase':i,'character':ch} for i,ch in enumerate(c['text']) if ch not in P]
   over=c['length']>c['cap'];repeats=[i for i,ch in enumerate(c['text']) if i>0 and ch==P[82]]
   state='INELIGIBLE' if unsupported or over else 'PRECLUDED_INTERIOR_RANK82' if repeats else 'NEW_ELIGIBLE'
   counts['nominal']+=1;counts[state]+=1;counts['flag_unsupported']+=bool(unsupported);counts['flag_overlength']+=over
   counts['flag_interior_P82']+=bool(repeats)
   dispositions.append({'alphabet_id':a['id'],'crib_id':c['id'],'family':c['family'],'group':c['group'],'state':state,
   'unsupported':unsupported,'overlength':over,'interior_rank82_phases':repeats,
   'preclusion_basis':'Historical no-adjacent-ciphertext fact plus literal rule; source-only/0 new Eye credit' if state=='PRECLUDED_INTERIOR_RANK82' else None})
 return {'alphabets':alphas,'cribs':cribs,'configurations':configurations,'dispositions':dispositions,'preparation_counts':dict(counts)}
def assumptions():
 return {'tier':'1 deterministic crib plus primer-independent body reading','rule':RULE,'frame':FRAME,'groups':GROUPS,
 'book':'ONE literal LUMIKKI; C=stableunique(LUMIKKI+P), B[j]=index_P(C[j]); no fitted entries or book menu.',
 'initial_key':'D0[j]=B[(rho+j)mod83],rho0..82. First crib event gives rho=Q(c1)-p0; check all known later events. Empty crib unidentified; no arbitrary completion.',
 'algebra':'q_t=Q(c_(t+1)); p0=q0-rho; for t>=1,p_t=(-1)^t*(q_t-q_(t-1))-1 mod83. Encoding q0=rho+p0, later q_t=q_prev+(-1)^t*(p_t+1). After event0 rho disappears from state conditional on emitted c1.',
 'primer_independent':'All text events1 onward decodable for every fixed P/book without rho. Preserve event0 UNKNOWN and exact full83 inventory. All30x9=270 bodies p15 onward are actually read whether a crib fits or not. No full-message/plaintext-key credit from these conditional readings.',
 'conditional_body_reencryption':'Parse decoded body characters through fixed P. Reconstruct event15 deck D15[j]=B[(Q(c15)-1-j)mod83] from observed carried state/parity, then literal rotate/reverse encode body. Full-key hits also reencode entire plaintext/header15/carried body from common rho.',
 'source_preclusions':'Every interior plaintext P[82] forces adjacent repeated ciphertext independently of rho. Historical no-adjacent fact precludes that unchanged crib before Eye access with0 new credit; preserve unsupported/window flags and full alphabet. First event P[82] is allowed.',
 'catalog_cribs':'Fixed30 P/14 memberships; exact orders/codepoints/provenance in MENU.598 unchanged SOC76/GEN16/KOC288/CASE32/GRM186 group hypotheses,caps24/20,no clipping or repair.',
 'overlap':'Physical rule is historical affine reverse(m,b)=(82,82). Named proof covers ranks{0,33..58}/common body reset/body phase; it does not close full83/header15 carry. No operation novelty or reused proof claim.',
 'limits':'Adjacent repeats at P[82] remain possible; no universal no-repeat,flatness,mod101,authoring/source/sqrt(-1) attribution or independent shared-opening confirmation. No fitted solver, optimizer,scorer,null,statistics,freeze,review,map node,child or new source fetch.',
 'success':'CRIB_HIT means compatibility. SIGNAL requires substantial coherent actually read uncribbed FI/EN and ordinary from-text reencryption. Isolated words receive0 plaintext credit.',
 'owned_paths':[SOURCE,OWN+'/'],'source_policy':'Unchanged after successful controls/canonical; explicit LF raw-byte source/output pins.',
 'input_allowlist':INPUTS+[EYE],'context_allowlist':CONTEXT,'all_nine_already_exposed':True}
def manifest(out):
 names=['CONTROLS.json','INPUTS.json','ASSUMPTIONS.json','RESULT.json','READING.json','KEY_TRIAL_ROWS.md','FRESH_REGEN.md','generated/SOURCE.py','generated/MENU.json','generated/ATTEMPTS.jsonl.gz','generated/PRIMER_INDEPENDENT_BODIES.json','generated/COMPLETE_KEYS.json']
 dump(out/'MANIFEST.json',{'files':{n:pin(out/n) for n in names if (out/n).exists()},'hash_mode':'raw bytes SHA256+size','generated_ignored':True,'explicit_LF_writes':True})
def prepare(root,out):
 assert not out.exists(),'fresh output directory required';m=menu(root);ctrl=controls(next(a['characters'] for a in m['alphabets'] if a['id']=='P83-015'))
 source=Path(__file__).resolve();ctrl['source_pin']=pin(source)
 out.mkdir(parents=True);(out/'generated').mkdir();(out/'generated/SOURCE.py').write_bytes(source.read_bytes())
 dump(out/'CONTROLS.json',ctrl);dump(out/'ASSUMPTIONS.json',assumptions());dump(out/'generated/MENU.json',m)
 dump(out/'INPUTS.json',{'source_pins':{p:pin(root/p) for p in INPUTS},'context_pins':{p:pin(root/p) for p in CONTEXT},'source_pin':pin(source),
 'canonical_accesses':0,'expected_canonical_pin':EYE_PIN,'preparation_counts':m['preparation_counts'],'all_nine_preexposed':True,'owned_paths':[SOURCE,OWN+'/']})
 print(json.dumps({'stage':'prepare','PASS':True,'checks':len(ctrl['checks']),'fresh_exact_rho':4,'fresh_exact_fulltexts':4,'canonical_accesses':0,'counts':m['preparation_counts'],'source_pin':pin(source)}))
def run(root,out):
 started=time.perf_counter();assert not (out/'RESULT.json').exists(),'one actual run; choose a fresh --out'
 ctrl=load(out/'CONTROLS.json');inputs=load(out/'INPUTS.json');source=Path(__file__).resolve()
 assert ctrl['PASS'] and ctrl['fresh_exact_rho']==ctrl['fresh_exact_fulltexts']==4
 assert pin(source)==ctrl['source_pin']==inputs['source_pin']==pin(out/'generated/SOURCE.py')
 for path,want in inputs['source_pins'].items():assert pin(root/path)==want,path
 m=load(out/'generated/MENU.json');assert pin(root/EYE)==EYE_PIN
 records=load(root/EYE)['messages'];assert set(records)==set(IDS);messages={n:records[n]['values'] for n in IDS}
 assert [len(messages[n]) for n in IDS]==LENGTHS
 for ys in messages.values():labels(ys);assert all(a!=b for a,b in zip(ys[1:],ys[2:]))
 for g in GROUPS.values():assert all(messages[n][1:g['cap']+1]==messages[g['members'][0]][1:g['cap']+1] for n in g['members'])
 cfgs={c['alphabet_id']:c for c in m['configurations']};alphas={a['id']:a for a in m['alphabets']};cribs={(c['family'],c['group'],c['id']):c for c in m['cribs']}
 counts=Counter({k:0 for k in ['nominal','ineligible','source_only_rank82_preclusions','new_eligible_checks','CONTRADICTION','CRIB_HIT','UNIDENTIFIED','current_run_aliases','prior_negatives_reused','full_key_outputs','ordinary_full','ordinary_header15','ordinary_complete_body','primer_independent_bodies','primer_body_characters','ordinary_conditional_body']})
 table=defaultdict(Counter);hits=[]
 with (out/'generated/ATTEMPTS.jsonl.gz').open('wb') as stream:
  with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0) as zipped:
   for disposition in m['dispositions']:
    aid=disposition['alphabet_id'];a=alphas[aid];P=a['characters'];cfg=cfgs[aid];c=cribs[(disposition['family'],disposition['group'],disposition['crib_id'])]
    row={**disposition,'crib_literal':c['text'],'crib_sha256':c['sha256'],'alphabet_order_sha256':a['UTF8_sha256'],'frame':FRAME,'new_hypothesis_credit':0}
    counts['nominal']+=1;tally=table[(aid,c['family'])];tally['nominal']+=1
    if disposition['state']=='INELIGIBLE':state='INELIGIBLE';counts['ineligible']+=1
    elif disposition['state']=='PRECLUDED_INTERIOR_RANK82':state='PRECLUDED_INTERIOR_RANK82';counts['source_only_rank82_preclusions']+=1
    else:
     p=[P.index(ch) for ch in c['text']];y=messages[GROUPS[c['group']]['members'][0]][1:];result=derive(p,y,cfg);state=result['state']
     counts['new_eligible_checks']+=1;counts[state]+=1;row.update(plaintext_crib_indices=p,derivation=result,new_hypothesis_credit=1)
     if state=='CRIB_HIT':
      rho=result['rho'];assert all(derive(p,messages[n][1:],cfg)['state']=='CRIB_HIT' for n in GROUPS[c['group']]['members'])
      hits.append({'alphabet_id':aid,'rho':rho,'crib_id':c['id'],'family':c['family'],'group':c['group'],'crib_literal':c['text']})
    row['state']=state;tally[state]+=1;zipped.write((json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n').encode('utf-8'))

 primer=[]
 for aid,a in alphas.items():
  P=a['characters'];cfg=cfgs[aid];B,Q=cfg['B'],cfg['Q']
  for name,c in messages.items():
   ranks=suffix(c[1:],Q);assert ranks[0] is None
   body_text=''.join(P[r] for r in ranks[15:]);parsed=[P.index(ch) for ch in body_text]
   ordinary=body_literal(parsed,B,Q,c[15])==c[16:];assert ordinary
   primer.append({'id':aid+'-'+name,'alphabet_id':aid,'alphabet_order_sha256':a['UTF8_sha256'],'message':name,'literal_book':'LUMIKKI','rho':'UNIDENTIFIED_NOT_NEEDED_FOR_BODY',
    'event0':{'plaintext_index':0,'state':'UNKNOWN','rho_required':True},'known_header_after_event0':''.join(P[r] for r in ranks[1:15]),
    'body':body_text,'body_chars':len(body_text),'body_sha256':hashlib.sha256(body_text.encode()).hexdigest(),'body_start_plaintext_index':15,'body_start_cipher_index':16,
    'body_entry_previous_label':c[15],'body_entry_parity':'odd,-1','ordinary_conditional_body':ordinary,'read':False})
   counts['primer_independent_bodies']+=1;counts['primer_body_characters']+=len(body_text);counts['ordinary_conditional_body']+=int(ordinary)
 assert len(primer)==270
 dump(out/'generated/PRIMER_INDEPENDENT_BODIES.json',{'records':primer,'full_alphabet_retained':True,'unknown_event0_retained':True})
 complete=[];aliases=[];seen={}
 for h in hits:
  ident=(h['alphabet_id'],h['rho'])
  if ident in seen:aliases.append({'representative':seen[ident],'alias':h});continue
  kid='K%04d'%(len(complete)+1);seen[ident]=kid;P=alphas[h['alphabet_id']]['characters'];cfg=cfgs[h['alphabet_id']];B,Q=cfg['B'],cfg['Q'];texts=[]
  for name,c in messages.items():
   ranks=decode(c[1:],Q,h['rho']);plaintext=''.join(P[r] for r in ranks);parsed=[P.index(ch) for ch in plaintext];full=[c[0]]+literal_encode(parsed,B,h['rho'])
   ordinary=full==c;header=full[1:16]==c[1:16];head=literal_encode(parsed[:15],B,h['rho']);carried=body_literal(parsed[15:],B,Q,head[-1])==c[16:]
   assert ordinary and header and carried
   counts['full_key_outputs']+=1;counts['ordinary_full']+=1;counts['ordinary_header15']+=1;counts['ordinary_complete_body']+=1
   texts.append({'message':name,'full':plaintext,'header15':plaintext[:15],'body':plaintext[15:],'ordinary_full':ordinary,'ordinary_header15':header,'ordinary_body':carried,'read':False})
  complete.append({'id':kid,'key':h,'messages':texts})
 dump(out/'generated/COMPLETE_KEYS.json',{'keys':complete,'aliases':aliases})
 assert counts['nominal']==17940
 assert counts['nominal']==counts['ineligible']+counts['source_only_rank82_preclusions']+counts['new_eligible_checks']
 assert counts['new_eligible_checks']==counts['CONTRADICTION']+counts['CRIB_HIT']+counts['UNIDENTIFIED']
 result={'schema':'rotate_reverse83_result_v1','date':'2026-10-12','state':'PENDING_BODY_READING','counts':dict(counts),
  'fixed_orders':30,'memberships':14,'group_crib_hypotheses':598,'source_pin':pin(source),'source_unchanged_after_controls':pin(source)==ctrl['source_pin'],
  'controls':{'PASS':True,'fresh_exact_rho':4,'fresh_exact_fulltexts':4,'checks':len(ctrl['checks'])},'runtime_seconds':time.perf_counter()-started,
  'complete_crib_hits':hits,'distinct_complete_keys':len(complete),'key_aliases':aliases,'reading':{'bodies_read':0,'body_chars_read':0,'body_unread':270,'full_key_outputs_read':0,'uncribbed_readable':0,'complete_plaintext_credit':0},
  'rule':RULE,'frame':FRAME,'SIGNAL':False,'Tier2':False,'all_nine_preexposed':True,'dependencies':'Python stdlib only','python':platform.python_version(),
  'scope':'Exact fixedP/book/rho-rule/crib/group/framing tuples and fixed primer-independent body readings; no family/author-use claim.',
  'raw_manifest':'MANIFEST.json','source_snapshot':'generated/SOURCE.py','fresh_output_commands':'FRESH_REGEN.md'}
 dump(out/'RESULT.json',result);dump(out/'READING.json',{'body_judgments':{},'complete_key_judgments':{},'no_automatic_reading_credit':True})
 lines=['# Rotate/reverse83 exact crib summary','',
 'Every literal/P-order/key derivation/first failure/source-only rank82 preclusion is in manifest-pinned ignored ATTEMPTS. All270 primer-independent bodies retain event0 UNKNOWN. Body reencryption alone is not readable decryption.','',
 '| P | Packet | Nominal | Ineligible | Source-only P82 preclusion | New checks | Contradiction | Unidentified | Crib hit |',
 '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
 for (aid,family),t in table.items():
  new=t['CONTRADICTION']+t['CRIB_HIT']+t['UNIDENTIFIED']
  lines.append('| %s | %s | %d | %d | %d | %d | %d | %d | %d |'%(aid,family,t['nominal'],t['INELIGIBLE'],t['PRECLUDED_INTERIOR_RANK82'],new,t['CONTRADICTION'],t['UNIDENTIFIED'],t['CRIB_HIT']))
 text(out/'KEY_TRIAL_ROWS.md','\n'.join(lines)+'\n')
 base='python scripts/tier1_crib_rotate_reverse83.py --root . --out results/tier1_crib_rotate_reverse83_REGEN'
 text(out/'FRESH_REGEN.md','# Fresh offline regeneration\n\nPython '+platform.python_version()+'; stdlib only, from repository root. Choose fresh --out. No download/login.\n\n```text\n'+base+' --stage prepare\n'+base+' --stage run\n'+base+' --stage show --read-alphabets P83-001,P83-002,P83-003,P83-004,P83-005\n```\n\nRepeat show for the remaining groups through P83-030 and actually inspect every full body. Then record only those read IDs with the same --read-alphabets and --stage mark-read --judgment NOTHING, SIGNAL or UNCLEAR. No automatic linguistic judgment. If complete keys exist, --stage show --show-keys displays all full/header15/body strings; mark only actually read key IDs using --read-keys. Substantial coherent uncribbed text is required; isolated words receive0 credit.\n\n```text\n'+base+' --stage finalize\n'+base+' --stage verify\n```\n\nprepare derives no Eye keys, records source-only rank82 preclusions, passes four fresh exact rho/fulltext controls and literal/arithmetic state checks, then snapshots/pins held LF source. run reads canonical input after guards and refuses to overwrite a result. All text uses explicit LF bytes; raw manifests do no newline normalization. The whole83 inventory and unknown event0 are preserved for conditional bodies. Ordinary conditional body checks reconstruct carried event15 state from observed c15/parity, then encode plaintext characters literally; these do not identify rho or give complete plaintext credit. Source stays unchanged; reading updates receipts only. Historical artifacts stay immutable. Bulk remains ignored/generated.\n')
 inputs['canonical_pin']=EYE_PIN;inputs['canonical_access_after_controls']=True;dump(out/'INPUTS.json',inputs);assert pin(source)==ctrl['source_pin'];manifest(out)
 print(json.dumps({'stage':'run','state':'PENDING_BODY_READING','counts':dict(counts),'source_pin':pin(source),'runtime_seconds':result['runtime_seconds']}))
def show(out,alphabets,show_keys):
 assert pin(Path(__file__).resolve())==load(out/'CONTROLS.json')['source_pin']
 wanted=set(alphabets.split(',')) if alphabets else set()
 records=load(out/'generated/PRIMER_INDEPENDENT_BODIES.json')['records'];selected=[r for r in records if r['alphabet_id'] in wanted]
 for r in selected:print(r['id']+' '+json.dumps(r['body'],ensure_ascii=False))
 if selected:print(json.dumps({'shown_bodies':len(selected),'shown_characters':sum(r['body_chars'] for r in selected),'event0':'UNKNOWN retained'}))
 if show_keys:
  for k in load(out/'generated/COMPLETE_KEYS.json')['keys']:
   print('KEY '+k['id']+' '+json.dumps(k['key']))
   for r in k['messages']:print(json.dumps(r,ensure_ascii=False))
def mark_read(out,alphabets,keys,judgment):
 assert pin(Path(__file__).resolve())==load(out/'CONTROLS.json')['source_pin']
 readings=load(out/'READING.json');wanted=set(alphabets.split(',')) if alphabets else set();key_ids=set(keys.split(',')) if keys else set()
 selected=[r for r in load(out/'generated/PRIMER_INDEPENDENT_BODIES.json')['records'] if r['alphabet_id'] in wanted]
 for r in selected:
  assert r['id'] not in readings['body_judgments'],'already recorded'
  readings['body_judgments'][r['id']]={'judgment':judgment,'characters':r['body_chars'],'body_sha256':r['body_sha256'],'actually_read':True,
   'method':'Agent inspected full displayed body under unchanged rule/alphabet; no score/automatic classifier','isolated_word_credit':0,'unknown_event0_retained':True}
 for k in load(out/'generated/COMPLETE_KEYS.json')['keys']:
  if k['id'] in key_ids:
   assert k['id'] not in readings['complete_key_judgments']
   readings['complete_key_judgments'][k['id']]={'judgment':judgment,'actually_read':True,'full_header15_body_read':9,'isolated_word_credit':0}
 dump(out/'READING.json',readings);manifest(out);print(json.dumps({'recorded_bodies':len(selected),'total_bodies_read':len(readings['body_judgments']),'recorded_complete_keys':len(readings['complete_key_judgments'])}))
def finalize(out):
 assert pin(Path(__file__).resolve())==load(out/'CONTROLS.json')['source_pin']
 r=load(out/'RESULT.json');reading=load(out/'READING.json');bodies=load(out/'generated/PRIMER_INDEPENDENT_BODIES.json')['records'];keys=load(out/'generated/COMPLETE_KEYS.json')['keys']
 assert set(reading['body_judgments'])=={b['id'] for b in bodies} and len(bodies)==270,'read every body first'
 assert set(reading['complete_key_judgments'])=={k['id'] for k in keys},'complete-key reading remains pending'
 judgments=list(reading['body_judgments'].values())+list(reading['complete_key_judgments'].values())
 signals=sum(j['judgment']=='SIGNAL' for j in judgments);unclear=sum(j['judgment']=='UNCLEAR' for j in judgments)
 r['state']='SIGNAL_REQUIRES_TIER2' if signals else 'UNCLEAR' if unclear or r['counts']['UNIDENTIFIED'] else 'NOTHING'
 r['SIGNAL']=bool(signals);r['reading']={'bodies_read':270,'body_chars_read':sum(j['characters'] for j in reading['body_judgments'].values()),'body_unread':0,
  'full_key_outputs_read':9*len(keys),'uncribbed_readable':signals,'complete_plaintext_credit':9*sum(j['judgment']=='SIGNAL' for j in reading['complete_key_judgments'].values()),
  'body_judgments':Counter(j['judgment'] for j in reading['body_judgments'].values()),'event0_UNKNOWN_retained_for_conditional_bodies':True,'isolated_word_credit':0}
 dump(out/'RESULT.json',r);manifest(out);print(json.dumps({'state':r['state'],'counts':r['counts'],'reading':r['reading']}))
def verify(out):
 m=load(out/'MANIFEST.json')
 for path,want in m['files'].items():assert pin(out/path)==want,path
 assert pin(Path(__file__).resolve())==load(out/'CONTROLS.json')['source_pin']
 print(json.dumps({'manifest_verified':True,'files':len(m['files']),'bytes':sum(v['bytes'] for v in m['files'].values()),'source_unchanged':True}))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,required=True);ap.add_argument('--stage',choices=['prepare','run','show','mark-read','finalize','verify'],required=True)
 ap.add_argument('--read-alphabets',default='');ap.add_argument('--read-keys',default='');ap.add_argument('--show-keys',action='store_true');ap.add_argument('--judgment',choices=['NOTHING','SIGNAL','UNCLEAR'],default='NOTHING');a=ap.parse_args()
 if a.stage=='prepare':prepare(a.root,a.out)
 elif a.stage=='run':run(a.root,a.out)
 elif a.stage=='show':show(a.out,a.read_alphabets,a.show_keys)
 elif a.stage=='mark-read':mark_read(a.out,a.read_alphabets,a.read_keys,a.judgment)
 elif a.stage=='finalize':finalize(a.out)
 else:verify(a.out)
if __name__=='__main__':main()
