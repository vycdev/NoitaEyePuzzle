from cwg956_common import *
from cwg956_models import *
from cwg956_source import packet
from cwg956_search import solve,compare
from cwg956_independent import literal_encrypt,chart_inverse
from cwg956_basenulls import null904
from cwg956_baseverify import certcheck,provenance
import cwg956_baserun as batch

def account(name,fn):
 clock(name+'_before');t=time.monotonic();spent=used()
 try:return fn()
 finally:charge(name+'_overhead',max(0,time.monotonic()-t-(used()-spent)));clock(name+'_checkpoint')
def files():return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('cwg956_*'))if p.is_file()}
def build():
 t=time.monotonic();subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/cwg956_native.cpp','-o',str(G/'census956.dylib')],check=True);charge('native_build',time.monotonic()-t)
 checks=0
 for m in IDS:
  for g in gs(m):
   p=permutation(m,g);iv=chart_inverse(m,g);assert sorted(p)==list(range(83))and all(iv[p[x]]==x for x in range(83));checks+=83
 write(R/'CHART_SELFTEST.json',dict(label='PASS',positions=checks,all_keyed_charts=True,independent_forward_inverse=True))
def freeze(kind,models,books,base,pilot=False):
 doc=dict(source_receipt_sha256=sha(R/'SOURCES.json'),lm_assets={str(p.relative_to(ROOT)):sha(p)for p in [G/'books/text11.txt',G/'books/text84.txt',G/'lm27.npy',ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md']},kind=kind,models=models,books=books,source_seed=base,key_seed=base+10000,null_seed=base+20000,seed_rule='base+100*model position in frozen phase list+case; no resampling',domain={m:domain(m)for m in models},pilot=pilot,files=files(),binaries={p.name:sha(p)for p in [G/'census956.dylib',G/'null956.dylib']},framing=dict(lengths=L,opening_forks=TREE,copied_pairs='18 shifted34-unit pairs'),solver='Full finite census;120s production and120s independent recount per call,2000-key cap fails; unchanged953 fixed A27v3, descending4gram/numeric key selection; no source lookup, fitted chart or crib.',success='2/2 pilot or>=3/4 gate plants>=98% positional chars; every residual covered by complete legal alternative key reencrypting all bodies exactly; each returned key reencrypts exactly; unique plaintext exact; every null0legal keys; no caps. Pilot every null depth vector has at least one shortened component, unchanged components no credit.',seal='All outputs sealed before grading; procedural file separation, no OS or human blinding claimed.',source_scope=read(R/'SOURCES.json')['source_scope'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_generation=True)
 write(R/f'{kind}_FREEZE.json',doc)
 if not pilot:
  for m in models:(R/f'GATE956_{m}.md').write_text('# Step956 '+m+' owner gate\n\n'+json.dumps(doc,indent=2)+'\n')
 return doc
def bind():
 for k in ['packet','drawkey','encode','domain','solve','compare','literal_encrypt']:setattr(batch,k,globals()[k])
 batch.freeze=freeze

def power():
 fr=read(R/'FAMILY_DEPTH.json');rows=[];certs=[];seals=[]
 for gi,m in enumerate(IDS):
  cases=[]
  for case,bid in enumerate(read(R/'SOURCES.json')['stages']['hard']):
   clock('power_before_plant',model=m,case=case);key=drawkey(m,956110000+100*gi+case);src=packet(m,bid,956100000+100*gi+case,key);ct=encode(m,key,src['plaintext']);validate_framing(ct);assert decode(m,key,ct)==src['plaintext'];assert literal_encrypt(m,key,src['plaintext'])==ct
   name=f'POWER_{m}_{case}';write(G/'answers'/f'{name}.json',dict(key=key,source=src));inp=dict(model=m,ciphertext=ct);write(G/'inputs'/f'{name}.json',inp);out=solve(inp);write(G/'outputs'/f'{name}.json',out);audit=compare(inp,out);assert any(c['key']==key for c in out['candidates']);seals.append(dict(label=name,sha256=sha(G/'outputs'/f'{name}.json')));nulls=[]
   for i in range(8):
    seed=956120000+1000*gi+8*case+i;null,cert=null904(ct,seed,src['pairs']);assert null is not None;spans=certcheck(ct,null,cert,src['pairs']);label=f'{name}_N{i}';p=dict(model=m,ciphertext=null);write(G/'inputs'/f'{label}.json',p);no=solve(p);write(G/'outputs'/f'{label}.json',no);na=compare(p,no);nulls.append(dict(seed=seed,depths=no['depths'],primary=no['depths'][5],legal=no['legal'],audit=na));certs.append(dict(label=label,certificate=cert,independent_spans=spans));seals.append(dict(label=label,sha256=sha(G/'outputs'/f'{label}.json')))
   ok=all(out['depths'][5]>n['primary']for n in nulls);cases.append(dict(case=case,depths=out['depths'],primary=out['depths'][5],above_all8=ok,audit=audit,nulls=nulls,provenance_characters=provenance(src)))
  rows.append(dict(model=m,passes=all(c['above_all8']for c in cases),cases=cases));write(R/'POWER_RESULTS.json',dict(rows=rows));clock('power_model_checkpoint',model=m,passes=rows[-1]['passes'])
 passes=sum(r['passes']for r in rows);write(R/'POWER_RESULTS.json',dict(label='POWER_PASSES'if passes>=4 else'FAMILY_TOO_WEAK',passing_geometries=passes,total=8,rows=rows));write(R/'POWER_NULL_CERTIFICATES.json',dict(rows=certs));write(R/'POWER_OUTPUT_SEAL.json',dict(rows=seals))

def facts(ct,pairs):
 return dict(no_adjacent_doubles=all(x!=y for row in ct for x,y in zip(row,row[1:])),symbol_range=all(type(x)is int and 0<=x<83 for row in ct for x in row),nine_exact_lengths=list(map(len,ct))==L,opening_forks=all(ct[i][:f]==ct[j][:f]and ct[i][f]!=ct[j][f]for i,j,f in TREE),shifted_copied_pairs=len(pairs)==18 and all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in pairs))
def hard():
 menu=read(R/'GEOMETRY_MENU.json');rows=[];costs=[]
 for gi,m in enumerate(IDS):
  cases=[]
  for i,bid in enumerate(read(R/'SOURCES.json')['stages']['hard']):
   clock('hard_before_case',model=m,case=i);key=drawkey(m,956310000+100*gi+i);src=packet(m,bid,956300000+100*gi+i,key);ct=encode(m,key,src['plaintext']);assert decode(m,key,ct)==src['plaintext']and literal_encrypt(m,key,src['plaintext'])==ct;f=facts(ct,src['pairs']);name=f'HARD_{m}_{i}';write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=ct));write(G/'answers'/f'{name}.json',dict(key=key,source=src));cases.append(dict(case=i,book=bid,key=key,facts=f,provenance_characters=provenance(src),ciphertext_sha256=digest(ct)))
  failed=sorted({k for c in cases for k,v in c['facts'].items()if not v});row=dict(model=m,label='MECH_INCOMPATIBLE'if failed else'HARD_FACTS_PASS',failed=failed,cases=cases);rows.append(row)
  if not failed:
   p=read(G/'inputs'/f'HARD_{m}_0.json');out=solve(p);write(G/'outputs'/f'COST_{m}.json',out);audit=compare(p,out);assert any(c['key']==cases[0]['key']for c in out['candidates']);seconds=out['seconds']+audit['seconds'];costs.append(dict(model=m,label='COST_READY'if seconds<=900 else'TOO_BIG',seconds=seconds,domain=out['domain'],audit=audit));row['label']='TOO_BIG'if seconds>900 else row['label']
  write(R/'HARD_FACTS.json',dict(rows=rows));write(R/'COST.json',dict(rows=costs));clock('hard_model_checkpoint',model=m,label=row['label'])

def admission(phase='pilot'):
 costs={x['model']:x for x in read(R/'COST.json')['rows']if x['label']=='COST_READY'};cells=[];reserved=0
 for m in IDS:
  if m not in costs:continue
  per=max(.5,costs[m]['seconds'])*2
  #4pilot + up to13 pair witnesses +8gate +5Eye +64family nulls.
  forecast=94*per;admit=used()+reserved+forecast+600<9000
  cells.append(dict(model=m,admitted=admit,label='ADMITTED'if admit else'TOO_BIG',per_call_seconds=per,reserved_seconds=forecast if admit else 0));reserved+=forecast if admit else 0
 write(R/'ADMISSION956.json',dict(cells=cells,rank=IDS,spent=used(),reserved=reserved,budget=9000,close_reserve=600,gate_quota=8,rolling=True,release='Full phase reservations released at completion; reforecast next phase using measured costs; no hidden INCOMPLETE.',unused_more_than_half_planning_rule=True))

def pilot():
 bind();admission();models=[r['model']for r in read(R/'ADMISSION956.json')['cells']if r['admitted']];fr=freeze('PILOT',models,read(R/'GEOMETRY_MENU.json')['books']['pilot'],956400000,True);labels=batch.prepare('PILOT',fr)
 for label in labels:
  if not label.endswith('_NULL'):
   ans=read(G/'answers'/f'{label}.json');cert=next(r['certificate']for r in read(R/'PILOT_NULL_CERTIFICATES.json')['rows']if r['label']==label);certcheck(read(G/'inputs'/f'{label}.json')['ciphertext'],read(G/'inputs'/f'{label}_NULL.json')['ciphertext'],cert,ans['source']['pairs']);provenance(ans['source'])
 batch.calls('PILOT',labels);batch.grade('PILOT',fr);write(R/'ADMISSION_PILOT_RELEASE.json',dict(released=True,spent=used(),remaining=9000-used()))

def gates():
 bind();eligible=read(R/'INEQUIVALENCE.json')['eligible'];models=[m for m in IDS if m in eligible][:8];fr=freeze('GATE',models,read(R/'GEOMETRY_MENU.json')['books']['gate'],956200000,False);labels=batch.prepare('GATE',fr)
 for label in labels:
  if label.endswith('_NULL'):continue
  ans=read(G/'answers'/f'{label}.json');cert=next(r['certificate']for r in read(R/'GATE_NULL_CERTIFICATES.json')['rows']if r['label']==label);certcheck(read(G/'inputs'/f'{label}.json')['ciphertext'],read(G/'inputs'/f'{label}_NULL.json')['ciphertext'],cert,ans['source']['pairs']);provenance(ans['source'])
 batch.calls('GATE',labels);batch.grade('GATE',fr);write(R/'ADMISSION_GATE_RELEASE.json',dict(released=True,spent=used(),remaining=9000-used(),incomplete_while_half_unused=False))
if __name__=='__main__':account(sys.argv[1],globals()[sys.argv[1]])
