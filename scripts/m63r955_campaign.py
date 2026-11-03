from m63r955_common import *
from m63r955_models import *
from m63r955_source import packet
from m63r955_search import solve,compare
from m63r955_nulls import null904
from m63r955_independent import literal_encrypt

def account(name,fn):
 clock(name+'_before');t=time.monotonic();spent=used()
 try:return fn()
 finally:charge(name+'_overhead',max(0,time.monotonic()-t-(used()-spent)));clock(name+'_checkpoint')
def files():return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m63_*'))if p.is_file()}
def freeze(kind,models):
 ispilot=kind.startswith('PILOT');books=read(R/'PROPOSALS.json')['sources_pilot'if ispilot else'sources_gate'];base=953130000 if kind=='PILOT_FRESH'else 953100000 if ispilot else 953200000
 if kind=='GATE':books=read(R/'SOURCE_PRECHECK_REPAIRS.json')['corrected_gate_books']
 doc=dict(kind=kind,models=models,books=books,source_seed=base,key_seed=base+10000,null_seed=base+20000,seed_rule='base+100*IDS.index(model)+case_index',files=files(),binary_sha256=sha(G/'census955.dylib'),null_binary_sha256=sha(G/'null955.dylib'),framing='933 physical lengths, drop rawc0 only atStage5. Synthetic physical unit windows preserve36 exact forks and18 shifted34-unit pairwise copies; no book/key/map coordinates supplied to solver.',domain={m:domain(m)for m in models},solver='All legal nominal(m,q,g), no crib or language pruning; canonical source parse; unchanged A27v3 after normalized decoded text, descending fixed4gram then numeric-key tie. No source lookup.',budget='120s per complete production census;120s per independent whole-domain recount;2000 legal keys maximum, a cap fails. One serial numerical worker,120 charged machine minutes,3.5awake hours.',nulls='Copied945904/759 detector and kernel; fixed prefix/fork values, histograms, no doubles, all detected parent isomorphs and borders, plus all18 planted synthetic copy pairs. No replacement or reroll on failure.',success='PILOT2/2;GATE>=3/4 plants at>=98% positional plaintext accuracy, every residual certified by independent legal re-encryption of planted and selected texts to identical ciphertext. Unique plaintext classes require exact. Zero readable/admitted nulls, zero caps, exact all-key independent recount on every call. Pilot discrimination additionally requires each null per-body legal prefix depth strictly below its parent full length.',equivalence='Certify the whole selected alternative with one complete legal key, not separate per-character repairs. Exact key need not match. First-symbol naming ambiguity is paid and may be nontrivial.',source_scope='Each body concatenates literal normalized natural-prose windows with artificial seams. Variable-unit plaintext lengths differ from physical ciphertext lengths. PN scored by frozen A27v3 after ordinary normalization; no new scorer calibration claimed.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_generation=True)
 write(R/f'{kind}_FREEZE.json',doc)
 if kind=='PILOT_FRESH':
  doc['success']=doc['success'].replace('each null per-body legal prefix depth strictly below its parent full length','the null nine-component depth vector to differ from the parent full-length vector (at least one strict shortening); every component is still reported, and unchanged bodies supply no discrimination credit')
  doc['fresh_correction']='Original PILOT_FAILS labels and all sealed outputs retained. A new disjoint-seed cohort corrects the unintended every-body conjunction; no model/domain/null/scorer/selection/budget change. Original null certificates can fix an entire body, making the old conjunction unattainable. Fresh outcomes alone determine gate admission.'
  write(R/f'{kind}_FREEZE.json',doc)
 if kind=='GATE':
  for m in models:(R/f'GATE_M63_{m}.md').write_text('# Marathon63 '+m+' owner gate\n\n'+json.dumps(doc,indent=2)+'\n\nThe98% plus proven-equivalence owner rule is unchanged. Only a pass may authorize one Stage5 Eye run, after its freeze is committed and pushed.\n')
 return doc
def prepare(kind,fr):
 labels=[];certs=[];commit=[]
 for m in fr['models']:
  for i,bid in enumerate(fr['books']):
   label=f'{kind}_{m}_{i}';off=100*IDS.index(m)+i;key=drawkey(m,fr['key_seed']+off);src=packet(m,bid,fr['source_seed']+off,key);ct=encode(m,key,src['plaintext']);validate_framing(ct)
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
  path=G/'outputs'/f'{label}.json';assert not path.exists(),'No rerun of sealed production call'
  out=solve(read(G/'inputs'/f'{label}.json'));write(path,out);seals.append(dict(label=label,sha256=sha(path)))
 write(R/f'{kind}_OUTPUT_SEAL.json',dict(rows=seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),all_outputs_sealed_before_any_answer_grading=True,blinding='One executor, separate input-only solver and answer files, procedural seal; no OS or human blinding claimed.'))
def accuracy(true,got):
 denominator=sum(map(len,true));correct=sum(a==b for s,t in zip(true,got)for a,b in zip(s,t));residual=[]
 for b,(s,t)in enumerate(zip(true,got)):
  for j in range(max(len(s),len(t))):
   a=s[j]if j<len(s)else None;z=t[j]if j<len(t)else None
   if a!=z:residual.append([b,j,a,z])
 return correct,denominator,residual
def grade(kind,fr):
 for row in read(R/f'{kind}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{row["label"]}.json')==row['sha256']
 rows=[];recounts=[];equiv=[]
 for m in fr['models']:
  cases=[]
  for i in range(len(fr['books'])):
   label=f'{kind}_{m}_{i}';packet_input=read(G/'inputs'/f'{label}.json');out=read(G/'outputs'/f'{label}.json');null=read(G/'outputs'/f'{label}_NULL.json')
   for suffix,o in[('',out),('_NULL',null)]:recounts.append(dict(input_label=label+suffix,**compare(read(G/'inputs'/f'{label+suffix}.json'),o)))
   ans=read(G/'answers'/f'{label}.json');sel=out['candidates'][out['selected']]if out['selected']is not None else None;correct=0;den=sum(map(len,ans['source']['plaintext']));cert=False;residual=[]
   if sel:
    correct,den,residual=accuracy(ans['source']['plaintext'],sel['plaintext']);assert literal_encrypt(m,ans['key'],ans['source']['plaintext'])==packet_input['ciphertext'];assert literal_encrypt(m,sel['key'],sel['plaintext'])==packet_input['ciphertext'];cert=True
    equiv.append(dict(label=label,planted_key=ans['key'],selected_key=sel['key'],correct=correct,denominator=den,residual=residual,planted_and_alternative_full_keys_reencrypt_same_ciphertext=True,ciphertext_sha256=digest(packet_input['ciphertext'])))
   unique=len({digest(c['plaintext'])for c in out['candidates']})==1
   qualify=bool(sel and correct/den>=.98 and cert and(not unique or not residual)and out['status']=='EXHAUSTIVE')
   discriminates=(any if kind=='PILOT_FRESH'else all)(d<n for d,n in zip(null['depths'],L));null_ok=not null['accepted_indices']and null['status']=='EXHAUSTIVE'
   cases.append(dict(case=i,correct=correct,denominator=den,fraction=correct/den,qualifies=qualify,exact=not residual and bool(sel),residual_count=len(residual),unique_plaintext=unique,legal=out['legal'],admitted=len(out['accepted_indices']),selected_key=sel['key']if sel else None,null_legal=null['legal'],null_admitted=len(null['accepted_indices']),plant_depths=out['depths'],null_depths=null['depths'],discriminates=discriminates,null_ok=null_ok,caps=int(out['status']!='EXHAUSTIVE')+int(null['status']!='EXHAUSTIVE')))
  ispilot=kind.startswith('PILOT');passes=sum(c['qualifies']for c in cases);ok=passes>=(2 if ispilot else 3)and all(c['null_ok']and not c['caps']for c in cases)and(not ispilot or all(c['discriminates']for c in cases))
  rows.append(dict(model=m,label=('PILOT_RECOVERS'if ok else'PILOT_FAILS')if ispilot else('GATE_PASSES'if ok else'GATE_FAILS'),plant_passes=passes,cases=cases))
 write(R/f'{kind}_RESULTS.json',dict(rows=rows));write(R/f'{kind}_RECOUNTS.json',dict(rows=recounts));write(R/f'{kind}_EQUIVALENCE_CERTIFICATES.json',dict(rows=equiv));return rows
def costs():
 rows=[]
 for m in read(R/'ADMISSION.json')['rank']:
  p=read(G/'inputs'/f'HARD_{m}_0.json');out=solve(p);audit=compare(p,out);truth=read(R/'HARD_FACTS.json')['rows'][IDS.index(m)]['cases'][0]['key'];assert any(c['key']==truth for c in out['candidates']),'FAILED_CONTROL known key omitted'
  write(G/'outputs'/f'COST_{m}.json',out);rows.append(dict(model=m,label='COST_READY'if out['status']=='EXHAUSTIVE'and out['seconds']<=120 else'TOO_BIG',seconds=out['seconds'],keys=out['keys_tested'],legal=out['legal'],audit=audit,truth_retained=True))
  clock('stage3_cost_cell_complete',model=m,seconds=out['seconds'])
 write(R/'COST.json',dict(rows=rows))
def pilots():
 models=[r['model']for r in read(R/'COST.json')['rows']if r['label']=='COST_READY'];fr=freeze('PILOT',models);labels=prepare('PILOT',fr);calls('PILOT',labels);rows=grade('PILOT',fr);clock('stage3_pilot_results',labels={r['model']:r['label']for r in rows})
def pilots_fresh():
 models=[r['model']for r in read(R/'COST.json')['rows']if r['label']=='COST_READY'];fr=freeze('PILOT_FRESH',models);labels=prepare('PILOT_FRESH',fr);calls('PILOT_FRESH',labels);rows=grade('PILOT_FRESH',fr);clock('stage3_fresh_pilot_results',labels={r['model']:r['label']for r in rows})
def inequivalence():
 recover={r['model']for r in read(R/'PILOT_FRESH_RESULTS.json')['rows']if r['label']=='PILOT_RECOVERS'};models=[m for m in RANK if m in recover][:5];rows=[]
 for a,b in itertools.combinations(models,2):
  witnesses=[]
  for src,target in[(a,b),(b,a)]:
   ct=read(G/'inputs'/f'HARD_{src}_0.json')['ciphertext'];inp=dict(model=target,ciphertext=ct);out=solve(inp);audit=compare(inp,out);witnesses.append(dict(source=src,target=target,source_key=read(R/'HARD_FACTS.json')['rows'][IDS.index(src)]['cases'][0]['key'],ciphertext_sha256=digest(ct),target_legal=out['legal'],audit=audit));write(G/'outputs'/f'INEQUIV_{src}_TO_{target}.json',out)
  assert any(w['target_legal']==0 for w in witnesses),('INEQUIVALENCE_NOT_PROVED',a,b)
  rows.append(dict(models=[a,b],label='PROVABLY_INEQUIVALENT',witnesses=witnesses))
 write(R/'PAIRWISE_INEQUIVALENCE.json',dict(models_for_gates=models,rows=rows,scope='Full finite-key ciphertext languages: a concrete legal packet from one model has no legal preimage under any key of the other. No language-score rejection counted as inequivalence.'))
def gates():
 models=read(R/'PAIRWISE_INEQUIVALENCE.json')['models_for_gates'];fr=freeze('GATE',models);labels=prepare('GATE',fr);calls('GATE',labels);rows=grade('GATE',fr);clock('stage4_gate_results',labels={r['model']:r['label']for r in rows})
if __name__=='__main__':account(sys.argv[1],globals()[sys.argv[1]])
