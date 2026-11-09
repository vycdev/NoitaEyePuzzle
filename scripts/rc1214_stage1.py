"""Sound root-only relaxations of the frozen CARRY puzzle host."""
from rc1214_common import *
from rc1214_workers import wave,native_text
MODES={0:'FULL',1:'DROP_FIRST49',2:'DROP_POST49',3:'FREE_POST49_CHART',4:'FREE_PRE49_PHASE',5:'FREE_POST49_PHASE',6:'DROP_HALL',7:'INDEPENDENT_BODY_NAMES',8:'FREE_A27_IMAGE',9:'FREE_AF_IMAGE',10:'WIDEN_BODY_OFFSETS',11:'WIDEN_DETENT_MENU',12:'INDEPENDENT_OCCURRENCE_NAMES',13:'FREE_INITIAL_BOS'}

def spec(ct,**kw):return dict(config=config('CARRY'),ct=ct,ties=[],**kw)
def job(tag,sp,mode,cap=180):return dict(tag=tag,spec=sp,cap=cap,binary='generated/rc1214/solver_root',args=[mode])

def validate():
 clock('stage1_validation_before');rows=[];inputs=[];rng=random.Random(1214000000)
 sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2']
 for i in range(200):
  pt=[[rng.randrange(27)for _ in range(n)]for n in L]
  for cl in sk:
   a=pt[cl[0][0]][cl[0][1]]
   for b,t in cl:pt[b][t]=a
  k,s=draw(config('CARRY'),1214000000+i);ct=encode(config('CARRY'),k,s,pt);assert ties_hold(pt,sk)
  # Exactly known tuple/offsets; hidden naming and hidden detents remain relaxed.
  inputs.append(dict(case=i,spec=spec(ct,supplied=k),planted_key=k,sigma=s,plaintext=pt))
 write(G/'answers/root_validation.json',inputs)
 # Batch the two hundred plants to avoid thousands of native process launches.
 for arm,subset in enumerate((list(range(0,7)),list(range(7,14)))):
  p=G/f'inputs/validate_{arm}.batch';count=len(inputs)*len(subset)
  text=str(count)+'\n'
  for x in inputs:
   for mode in subset:text+=str(mode)+'\n'+native_text(x['spec']|dict(seconds=20))
  p.write_text(text)
 # Batch command is separately supervised by a single owned worker per arm.
 calls=[]
 for arm in range(2):
  calls.append(dict(tag=f'validation_batch{arm}',spec=spec(inputs[0]['spec']['ct']),cap=120,binary='generated/rc1214/solver_validate',args=[str(G/f'inputs/validate_{arm}.batch')]))
 oo=wave(calls)
 for arm,o in enumerate(oo):
  assert o['status']=='PASS',o;rows.extend(o['rows'])
 assert len(rows)==200*len(MODES)and all(x['status']=='SURVIVES'for x in rows)
 # Exhaustive independent finite-domain Hall oracle, plus monotone cell/body relaxations.
 cases=0;permutations=0
 for i in range(60):
  n=4+i%3;d=[set(j for j in range(n)if rng.random()<.55)for _ in range(n)]
  direct=any(all(p[g]in d[g]for g in range(n))for p in itertools.permutations(range(n)));permutations+=math.factorial(n)
  def match(ds):
   own={}
   def aug(g,seen):
    for x in ds[g]-seen:
     seen.add(x)
     if x not in own or aug(own[x],seen):own[x]=g;return True
    return False
   return all(aug(g,set())for g in range(n))
  assert direct==match(d)
  for mode in MODES:
   wide=[s|{rng.randrange(n)}for s in d];assert not direct or match(wide);cases+=1
 write(R/'RELAXATION_VALIDATION1214.json',dict(status='PASS',fresh_full_size_plants=200,relaxations=len(MODES),survival_checks=len(rows),rows=pin(G/'outputs/validation_rows.json')if (G/'outputs/validation_rows.json').exists()else None,finite_checks=cases,finite_naming_permutations=permutations,proof='At each fixed legal tuple, replace a cell mask by a superset, omit an intersection, omit Hall, enlarge the offset union, or separate naming variables. Every original naming/offset witness remains. Widened per-cell phase/chart images forget dependency and are necessary filters, not complete changed-host witnesses.',owner_gate_credit=False))
 write(G/'outputs/validation_rows.json',rows)
 clock('stage1_validation_complete',checks=len(rows))

def protocol():
 entries=[]
 desc={0:'Exact frozen unary/Hall/body-offset root; stop immediately before exact() and chronological dfs.',1:'Omit all t<49 unary intersections.',2:'Omit all t>=49 unary intersections.',3:'Replace the fixed post49 body-chart permutation by union over every possible permutation at each cell; image ALL83. This is a sound overrelaxation of only the fixed-chart lock; shared unknown-chart coupling is forgotten.',4:'Union every phase j in0..P-1 at pre49 cells; keep source image and chart.',5:'Union every phase j in0..P-1 at post49 cells; keep source image and chart.',6:'Retain shared glyph domains but omit all injective naming Hall checks.',7:'Separate the nine bijective body naming variables; retain every cell/offset constraint.',8:'Replace the restricted27-site image by ALL83 before rank/chart maps; no A30 model or decode.',9:'Forget AF source-image membership and cardinality coupling using ALL83; same relaxed root as mode8, a different semantic lock.',10:'Union every body offset0..P-1, retaining common offsets per body.',11:'Widen root detent0..2 to every residue0..P-1; retain chart/source.',12:'Separate each occurrence naming variable; every nonempty cell image survives.',13:'At the very first cell widen fixed BOS phase0 to0..2; later carry-root domains already include all incoming detents.'}
 for m,n in MODES.items():entries.append(dict(mode=m,name=n,rule=desc[m],legal_set='superset',chronological_search=False))
 inactive=[dict(name='S2_TIES',reason='Only prepareTies/exact/propagate/dfs; no root evaluation.'),dict(name='REUSABLE_TAU_IDENTITY',reason='Root already unions every detent independently; reusability begins in propagate/dfs.'),dict(name='CARRY_BODY_BOUNDARIES',reason='Carry already gives all0..2 incoming detents after body0; widening predecessor framing has no further root effect. Dropping carry by replacing with reset would shrink these masks and is not a relaxation.'),dict(name='SOURCE_AND_FIELD_MENUS',reason='u=all82nonzero field multipliers, e=all40units modulo82, c=all83residues are already complete legal AF menus. Widening to arbitrary images is mode9; individual menu removals would shrink, not relax.'),dict(name='PERIOD_RANK_MENUS',reason='Explicit finite model membership; widened diagnostic menus are separate calls: periods1..24 and ranks0..15, while all original tuples remain.'),dict(name='FRAMING_SPLIT49_ALIGN_LENGTHS',reason='Cell coordinates and nine public body lengths are inputs. Dropping first49/post49 groups or widening post phases audits their root contributions; arbitrary reframing is not one-lock removal and is not claimed.' )]
 write(R/'RELAXATIONS1214.json',dict(entries=entries,root_source=pin(ROOT/'scripts/sk1205_host.cpp'),scalar_model=pin(ROOT/'scripts/sk1205_model.py'),inactive_or_input=inactive,selection_rule='Minimum declared component count, prefer specific fixed post49 chart over dropping all post49 constraints or forgetting alphabet/names; root survival used only as disclosed design selection, never evidence of a complete cipher.'))

def stage1():
 clock('stage1_before');protocol();validate();checkpoint('stage1 sound relaxation validation before Eye legality')
 # Explicit Stage1 read-only legality authorization, independent of any recovery gate.
 f=read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json');ep=pathlib.Path(f['Eye']['packet_source']);assert pin(ep)['sha256']==f['Eye']['expected_sha256'];x=read(ep);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
 packets=[('Eye',ct)]
 for i in range(4):
  p=ROOT/f'generated/cg1212/inputs/parent_packet_{i}.json';cert=read(ROOT/f'results/carrygate_1212_20261108/PARENT_CERT1212_{i}.json');assert pin(p)==cert['packet'];packets.append((f'parent{i}',read(p)['ct']))
 for i in range(4,8):
  nu,cert=structural_null(ct,1214050000+i);write(G/f'inputs/parent_packet_{i}.json',dict(ct=nu,certificate=cert));packets.append((f'parent{i}',nu))
 write(G/'inputs/root_packets.json',[dict(tag=t,ct=v)for t,v in packets]);write(R/'ROOT_INPUTS1214.json',dict(packets=[dict(tag=t,sha256=hashlib.sha256(json.dumps(v).encode()).hexdigest())for t,v in packets],Eye_authorization='Stage1 read-only root legality only; no plaintext inference, no chronological branches',prior_exposure='All nine public openings/copy geometry, prior1211/1212 UNSATs and frozen S2 hypotheses known; no heldout claim.'))
 rows=[]
 # Fast decisive widenings first, followed by exact shared-domain removals.
 order=[3,5,11,8,9,12,2,4,13,7,10,6,1,0]
 end=time.monotonic()+max(1,3600-(14400-remaining()-279))
 for mode in order:
  if time.monotonic()>end:break
  jobs=[job(f'root_{t}_{MODES[mode]}',spec(v),mode,cap=180)for t,v in packets]
  for pos in range(0,len(jobs),2):
   if time.monotonic()+180>end:break
   oo=wave(jobs[pos:pos+2]);rows.extend(oo);write(R/'ROOT_ROWS1214.json',dict(rows=rows,complete=False));
  clock('stage1_mode_complete',mode=mode,rows=len(rows))
 # Menu widening uses the same kernel; no modification to field group.
 for name,field,vals in [('WIDEN_PERIOD_MENU','periods',list(range(1,25))),('WIDEN_RANK_MENU','ranks',list(range(16)))]:
  if time.monotonic()+180>end:break
  cc=config('CARRY');cc[field]=vals;jobs=[job(f'root_{t}_{name}',dict(config=cc,ct=v),0,180)for t,v in packets]
  for pos in range(0,len(jobs),2):
   if time.monotonic()+180>end:break
   oo=wave(jobs[pos:pos+2]);rows.extend([o|dict(menu_relaxation=name)for o in oo]);write(R/'ROOT_ROWS1214.json',dict(rows=rows,complete=False))
 write(R/'ROOT_ROWS1214.json',dict(rows=rows,complete=len(rows)>=len(packets)*len(MODES)))
 summarize(rows);clock('stage1_complete',calls=len(rows));checkpoint('stage1 root core and prior component comparison')

def summarize(rows):
 table=[]
 for mode,name in MODES.items():
  rr=[x for x in rows if x.get('mode')==mode and not x.get('menu_relaxation')];eye=next((x for x in rr if x['tag'].startswith('root_Eye_')),None);pp=[x for x in rr if x is not eye]
  table.append(dict(mode=mode,name=name,Eye=eye['status']if eye else'NOT_RUN_TIME',parents_survive=sum(x['status']=='SURVIVES'for x in pp),parents_reject=sum(x['status']=='REJECTS_ALL'for x in pp),parents_capped=sum(x['status']=='CAPPED'for x in pp),parents_completed=len(pp),seconds=sum(x['seconds']for x in rr)))
 singles=[x for x in table if x['Eye']=='SURVIVES'and x['mode']!=0];contrast=[x for x in table if(x['Eye']=='SURVIVES'and x['parents_reject']>=6)or(x['Eye']=='REJECTS_ALL'and x['parents_survive']>=6)]
 core=dict(name='ROOTCORE1214',status='HOST_CORE_FOUND'if singles else'ROOT_NO_SINGLE_CORE',smallest_removed_component_count=1 if singles else None,single_removals=singles,selected='FREE_POST49_CHART'if any(x['mode']==3 for x in singles)else singles[0]['name']if singles else None,EYE_CONTRAST=bool(contrast),contrast=contrast,table=table,qualification='Minimum among declared component-group necessary relaxations; not a unique irreducible cell core or a complete legal model witness. Chart relaxation forgets shared chart consistency and can be weaker than exact unknown-chart legality.')
 write(R/'ROOTCORE1214.json',core)
 prior=read(ROOT/'results/marathon107_1211_20261108/CORE1211.json');write(R/'CORE_COMPARE1214.json',dict(prior=pin(ROOT/'results/marathon107_1211_20261108/CORE1211.json'),suffix=pin(ROOT/'results/marathon107_1211_20261108/SUFFIX_EXCLUSION1211.json'),differences=['1211 engineP has one fixed seven-detent suffix context per body (step2*v);1214CARRY root already unions0..2 independently at every cell and suffix memory stays active.','1211 equal24prefix implies equal reset context;CARRY has no such root implication.','CARRY trial applies first49 plus fixed-offset suffix bodies then Hall and exact offset DFS;1211 applies stronger invariant suffix-domain options before chronological search.','Same A27 AF source image, rank permutations, public charts, alignment and body-offset menus.','S2 ties are absent from both necessary root filters;CARRY ties begin only after root survives.'],prior_single_removals=prior['single_removal_passes'],current_table=table,EYE_CONTRAST=bool(contrast),no_engineP_calls=True))
if __name__=='__main__':stage1()
