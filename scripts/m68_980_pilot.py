"""Frozen crib-shape pilot; answers are used for synthetic cribs and grading only."""
from m68_980_common import *
from m68_980_verify import certify

def setup():
 boundary('0 start and pins')
 paths=[ROOT/'scripts'/n for n in ['fnrt976_engine.cpp','fnrt976_run.py','fnc972_engine.cpp','fnc972_rules.cpp','fnc972_reference.py','engrt949_model.py']]
 paths += [ROOT/'results/fn_redteam_976_20261103'/n for n in ['LADDER_FREEZE976.json','ENGINE_SEAL.json','ENGINE_SPEC976.md','GENERATED_MANIFEST.json','REPLICATION976.json']]
 paths += [OLD/n for n in ['PILOT_FREEZE.json','GENERATED_MANIFEST.json','CELL_TABLE.json','ENGINE_SPEC.md','PINS.json']]
 paths += [ROOT/'results/form_templates_20261102'/n for n in ['SKELETON_INPUT.json','GRAMMARS.json','MENU_RULE.md','MENU_BUILD.json','MENU_SOURCES.json','GENERATED_MANIFEST.json']+['SKELETON_'+r+'.md'for r in RULES]]
 paths += [DATA/'MENU.json',DATA/'GROUPS.json']
 manifest=load(OLD/'GENERATED_MANIFEST.json')
 for row in manifest['files']:
  rel=row['path']
  if rel.startswith(('generated/inputs/','generated/answers/','generated/outputs/','generated/controls/')):
   p=OLD/rel;assert p.exists(),str(p);assert sha(p)==row['sha256'],str(p);paths.append(p)
 pins={str(p):{'sha256':sha(p),'bytes':p.stat().st_size}for p in sorted(set(paths))}
 freeze=load(ROOT/'results/fn_redteam_976_20261103/LADDER_FREEZE976.json')
 assert sha(ROOT/'scripts/fnrt976_engine.cpp')==freeze['files']['scripts/fnrt976_engine.cpp']
 save(OUT/'PINS980.json',{'files':pins,'eye_packet_sha256_record_only':'92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f','eye_record':'notes/FREE_NAMING_CRIB_20261103.md','eye_bytes_read':False})
 for name,cmd in [('build976',['clang++','-O3','-Wno-unqualified-std-cast-call','-std=c++17','scripts/fnrt976_engine.cpp','-o',str(GEN/'engine')]),('build972',['clang++','-std=c++17','-O3','-dynamiclib','scripts/fnc972_engine.cpp','-o',str(GEN/'engine972.dylib')])]:
  t=time.monotonic();subprocess.run(cmd,cwd=ROOT,check=True);charge(name,time.monotonic()-t)
 actual=sha(GEN/'engine');expected=freeze['files']['results/fn_redteam_976_20261103/generated/engine']
 save(OUT/'BUILD980.json',{'engine976_sha256':actual,'expected976_sha256':expected,'match':actual==expected,'engine972_sha256':sha(GEN/'engine972.dylib'),'compiler':subprocess.run(['clang++','--version'],capture_output=True,text=True).stdout})
 assert actual==expected,('sealed binary mismatch',actual,expected)
 save(OUT/'PILOT_FREEZE980.json',{'start_utc':'2026-11-03T17:51:23+00:00','shapes':SHAPES,'known_counts':{s:sum(v)for s,v in SHAPES.items()},'choice':'S37 extends every body through position36 inclusive, covering the E1/W1 fork24..27, return28..31, second fork32..35 and start of return36..48; equal ciphertext after a fork is not imposed as equal plaintext.','order':'shape S2,S15,SE,SEW,S37; cells H3,H2,B3,L1,T1,B2 x A27,A30; plant0,1; truth then4wrong','truth_cap':60,'wrong_cap':10,'wrong':'two other-book windows; two single-word substitutions; only letters after the true opening may change','seed_base':980000000,'pilot_machine_seconds':3000,'budget_rule':'Do not start a call whose full cap plus5s exceeds remaining3000s. Record unstarted calls as TIME_LIMIT, never EMPTY.','usable':'both truths exhaustive; every admitted text >=1007/1027 correct and all keys/ciphertexts certified; all8 wrong calls exhaustive empty','ready':'fewest-known usable shape, then frozen shape order; median wrong call<1s and capped fraction<=.05','blinding':'Development plants, not an owner gate; answer use only for crib construction and post-seal grading.','no_eye_access':True})
 boundary('0 pins and builds checkpoint')

def wrong(text,A,shape,seed,kind,other):
 rng=random.Random(seed);alpha=alphabet(A);base=prefixes(text,shape)
 if kind<2:
  # Another public pilot book, never the source book of this plant.
  for i,(row,n)in enumerate(zip(base,OPEN)):
   extra=len(row)-n;off=rng.randrange(len(other)-extra);replacement=list(other[off:off+extra])
   if replacement==row[n:]and extra:replacement[0]=(replacement[0]+1)%A
   row[n:]=replacement
 else:
  # Replace exactly one non-space word fragment in the continuation.
  pool=['amber','copper','silver','stone','water']if A==27 else['kivi','vesi','tuli','maa','ilma']
  candidates=[]
  for b,row in enumerate(base):
   j=OPEN[b]
   while j<len(row):
    if row[j]==A-1:j+=1;continue
    k=j+1
    while k<len(row)and row[k]!=A-1:k+=1
    candidates.append((b,j,k));j=k
  b,j,k=rng.choice(candidates);s=rng.choice(pool);repl=[alpha.index(c)for c in (s*((k-j+len(s)-1)//len(s)))[:k-j]]
  if repl==base[b][j:k]:repl[0]=(repl[0]+1)%(A-1)
  base[b][j:k]=repl
 assert any(a!=b for row,orig in zip(base,text)for a,b in zip(row,orig))
 assert all(row[:n]==orig[:n]for row,orig,n in zip(base,text,OPEN))
 return base

def run():
 boundary('1 pilot begin');freeze=load(OUT/'PILOT_FREEZE980.json');rows=load(OUT/'PILOT_PROGRESS980.json')['rows']if(OUT/'PILOT_PROGRESS980.json').exists()else[];skips=[]
 starts=[json.loads(s)['machine_seconds']for s in(OUT/'CLOCK.jsonl').read_text().splitlines()if json.loads(s)['stage']=='1 pilot begin'];start_machine=min(starts)
 completed={r['name']for r in rows};sealed={r['name']:r for r in map(json.loads,(OUT/'CALLS.jsonl').read_text().splitlines())}if(OUT/'CALLS.jsonl').exists()else{}
 for shape in SHAPES:
  for R in ['H3','H2','B3','L1','T1','B2']:
   for A in [27,30]:
    for i in range(2):
     name=f'{R}_A{A}_{i}';p=plant(name);a=plant(name,True);text=a['source']['plaintext']
     other_id={27:[4980,2917],30:[79313,78699]}[A];other_bid=next(b for b in other_id if b!=a['source']['book'])
     other=[alphabet(A).index(c)for c in (DATA/'books'/f'A{A}_{other_bid}.txt').read_text()]
     for kind in range(-1,4):
      cap=60 if kind==-1 else 10;callname=f'{name}_{shape}_'+('truth'if kind==-1 else f'wrong{kind}')
      if callname in completed:continue
      if used()-start_machine+cap+5>3000:
       skips.append({'name':callname,'reason':'Stage1 50-machine-minute limit'});continue
      crib=prefixes(text,shape)if kind==-1 else wrong(text,A,shape,980000000+10000*list(SHAPES).index(shape)+1000*RULES.index(R)+100*(A==30)+10*i+kind,kind,other)
      if callname in sealed:
       s=sealed[callname];h=[json.loads(line)for line in(GEN/'calls'/(callname+'.jsonl')).read_text().splitlines()][:-1]
      else:s,h=call(callname,p['ciphertext'],crib,A,R,cap)
      certify(callname,p['ciphertext'],h,A,R,text)
      s.update(plant=name,shape=shape,kind='truth'if kind==-1 else f'wrong{kind}')
      # All output bytes are sealed by call() before any grade is calculated.
      if kind==-1:s['correct']=[sum(x==y for b,c in zip(hit['text'],text)for x,y in zip(b,c))for hit in h]
      rows.append(s);save(OUT/'PILOT_PROGRESS980.json',{'rows':rows,'skips':skips,'pilot_machine_seconds':used()-start_machine})
     if kind==3:boundary('1 checkpoint '+name+' '+shape)
 save(OUT/'PILOT_PROGRESS980.json',{'rows':rows,'skips':skips,'pilot_machine_seconds':used()-start_machine})
 boundary('1 pilot search checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
