from m87_1091_models import *
def freeze():
 clock('stage1_before')
 people=['cloisonne enamel wire setter','pysanky egg wax resister','scrimshaw tooth engraver','kintsugi ceramic restorer']
 stems=['cloison','pysank','scrimshaw','kintsugi']
 paths=subprocess.check_output(['git','ls-files','--','notes/*MARATHON*','notes/M[0-9]*','results/*/PERSONAS*','notes/IDEAS.md','data/research-map.json'],text=True).splitlines()
 safe=[]
 for p in paths:
  if any(x in p.lower() for x in DENY):continue
  nums=[int(x) for x in re.findall(r'(?:PERSONAS(?:_ALIAS_SUPPLEMENT)?)(\d+)',Path(p).name)]
  if nums and max(nums)>1084:continue
  if '1089' in p or '1088' in p:continue
  if p not in safe:safe.append(p)
 hay={p:(ROOT/p).read_text() for p in safe}
 hits={s:[dict(path=p,line=i+1,text=l[:250]) for p,t in hay.items() for i,l in enumerate(t.splitlines()) if s in l.lower()] for s in stems}
 assert not any(hits.values()),hits
 write(R/'PERSONAS1091.json',dict(personas=people,stems=stems,hits=hits,files=[pin(ROOT/p) for p in safe],all_prior_PERSONAS_through1084=[p for p in safe if 'PERSONAS' in Path(p).name],roles='Four perspectives of one executor; no subagents. Earlier notes including six M-numbered aliases checked.'))
 queries=['public.{0,40}clock.{0,40}(bank|naming)','(clock|time).{0,30}(sparse.bank|free.naming)','body.{0,20}chart','EVENT_CLOCK3','RANK7','BRAID_JUMP','TOPDECK']
 checks={q:[dict(path=p,line=t.count('\n',0,z.start())+1,match=z.group(0)) for p,t in hay.items() for z in re.finditer(q,t,re.I)][:40] for q in queries}
 rows=[]
 for i,name in enumerate(NAMES):
  m=recipe(name);feat=anatomy(m)
  sentence='Copied source becomes a relabelled passage through the fixed body chart and constant clock offset; the entire per-letter clock/chart update is public from ciphertext position, with0 hidden update bits.'
  if i>=6:sentence+=' The occasional extra public tick can break that transport when the two copied windows have different clock phases; this must pass the planted transport screen.'
  rows.append(dict(id=name,persona=people[i%4],novelty='NEW' if i<6 else 'EXTENSION',recipe=m,anatomy=feat,tension_resolution=sentence,rank=i+1,exact_test='Exact free-naming census: intersect each observed glyph position domain across every occurrence; enumerate every injective matching, quotient unused names, block duplicate full plaintexts.',nearest='Clocked homophonic/rail machines and1073publicclocks are prior;1085registers accumulate source-selected jumps. Here plaintext selects a fixed sparse bank while clock/chart movement is wholly public. Scoped novelty only for this complete bank/chart/free-naming consumer.',gauge='Normalize common cycle to+1 and bank[0]=0. Relative ordered bank coordinates distinguish six stable recipes under cycle centralizer translations. Body charts differ with the fixed bank. All six are relatives, not independent cipher-family evidence.'))
 write(R/'NOVELTY1091.json',dict(new=6,extensions=6,duplicates=0,queries=checks,reviewed_files=[pin(ROOT/p) for p in safe],rows=[{k:r[k] for k in ['id','novelty','nearest','gauge']} for r in rows],excluded_recipes=['TOPDECK','PORT7','PORT10','BANK1','BANK2','BANK6','MOD3','H27','new1638'],not_new='No invention of clocked substitution, sparse banks, body charts, matching, or copy transport is claimed.'))
 write(R/'CANDIDATES_FREEZE1091.json',dict(before_any_plant=True,proposals=rows,count=12,new=6,source='Four fresh public English prose books chosen solely by published title/language/format before any plant; same books all12developmentrecipes. Joined verbatim windows with36forks and18copies; two4character W1windows differ pointwise, equal source resumes at28and36. No key or source redraw from detector/recovery results.',seeds=[1091010000+i for i in range(4)],naming='One83!free bijection per packet; deterministic key RNG1091013000+k shared across recipes for paired comparison, no redraw.',screens_order=['1054labelling-invariant native fact anatomy','1085transportmeasurement>=12of18copies; each disruptive detector-null0hits','exact hiddenupdatebits'],admission='At least3of4developmentcases simultaneously all83labels,Pearson<=180,no doubles,36forks,mask49,>=12of18copies,>=18nonidentityhits,>=12mergedwindows,>=7closures,>=119noncommuting comparisons. Strict1084lockednulls reserved for recovery, never required to have zero detectorhits.',selection='Keep first4to6fullpassers in frozen rank order; rank by zero hidden action bits and exact unary-domain/matching cost, then catalogue order. At most3gatecalls. If no transportpasser MARATHON_NONE_TRANSPORTS.',models=pin(ROOT/'scripts/m87_1091_models.py')))
 checkpoint('stage1 freeze twelve public-clock proposals and four unused personas before plants')
if __name__=='__main__':freeze()
