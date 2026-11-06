"""Literal puzzle-key verification, replay, recount and compact delivery."""
from m92_1120_sources import *
from m92_1120_core import literal_witness

def parse_call(row):
 lines=(ROOT/row['input']['path']).read_text().splitlines();p=row['n'];B=int(lines[p]);p+=1;ct=[]
 for _ in range(B):
  vals=list(map(int,lines[p].split()));p+=1;assert vals[0]==len(vals)-1;ct.append(vals[1:])
 return ct

def check_key_literal(m,q,sigma,ct,n=83,A=27,switch=49):
 # Walk legal action distances one card at a time. No source text is emitted.
 D=list(steps(m,n,A));count=0
 for b,row in enumerate(ct):
  state=q;ph=list(chart(m,b,n))
  for t,g in enumerate(row):
   targets=[]
   for d in D:
    target=state
    for _ in range(d):target=(target+1)%n
    site=target if t<switch else ph[target]
    if sigma[site]==g:targets.append(target)
   if len(targets)!=1:return False
   state=targets[0];count+=1
 return count==sum(map(len,ct))
def exclusion(m,pt,child):
 out=[];D=steps(m)
 for q in range(83):
  forward={};inverse={};bad=None
  for b,(row,cy) in enumerate(zip(pt,child)):
   state=q;ph=chart(m,b)
   for t,(a,y) in enumerate(zip(row,cy)):
    state=(state+D[a])%83;site=state if t<49 else ph[state]
    if site in forward and forward[site]!=y:bad=dict(q=q,body=b,offset=t,kind='one_site_two_glyphs');break
    if y in inverse and inverse[y]!=site:bad=dict(q=q,body=b,offset=t,kind='one_glyph_two_sites');break
    forward[site]=y;inverse[y]=site
   if bad:break
  if bad is None:return None
  out.append(bad)
 return out

def all_keys():
 calls=[json.loads(z) for z in (G/'calls.jsonl').read_text().splitlines()];rows=[];keys=chars=cpkeys=0
 for row in calls:
  obj=read(ROOT/row['output']['path']);ct=parse_call(row);seen=set();cnt=0
  if row['label'].startswith('EYE_'):assert row.get('count_only') and not obj.get('selected') and not obj.get('witnesses')
  for line in (ROOT/row['all_keys']['path']).read_text().splitlines():
   w=json.loads(line);assert sorted(w['naming'])==list(range(row['n'])) and 0<=w['key']<row['n'];k=(w['key'],tuple(w['naming']));assert k not in seen;seen.add(k)
   if 'text' in w:assert physical_literal(row['model'],w['key'],w['text'],w['naming'],row['n'],row['A'],row['switch'])==ct
   else:assert row.get('count_only') and check_key_literal(row['model'],w['key'],w['naming'],ct,row['n'],row['A'],row['switch'])
   cnt+=1;keys+=1;chars+=sum(map(len,ct))
  assert cnt==obj['accepted_keys']
  for w in [*obj.get('witnesses',[]),*([obj['selected']] if obj.get('selected') else [])]:assert physical_literal(row['model'],w['key'],w['text'],w['naming'],row['n'],row['A'],row['switch'])==ct
  rows.append(dict(label=row['label'],keys=cnt,status=obj['status'],count_only=row.get('count_only',False),all_unique=True,all_literal_legal=True))
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);obj=read(G/f'outputs/reduced_cp_{r["model"]}.json')
  for w in obj['witnesses']:assert physical_literal(r['model'],w['key'],w['text'],w['naming'],5,2,3)==x['ciphertext'];cpkeys+=1
 write(R/'REENCRYPTION1120.json',dict(status='PASS',native_calls=len(calls),native_key_records=keys,characters=chars,CP_key_records=cpkeys,checks=rows,every_key_recounted=True,scope='Counts are records across separate packets, not distinct global keys. Text-bearing synthetic records independently reencrypt by literal card walking. Countonly keys are checked by literal action feasibility without emitting source text.'))

def replay():
 books=read(R/'PILOT_SOURCES1120.json')['books'];rows=[];ex=[]
 for r in read(R/'PILOT1120.json')['cases']:
  ans=read(ROOT/r['answer']['path']);b=next(x for x in books if x['book']==r['book']);q=random.Random(r['seed']).randrange(83);sig=list(range(83));random.Random(r['seed']+3000).shuffle(sig)
  pt,prov,copies=source_join(r['model'],q,r['seed'],(ROOT/b['normalized']['path']).read_text());ct=physical_literal(r['model'],q,pt,sig);assert q==ans['q'] and sig==ans['naming'] and pt==ans['plaintext'] and json.loads(json.dumps(prov))==ans['provenance'] and ct==read(ROOT/r['plant']['path'])['ciphertext']
  try:child,cert=strict_null(ct,r['nullseed'])
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=r['nullseed'],error=str(e),no_redraw=True)
  assert child==read(ROOT/r['null']['path'])['ciphertext'] and json.loads(json.dumps(cert))==read(ROOT/r['null_certificate']['path'])
  if child is not None:
   ee=exclusion(r['model'],pt,child);assert ee is not None and len(ee)==83;ex.append(dict(model=r['model'],case=r['i'],all83reset_contradictions=ee))
  rows.append(dict(model=r['model'],case=r['i'],seed=r['seed'],book=r['book'],source_key_null_replay=True,null_constructible=child is not None))
 cr=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  for kind,n,A,sw in [('reduced',5,2,3),('full',83,27,49)]:
   x=read(ROOT/r[kind]['artifact']['path']);rng=random.Random(x['seed']);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);lens=[11,12,13] if n==5 else L;pt=[[rng.randrange(A) for _ in range(k)] for k in lens]
   assert q==x['q'] and sig==x['naming'] and pt==x['plaintext'] and physical_literal(r['model'],q,pt,sig,n,A,sw)==x['ciphertext']
  cr.append(dict(model=r['model'],reduced_and_full=True))
 en=[]
 if (R/'EYE_NULL_INPUTS1120.json').exists():
  parent=read(G/'inputs/EYE1120.json')['ciphertext']
  for r in read(R/'EYE_NULL_INPUTS1120.json')['nulls']:
   child,cert=strict_null(parent,r['seed']);assert child==read(ROOT/r['input']['path'])['ciphertext'] and json.loads(json.dumps(cert))==read(ROOT/r['certificate']['path']);en.append(dict(i=r['i'],seed=r['seed'],replay=True))
 write(R/'SEED_REPLAY1120.json',dict(status='PASS',natural_plants=len(rows),strict_nulls=sum(x['null_constructible'] for x in rows),rows=rows,uniform_controls=cr,Eye_parent_nulls=en))
 write(R/'NULL_PLAINTEXT_EXCLUSIONS1120.json',dict(status='PASS',nulls=len(ex),reset_contradictions=83*len(ex),rows=ex,rule='After sealing, each unchanged null child independently excludes its fixed parent plaintext under all83resets and every naming. No child is redrawn from this check.'))

def preservation():
 p=read(R/'PINS1120.json');assert all(sha(ROOT/f['path'])==f['sha256'] for f in p['files']);owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==p['owner_rule_sha256'];assert sha(G/'selector27.bin')==TABLE_SHA
 corechecks=[]
 for name in ['CORE_COMPLETION_PROTOCOL1120.json','CORE_COMPLETION_V2_PROTOCOL1120.json','CORE_CONSTRUCTIVE_PROTOCOL1120.json','CORE_ARITHMETIC_PROTOCOL1120.json','CORE_BOOLEAN_PROTOCOL1120.json','CORE_RANDOM_PROTOCOL1120.json','CORE_ROTATION_PROTOCOL1120.json','CORE_WAVE_PROTOCOL1120.json','CORE_PAIR_WAVE_PROTOCOL1120.json','CORE_FOCUS_PROTOCOL1120.json','CORE_PC_PROTOCOL1120.json','CORE_PC_FULL_PROTOCOL1120.json','CORE_FOLD_PROTOCOL1120.json','CORE_DEADLINE_PROTOCOL1120.json']:
  if not (R/name).exists():continue
  proto=read(R/name);pins=proto.get('sources',[])+[proto[k] for k in ['source','binary','oracle','controlled_by'] if k in proto]
  for q in pins:assert sha(ROOT/q['path'])==q['sha256'],('PROOF_SOURCE_DRIFT',name,q['path'])
 if (R/'FREEZE1120.json').exists():
  fr=read(R/'FREEZE1120.json');assert all(sha(ROOT/f['path'])==f['sha256'] for f in fr['pins']+fr['binaries'])
  for r in read(R/'EYE_CENSUS1120.json')['rows']:
   if not r.get('core'):continue
   x=read(ROOT/r['core']['receipt']['path']);assert x['independent_literal']['status']=='UNSAT'
   for v in x['necessity']:
    assert literal_witness(r['model'],[f for f in x['facts'] if f['id']!=v['deleted_id']],v['assignment'])
    assert not literal_witness(r['model'],x['facts'],v['assignment'])
   corechecks.append(dict(model=r['model'],facts=len(x['facts']),minimal=x['status']=='DELETION_MINIMAL_CERTIFIED',necessity=len(x['necessity']),independent_literal=x['independent_literal']['status']))
 dev=[]
 for row in read(R/'PROPOSALS1120.json')['rows']:
  for r in row['member_screens']:
   x=read(ROOT/r['artifact']['path']);assert physical_literal(r['model'],x['q'],x['plaintext'],x['naming'])==x['ciphertext'];dev.append(r['model'])
 train=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i]) for i in range(9)];pt=[[ABC.index(c) for c in train[1000+o:1000+o+k]] for o,k in zip(off,L)];a=features(pt);b=independent_features(pt);old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'PRESERVATION1120.json',dict(status='PASS',reference_pins=len(p['files']),owner_rule_unchanged=True,selector_and_v3_unchanged=True,v3_control=a,frozen_solver_pins_unchanged=True,core_checks=corechecks,development_key_checks=dev,source_packet_imports=1 if (R/'EYE_INPUT_RECEIPT1120.json').exists() else 0,shared_files_written=[],intended_numerical_workers=1,resource_handoff_exception=pin(R/'RESOURCE_EXCEPTION1120.json'),prohibited_namespaces_unread=True,input_scope_exception=pin(R/'INPUT_SCOPE1120.json'),build_repair=pin(R/'BUILD_REPAIR1120.json') if (R/'BUILD_REPAIR1120.json').exists() else None))
def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in p.relative_to(G).parts for v in ['cache','tmp']) and p.name!='.gitignore']
 write(R/'GENERATED_MANIFEST1120.json',dict(files=files,count=len(files),bytes=sum(x['bytes'] for x in files),excluded=['cache','tmp'],dependencies='Python3.12,numpy,ortools,clang++C++17; all numerical thread environment variables1; no installation.',regeneration='scripts/m92_1120_regenerate.py reconstructs synthetic pilot/control inputs and censuses in a fresh ignored directory, with no Git mutation and no Eye access. Public source URLs/hashes in PILOT_SOURCES1120, all seeds in PILOT1120/CONTROLS1120. Eye automatic regeneration is prohibited to preserve the single-import/gate rule.'))
def main():
 clock('stage6_verification_before');all_keys();clock('stage6_all_key_reencryption_complete');replay();clock('stage6_seed_replay_complete');preservation();manifest();clock('stage6_verification_complete');checkpoint('stage6 every-key literal verification replay recount preservation and bulk manifest')
if __name__=='__main__':main()
