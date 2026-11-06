"""New craft perspectives, naming quotient and synthetic transport admission."""
from m88_1098_source import *
PEOPLE=['bamboo fly-rod node straightener','cymbal lathe turner','opal doublet lapidary','bellfoundry loam moulder']
STEMS=['fly-rod','cymbal','opal doublet','bellfoundry']
DETAILS={
 'REED16':'A four-bit keyword chooses one of16 irregular sparse banks with cyclic gaps seven2, eleven3, nine4; constant public clock and body charts give copied tails a fixed nonidentity conjugated translation.',
 'ROTOR4':'Four recurring hidden bits choose one extra complement-cycle turn in each of eight body charts (body b uses bit(b-1)mod4); constant clock transports copied tails through the two selected body charts.',
 'OFFSET4':'Four recurring hidden bits choose body-tail clock offset0or1, with minimum3bank and a distinct fixed chart shift; copied tails differ by a constant offset and hence one nonidentity relabelling.',
 'SWITCH8':'Three hidden bits choose common chart switch50through57; copied portions wholly after both switches transport by fixed body charts and their constant clock difference.',
 'ROUTE16':'Four hidden bits choose the quadratic coefficient ordering the complement in every body; copied tails transport through those chosen fixed body charts.',
 'ORDER24':'A24value keyword permutes source ranks1through4 of a fixed irregular bank; a common rank permutation preserves copied words, whose clock/body transport remains a fixed relabelling.',
 'GAP5':'A27value key chooses the rank of a single gap5 among26gaps3; its tail charts and public constant clock give copied words fixed body-to-body relabelling.',
 'GAP26':'A702value key places one gap2 and one gap6 among25gaps3; a constant public clock transports copies through its fixed body charts.',
 'PULSE4':'Four hidden periodic step bits append a public1or2 increment after49; copied tails transport only where their resulting clock difference is constant, to be tested.',
 'PHASE7':'A7value phase chooses when the extra tick in a seven-character tail clock occurs; copied tails require compatible phases to admit one relabelling.',
 'RATE8':'Eight hidden bits select tail clock speed1or2 separately for bodies1through8; same-speed copied tails have constant offsets, unlike opposite-speed copies.',
 'OCTAVE24':'Three hidden bits independently choose one of eight complement rotations in each nonzero body; fixed clock/body charts transport copies, but the whole key space has24bits.'}
def freeze():
 clock('stage1_freeze_before');paths=subprocess.check_output(['git','ls-files','--','notes/*MARATHON*','notes/M[0-9]*','results/*/PERSONAS*','notes/IDEAS.md','data/research-map.json'],text=True).splitlines();safe=[]
 for p in paths:
  if any(x in p.lower() for x in DENY):continue
  if p.endswith('MARATHON88_20261106.md'):continue
  # PERSONAS1089 is craft metadata explicitly requested; no1089 scientific data.
  if ('1095' in p or '1096' in p or '1097' in p or '1089' in p) and 'PERSONAS' not in p:continue
  safe.append(p)
 hay={p:(ROOT/p).read_text() for p in safe};hits={s:[dict(path=p,line=i+1,text=l[:220]) for p,t in hay.items() for i,l in enumerate(t.splitlines()) if s in l.lower()] for s in STEMS}
 assert not any(hits.values()),hits
 write(R/'PERSONAS1098.json',dict(personas=PEOPLE,stems=STEMS,hits=hits,files=[pin(ROOT/p) for p in safe],all_prior_personas=[p for p in safe if 'PERSONAS' in Path(p).name],roles='Four perspectives of this one executor, no subagents. Earlier marathon aliases and every prior safe PERSONAS file checked.'))
 qs=['keyword.{0,50}(bank|clock)','body.{0,30}(offset|toggle|rotation)','switch.{0,30}(hidden|key)','periodic.{0,30}step','public.{0,30}clock','gap.{0,20}(five|5|six|6)']
 nearest={q:[dict(path=p,line=t.count('\n',0,z.start())+1,match=z.group(0)) for p,t in hay.items() if p in ['notes/IDEAS.md','data/research-map.json'] for z in re.finditer(q,t,re.I)][:30] for q in qs}
 rows=[]
 for i,name in enumerate(NAMES):
  m=member(name,0);rows.append(dict(id=name,persona=PEOPLE[i%4],novelty='NEW' if name in NEW else 'EXTENSION',sentence=DETAILS[name],key_count=SIZES[i],key_bits=math.log2(SIZES[i]),free_naming_bits=math.lgamma(84)/math.log(2),anatomy=anatomy(m),nearest='1094two-gap4banks and1091publicclock charts; this is a scoped new finite-key rule, not a new general cipher family.',quotient='Bank[0]=0; rank0 before49 fixes sites0..48 under any source-preserving glyph renaming, and each other rank visits an intersecting49site interval. Thus all ordered bank coordinates agree. With bank fixed, all83sites occur before49, so a remaining naming gauge is identity; distinct tail truth tables are distinct keys. Per-body key choices are not counted again as initial names.',rank=i+1))
 write(R/'NOVELTY1098.json',dict(new=len(NEW),extensions=len(NAMES)-len(NEW),duplicates=0,scope='Scoped complete finite-key recipes only; public clocks, sparse banks and chart conjugation are prior. Each stable recipe differs from every351oldnormalizedgeometry; no1086/new1638 action widening or concurrent1096/1097 work used.',nearest_queries=nearest,rows=[{k:r[k] for k in ['id','novelty','nearest','quotient']} for r in rows],reviewed=[pin(ROOT/'notes/IDEAS.md'),pin(ROOT/'data/research-map.json')]))
 write(R/'CANDIDATES_FREEZE1098.json',dict(before_plants=True,count=len(rows),new=len(NEW),proposals=rows,seeds=[1098010000+k for k in range(4)],key_seeds=[1098012000+k for k in range(4)],naming_seeds=[1098013000+k for k in range(4)],sources='slot0 first4qualified fresh public English prose books; all12proposals paired on same joined windows. No key/source redraw from outputs.',screens_order=['1054labelling-invariant native no-double/injective/readbank facts plus83labels/Pearson<=180/maxcount<=35/36forks/49mask','1085>=12of18copiedpassages detected as nonidentity, disruptive power null0hits; paired detectors agree','whole key space<=2^20 after exact free-naming quotient'],keep='First5 simultaneous passers in frozen priority. Smallkeyirregularbanks and bodybit schedules prioritized by predictedexactmatchingcost*plausibility; switch-only and quadratic-coefficient catalogues follow. Census/selector price then decides local exactscope. Atmost3familiesreachfreshgate.',admission='Atleast3/4 fixed development cases simultaneously pass, universal adjacent banks disjoint for every key schedule, no source/key redraw.',priority=NAMES,source_slots=dict(development=0,gate_slots=[1,2,3]),model=pin(ROOT/'scripts/m88_1098_models.py')))
 checkpoint('freeze twelve small-key recipes and four unused craft personas')
def quotient():
 clock('stage1_quotient_before');rows=[]
 for name in NAMES:
  size=SIZES[NAMES.index(name)];keys=list(range(size)) if size<=1024 else [0,*[1<<(3*j) for j in range(8)],size-1]
  sigs=[];an=[]
  for key in keys:
   m=member(name,key);word=[x for b in range(9) for t in range(136) for x in sites(m,b,t)]
   sigs.append(hashlib.sha256(bytes(pattern(word))).hexdigest());a=anatomy(m);an.append(a)
  assert len(set(sigs))==len(keys),(name,'equivalent keys')
  # Independent exhaustive7! naming quotient for two reduced keys, every family.
  words=[]
  for key in [0,1]:
   sm=member(name,key,7,3);words.append([x for b in range(2) for t in range(14) for x in sites(sm,b,t)])
  equiv=[];checks=0
  for i,w in enumerate(words):
   for j,z in enumerate(words):
    count=0
    for perm in itertools.permutations(range(7)):
     checks+=1
     if all(perm[a]==b for a,b in zip(w,z)):count+=1
    # Reduced banks can coincide when key changes only the full-size catalogue.
    expected=int(pattern(w)==pattern(z));assert bool(count)==bool(expected)
    equiv.append(dict(i=i,j=j,namings=count))
  rows.append(dict(family=name,members=size,bits=math.log2(size),full_table_signatures_checked=len(sigs),distinct=len(set(sigs)),native_all_tested=all(a['native'] for a in an),full_adjacency_checks=len(keys)*1215,reduced_n=7,reduced_permutations=checks,reduced_equivalences=equiv,quotient=1,proof='Every normalized ordered bank has no further glyph-naming symmetry by pre49overlap argument. With common bank, pre49 tables coverall83sites and force identity naming conjugacy. Each tail key value changes at least one full ordered output table. Independent choices in OCTAVE24 change distinct body charts, so8^8distinct; no enumeration of16millionkeys claimed.'))
 write(R/'KEY_QUOTIENT1098.json',dict(rows=rows,proof='Shared physical translation of the entire rule is83fold naming gauge; all bank0 fixed0 remove it. No source-letter renaming is a free-glyph gauge. Reduced finite oracle tests exact criterion by all7!namings; full table signatures certify each<=1024catalogue. OCTAVE24factorizes across8bodies.'))
 clock('stage1_quotient_complete')
def development():
 clock('stage1_measure_before');build_detectors();books=sources(0,'development');rows=[]
 for mi,name in enumerate(NAMES):
  clock('stage1_proposal_before',family=name);cases=[]
  for k,b in enumerate(books):
   seed=1098010000+k;key=random.Random(1098012000+k).randrange(SIZES[mi]);m=member(name,key);pt,prov,copies=source_join(seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(1098013000+k).shuffle(sig);ct=encode(m,pt,sig)
   st=structural(ct);invariant=anatomy(m)['native'] and st['lengths'] and st['forks']==36 and st['mask49'] and st['doubles']==0 and st['labels']==83 and st['pearson']<=180 and st['max_count']<=35
   ms,hits=measures(ct,copies) if invariant else (st,[]);child,nr=loose_block_null(ct,1098016000+100*mi+k) if invariant else (None,None);nm,nh=measures(child) if child is not None else ({},[])
   transport=invariant and ms['copies_found']>=12 and ms['non_identity']>=12 and nm['detected']==0
   checks=dict(invariant=invariant,transport=transport,key_space=SIZES[mi]<=2**20)
   ap=G/f'plants/development_{name}_{k}.json';write(ap,dict(recipe=m,seed=seed,key_seed=1098012000+k,naming_seed=1098013000+k,book=b['book'],plaintext=pt,provenance=prov,copies=copies,naming=sig,ciphertext=ct,hits=hits,null=child,null_hits=nh,null_receipt=nr))
   cases.append(dict(case=k,key=key,book=b['book'],seed=seed,metrics=ms,null_metrics=nm,checks=checks,pass_=all(checks.values()),artifact=pin(ap)))
  passes=sum(c['pass_'] for c in cases);iv=sum(c['checks']['invariant'] for c in cases);tr=sum(c['checks']['transport'] for c in cases)
  stage='PASS' if passes>=3 else 'INVARIANT_SCREEN' if iv<3 else 'TRANSPORT_SCREEN' if tr<3 else 'KEYSPACE_SCREEN'
  rows.append(dict(id=name,passes=passes,invariant_passes=iv,transport_passes=tr,status=stage,cases=cases));write(R/'SCREEN1098.json',dict(rows=rows))
  print('SCREEN',name,stage,[(c['metrics'].get('copies_found'),round(c['metrics']['pearson'],2),c['null_metrics'].get('detected')) for c in cases],flush=True)
 kept=[r['id'] for r in rows if r['passes']>=3][:5]
 write(R/'PROPOSALS1098.json',dict(status='FROZEN_SURVIVORS' if kept else 'MARATHON_NONE_TRANSPORTS' if not any(r['transport_passes']>=3 for r in rows) else 'NO_FULL_SURVIVOR',kept=kept,rows=[{k:v for k,v in r.items() if k!='cases'} for r in rows],ranking='Frozen exact-cost*plausibility priority: irregular bank keyword and repeated bodybits first; ordinal switch/coefficient catalogues next. Actual whole-family price pilots are report-only in stage2.',freeze=pin(R/'CANDIDATES_FREEZE1098.json'),screen=pin(R/'SCREEN1098.json'),quotient=pin(R/'KEY_QUOTIENT1098.json'),eye_unopened=True))
 clock('stage1_complete',kept=kept);checkpoint('seal invariant, transport, whole-key screens and frozen survivor order')
if __name__=='__main__':globals()[sys.argv[1]]()
