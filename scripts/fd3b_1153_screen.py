"""Frozen compression classes, explicit class/fact probabilities and controls."""
from fd3b_1153_solver import *
import ctypes
FACTS=['83_LABELS_AND_0_82_TRIGRAM_RANGE','NO_ADJACENT_DOUBLES','OFFSET_ISOMORPHS_1054','OPENING_TREE_AND_MASK','F1100','FLATNESS_1054']

def native_metrics(ct):
 # Literal1054detector on actual emitted lengths, not an assumed source clock.
 lib=G/'screen_metrics.dylib'
 if not lib.exists():
  subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/fd3b_1153_screen_metrics.cpp'),'-o',str(lib)],check=True,timeout=10)
 def arr(xs):return (ctypes.c_int*len(xs))(*xs)
 out=(ctypes.c_int*(8+len(COPIES)))();fn=ctypes.CDLL(str(lib)).cy_metrics;fn.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
 assert fn(arr(flat(ct)),arr(list(map(len,ct))),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
 C=collections.Counter(flat(ct));N=sum(map(len,ct));m=dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8])))
 m.update(lengths=list(map(len,ct)),total=N,labels=len(C),range83=all(0<=x<83 for x in C),doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=min(map(len,ct[:2]))>=49 and [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,F=any(ct[i][t]==ct[j][t+1] for i in range(9) for j in range(9) if i!=j for t in range(min(48,len(ct[i]),len(ct[j])-1))),pearson=sum((C[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(C.values()))
 return m


def basic_metrics(ct):
 C=collections.Counter(flat(ct));N=sum(map(len,ct));return dict(lengths=list(map(len,ct)),total=N,labels=len(C),range83=all(0<=x<83 for x in C),doubles=sum(a==b for r in ct for a,b in zip(r,r[1:])),forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=min(map(len,ct[:2]))>=49 and [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,F=any(ct[i][t]==ct[j][t+1] for i in range(9) for j in range(9) if i!=j for t in range(min(48,len(ct[i]),len(ct[j])-1))),pearson=sum((C[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(C.values()),detected=None,non_identity=None,merged=None,closures=None,raw_closures=None,noncommuting=None,defined_comparisons=None,copies_found=None,isomorph_measurement='NOT_NEEDED_FOR_ALREADY_FALSE_PRINTED_LENGTH_CONTRACT')
def metrics(ct):
 m=basic_metrics(ct)
 if m['lengths']!=L:return m
 ip=G/'tmp/metric_input.json';op=G/'tmp/metric_output.json';write(ip,dict(ciphertext=ct))
 try:
  subprocess.run([sys.executable,str(ROOT/'scripts/fd3b_1153_screen.py'),'metric_child',str(ip),str(op)],check=True,timeout=3,capture_output=True);return read(op)
 except subprocess.TimeoutExpired:m['isomorph_measurement']='UNKNOWN_NATIVE3SECOND_CAP';return m

def metric_child():write(sys.argv[3],native_metrics(read(sys.argv[2])['ciphertext']))

def checks(m):return dict(zip(FACTS,[m['range83'] and m['labels']==83,m['doubles']==0,None if m['detected'] is None else m['detected']>=18 and m['non_identity']>=18 and m['merged']>=12 and m['closures']>=7 and m['noncommuting']>=119,m['forks']==36 and m['mask49'],m['F'],m['pearson']<=180 and m['max_count']<=35]))

def freeze():
 clock('stage2_classdef_before')
 trees={c:{str(a):list(z) for a,z in tree(spec(c)['q'],spec(c)['tree']).items()} for c in CODECS if c.startswith('HUFF')}
 write(R/'CLASSDEF1153.json',dict(status='FROZEN_BEFORE_SCREEN_PLANTS',classes=['HUFF','LZ','ARITH'],codecs=CODECS,layers=LAYERS,subclasses=[dict(codec=c,layer=l) for c in CODECS for l in LAYERS],alphabet='A27:a..z,space, ranks0..26. No Finnish/private fixture. Compressor and key clock reset at every body.',Huffman=dict(binary_and_quinary=True,tree_menu=['ENGLISH','UNIFORM'],unknown_tree='One of the two exactly listed prefix trees for each radix; chosen once for all9bodies. No arbitrary-tree claim.',public_frequency_weights=FREQ,frequency_scope='Fixed conventional public English letter-frequency integer weights, with an explicitly assumed18000space weight; no fit to Eye or fresh books. UNIFORM uses unit weights. Two zero-weight dummy leaves make the quinary29leaf full tree; they are illegal source symbols.',exact_trees=trees,prefix_free=True),LZ=dict(LZ78='Dictionary empty phrase index0. Each token: max(1,bit_length(nextid-1))bit prefix index,5bit literal0..26. Final existing phrase uses literal27 only as final token. Duplicate phrases or non-greedy/noncanonical streams rejected by forward replay.',LZW='Initial alphabet0..26, clear27,end28, first dynamic29. Fixed12bit words. Clear is mandatory first word; end mandatory last; dictionary freezes at4096. No extra resets. Canonical forward replay required.',LZ77='64character sliding window, greedy longest overlap match,3..18characters; nearest-distance tie. Literal is0+5bit letter; match is1+6bit(distance-1)+4bit(length-3). Canonical replay required.'),ARITH=dict(model='Order0 fixed A27 probabilities FREQ/sum(FREQ). Exact rational arithmetic interval; choose shortest dyadic cylinder wholly inside final interval, ties lowest numerator. No floating point.',length_header='16bit bigendian character count; legal source length0..4095. This bound makes the first4bits zero. Headerless, adaptive and other termination conventions remain outside this explicit subclass.'),packing=dict(binary='Six bits bigendian per numeric printed raw symbol0..63; no entropy-repacking to83. This deliberate simple packing loses some capacity.',quinary='Three base5digits bigendian per raw symbol0..124. A83layer applies only if every packed value is0..82;83..124 makes that source/key draw undefined, retained as domain/source-contract failure. Range0..82 means highdigit0..2 with any lowdigits, or highdigit3 with lower pair0..7.',termination='Append digit1, then0..w-1zero digits until a whole w-digit chunk. Decoder removes at mostw-1trailing zeros and final1, then exactly parses the payload. Empty source legal, empty printed body illegal. Every compressor is decoded and canonically re-encoded.'),keyed_layers=dict(SUB='Any single permutation of0..82, common across bodies, reset table.',ADD1='One83ary offset.',ADD2='Two independent offsets, tmod2, reset each body.',ADD3='Three independent offsets, tmod3, reset each body.',DIFF='One offsetk: c[t]=(raw[t]-raw[t-1]+k)mod83,raw[-1]=0eachbody; inverse cumulative sum. It can suppress an equal raw pair unless k=previous output; no universal no-double guarantee.'),framing='Legality allows arbitrary A27 source body lengths (ARITH<=4095), exact printed lengths98,102,117,101,136,123,118,119,113. Power source constructor uses plaintext lengthsL and unchanged1144tree/49mask/copied passages; emitted lengths and every source-contract fact are checked, no cropping/padding/redraw.',fact_cell_policy='Exact witnesses only when the full printed packet has the Eye lengths; otherwise finite source-law proportions and exact binomial95%intervals, explicitly statistical and never family refutations. Statistics also report raw fact proportions without requiring printed lengths.',screen_seeds=list(range(1150020000,1150020024)),screen_law='24uniform A27 source packets atL, with known equality tree/mask/copied geometry imposed, fresh random inequality-respecting graph colouring. One key percodec/layer/case; quinary domain failure retained. This is a diagnostic source prior, not a natural-language posterior.',transport='1054labels/offset/nonidentity/closure/noncommuting thresholds unchanged.1085 finite equality partitions establish only partial isomorphs; universal continuation equivariance is a stronger premise. No class exclusion from noncommutation alone.',COUNTGATE='1141unchanged:Epaid49>=1 and Eall-text-alias1027<=1e-6. Finite DFA image/projection counts sum OUTSIDE shared-key products; no averaged reach.',solver='Finite exact key inversion plus complete prefix-code DFA forHUFF, literal canonical token grammar forLZ, exact interval-model inversion forARITH. Capped decision is UNKNOWN.',power=dict(seeds=list(range(1150100000,1150100004)),null_seeds=list(range(1150150000,1150150004)),source='Fresh books0..3, source-only1141window constructor preserving published opening tree/mask and copies, one key draw. Source-invalid or undefined emitted packets are WALL.',gate_seeds=list(range(1150400000,1150400004)),gate_null_seeds=list(range(1150450000,1150450004)),gate_books='4..7 unused unless FULL_POWERED.',selection='First exact legal key in canonical solver order; no prose score or answer in solver. Unknown finite tree selected in statedcodecorder. Each literal tree is separately paid/reported; no best-of-case selection.',owner_rule=read(R/'PINS1153.json')['owner_rule'],FULL_POWERED='At least3/4 owner-successplants,4/4complete emitted source contracts,4strict nonreadable nulls. Source failures stop asWALL even if text recovery succeeds.',budgets=dict(per_solver_seconds=45,pilot_seconds_per_arm=360,stage5_seconds=1200)),runtime=[pin(ROOT/'scripts'/p) for p in ['fd3b_1153_models.py','fd3b_1153_solver.py','fd3b_1153_huff.cpp','fd3b_1153_screen.py']],Eye_packet_reads_this_stage=0,prior_Trifid='Stage1alreadyimportedtheexposedpacket forindependentTrifidclosure. Compressionmodel/screen/count/pilotread nooriginal orcachedEye packet. This is not an unexposedholdout.'))
 clock('stage2_classdef_complete');checkpoint('stage2 freeze literal compression formats keyed layers and power rule')

def source_uniform(seed):
 # Pure prior geometry function from1145; no imports or writes there.
 ns=dict(globals());defs(ROOT/'scripts/fd1145_sources.py',{'geometry'},ns);loc,pos=ns['geometry']();rng=random.Random(seed);V=[rng.randrange(27) for _ in loc]
 # Random legal colouring protects source equalities, forks and no doubles.
 edges=[set() for _ in loc]
 for b,n in enumerate(L):
  for t in range(n-1):i,j=pos[b,t],pos[b,t+1];edges[i].add(j);edges[j].add(i)
 for i,j,f in TREE:a,b=pos[i,f],pos[j,f];edges[a].add(b);edges[b].add(a)
 for t,e in enumerate(MASK):
  if not e:a,b=pos[0,t],pos[1,t];edges[a].add(b);edges[b].add(a)
 for i in range(len(V)):V[i]=rng.choice([a for a in range(27) if a not in {V[j] for j in edges[i] if j<i}])
 pt=[[V[pos[b,t]] for t in range(n)] for b,n in enumerate(L)]
 assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE)
 return pt

def binom_interval(k,n):
 from scipy.stats import beta
 return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]

def run():
 clock('stage2_screen_before');frozen(R/'CLASSDEF1153.json');records=[];summary=[]
 for name in CODECS:
  for layer in LAYERS:
   rows=[]
   for i in range(24):
    seed=1150020000+i;pt=source_uniform(seed);key=draw_key(layer,seed);raw=raw_encode(name,pt)
    try:
     ct=layer_encode(raw,layer,key);assert raw_decode(name,layer_decode(ct,layer,key))==pt;defined=True
    except ValueError:ct=raw;defined=False
    m=metrics(ct);fs=checks(m);framed=list(map(len,ct))==L
    p=G/f'controls/screen_{name}_{layer}_{i}.json';write(p,dict(seed=seed,plaintext=pt,key=key,raw=raw,ciphertext=ct if defined else None,defined=defined,metrics=m,facts=fs,printed_framing=framed))
    rows.append(dict(seed=seed,artifact=pin(p),defined=defined,printed_framing=framed,facts={f:(None if v is None else defined and v) for f,v in fs.items()},metrics=m))
   cells={f:dict(status='STATISTICAL_SOURCE_LAW_BOUND',successes=sum(r['defined'] and r['printed_framing'] and r['facts'][f] for r in rows),trials=24,raw_fact_successes=sum(r['facts'][f] is True for r in rows),qualification='Exact two-sided ClopperPearson95%interval under independent seeded diagnostic draws. Not an exact family exclusion, not calibrated to all compression sources; full-fact event requires legal printedLframing.') for f in FACTS}
   for f,c in cells.items():
    missing=sum(r['facts'][f] is None for r in rows);c['raw_fact_censored']=missing;c['probability_interval95']=binom_interval(c['successes'],24);c['raw_fact_interval95']=[binom_interval(c['raw_fact_successes'],24)[0],binom_interval(c['raw_fact_successes']+missing,24)[1]]
   refuted=spec(name)['q']==2 and layer=='SUB'
   if refuted:cells[FACTS[0]]=dict(status='EXACT_REFUTATION',bound=64,required=83,proof='Every6bit raw chunk lies in0..63, including termination. A single fixed output permutation preserves support cardinality for every source/key, irrespective of its length.')
   summary.append(dict(codec=name,family=spec(name)['family'],layer=layer,status='REFUTED' if refuted else 'SURVIVES_NO_EXACT_REFUTATION',cells=cells,defined_packets=sum(r['defined'] for r in rows),printed_framing_matches=sum(r['defined'] and r['printed_framing'] for r in rows)))
   records.append(dict(codec=name,layer=layer,rows=rows));print('SCREEN',name,layer,'defined',summary[-1]['defined_packets'],flush=True)
 write(G/'screen_records.json',records)
 # Exact independent full joint witness attempt: a historical SYNTHETIC
 #1145fact witness only; never the Eye, its parent null or a recovery answer.
 synthetic=read(ROOT/'generated/fd1145/outputs/joint_witness.json')['ciphertext'];witnesses=[]
 for name in ['HUFF_5_ENGLISH','HUFF_5_UNIFORM']:
  o=solve(name,synthetic,'SUB',cap=45);p=G/f'controls/joint_{name}.json';write(p,o|dict(ciphertext=synthetic));rec=dict(codec=name,layer='SUB',status=o['status'],artifact=pin(p))
  if o['status']=='SAT':
   assert independent_encode(name,o['plaintext'],'SUB',o['key'])==synthetic;m=basic_metrics(synthetic);m.update(read(ROOT/'results/famdiv_1145_20261106/FAMILY_SCREEN1145.json')['joint_witnesses'][0]['metrics']);assert all(checks(m).values());rec['facts']=m
   row=next(r for r in summary if r['codec']==name and r['layer']=='SUB');row['cells']={f:dict(status='EXACT_EXISTENCE_WITNESS',artifact=pin(p),proof='Legal A27 source and key re-emit one complete1027cellsynthetic packet satisfying all requestedfacts. No natural source or recovery-power claim.') for f in FACTS}
  witnesses.append(rec)
 # One copied-passage experiment, without assuming output clocks are letters.
 passage=[(7*i+i*i)%27 for i in range(64)];copyrows=[]
 for name in CODECS:
  packets=[]
  for i in range(6):
   rng=random.Random(1150040000+i);prefix=[rng.randrange(27) for _ in range(21+i)];suffix=[rng.randrange(27) for _ in range(31)];packets.append(prefix+passage+suffix)
  raw=raw_encode(name,packets);hits=0
  for i,j in itertools.combinations(range(6),2):
   n=24;found=False
   for s in range(max(0,len(raw[i])-n+1)):
    a=raw[i][s:s+n]
    if len(set(a))>n-3:continue
    for t in range(max(0,len(raw[j])-n+1)):
     if s!=t and pattern(a)==pattern(raw[j][t:t+n]):found=True;break
    if found:break
   hits+=found
  cp=G/f'controls/copy_{name}.json';write(cp,dict(source=packets,raw=raw,copied_plaintext=passage));copyrows.append(dict(codec=name,paired_bodies=15,detected_offset24_isomorph_pairs=hits,artifact=pin(cp),interpretation='Synthetic finite example only. Exact source copies do not imply a printed isomorph under arbitrary packing phase or adaptive compression state. Huffman preserves the code-digit substring, but reblocking changes the glyph partition; LZ dictionary state and arithmetic global intervals can remove that exact substring. No plaintext copy conclusion from ciphertext maps.'))
 write(R/'FAMILY_SCREEN1153.json',dict(status='COMPLETE',rows=summary,exact_refuted_subclasses=sum(r['status']=='REFUTED' for r in summary),full_joint_witnesses=witnesses,statistics=pin(G/'screen_records.json'),copy_transport=copyrows,facts=FACTS,transport1085='No universal continuation-equivariance premise established;1054partialnoncommutation causes no extra compression-family exclusion.',Eye_reads_this_stage=0))
 clock('stage2_complete',subclasses=len(summary),refuted=sum(r['status']=='REFUTED' for r in summary));checkpoint('stage2 exact sixbit support refutations and explicit statistical class fact cells')
if __name__=='__main__':globals()[sys.argv[1]]()
