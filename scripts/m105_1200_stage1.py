"""Frozen Marathon105 proposals, paid counts and paired A27 column bands."""
from m105_1200_models import *
from m105_1200_panel_source import normalize,Segmented,Continuous,assert_tree
from m105_1200_stat import geometry,eligible
import numpy as np,urllib.request
BOOKS=[(55,'EN','panel'),(74,'EN','panel'),(13850,'FI','panel'),(13140,'FI','panel'),(521,'EN','pilot'),(13919,'FI','pilot'),(1232,'EN','calibration'),(13593,'FI','calibration'),(1184,'EN','gate'),(2600,'EN','gate'),(11295,'FI','gate'),(13976,'FI','gate')]
N,F,E=geometry();CELLS=np.array(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
def K(rows):
 p=np.asarray(rows);return int(np.count_nonzero(p[AA,TT]==p[BB,TT]))
def body(bid):return (G/f'books/PG{bid}.body.txt').read_text()
def freeze():
 clock('stage1_start');rows=[]
 excluded=set(read(ROOT/'results/rgate_1199_20261108/RESERVATIONS1199.json')['excluded_books'])
 excluded.update(x['book']for x in read(ROOT/'results/rgate_1199_20261108/RESERVATIONS1199.json')['books'])
 excluded.update(x['book']for x in read(ROOT/'results/phasem1_1196_20261108/RESERVATIONS1196.json')['books'])
 assert not (set(b for b,_,_ in BOOKS)&excluded)
 for bid,lang,role in BOOKS:
  p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
  raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  header=raw[:a.start()];language=re.search(r'^Language:\s*(.+)',header,re.M)[1];assert ('English'if lang=='EN'else'Finnish')in language
  bp=G/f'books/PG{bid}.body.txt';bp.write_text(raw[a.end():z.start()]);rows.append(dict(book=bid,language=lang,role=role,title=re.search(r'^Title:\s*(.+)',header,re.M)[1],raw=pin(p),body=pin(bp),url=url))
 dump('SOURCES1200',dict(books=rows,freshness='Disjoint explicit excluded_books and books fields in1199 plus1196 book fields; no globally unused-corpus claim. Calibration, panel, pilot and gate books disjoint. Authors overlap.'))
 r=read(R/'RESERVATIONS1200.json');r.update(books=[dict(book=b,language=l,role=r)for b,l,r in BOOKS],sources_pending=False);dump('RESERVATIONS1200',r)
 prior=[ROOT/'notes'/f'MARATHON{i}_2026110{7 if i<103 else 8}.md'for i in range(100,105)]
 novelty=[]
 for pattern in PERSONAS+['PARITY7|RESIDUE8|MIRROR9|VOWEL11|ARTIC10|KEYROW12|LETTER049|LETTER07|RESET11_7|RESET17_8|RESET7_9|EDGE49_10',r'(predecessor|memory).*(parity|residue|keyboard|articulatory|detent)',r'(memory|clock).*(reset.*eleven|reset.*seventeen|0.?4.?9|0.?6.?11)']:
  paths=prior if pattern in PERSONAS else [ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json']
  cmd=['rg','-n','-i',pattern,*map(str,paths)];p=subprocess.run(cmd,capture_output=True,text=True);assert p.returncode in(0,1)
  novelty.append(dict(command=cmd,matches=p.stdout,match_lines=len(p.stdout.splitlines())))
 assert all(x['match_lines']==0 for x in novelty[:6])
 dump('PERSONAS1200',dict(personas=PERSONAS,one_executor_perspectives=True,no_subagents=True,prior_notes=[pin(p)for p in prior],checks=novelty,novelty_scope='Six scoped new fixed-class-sharing encoder axes and six detent/reset extensions in this repository; inherited AF host, predecessor-memory and classification primitives are not new. First six introduce explicit fixed class-sharing plus noncontiguous detents; last six new detent/reset combinations. No worldwide novelty claim.'))
 ds=designs();dump('DESIGNS1200',dict(designs=ds,new_complete_schedules=6,encoder_spec='At every body BOS use memory offset0. Before each cell emit AF at phase(base+steps[tau[previous letter]]) mod period, except offset0 at declared public reset cells. tau is constant on the fixed classes. AF base is t before49 and t-ALIGN[b]+offset[b] thereafter; site=u*(a+1)^e+c mod83, literal Prouhet rank phase+P*k, inherited post49 body chart, common arbitrary S83 naming. Memory is predecessor only, never accumulated. No hidden state passes across bodies.',key_count='AF paid tuple count from1180 plus number_of_groups*log2(step_count), including arbitrary83! naming. First moment bits/log2(83/27) is a counting diagnostic, not an identifiability proof.',screen=dict(target_K=50,target_already_published=True,Eye_read=False,n_per_cell=200,alphabet='A27',laws=['segmented','continuous'],bands='Inverted-CDF empirical1%..99%; paired T0 uses same source and AF tuple. >=half populated prose cells must contain50; T0 must fail. Empty continuous cells counted explicitly.',rank='ascending total_paid_bits * (1 + mean absolute distance of panel median from50/50), ties original proposal order',retain_max=4,retain_reason='Four entries have <=40h worst-case serial call budget, leaving4h supervision/checkpoint reserve inside44h.',code=pin(Path(__file__)))))
def encode49(cfg,key,sig,p):
 # Array implementation used only for the cheap column statistic.
 p=np.asarray(p);prev=np.concatenate([p[:,:1],p[:,:-1]],axis=1);tau=np.array(key['tau']);steps=np.array(cfg['steps']);v=steps[tau[prev]]
 v[:,0]=0
 if cfg['reset_interval']:v[:,::cfg['reset_interval']]=0
 h=(np.arange(49)[None,:]+v)%key['period']+key['period']*key['rank']
 tables=np.array([rankperm(j)for j in range(138)])
 sites=np.array([(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83 for a in range(27)])
 return np.array(sig)[tables[h,sites[p]]]
def reduced_difference(cfg):
 # Exhaust all assignments on the active predecessor letters; retain every
 # full coordinate table (not merely the planted observation). Naming is fixed.
 active=[0,1,26];groups=sorted(set(cfg['groups'][a]for a in active));sets={}
 for label,steps,gg in [('candidate',cfg['steps'],cfg['groups']),('M1-3',[0,1,2],list(range(27))),('M1-6',list(range(6)),list(range(27)))]:
  groupids=sorted(set(gg[a]for a in active));seen=set()
  for vals in itertools.product(range(len(steps)),repeat=len(groupids)):
   tau=dict(zip(groupids,vals));flat=[]
   for prev in active:
    for t in [1,7,11,17,49,50]:
     offset=0 if inactive(cfg,t)and label=='candidate'else steps[tau[gg[prev]]]
     for a in active:flat.append(rankperm((t+offset)%13)[a+1])
   seen.add(tuple(flat))
  sets[label]=seen
 return dict(active_letters=active,period=13,full_coordinate_tables={k:len(v)for k,v in sets.items()},not_M13=sets['candidate']!=sets['M1-3'],not_M16=sets['candidate']!=sets['M1-6'],witness_table_digest=hashlib.sha256(repr(next(iter(sets['candidate']-sets['M1-6']))).encode()).hexdigest()if sets['candidate']-sets['M1-6']else None,scope='Complete reduced fixed-host key-table sets, all assignments; shared alphabet relabellings preserve set cardinality. Not a universal theorem excluding arbitrary host-coordinate gauges.')
def panel():
 clock('stage1_panel');ds=read(R/'DESIGNS1200.json')['designs'];rows=[];controls=[]
 for di,cfg in enumerate(ds):
  cases=[]
  for z in range(4):
   rng=random.Random(1200001000+100*di+z);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sig=draw(1200002000+100*di+z,cfg)
   ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
   first=[r[:49]for r in pt];assert encode49(cfg,key,sig,first).tolist()==[r[:49]for r in ct]
   cases.append(dict(seed=1200001000+100*di+z,chars=1027,exact_reencryption=True))
  diff=reduced_difference(cfg);assert diff['not_M13']and diff['not_M16'];controls.append(dict(design=cfg['name'],plants=cases,reduced_nonrenaming=diff))
 for bi,(bid,lang,role)in enumerate(BOOKS):
  if role!='panel':continue
  text,starts=normalize(body(bid),'A27')
  for law in ['segmented','continuous']:
   src=Segmented(text,starts)if law=='segmented'else Continuous(text)
   if law=='continuous'and not src.support['root_pairs']:
    rows.append(dict(book=bid,language=lang,law=law,status='EMPTY_SOURCE_SUPPORT',support=src.support));continue
   bands={d['name']:[]for d in ds};t0=[]
   for i in range(200):
    seed=1200100000+bi*10000+(1000 if law=='continuous'else 0)+i;rng=random.Random(seed);p,prov=src.packet(rng);p=[[ABC.index(c)for c in row]for row in p];t0.append(K(p))
    for di,cfg in enumerate(ds):
     key,sig=draw(seed+200000+di*1000,cfg);bands[cfg['name']].append(K(encode49(cfg,key,sig,p)))
   def stats(v):
    lo,hi=np.quantile(v,[.01,.99],method='inverted_cdf').astype(int);return dict(q01=int(lo),q99=int(hi),median=float(np.median(v)),contains50=bool(lo<=50<=hi))
   row=dict(book=bid,language=lang,law=law,status='COMPLETE',draws=200,T0=stats(t0),designs={n:stats(v)for n,v in bands.items()})
   path=G/f'outputs/panel_{bid}_{law}.json';write(path,dict(T0=t0,designs=bands));row['bulk']=pin(path);rows.append(row)
   dump('ADMISSION_PROGRESS1200',dict(rows=rows));print('PANEL',bid,law,'T0',row['T0'],flush=True)
 populated=[r for r in rows if r['status']=='COMPLETE'];assert populated and not any(r['T0']['contains50']for r in populated)
 verdicts=[]
 for cfg,c in zip(ds,controls):
  passing=sum(r['designs'][cfg['name']]['contains50']for r in populated);plausibility=1+sum(abs(r['designs'][cfg['name']]['median']-50)/50 for r in populated)/len(populated)
  verdicts.append(dict(name=cfg['name'],new=ds.index(cfg)<6,paid_bits=cfg['total_paid_bits'],counting_horizon=cfg['counting_horizon'],populated_cells=len(populated),containing50=passing,passes=2*passing>=len(populated)and cfg['counting_horizon']<700,rank_score=cfg['total_paid_bits']*plausibility))
 admitted=sorted([x for x in verdicts if x['passes']],key=lambda x:x['rank_score'])[:4]
 dump('ADMISSION1200',dict(utc=utc(),rows=rows,controls=controls,verdicts=verdicts,proposed=12,new_complete_schedules=6,populated_cells=len(populated),empty_cells=len(rows)-len(populated),all_T0_fail=True,admitted=[x['name']for x in admitted],all_pass_screen=[x['name']for x in verdicts if x['passes']],retained=len(admitted),source=pin(R/'SOURCES1200.json'),Eye_bytes_opened=False))
 clock('stage1_complete');print('ADMITTED',[x['name']for x in admitted],flush=True)
if __name__=='__main__':{'freeze':freeze,'panel':panel}[sys.argv[1]]()
