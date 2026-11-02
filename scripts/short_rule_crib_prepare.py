"""Stage0 exact pins/replays, compact-menu reconstruction, owned public sources."""
from short_rule_crib_common import *
import ast,shutil,urllib.request

def menu():
 compact=read(MENUROOT/'MENU_COMPACT.json');p=G/'MENU.json'
 tree=ast.parse((ROOT/'scripts/b2_eye_crib_menu.py').read_text());formulas=next(ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='FORMULAS'for t in n.targets))
 obj={k:v for k,v in compact.items()if k not in['schema','full_menu_sha256','formula_source']};obj['step']=921;obj['alphabets']={}
 for a,rows in compact['alphabets'].items():
  A=int(a);out=[]
  for i,(crib,refs)in enumerate(rows):
   ps=[]
   for ref in refs:
    if ref[0]=='T':r=dict(kind='template',template=ref[1])
    elif ref[0]=='F':
     j=ref[1];r=dict(kind='well_known_formula',index=j,phrase=formulas[A][j],source='Predeclared conventional wording; a hypothesis, not a quotation-based provenance claim')
    else:
     _,bid,pos,mask,freq=ref;r=dict(kind='public_opening',frequency=freq,book=bid,raw_offset=pos,kinds=sorted(k for k,b in [('sentence',1),('paragraph',2),('chapter',4),('letter',8)]if mask&b))
    ps.append(r)
   out.append(dict(crib=crib,provenance=ps,index=i,symbols=sequence(crib,A)))
  obj['alphabets'][a]=out
 write(p,obj);assert sha(p)==compact['full_menu_sha256']==read(MENUROOT/'EYE_FREEZE.json')['menu_sha256'],('MENU_SHA',sha(p))
 return obj

def ledger():
 pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[];p=ROOT/'notes/IDEAS.md';txt=p.read_text()
 for f in pending:txt=f.read_text()+'\n\n'+txt;folded.append(dict(path=str(f.relative_to(ROOT)),sha256=sha(f)));f.unlink()
 txt=txt.replace('|916-U1 / unstarted|Test CR_ALL with the reader bank supplied and labels and actions hidden, to locate the remaining I_ARC key wall.|UNSTARTED.|Single next agent-only task; no follow-on begun.|','|916-U1 / queued new1245|Test CR_ALL with the reader bank supplied and labels and actions hidden, to locate the remaining I_ARC key wall.|QUEUED as new1245; not taken in923.|No follow-on begun.|')
 text='''<!-- step923 short-rule-crib -->
## Daily summary — November 2, 2026 (UTC), step923 in progress

We are extending the exact opening-guess search to five previously screened short deck rules.
Each rule must reproduce its original encoder and pass fresh artificial-message controls before any Eye trial.
The fixed menu contains4,096 six-character guesses in each of two alphabets.
Eye ciphertext remains unopened while the synthetic stages run.
The I_ARC solver wall from step916 remains recorded, and its reader-bank localization is queued separately as new1245.

## Step923 — Other short-rule opening cribs

|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /923|Exact crib-consistent search for T1,H2,H3,B3,L1 using921’s frozen menu.|IN PROGRESS; synthetic controls precede target access.|[Report](SHORT_RULE_CRIB_20261102.md); no B2 run or922-output access.|

<!-- /step923 short-rule-crib -->

'''
 p.write_text(text+txt)
 (ROOT/'notes/SHORT_RULE_CRIB_20261102.md').write_text('# Short-rule opening cribs — step923\n\nStage0 in progress. Eye input unopened. Start2026-11-02T17:23:19Z; four-hour awake cap,100 machine minutes, one search worker.\n')
 q=read(ROOT/'data/research-map.json');q['nodes'] += [dict(id='iarc-template-crib-wall',parent='stateful',title='I_ARC full-known-text key search walls',kind='test',status='inconclusive',entryCondition='I_ARC delayed deck with hard public-text cribs.',rule='Known text must yield a complete key before a crib recovery gate.',observed='Step916 KP_WALL: unknown labels/readers/actions with all1027 letters supplied,0 keys at600s. Pilot12/96 calls uses2399.715s; no L*. Supplied-label controls2/2 legal keys.',limits='Caps remain UNKNOWN; no Eye decode or gate credit.',next='Reader-bank-supplied wall localization queued as new1245; not taken in923.',description='Preserves the full-known-plaintext practical wall and identifies its separately queued diagnostic.',revisitWhen='A fresh supplied-reader test distinguishes the remaining key bottleneck.',evidence=[dict(path='notes/CRIB_RUNG_20261102.md',label='Step916 report')]),dict(id='short-rule-opening-crib',parent='stateful',title='Other short-rule exact opening guesses',kind='test',status='inconclusive',entryCondition='T1,H2,H3,B3,L1 short rules and frozen921 six-character opening menu.',rule='Own exact synthetic gate and Eye-conditioned controls precede one full menu run.',observed='Step923 in progress; Eye unopened.',limits='No family exclusion, B2 run or922-output access.',next='Finish exact rule controls and frozen per-rule gates.',description='Ports919 exact crib enumeration while retaining all legal keys and caps.',revisitWhen='Own synthetic gate and decoy controls pass.',evidence=[dict(path='notes/SHORT_RULE_CRIB_20261102.md',label='Step923 report')])]
 (ROOT/'data/research-map.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Unsolved; no readable Eye text or key recovered.** Step923 is testing exact six-character opening cribs for T1,H2,H3,B3,L1, with synthetic gates before any Eye access.\n\nStep916 remains KP_WALL; reader-bank-supplied localization is queued as new1245, not taken here.\n\n[Current report](notes/SHORT_RULE_CRIB_20261102.md), [ledger](notes/IDEAS.md), [research map](research-map.html).\n')
 write(R/'LEDGER_FOLD.json',dict(present_at_start=folded,count=len(folded),step916='already present; NEXT marked queued new1245'))
 subprocess.run([sys.executable,str(ROOT/'scripts/build_research_map.py')],check=True);subprocess.run(['node',str(ROOT/'tests/test_research_map.cjs')],check=True)

def replay():
 enc=load('b2enc923',S/'independent898.py');ph=load('b2ph923',S/'checker898.py')
 for src,dst in[(ROOT/'scripts/short_rule_crib923.cpp','search923.dylib'),(ROOT/'scripts/short_rule_crib_counter.cpp','counter923.dylib'),(OLD/'search919.cpp','replay919.dylib'),(OLD/'check919.cpp','check923.dylib'),(D/'source759_904.cpp','source923.dylib'),(D/'detect759_904.cpp','detect759.dylib')]:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/dst)],check=True)
 lib=C.CDLL(str(G/'replay919.dylib'));P=C.c_void_p
 for n,args in[('init898',[C.c_int]),('labels919',[P,P,P,P]),('search919',[P,P,P,C.c_int,P,C.c_int,C.c_double,CALLBACK,P])]:getattr(lib,n).argtypes=args
 def search(c,A,kn):
  lib.init898(A);c=arr(sum(c,[]));kn=arr(kn);labels=np.empty(720*6806*3,np.int32);st=np.zeros(3,np.uint64);n=lib.labels919(ptr(c),ptr(kn),ptr(labels),ptr(st));stats=np.zeros(3,np.uint64);hits=[]
  @CALLBACK
  def emit(k,p):hits.append(dict(key=dict(A=A,w=list(k[:6]),mul=k[6],off=k[7]),plaintext=split(list(p[:1027]))))
  lib.search919(ptr(c),ptr(kn),None,0,ptr(labels),n,120,emit,ptr(stats));assert not stats[2];return dict(labels=labels[:3*n].reshape(-1,3).tolist(),tested_words=int(stats[0]),count=len(hits),hits=hits)
 rr=read(S/'R0.json')['rows'][0];src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/small_key_solver_20261102/generated/plantbook27.npy');seq=np.load(src);rng=random.Random(rr['seed']);offset=rng.randrange(0,int(.2*len(seq))-1027);pt=split(seq[offset:offset+1027].tolist());k=enc.key(rng,27);assert k==rr['true_key']and digest(pt)==rr['plaintext_hash'];cipher=enc.encode(pt,**k);out=search(cipher,27,sum(pt,[]));assert out['count']==1 and out['tested_words']==rr['tested_words']and out['hits']==[dict(key=k,plaintext=pt)];assert ph.physical(pt,k)==cipher
 # Explicitly authorized historical919 gate replay; no922 output paths used.
 other=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/b2_crib_rung_20261102/generated');case='gate_27_0_PLANT';inp=read(other/f'gate_inputs/{case}.json');ap=other/f'gate_sealed_answers/{case}.json';expected=next(r for r in read(OLD/'GATE_INPUT_COMMITMENT.json')['rows']if r['case']==case);assert sha(ap)==expected['answer_sha256']and sha(other/f'gate_inputs/{case}.json')==expected['sha256'];ans=read(ap);p=ans['packet'];idx=ans['true_index'];old=read(other/f'gate_outputs/{case}.json')['searches'][idx];gate=search(p['ciphertext'],27,known(p['plaintext'][0][:6]));assert all(gate[x]==old[x]for x in gate);assert gate['count']==1 and gate['hits'][0]['plaintext']==p['plaintext'];assert ph.physical(p['plaintext'],p['key'])==p['ciphertext']
 write(R/'REPLAY.json',dict(passed=True,R0=dict(count=out['count'],tested_words=out['tested_words'],plaintext_sha256=digest(pt)),gate919=dict(count=gate['count'],tested_words=gate['tested_words'],answer_sha256=sha(ap),deterministic_fields_exact=True)))

def sources():
 rows=[];ex={r['book']for r in read(B/'BOOKS.json')['rows']};compact=read(MENUROOT/'MENU_COMPACT.json');ex|={r[1]for rs in compact['alphabets'].values()for _,refs in rs for r in refs if r[0]=='B'}
 local=read(ROOT/'results/eye_map_source_20261030/generated/books.json')
 for A,bid in[(27,76),(27,120),(30,36190),(30,45046)]:
  assert bid not in ex;dest=G/f'pg{bid}.txt';ref=next((r for r in local if r['book']==bid),None);url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if ref and(ROOT/ref['path']).exists():shutil.copyfile(ROOT/ref['path'],dest);assert sha(dest)==ref['sha256']
  else:dest.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=dest.read_text(encoding='utf-8-sig');title=re.search(r'^Title:\s*(.*)',raw,re.M);lang=re.search(r'^Language:\s*(.*)',raw,re.M);assert lang and('English'if A==27 else'Finnish')in lang[1]
  s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert s and e;text=normalize(raw[s.end():e.start()],A);(O/f'text{bid}.txt').write_text(text);np.save(O/f'seq{bid}.npy',arr(sequence(text,A)))
  rows.append(dict(A=A,book=bid,title=title[1]if title else'',url=url,raw_sha256=sha(dest),normalized_sha256=sha(O/f'text{bid}.txt'),characters=len(text),disjoint_from_902_919_921=True))
 write(R/'SOURCES.json',rows)

def run():
 checkpoint('stage0_before');t=time.monotonic();write(R/'START.json',dict(start_utc=START.isoformat(),awake_cap_seconds=14400,machine_cap_seconds=6000,max_workers=2,actual_search_workers=1,owned_paths=['scripts/short_rule_crib*','results/short_rule_crib_20261102/','notes/SHORT_RULE_CRIB_20261102.md','ledger files'],eye_access_stage4_only=True))
 files=[S/x for x in['search898.cpp','independent898.py','checker898.py']]+[OLD/x for x in['search919.cpp','check919.cpp','CRIB_MODE.md','GATE.md']]+[ROOT/'results/marathon53_20261102'/x for x in['small896.py','rebuild896.py']]+[MENUROOT/x for x in['EYE_FREEZE.json','MENU_COMPACT.json','MENU.md']]+[ROOT/'results/small_key_longjob_20261102'/x for x in['READABILITY_V3.md','readability917.py']]+[D/x for x in['plan904.py','filler904.py','nulls904.py','source759_904.cpp','detect759_904.cpp']]
 pins=[]
 for p in files:
  rel=str(p.relative_to(ROOT));assert p.read_bytes()==subprocess.check_output(['git','show','HEAD:'+rel]);pins.append(dict(path=rel,sha256=sha(p),bytes=p.stat().st_size))
 assert sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 menu();write(R/'PINS.json',dict(files=pins,menu_rebuilt_sha256=sha(G/'MENU.json'),raw_eye_access=False));ledger();replay()
 m=types.ModuleType('common904');m.__dict__.update(globals());sys.modules['common904']=m;load('plan923',D/'plan904.py').run();sources();charge('stage0_pins_replay_sources_ledger',time.monotonic()-t+3,includes_initial_compilation_allowance=3);checkpoint('stage0_complete',passed=True)
if __name__=='__main__':run()
