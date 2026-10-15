"""Tier1 keyword-columnar ROTATE crib decoder. No fitting or module imports.
Preparation is synthetic/source-only. One --run follows root authorization.
"""
from __future__ import annotations
import argparse, ast, gzip, hashlib, json, random, time, unicodedata
from collections import Counter
from pathlib import Path
N=83
KEYS=['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
SOURCE='results/grimm_small_cribs_20261012'
OUT='results/tier1_keyword_rotate_cribs_20261015'
SCRIPT='scripts/tier1_keyword_rotate_cribs.py'
EYES='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PINS={'COMPACT_PREFIXES.json':'192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3','ALPHABETS.json':'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08','RESULT.json':'50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e','INPUTS.json':'731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2','MANIFEST.json':'7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2'}

def digest(b): return hashlib.sha256(b).hexdigest()
def canonical(x): return (json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f: f.write(canonical(x))
def load(p): return json.loads(p.read_bytes())
def pin(p,rel):
 b=p.read_bytes(); return {'path':rel,'bytes':len(b),'sha256':digest(b)}
def inv(q):
 z=[0]*N
 for i,x in enumerate(q): z[x]=i
 return z

def keyword_q(k):
 k=unicodedata.normalize('NFC',unicodedata.normalize('NFC',k).upper())
 assert k
 return [0]+sorted(range(1,N),key=lambda i:(ord(k[(i-1)%len(k)]),i))

def step(d,j,q): return [d[(j+x)%N] for x in q]
def literal_step(d,j,q):
 rotated=d[j:]+d[:j]
 return [rotated[i] for i in q]

def encode(ranks,q,v,rho,literal=False):
 d=[(i+rho)%N for i in range(N)]; wire=[]; states=[]
 for p in ranks:
  j=(p+v)%N; wire.append(d[j]); d=(literal_step if literal else step)(d,j,q); states.append(d)
 return wire,states

def derive(wire,ranks,q):
 assert len(wire)>=2 and len(ranks)>=2
 v=(inv(q)[(wire[1]-wire[0])%N]-ranks[1])%N
 rho=(wire[0]-ranks[0]-v)%N
 return v,rho

def decode(wire,q,v,rho,alphabet):
 d=[(i+rho)%N for i in range(N)]; text=[]; cuts=[]; after_header=None
 stop=None
 for t,c in enumerate(wire):
  j=d.index(c); p=(j-v)%N
  reason='LATER_ZERO_CUT' if t>0 and j==0 else 'OUTSIDE_PLAINTEXT' if p>=len(alphabet) else None
  if reason:
   stop={'event':t,'canonical_index':t+1,'reason':reason,'cut':j,'rank':p,'state_before_update':d};break
  text.append(alphabet[p]); cuts.append(j); d=step(d,j,q)
  if t==14: after_header=list(d)
 return {'text':''.join(text),'cuts':cuts,'stop':stop,'final_state':d,'after_header':after_header}

def source_packet(primary):
 pins=[]
 for name,expected in PINS.items():
  p=primary/SOURCE/name; r=pin(p,SOURCE+'/'+name); assert r['sha256']==expected,(name,r);pins.append(r)
 packet=load(primary/SOURCE/'COMPACT_PREFIXES.json')
 alph=load(primary/SOURCE/'ALPHABETS.json')['inventories']; rows=packet['hypotheses']
 expected=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ','ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?']
 assert [a['id'] for a in alph]==['EN27','FI30','EN31','FI34']
 assert [a['characters'] for a in alph]==expected
 assert len(rows)==312 and len({r['id'] for r in rows})==312
 eligible=0;short=0
 for r in rows:
  assert len(r['text'])==r['length'] and digest(r['text'].encode())==r['UTF8_sha256']
  assert unicodedata.normalize('NFC',r['text'])==r['text']
  for a in alph:
   ok=all(c in a['characters'] for c in r['text']); assert ok==(a['id'] in r['eligible_inventory_ids'])
   eligible+=ok;short+=ok and len(r['text'])<2
 assert eligible==779
 return rows,alph,pins,{'source_rows':312,'inventory_pairs':1248,'eligible_pairs':eligible,'unsupported_pairs':1248-eligible,'short_eligible_pairs':short,'literal_keys':8,'nominal_tuples':9984,'eligible_tuples':8*eligible,'unsupported_tuples':8*(1248-eligible)}

def menu_clearance(primary):
 p=primary/'scripts/rotation_shuffle_aba_probe.py';raw=p.read_bytes();tree=ast.parse(raw)
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'inverse','fixed_shuffles'}]
 assert len(nodes)==2
 forbidden={'open','eval','exec','compile','__import__','read_text','read_bytes','write_text','write_bytes'}
 for n in nodes:
  assert not n.decorator_list
  for z in ast.walk(n):
   assert not isinstance(z,(ast.Import,ast.ImportFrom))
   if isinstance(z,ast.Call):
    assert not(isinstance(z.func,ast.Name) and z.func.id in forbidden)
    assert not(isinstance(z.func,ast.Attribute) and z.func.attr in forbidden)
 env={'SIZE':N}; exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(p)+':pure-functions','exec'),env)
 menu=env['fixed_shuffles']();assert len(menu)==337
 seen={};rows=[]
 for k in KEYS:
  q=keyword_q(k);assert q[0]==0 and sorted(q)==list(range(N))
  prior=[name for name,b in menu.items() if b==q]; alias=seen.get(tuple(q))
  rows.append({'keyword':k,'Q':q,'Q_sha256':digest(canonical(q)),'historical_exact_matches':prior,'same_screen_alias':alias,'execute':not prior and alias is None})
  seen.setdefault(tuple(q),k)
 return {'historical_menu_count':337,'provider':pin(p,'scripts/rotation_shuffle_aba_probe.py'),'executed_definitions_only':['inverse','fixed_shuffles'],'external_payload_reads_by_definitions':0,'rows':rows,'unique_new_Q':sum(r['execute'] for r in rows)}

def controls():
 checks=[];fixtures=[]
 def check(label,value):
  assert value,label;checks.append(label)
 for n,(aid,alphabet) in enumerate([('EN27','ABCDEFGHIJKLMNOPQRSTUVWXYZ '),('FI30','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 '),('EN31','ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?'),('FI34','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?')]):
  rng=random.Random(202610150022+n);q=keyword_q(KEYS[n]);v=40+n;rho=8+11*n;ranks=[rng.randrange(len(alphabet)) for _ in range(116+n)]
  w,s=encode(ranks,q,v,rho);wo,so=encode(ranks,q,v,rho,True)
  check(aid+'_literal_wire',w==wo);check(aid+'_every_state',s==so)
  check(aid+'_derive_complete_key',derive(w[:2],ranks[:2],q)==(v,rho))
  d=decode(w,q,v,rho,alphabet)
  check(aid+'_all_plaintext',d['text']==''.join(alphabet[x] for x in ranks) and d['stop'] is None)
  check(aid+'_header_carry',d['after_header']==s[14] and d['final_state']==s[-1])
  check(aid+'_postfirst_state',s[0]==[(w[0]+q[i])%N for i in range(N)])
  check(aid+'_numeric_prefix',encode([alphabet.index(c) for c in d['text']],q,v,rho)[0]==w)
  altered=list(w);altered[2]=(altered[2]+1)%N
  check(aid+'_crib_corruption',encode(ranks[:24],q,v,rho)[0]!=altered[:24])
  fixtures.append({'inventory':aid,'keyword':KEYS[n],'v':v,'rho':rho,'ranks':ranks,'wire':w,'all_plaintext_exact':True,'known_public_control_not_blind_recovery':True})
 q=keyword_q(KEYS[0]);alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
 w,s=encode([0,1,2,3],q,0,0);d=decode(w,q,0,0,alphabet)
 check('first_zero_allowed',d['text']=='ABCD' and d['stop'] is None and d['cuts'][0]==0)
 w,s=encode([1,0,2],q,0,0);d=decode(w,q,0,0,alphabet)
 check('later_zero_stop_before_update',w[0]==w[1] and d['text']=='B' and d['stop']['reason']=='LATER_ZERO_CUT' and d['final_state']==s[0])
 w,s=encode([1,2,3],q,0,0);d=decode(w,q,0,0,alphabet)
 check('unused_zero_letter_allowed',d['text']=='BCD' and d['stop'] is None)
 w,s=encode([1,29,2],q,40,5);d=decode(w,q,40,5,alphabet)
 check('invalid_rank_stop_before_update',d['text']=='B' and d['stop']['rank']==29 and d['final_state']==s[0])
 check('unicode_NFC_keyword_alias',keyword_q('va\u0308ina\u0308mo\u0308inen')==keyword_q('V\u00c4IN\u00c4M\u00d6INEN'))
 check('unsupported_Finnish_plaintext_not_repaired','\u00c4' not in alphabet)
 check('case_keyword_alias',keyword_q('lumikki')==keyword_q('LUMIKKI'))
 return {'status':'PASS','checks':len(checks),'labels':checks,'fresh_known_complete_key_fixtures':4,'blind_fitted_gate_credit':0,'fixtures':fixtures,'canonical_reads':0}

def prepare(primary,workroot):
 out=workroot/OUT;assert not out.exists()
 rows,alph,pins,counts=source_packet(primary);duplicates=menu_clearance(primary);test=controls()
 save(out/'CONTROLS.json',test);save(out/'DUPLICATES.json',duplicates)
 source=(workroot/SCRIPT).read_bytes();save(out/'PREPARED.json',{'status':'PREPARED NO CANONICAL ACCESS','counts':counts,'new_Q_count':duplicates['unique_new_Q'],'scientific_inputs':pins+[duplicates['provider']],'source':{'path':SCRIPT,'bytes':len(source),'sha256':digest(source)},'control_checks':test['checks'],'canonical_reads':0,'command':'python scripts/tier1_keyword_rotate_cribs.py --run --primary <primary_repo> --authorization ROOT_APPROVED_SCREEN22'})
 (out/'SOURCE_SNAPSHOT.py').write_bytes(source)
 (out/'REPRODUCE.md').write_text('Status: prepared Tier1 screen22; execution requires root authorization.\n\nPython3 standard library. Exact inputs are pinned in PREPARED.json.\nPrepare in a fresh result directory using --prepare --primary <primary_repo>; then --run with --authorization ROOT_APPROVED_SCREEN22.\nBulk JSONL/gzip outputs are under ignored generated/; MANIFEST.json supplies their raw and decoded hashes.\nFour public known-key controls provide zero blind fitted-gate credit. No old module/CLI runs.\n',encoding='utf-8')
 print(json.dumps({'status':'PREPARED','source_sha256':digest(source),'source_bytes':len(source),'controls':test['checks'],'new_Q':duplicates['unique_new_Q'],'counts':counts},sort_keys=True))

def forced_cuts(wire,q):
 assert len(wire)>=2
 d=[(wire[0]+q[i])%N for i in range(N)];cuts=[]
 for c in wire[1:]:
  j=d.index(c);cuts.append(j);d=step(d,j,q)
 return cuts

def run(primary,workroot,authorization):
 assert authorization=='ROOT_APPROVED_SCREEN22';out=workroot/OUT;pre=load(out/'PREPARED.json')
 assert not(out/'ACTUAL_STARTED.json').exists() and not(out/'RESULT.json').exists()
 assert digest((workroot/SCRIPT).read_bytes())==pre['source']['sha256']
 for r in pre['scientific_inputs']:
  b=(primary/r['path']).read_bytes();assert len(b)==r['bytes'] and digest(b)==r['sha256']
 rows,alph,pins,counts=source_packet(primary);duplicates=load(out/'DUPLICATES.json');t0=time.monotonic()
 save(out/'ACTUAL_STARTED.json',{'status':'STARTED sole canonical batch','authorization':authorization,'time_utc':time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime()),'canonical_reads_before_marker':0})
 raw=(primary/EYES).read_bytes();assert digest(raw)==EYE_SHA;msgs=json.loads(raw)['messages'];assert set(msgs)==set(NAMES)
 wires={n:msgs[n]['values'][1:] for n in NAMES}
 assert [len(msgs[n]['values']) for n in NAMES]==[99,103,118,102,137,124,119,120,114]
 generated=out/'generated';generated.mkdir(exist_ok=True)
 files={name:gzip.open(generated/(name+'.jsonl.gz'),'wb') for name in ['TRIALS','FORCED_CUTS','CANDIDATES','OUTPUTS']}
 def emit(name,x):files[name].write(canonical(x))
 tally=Counter();supports=[];candidate_origins={};allkeys=[];prefix_checks=full_checks=body_checks=0;readitems=[];readseen={}
 for keyrow in duplicates['rows']:
  k=keyrow['keyword'];q=keyrow['Q']
  if not keyrow['execute']:
   tally['duplicate_tuples']+=1248;continue
  cutby={n:forced_cuts(wires[n],q) for n in NAMES};union=set().union(*(set(z) for z in cutby.values()));offsets={a['id']:[v for v in range(N) if all((j-v)%N<a['size'] for j in union)] for a in alph}
  support={'keyword':k,'interior_support_count':len(union),'interior_support':sorted(union),'eligible_offsets':offsets,'later_zero_cut_events':sum(z.count(0) for z in cutby.values()),'events':sum(map(len,cutby.values()))}
  supports.append(support)
  for n,z in cutby.items():emit('FORCED_CUTS',{'keyword':k,'message':n,'cuts_at_canonical_c2_onward':z})
  for a in alph:
   A=a['characters']
   for r in rows:
    trial={'keyword':k,'inventory':a['id'],'source':r['id'],'group':r['group'],'source_length':r['length']}
    if not all(c in A for c in r['text']):trial['status']='UNSUPPORTED';tally['unsupported']+=1;emit('TRIALS',trial);continue
    if len(r['text'])<2:trial['status']='UNIDENTIFIED_SHORT';tally['short']+=1;emit('TRIALS',trial);continue
    ranks=[A.index(c) for c in r['text']];anchor=r['members'][0];v,rho=derive(wires[anchor][:2],ranks[:2],q);trial.update(v=v,rho=rho)
    expected,states=encode(ranks,q,v,rho);mismatches=[]
    for n in r['members']:
     actual=wires[n][:len(ranks)];tally['member_checks']+=1
     mismatch=next((i for i,(x,y) in enumerate(zip(expected,actual)) if x!=y),None)
     if mismatch is not None:mismatches.append({'message':n,'event':mismatch,'expected':expected[mismatch],'actual':actual[mismatch]})
    assert expected[:2]==wires[anchor][:2]
    trial['whole_corpus_cut_admissible']=v in offsets[a['id']] and not support['later_zero_cut_events']
    if mismatches:
     trial['status']='CRIB_CONTRADICTION';trial['first_mismatches']=mismatches;tally['contradictions']+=1
    else:
     trial['status']='COMPLETE_CRIB_KEY';tally['crib_keys']+=1;token=(k,a['id'],v,rho)
     if token not in candidate_origins:candidate_origins[token]=[];allkeys.append(token)
     candidate_origins[token].append({'source':r['id'],'group':r['group'],'members':r['members'],'length':len(ranks),'text':r['text']})
    emit('TRIALS',trial)
 for idx,token in enumerate(allkeys):
  k,aid,v,rho=token;q=keyword_q(k);A=next(a['characters'] for a in alph if a['id']==aid);origins=candidate_origins[token];cid='C%05d'%idx
  emit('CANDIDATES',{'id':cid,'keyword':k,'inventory':aid,'v':v,'rho':rho,'origins':origins,'complete_key':True})
  for n in NAMES:
   d=decode(wires[n],q,v,rho,A);text=d['text'];ranks=[A.index(c) for c in text]
   assert encode(ranks,q,v,rho)[0]==wires[n][:len(text)];prefix_checks+=1
   if d['stop'] is None:full_checks+=1
   if d['stop'] is None and d['after_header'] is not None:
    state=d['after_header'];back=[]
    for p in ranks[15:]:j=(p+v)%N;back.append(state[j]);state=step(state,j,q)
    assert back==wires[n][15:];body_checks+=1
   known=max([z['length'] for z in origins if n in z['members']]+[0]);uncribbed=text[known:]
   record={'candidate':cid,'keyword':k,'inventory':aid,'v':v,'rho':rho,'message':n,'prefix_text':text,'cribbed_prefix_length':known,'uncribbed_text':uncribbed,'stop':d['stop'],'ordinary_prefix_reencryption':True,'ordinary_full_reencryption':d['stop'] is None}
   emit('OUTPUTS',record)
   if uncribbed:
    readtoken=(uncribbed,known)
    if readtoken not in readseen:
     item={'id':'P%05d'%len(readitems),'text':uncribbed,'cribbed_prefix_length':known,'origins':[]};readseen[readtoken]=item;readitems.append(item)
    readseen[readtoken]['origins'].append({'candidate':cid,'message':n})
 for f in files.values():f.close()
 save(out/'SUPPORT.json',{'status':'EXACT NECESSARY INTERIOR_CUT_ADMISSIBILITY','rows':supports,'no_p_value_or_language_score':True,'full_nine_events':sum(len(wires[n])-1 for n in NAMES),'first_cuts_not_pooled':True})
 save(out/'READING_PACKET.json',{'status':'PENDING ROOT READING' if readitems else 'EMPTY NO READING CREDIT','items':readitems,'items_count':len(readitems),'characters':sum(len(x['text']) for x in readitems)})
 result={'status':'COMPLETED TIER1; READING PENDING' if readitems else 'COMPLETED NOTHING: NO CRIB KEYS OR TEXT','counts':counts,'tallies':dict(tally),'distinct_complete_crib_keys':len(allkeys),'ordinary_prefix_reencryptions':prefix_checks,'ordinary_full_message_reencryptions':full_checks,'ordinary_carried_body_reencryptions':body_checks,'reading_items':len(readitems),'reading_characters':sum(len(x['text']) for x in readitems),'canonical_reads':1,'elapsed_seconds':round(time.monotonic()-t0,6),'source':pre['source'],'input':pin(primary/EYES,EYES),'fitted_solver_runs':0,'nulls':0,'historical_transferred_negatives':0,'complete_decoder_explains_all_nine':False,'scope':'eight keyword Q, ordered initial rotation, slope1, exact small inventories/source312/c0metadata/c1text/header15carry/commonreset; unused zero allowed; later zero invalid'}
 assert tally['unsupported']+tally['short']+tally['contradictions']+tally['crib_keys']+tally['duplicate_tuples']==counts['nominal_tuples']
 save(out/'RESULT.json',result)
 manifest=[]
 for p in sorted(generated.iterdir()):
  raw=p.read_bytes();decoded=gzip.decompress(raw)
  manifest.append({'path':p.relative_to(out).as_posix(),'bytes':len(raw),'sha256':digest(raw),'decoded_bytes':len(decoded),'decoded_sha256':digest(decoded),'rows':decoded.count(b'\n')})
 save(out/'MANIFEST.json',{'status':'generated outputs ignored; pinned for exact regeneration','files':manifest})
 print(json.dumps(result,sort_keys=True))

def main():
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--prepare',action='store_true');g.add_argument('--run',action='store_true');p.add_argument('--primary',required=True);p.add_argument('--authorization');a=p.parse_args()
 primary=Path(a.primary).resolve();workroot=Path(__file__).resolve().parents[1]
 if a.prepare:prepare(primary,workroot)
 else:run(primary,workroot,a.authorization)
if __name__=='__main__':main()
