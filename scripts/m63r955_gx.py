"""Synthetic GX proposals, hard facts, bounded admission, pilots and gates."""
from m63r955_common import *
from m63r955_gxmodels import *
from m63r955_gxsource import packet
from m63r955_source import fetch
from m63r955_gxsearch import solve,compare
from m63r955_gxindependent import literal_encrypt
from m63r955_verify import certcheck
import m63r955_run as batch

def proposals():
 clock('stage3a_before');books=dict(hard=[159,215,220,244],pilot=[523,541],gate=[86,121,141,2852]);old=read(ROOT/'results/marathon63_20261103/SOURCES.json');excluded=set(old['old_book_ids'])|{b['book']for b in old['books']}|set(read(R/'REST_FREEZE.json')['books'])|{155}
 assert not excluded.intersection(sum(books.values(),[]))
 sources=[fetch(b)for b in sum(books.values(),[])];write(R/'SOURCES_GX.json',dict(books=sources,stages=books,inherited_excluded=sorted(excluded),unpublished952_954_not_accessed=True))
 reasons={'GXV':'A five-vowel audit light can accompany a three-arrow glyph odometer; each vowel consumes a second transmitted glyph.','GXW':'A programmer may append word-length modulo3 to each space before translating the ring to the restricted glyph alphabet.','GXD':'Eight frequent printer ligatures reduce text units before three keyed five-position wheels name each83-ring site.','GXR':'A twin-letter punch saves a token for repeated letters; a two-round arithmetic glyph relay names the83 outputs.','GXH':'A body selector can gear a telegraph wheel after the common24-unit header, retaining the same early glyph mapper and header behaviour.'}
 units={'GXV':'A27 letters1..26,space27; after each a/e/i/o/u append28/29/30/31/32; canonical audit required.','GXW':'A27; after each space append28+(preceding word character length mod3), reset word counter.','GXD':'Greedy left-to-right th/he/in/er/an/re/on/at ->28..35, other A27 characters1..27.','GXR':'Greedy repeated a..z pair ->28..53; otherwise A27.','GXH':'Ordinary A27 tokens1..27. Each increment at t>=24 multiplied by h^(b*(b+1)/2) mod83, h1..5; earlier increments unchanged.'}
 rows=[]
 for m in IDS:
  geometry=CFG[m][0];rows.append(dict(id=m,base=geometry,second_change='d:post-header body gear'if m=='GXH'else'b:digraph unit'if m=='GXD'else'a:variable output count',designer_rationale=reasons[m],token_rule=units[m],exact_model='For each body reset x=0. x <- x+rate(b,t)*token mod83. Emit P_g((m*x+q) mod83). P_g is unchanged953 '+geometry+'. No extra initial state or fitted table.',naming='G1: base5 digitwise translation on125 states, cycle-walk until<83.'if geometry=='G1'else'G2: two keyed maps(a,b,c)->(b,c,a+b*c+k mod5) on125 states, cycle-walk until<83.',key_fields='m1..82,q0..82; packed g=5*chart+(h-1), chart0..124,h1..5'if m=='GXH'else'm1..82,q0..82,g0..'+str(len(gs(m))-1),key_domain=domain(m),key_bits=math.log2(domain(m)),keeps_G1_first13_body5=m=='GXH',no_doubles='Every legal token and rate is nonzero mod83; P is a permutation.',shifted_copies='Equal token increments induce translations on83-ring; body rates are constant after24, and copies start>=28. Conjugating by the glyph chart preserves equality patterns.',falsification='Any failed known-key roundtrip/hard fact, finite-domain control mismatch,>15min per search forecast, sealed pilot/gate failure, or legal matched null ends admission. Empty Eye census excludes only this literal finite model.'))
 paths=[ROOT/'scripts'/('m63r955_'+n)for n in ['gx.py','gxmodels.py','gxsource.py','gxsearch.py','gxindependent.py','gxnative.cpp']]
 doc=dict(rows=rows,books=books,rank_if_upper=['GXH','GXV','GXW','GXD','GXR'],rank_otherwise=['GXR','GXV','GXW','GXD','GXH'],rank_reason='If G1 body5 upper-tail, prioritize GXH which leaves the first24 symbols exactly unchanged; others keep G1 naming next. Otherwise smallest domain first, then simple vowel check before word check before ligatures, then largest gear domain.',admission='Rolling cost forecasts plus15min close reserve must fit120 summed machine minutes; release reservations after each phase; at most4 gates even if5 recover. Quota deferral is not budget INCOMPLETE.',settings='Same120s production/120s independent recensus caps and2000 legal-key cap, same fixed A27v3 and98%+whole-key equivalence rule as953/REST. Whole-domain cost >15machine min ends model as TOO_BIG.',pilot='2 sealed plants+2 block-preserving nulls, fresh-cohort corrected vector discrimination. Every null must have0 legal keys. Pairwise whole-domain zero-preimage witness against G1/G2 and every surviving other variant before gate.',files={str(p.relative_to(ROOT)):sha(p)for p in paths},utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_GX_synthetic_test=True)
 write(R/'GX_PROPOSALS.json',doc);clock('stage3a_checkpoint')

def facts(ct,pairs):
 return dict(no_adjacent_doubles=all(x!=y for row in ct for x,y in zip(row,row[1:])),symbol_range=all(type(x)is int and 0<=x<83 for row in ct for x in row),nine_exact_lengths=list(map(len,ct))==L,known_opening_forks=all(ct[i][:f]==ct[j][:f]and ct[i][f]!=ct[j][f]for i,j,f in TREE),shifted_isomorphs=all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in pairs))

def hard():
 clock('stage3b_before');pr=read(R/'GX_PROPOSALS.json')
 for p,h in pr['files'].items():assert sha(ROOT/p)==h
 t=time.monotonic();subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib',str(ROOT/'scripts/m63r955_gxnative.cpp'),'-o',str(G/'censusgx955.dylib')],check=True);charge('gx_native_build',time.monotonic()-t);rows=[];cost=[]
 for mi,m in enumerate(IDS):
  clock('stage3b_before_model',model=m);cases=[]
  for i,b in enumerate(pr['books']['hard']):
   seed=955250000+mi*100+i;key=drawkey(m,955260000+mi*100+i);src=packet(m,b,seed,key);ct=encode(m,key,src['plaintext']);assert decode(m,key,ct)==src['plaintext'];assert literal_encrypt(m,key,src['plaintext'])==ct
   f=facts(ct,src['pairs']);write(G/'inputs'/f'HARD_{m}_{i}.json',dict(model=m,ciphertext=ct));write(G/'answers'/f'HARD_{m}_{i}.json',dict(key=key,source=src));cases.append(dict(book=b,seed=seed,key=key,facts=f,roundtrip=True,ciphertext_sha256=digest(ct),labels_seen=len(set(flatten(ct)))))
  failed=sorted({k for c in cases for k,v in c['facts'].items()if not v});label='MECH_INCOMPATIBLE'if failed else'HARD_FACTS_PASS';row=dict(model=m,label=label,failed=failed,cases=cases);rows.append(row)
  if not failed:
   inp=read(G/'inputs'/f'HARD_{m}_0.json');out=solve(inp);audit=compare(inp,out);assert any(c['key']==cases[0]['key']for c in out['candidates']),'FAILED_CONTROL truth missing';write(G/'outputs'/f'COST_{m}.json',out);seconds=out['seconds']+audit['seconds'];cost.append(dict(model=m,label='TOO_BIG'if seconds>900 or out['status']!='EXHAUSTIVE'else'COST_READY',seconds=seconds,production_seconds=out['seconds'],audit=audit,domain=out['domain'],known_key_retained=True));row['label']='TOO_BIG'if cost[-1]['label']=='TOO_BIG'else label
  write(R/'GX_HARD_FACTS.json',dict(rows=rows));write(R/'GX_COST.json',dict(rows=cost));clock('stage3b_model_checkpoint',model=m,label=row['label'])
 clock('stage3b_checkpoint')

def admission():
 pr=read(R/'GX_PROPOSALS.json');depth=read(R/'DEPTH_RESULTS.json')['label'];rank=pr['rank_if_upper']if depth=='DEPTH_UPPER_TAIL'else pr['rank_otherwise'];ready={r['model']:r for r in read(R/'GX_COST.json')['rows']if r['label']=='COST_READY'};cells=[];reserved=0
 for m in rank:
  if m not in ready:continue
  secs=max(2,ready[m]['seconds'])*2;forecast=4*secs+12*secs+16*secs+5*secs
  admitted=used()+reserved+forecast+900<=7200
  cells.append(dict(model=m,admitted=admitted,per_call_forecast_seconds=secs,total_forecast_seconds=forecast if admitted else 0,label='ADMITTED'if admitted else'TOO_BIG'))
  if admitted:reserved+=forecast
 write(R/'ADMISSION955.json',dict(depth_label=depth,rank=rank,cells=cells,budget_seconds=7200,spent_seconds=used(),reserved_seconds=reserved,close_reserve_seconds=900,gate_quota=4,rule='Release full pilot/pairwise/gate/Eye reservation at phase completion. If forecast exceeds budget defer as TOO_BIG rather than INCOMPLETE; at most4 gates.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def usebatch():
 # Only this module's imported batch globals are rebound in this process.
 batch.packet=packet;batch.drawkey=drawkey;batch.encode=encode;batch.domain=domain;batch.solve=solve;batch.compare=compare;batch.literal_encrypt=literal_encrypt

def pilots():
 usebatch();admission();pr=read(R/'GX_PROPOSALS.json');models=[r['model']for r in read(R/'ADMISSION955.json')['cells']if r['admitted']];fr=batch.freeze('GX_PILOT',models,pr['books']['pilot'],955270000,True);labels=batch.prepare('GX_PILOT',fr);batch.calls('GX_PILOT',labels);rows=batch.grade('GX_PILOT',fr);write(R/'ADMISSION955_PILOT_RELEASE.json',dict(spent_seconds=used(),released=True,results={r['model']:r['label']for r in rows},remaining_seconds=7200-used()));clock('stage3c_pilot_checkpoint')

def inequivalence():
 from m63r955_search import solve as oldsolve,compare as oldcompare
 models=[r['model']for r in read(R/'GX_PILOT_RESULTS.json')['rows']if r['label']=='PILOT_RECOVERS'];targets=['G1','G2']+models;rows=[]
 for ai,a in enumerate(targets):
  for b in targets[ai+1:]:
   if a in['G1','G2']and b in['G1','G2']:continue
   witnesses=[]
   # Four fresh full hard packets available in each GX direction. A G1/G2
   # witness can be regenerated without any Eye input if needed.
   for src,target in[(b,a),(a,b)]:
    if src not in models:continue
    for i in range(4):
     ct=read(G/'inputs'/f'HARD_{src}_{i}.json')['ciphertext'];inp=dict(model=target,ciphertext=ct);ss,cc=(oldsolve,oldcompare)if target in['G1','G2']else(solve,compare);name=f'INEQ_{src}_{i}_TO_{target}';out=ss(inp);write(G/'inputs'/f'{name}.json',inp);write(G/'outputs'/f'{name}.json',out);audit=cc(inp,out);key=read(G/'answers'/f'HARD_{src}_{i}.json')['key'];witnesses.append(dict(source=src,target=target,case=i,source_key=key,ciphertext_sha256=digest(ct),target_legal=out['legal'],audit=audit))
     if out['legal']==0:break
    if any(w['target_legal']==0 for w in witnesses):break
   ok=any(w['target_legal']==0 for w in witnesses);rows.append(dict(models=[a,b],label='PROVABLY_INEQUIVALENT'if ok else'NOT_PROVED',witnesses=witnesses));write(R/'GX_PAIRWISE_INEQUIVALENCE.json',dict(rows=rows));clock('stage3c_pair_checkpoint',models=[a,b],proved=ok)
 eligible=[m for m in models if all(r['label']=='PROVABLY_INEQUIVALENT'for r in rows if m in r['models'])];rank=read(R/'ADMISSION955.json')['rank'];chosen=[m for m in rank if m in eligible][:4];write(R/'GX_GATE_ADMISSION.json',dict(models=chosen,eligible=eligible,quota_deferred=[m for m in rank if m in eligible and m not in chosen],spent_seconds=used(),remaining_seconds=7200-used(),all_previous_reservations_released=True,no_budget_incomplete=True));clock('stage3c_checkpoint')

def gates():
 usebatch();pr=read(R/'GX_PROPOSALS.json');models=read(R/'GX_GATE_ADMISSION.json')['models'];fr=batch.freeze('GX',models,pr['books']['gate'],955300000)
 for m in models:(R/f'GATE955_{m}.md').rename(R/f'GATE955_GX_{m}.md')
 labels=batch.prepare('GX',fr);batch.calls('GX',labels);batch.grade('GX',fr);write(R/'ADMISSION955_GATE_RELEASE.json',dict(spent_seconds=used(),released=True,remaining_seconds=7200-used()));clock('stage3d_checkpoint')
if __name__=='__main__':batch.account('gx_'+sys.argv[1],globals()[sys.argv[1]])
