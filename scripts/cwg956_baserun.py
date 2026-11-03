"""Step955 frozen batches, sealing, independent recensus and source custody."""
from cwg956_common import *
from cwg956_basemodels import *
from cwg956_basesource import fetch,packet
from cwg956_basesearch import solve,compare
from cwg956_basenulls import null904
from cwg956_baseindependent import literal_encrypt
REST=['V2','R1','DG','PN']
def account(name,fn):
 clock(name+'_before');t=time.monotonic();spent=used()
 try:return fn()
 finally:charge(name+'_overhead',max(0,time.monotonic()-t-(used()-spent)));clock(name+'_checkpoint')
def files():return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m63r955_*'))if p.is_file()}
def freeze(kind,models,books,base,pilot=False):
 fr=dict(kind=kind,models=models,books=books,source_seed=base,key_seed=base+10000,null_seed=base+20000,seed_rule='base+100*model position in frozen models list+case index',files=files(),binaries={p.name:sha(p)for p in [G/'base956.dylib',G/'null956.dylib']},domain={m:domain(m)for m in models},framing=dict(lengths=L,opening_forks=TREE,copied_pairs='18 shifted pairs of34 physical units'),solver='Unchanged953 full finite census and canonical tokenizer, fixed A27v3, descending4gram and numeric key tie; no source lookup or crib; each call120s,2000-key cap fails; independent all-key recensus120s.',success='2/2 pilot or>=3/4 gate plants at>=98% positional characters, residual differences covered by complete legal alternative key reencrypting every body exactly; unique plaintext requires exact; EVERY null zero legal keys, no caps. Fresh pilot depth discrimination: at least one of9 null depths strictly below full plant length; unchanged components earn no credit.',pilot=pilot,seal='All plant/null outputs sealed before any answer grading; procedural input/answer file separation only, no technical or human blinding claimed.',source_scope='Verbatim normalized public-prose windows at artificial seams. Fresh books selected against inherited945-953 source inventory. Prohibited in-progress952/954 paths were not read; no unpublished-source disjointness claim.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_generation=True)
 write(R/f'{kind}_FREEZE.json',fr)
 if not pilot:
  for m in models:(R/f'GATE955_{m}.md').write_text('# Step955 '+m+' owner gate\n\n'+json.dumps(fr,indent=2)+'\n')
 return fr
def prepare(kind,fr):
 labels=[];certs=[];commit=[]
 for mi,m in enumerate(fr['models']):
  for i,bid in enumerate(fr['books']):
   label=f'{kind}_{m}_{i}';off=100*mi+i;key=drawkey(m,fr['key_seed']+off);src=packet(m,bid,fr['source_seed']+off,key);ct=encode(m,key,src['plaintext']);validate_framing(ct)
   assert all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in src['pairs'])
   null,cert=null904(ct,fr['null_seed']+off,src['pairs']);assert null is not None,('NULL_BUILD_BLOCKED',label,cert)
   write(G/'answers'/f'{label}.json',dict(key=key,source=src))
   for suffix,cipher in[('',ct),('_NULL',null)]:
    name=label+suffix;write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=cipher));labels.append(name)
   certs.append(dict(label=label,certificate=cert));commit.append(dict(label=label,answer_sha256=sha(G/'answers'/f'{label}.json'),input_sha256=sha(G/'inputs'/f'{label}.json'),null_sha256=sha(G/'inputs'/f'{label}_NULL.json')))
 write(R/f'{kind}_INPUT_COMMITMENT.json',dict(rows=commit,before_search=True));write(R/f'{kind}_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True));return labels
def calls(kind,labels):
 seals=[]
 for label in labels:
  path=G/'outputs'/f'{label}.json';assert not path.exists(),'NO_RERUN';out=solve(read(G/'inputs'/f'{label}.json'));write(path,out);seals.append(dict(label=label,sha256=sha(path)))
 write(R/f'{kind}_OUTPUT_SEAL.json',dict(rows=seals,all_outputs_sealed_before_any_answer_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def accuracy(true,got):
 den=sum(map(len,true));correct=sum(a==b for s,t in zip(true,got)for a,b in zip(s,t));residual=[]
 for b,(s,t)in enumerate(zip(true,got)):
  for j in range(max(len(s),len(t))):
   a=s[j]if j<len(s)else None;z=t[j]if j<len(t)else None
   if a!=z:residual.append([b,j,a,z])
 return correct,den,residual
def grade(kind,fr):
 for row in read(R/f'{kind}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{row["label"]}.json')==row['sha256']
 rows=[];recounts=[];equiv=[]
 for m in fr['models']:
  cases=[]
  for i,bid in enumerate(fr['books']):
   label=f'{kind}_{m}_{i}';inp=read(G/'inputs'/f'{label}.json');out=read(G/'outputs'/f'{label}.json');null=read(G/'outputs'/f'{label}_NULL.json')
   for suffix,o in[('',out),('_NULL',null)]:recounts.append(dict(input_label=label+suffix,**compare(read(G/'inputs'/f'{label+suffix}.json'),o)))
   ans=read(G/'answers'/f'{label}.json');sel=out['candidates'][out['selected']]if out['selected']is not None else None;correct=0;den=sum(map(len,ans['source']['plaintext']));cert=False;residual=[]
   if sel:
    correct,den,residual=accuracy(ans['source']['plaintext'],sel['plaintext']);assert literal_encrypt(m,ans['key'],ans['source']['plaintext'])==inp['ciphertext'];assert literal_encrypt(m,sel['key'],sel['plaintext'])==inp['ciphertext'];cert=True
    equiv.append(dict(label=label,planted_key=ans['key'],selected_key=sel['key'],correct=correct,denominator=den,residual=residual,full_legal_alternative_reencrypts=True,ciphertext_sha256=digest(inp['ciphertext'])))
   unique=len({digest(c['plaintext'])for c in out['candidates']})==1
   qualifies=bool(sel and correct/den>=.98 and cert and(not unique or not residual)and out['status']=='EXHAUSTIVE')
   cases.append(dict(case=i,book=bid,correct=correct,denominator=den,fraction=correct/den,qualifies=qualifies,exact=not residual and bool(sel),residual_count=len(residual),unique_plaintext=unique,legal=out['legal'],admitted=len(out['accepted_indices']),null_legal=null['legal'],null_admitted=len(null['accepted_indices']),plant_depths=out['depths'],null_depths=null['depths'],discriminates=any(d<n for d,n in zip(null['depths'],L)),null_ok=null['legal']==0 and null['status']=='EXHAUSTIVE',caps=int(out['status']!='EXHAUSTIVE')+int(null['status']!='EXHAUSTIVE')))
  passes=sum(c['qualifies']for c in cases);ok=passes>=(2 if fr['pilot']else 3)and all(c['null_ok']and not c['caps']for c in cases)and(not fr['pilot']or all(c['discriminates']for c in cases))
  rows.append(dict(model=m,label=('PILOT_RECOVERS'if ok else'PILOT_FAILS')if fr['pilot']else('GATE_PASSES'if ok else'GATE_FAILS'),plant_passes=passes,cases=cases))
 write(R/f'{kind}_RESULTS.json',dict(rows=rows));write(R/f'{kind}_RECOUNTS.json',dict(rows=recounts));write(R/f'{kind}_EQUIVALENCE_CERTIFICATES.json',dict(rows=equiv));return rows
def rest():
 books=[105,158,160,163];old=read(ROOT/'results/marathon63_20261103/SOURCES.json');excluded=set(old['old_book_ids'])|{b['book']for b in old['books']}|{155};assert not excluded.intersection(books)
 records=[fetch(b)for b in books];write(R/'SOURCES_REST.json',dict(books=records,inherited_excluded=sorted(excluded),source_scope='Allowed historical inventories only; prohibited952/954 unpublished sources not accessed.'))
 fr=freeze('REST',REST,books,955100000);labels=prepare('REST',fr);calls('REST',labels);print(canon(grade('REST',fr)),flush=True)
if __name__=='__main__':account(sys.argv[1],globals()[sys.argv[1]])
