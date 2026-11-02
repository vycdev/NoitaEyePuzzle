"""Pins and explicitly requested historical synthetic replay. No target loader."""
from short_rule_map932_common import *
from short_rule_map932_reference import expand
from short_rule_map932_physical import rebuild_key,physical_encrypt

def fold(phase):
 pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
 rows=[];ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
 for p in pending:
  content=p.read_text();marker='## Folded lane handoff — '+p.stem
  # Moving a handoff one directory up must keep its relative evidence links.
  def link(match):
   target=match.group(1)
   if '://'in target or target.startswith(('/', '#')):return match.group(0)
   path,sep,anchor=target.partition('#');relative=os.path.relpath(os.path.normpath(str(p.parent/path)),str(ledger.parent))
   return ']('+relative+(sep+anchor if sep else '')+')'
  relocated=re.sub(r'\]\(([^)]+)\)',link,content)
  if marker not in text:text+='\n\n'+marker+'\n\n'+relocated+'\n'
  rows.append(dict(file=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,already_folded=marker in ledger.read_text()))
  p.unlink()
 if rows:ledger.write_text(text)
 old=read(R/'LEDGER_FOLD.json')if(R/'LEDGER_FOLD.json').exists()else{}
 previous=old.get(phase,{}).get('rows',[])
 old[phase]=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=previous+[r for r in rows if r['file']not in {x['file']for x in previous}])
 write(R/'LEDGER_FOLD.json',old)
 return rows

def replay():
 clock('stage0_before');t=time.monotonic()
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 write(R/'START.json',dict(start_utc=START.isoformat(),commit=commit,awake_cap_seconds=12600,numerical_cap_seconds=2700,numerical_workers=1,raw_eye_access=False))
 fold('stage0')
 paths=[ROOT/'results/marathon53_20261102'/s for s in ['small896.py','rebuild896.py']]
 paths += [p for pattern in ['small_key_gate*','h3_key_gate_longjob.py','h3_fullkey926*','b2_eye_a27_longjob.py','b2_gate_collect928.py','short_rule_crib*']for p in (ROOT/'scripts').glob(pattern)if p.is_file()]
 paths += [ROOT/'results/natural_forms_20261102/vendor/core751.cpp',ROOT/'results/map_transport_20261102/MAPW_SIDES.json',ROOT/'results/crib_rung_20261102/FORM.json']
 hashes={str(p.relative_to(ROOT)):sha(p)for p in sorted(set(paths))}
 fixed=dict(w=[1,4,7,10,13,16],mul=17,off=29);encoders=[]
 for rule in RULES:
  for A in [27,30]:
   k=dict(A=A,**fixed);a=expand(params(k,rule));b=rebuild_key(params(k,rule));assert all(a[f]==b[f]for f in b)
   encoders.append(dict(rule=rule,A=A,reference_file_sha256=hashes['results/marathon53_20261102/small896.py'],physical_file_sha256=hashes['results/marathon53_20261102/rebuild896.py'],pin_key=k,expanded_encoder_sha256=digest(b)))
 # The committed FORM contains only coordinates/classes/opening summary facts.
 f=read(ROOT/'results/crib_rung_20261102/FORM.json');h=f['passages'];assert len(h)==18
 write(R/'MAP_COORDINATES.json',dict(lengths=L,passages=h,tree=TREE,same_body=[dict(i=1,j=1,start=31,other_start=61,length=25,offset=30),dict(i=2,j=2,start=36,other_start=71,length=25,offset=35)],indexing='zero-based c1, exclusive end',source='results/crib_rung_20261102/FORM.json',source_sha256=sha(ROOT/'results/crib_rung_20261102/FORM.json')))
 rows=[]
 for rule in RULES:
  try:
   if rule=='B2':
    # 923 has only five non-B2 cohorts. Use the explicitly named 918 B2 pilot.
    base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/small_key_longjob2_20261102/generated/pilot')
    q=read(base/'sealed_truth/00_PLANT.json');inp=read(base/'inputs/00_PLANT.json');pt=q['plaintext'];k=q['key'];cipher=inp['ciphertext'];files=[base/'sealed_truth/00_PLANT.json',base/'inputs/00_PLANT.json'];sub='923 has no B2 cohort; replay stored918 B2 pilot read-only instead'
   else:
    p=ROOT/f'results/short_rule_crib_20261102/generated/gate_answers/{rule}_27_0_PLANT.json';q=read(p)['packet'];pt=q['plaintext'];k=q['key'];cipher=q['ciphertext'];files=[p];sub=None
   a=expand(params(k,rule));b=rebuild_key(params(k,rule));assert encode(pt,a)==cipher==physical_encrypt(pt,b);assert decode(cipher,b)==pt
   rows.append(dict(rule=rule,label='PASS',characters=1027,ciphertext_sha256=digest(cipher),key_sha256=digest(k),plaintext_sha256=digest(pt),files=[dict(path=str(p),sha256=sha(p))for p in files],substitution=sub))
  except Exception as e:rows.append(dict(rule=rule,label='FAILED_CONTROL',reason=repr(e)))
 base=ROOT/'results/h3_fullkey_20261102/generated/pilot';q=read(base/'sealed_truth/00_PLANT.json');inp=read(base/'inputs/00_PLANT.json');k=q['key'];pt=q['plaintext'];c=inp['ciphertext'];a=expand(params(k,'H3'));b=rebuild_key(params(k,'H3'))
 assert encode(pt,a)==c==physical_encrypt(pt,b)and decode(c,b)==pt
 # Byte-for-byte compare 926's stored production expansion without importing its runtime.
 lib=C.CDLL(str(ROOT/'results/h3_fullkey_20261102/generated/search926.dylib'));lib.init898.argtypes=[C.c_int];lib.init898(27);lib.expand926.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p]
 w=(C.c_int*6)(*k['w']);d=(C.c_int*83)();act=(C.c_int*(27*83))();lib.expand926(w,k['mul'],k['off'],d,act)
 assert list(d)==a['deck']and[list(act[i*83:(i+1)*83])for i in range(27)]==a['actions']
 write(R/'PINS.json',dict(commit=commit,files=hashes,encoders=encoders))
 write(R/'REPLAY.json',dict(rows=rows,h3_926=dict(label='PASS',characters=1027,ciphertext_sha256=digest(c),native_expansion_exact=True,input_sha256=sha(base/'inputs/00_PLANT.json'),truth_sha256=sha(base/'sealed_truth/00_PLANT.json')),label='PASS'if all(r['label']=='PASS'for r in rows)else'FAILED_CONTROL'))
 charge('stage0_pins_and_replay',time.monotonic()-t);clock('stage0_complete',replays=len(rows)+1)

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='fold':clock('final_fold_before');print(canon(fold('final')));clock('final_fold_complete')
 else:replay()
