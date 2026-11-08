"""Freeze exact alternative-base menu, then synthetic-only admission."""
from bm1203_models import *
from bm1203_panel_source import normalize,Segmented,Continuous
from bm1203_stat import geometry,eligible
from bm1203_stage0 import BOOKS
import numpy as np,urllib.request
_,F,E=geometry();CELLS=np.array(eligible(9,F,E));AA,BB,TT,_=CELLS.T
def K(rows):
 p=np.asarray(rows);return int(np.count_nonzero(p[AA,TT]==p[BB,TT]))
def freeze():
 clock('stage1_freeze_before_plants');sources=[]
 for bid,lang,role in BOOKS:
  p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
  raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  header=raw[:a.start()];language=re.search(r'^Language:\s*(.+)',header,re.M)[1];assert ('English'if lang=='EN'else'Finnish')in language,(bid,language)
  bp=G/f'books/PG{bid}.body.txt';bp.write_text(raw[a.end():z.start()]);sources.append(dict(book=bid,language=lang,role=role,title=re.search(r'^Title:\s*(.+)',header,re.M)[1],raw=pin(p),body=pin(bp),url=url))
 dump('SOURCES1203',dict(books=sources,catalogue='https://www.gutenberg.org/browse/languages/fi',freshness='Reserved before plants, distinct book per role. All6Finnish books are Aho; book-disjoint does not imply author-independent. Source law inherited segmented word-boundary suffix/copy/mask; natural continuous49-character panel support measured separately.'))
 ds=designs();dump('BASEMEM1203',dict(designs=ds,proposed=3,optional_fourth='Omitted to reserve full pilots/gate budget',encoder_spec='A27 a=0..26. base=t for t<49, else t-ALIGN[b]+o[b]. Phase j=(base+tau[previous source letter]) modP; BOS has memory0; carry across49, reset only at each body. tau[a] in{0,1,2}. h=j+P*k. Site x=u*(a+1)^e+c mod83. R_h is exact inverse sorted rank of the1175/1176 public base score tuple. Emit sigma[R_h(x)] before49, sigma[C_b(R_h(x))] after49. C_b is unchanged1186 public body chart; sigma is one common arbitrary S83 naming. All83glyphs and27letters are puzzle symbols.',score_tuples={'COSTAS19':'(3^(x+(7h+3 mod88)) mod89,x)','STERN17':'((a+(1+(11h+7 mod96))*b)mod97,b,a,x), (a,b)=Calkin-Wilf(x+1)','BEATTY17':'(((2x+1)*(1+(13h+29 mod166)))mod167,x)'},paid_count='Upper bound on key tuples:83! *4periods*16rawranks*82multipliers*40coprimepowers*83shifts*4^5offsets*3^27tau. B/1.62<700 and log2 expectation B-1.62*1027<0. Extra aliases would reduce the count; no unproved quotient is used.',column_rule=dict(target_K=50,already_public=True,draws_per_populated_cell=200,prose_cells='2EN+2FI x segmented/continuous',band='empirical inverted-CDF1%..99%',admit='At least half populated cells contain50; every populated T0 band fails50. Must also pass paidcount, independent replay, unary, noncommutation, reduced separation.',ranking='Ascending total_paid_bits*(1+mean(abs(medianK-50)/50)); original menu order breaks ties.',screen_is_descriptive=True),seeds='1203100000+; exact per-cell and per-control offsets in script',source=pin(R/'SOURCES1203.json'),code=pin(Path(__file__)),Eye_bytes_read=False))
def encode49(cfg,key,sig,p):
 p=np.asarray(p);prev=np.concatenate([p[:,:1],p[:,:-1]],axis=1);v=np.asarray(key['tau'])[prev].copy();v[:,0]=0
 h=(np.arange(49)[None,:]+v)%key['period']+key['period']*key['rank']
 tab=np.array([rankperm(cfg['base_name'],j)for j in range(23*16)])
 sites=np.array([(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83 for a in range(27)])
 return np.asarray(sig)[tab[h,sites[p]]]
def pattern(v):
 d={};return tuple(d.setdefault(x,len(d))for x in v)
def separation(cfg):
 # Exhaust finite equality patterns with arbitrary common glyph naming. Every
 # active-letter relabelling is already included by enumerating ALL texts/tau.
 A=2;texts=list(itertools.product(range(A),repeat=8));keys=list(itertools.product(range(3),repeat=A));sets={};witness={}
 for name in [cfg['base_name'],'PROUHET13']:
  seen=set();tabs={h:rankperm(name,h)for h in range(13)}
  for tau in keys:
   for pt in texts:
    v=[tabs[(t+(tau[pt[b*4+t-1]]if t else 0))%13][pt[b*4+t]+1]for b in range(2)for t in range(4)]
    pat=pattern(v);seen.add(pat);witness.setdefault((name,pat),dict(tau=list(tau),plaintext=[list(pt[:4]),list(pt[4:])],unlabelled_ciphertext=list(pat)))
  sets[name]=seen
 diff=sets[cfg['base_name']]-sets['PROUHET13'];assert diff,'No reduced separating puzzle found'
 pat=min(diff);return dict(status='PASS',candidate_patterns=len(sets[cfg['base_name']]),PROUHET_patterns=len(sets['PROUHET13']),candidate_only=len(diff),witness=witness[cfg['base_name'],pat],PROUHET_solutions=0,keys_per_model=len(keys)*len(texts),source_labels=[0,1],given='P13,rank0,u1,power1,c0,offset0; arbitrary common glyph naming; all2^8texts,3^2tau',not_mere_active_letter_renaming=True,scope='Complete reduced finite puzzle, including active-source swaps; not a theorem excluding every full AF global-coordinate gauge.')
def structural(cfg):
 key,sig=draw(1203107000,cfg);key.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=[0]*27)
 banks=[[rankperm(cfg['base_name'],t%13)[a+1]for a in range(27)]for t in range(49)]
 found=None
 for t in range(48):
  both=set(banks[t])&set(banks[t+1])
  if both:
   x=min(both);found=dict(bodies=[0,1],clocks=[t,t+1],site=x,letters=[banks[t].index(x),banks[t+1].index(x)]);break
 assert found
 p=[[0]*49 for _ in range(9)];p[0][found['clocks'][0]]=found['letters'][0];p[1][found['clocks'][1]]=found['letters'][1]
 ct=encode(cfg,key,list(range(83)),p);assert ct[0][found['clocks'][0]]==ct[1][found['clocks'][1]]
 # Legal equal-chart-phase copied texts: o=0 makes body copy clocks agree.
 # Copy transfer C1 and C2 is exact at every cell, regardless of predecessor.
 f,g=chart(1),chart(2);bad=[x for x in range(83)if f[g[x]]!=g[f[x]]];assert bad
 return dict(UNARY_SCREEN1100=dict(status='ADMITS_F',witness=found,physical_pair_checked=True,argument='Tau0 is a legal subcase; occupied banks intersect at neighbouring clocks in distinct bodies. Therefore the existential equal-glyph motif is admitted.'),labelling_invariant=dict(status='NOT_FORCED_TO_COMMUTE',maps=['C1','C2'],defined_squares=83,noncommuting_squares=len(bad),witness_site=bad[0],compositions=[f[g[bad[0]]],g[f[bad[0]]]],argument='Three body copies at ALIGN[b] with equal offsets have equal memory/phase; their transfer maps from body0 are C1,C2, independent of R_h. A common glyph naming only conjugates the maps. Explicit noncommutation survives every naming.'))
def panel():
 clock('stage1_admission');ds=read(R/'BASEMEM1203.json')['designs'];rows=[];controls=[]
 for di,cfg in enumerate(ds):
  cases=[]
  for z in range(4):
   seed=1203101000+100*di+z;rng=random.Random(seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sig=draw(seed+1000,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct;assert encode49(cfg,key,sig,[r[:49]for r in pt]).tolist()==[r[:49]for r in ct]
   cases.append(dict(seed=seed,cells=1027,independent_reencryption=True))
  controls.append(dict(name=cfg['name'],plants=cases,structural=structural(cfg),separation=separation(cfg)))
 for bi,(bid,lang,role)in enumerate(BOOKS):
  if role!='panel':continue
  text,starts=normalize((G/f'books/PG{bid}.body.txt').read_text(),'A27')
  for law in ['segmented','continuous']:
   src=Segmented(text,starts)if law=='segmented'else Continuous(text)
   if law=='continuous'and not src.support['root_pairs']:
    rows.append(dict(book=bid,language=lang,law=law,status='EMPTY_SOURCE_SUPPORT',support=src.support));continue
   bands={d['name']:[]for d in ds};t0=[]
   for i in range(200):
    seed=1203110000+bi*10000+(1000 if law=='continuous'else 0)+i;rng=random.Random(seed);p,_=src.packet(rng);p=[[ABC.index(c)for c in r]for r in p];t0.append(K(p))
    for di,cfg in enumerate(ds):
     key,sig=draw(seed+100000+di*1000,cfg);bands[cfg['name']].append(K(encode49(cfg,key,sig,p)))
   def stats(v):
    lo,hi=np.quantile(v,[.01,.99],method='inverted_cdf').astype(int);return dict(q01=int(lo),q99=int(hi),median=float(np.median(v)),contains50=bool(lo<=50<=hi))
   row=dict(book=bid,language=lang,law=law,status='COMPLETE',draws=200,T0=stats(t0),designs={n:stats(v)for n,v in bands.items()});p=G/f'outputs/panel_{bid}_{law}.json';write(p,dict(T0=t0,designs=bands));row['bulk']=pin(p);rows.append(row);dump('ADMISSION_PROGRESS1203',dict(rows=rows));print('PANEL',bid,law,row,flush=True)
 populated=[r for r in rows if r['status']=='COMPLETE'];t0fail=bool(populated)and not any(r['T0']['contains50']for r in populated);verdicts=[]
 for cfg,c in zip(ds,controls):
  passing=sum(r['designs'][cfg['name']]['contains50']for r in populated);plausibility=1+sum(abs(r['designs'][cfg['name']]['median']-50)/50 for r in populated)/len(populated)
  ok=2*passing>=len(populated)and cfg['counting_horizon']<700 and cfg['log2_expected_random_survivors_1027']<0 and t0fail
  verdicts.append(dict(name=cfg['name'],paid_bits=cfg['total_paid_bits'],counting_horizon=cfg['counting_horizon'],log2_expected_random_survivors_1027=cfg['log2_expected_random_survivors_1027'],populated_cells=len(populated),containing50=passing,passes=ok,rank_score=cfg['total_paid_bits']*plausibility,reject_reason=None if ok else 'Panel or paidcount admission failed'))
 admitted=[v['name']for v in sorted(verdicts,key=lambda v:v['rank_score'])if v['passes']]
 dump('ADMISSION1203',dict(utc=utc(),rows=rows,controls=controls,verdicts=verdicts,proposed=3,populated_cells=len(populated),empty_cells=len(rows)-len(populated),all_T0_fail=t0fail,admitted=admitted,Eye_bytes_read=False));clock('stage1_complete');print('ADMITTED',admitted,flush=True)
if __name__=='__main__':{'freeze':freeze,'panel':panel}[sys.argv[1]]()
