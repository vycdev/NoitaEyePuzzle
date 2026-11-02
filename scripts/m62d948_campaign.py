from m62d948_common import *
from m62d948_models import *
from m62d948_frame import map_packet
from m62d948_search import solve,compare
from m62d948_nulls import null904,pattern
from jlp948_stage_g import run

def frozen_files():return {str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m62d948_*'))}
def key_for(seed):
 r=random.Random(seed);return [r.randrange(27),r.randrange(27),r.randrange(83)]
def control_and_cost():
 checkpoint('stage3_start');results=[];controls=[]
 for mi,row in enumerate(read(R/'HARD_FACTS.json')['rows']):
  if row['label']!='HARD_FACTS_PASS':continue
  m=row['model'];src=map_packet(62,945100000+mi);key=key_for(945110000+mi);ct=encode(m,key,src['plaintext']);packet=dict(model=m,ciphertext=ct)
  write(G/'inputs'/f'COST_{m}.json',packet);out=solve(packet);write(G/'outputs'/f'COST_{m}.json',out)
  assert out['status']=='EXHAUSTIVE','Known-key production did not finish'
  assert any(c['key']==key and c['plaintext']==src['plaintext'] for c in out['candidates']),('FAILED_CONTROL',m,key)
  audit=compare(packet,out);controls.append(dict(model=m,known_key=key,full_size_known_key_in_complete_census=True,audit=audit))
  results.append(dict(model=m,label='COST_READY' if out['seconds']<=120 else 'TOO_BIG',seconds=out['seconds'],keys=out['keys_tested'],legal=out['legal'],admitted=len(out['accepted_indices']),input_sha256=digest(packet)))
 write(R/'COST.json',dict(rows=results));write(R/'NATIVE_CONTROLS.json',dict(rows=controls,label='PASS',production_deck_list_vs_independent_face_positions=True))
 checkpoint('stage3_cost_complete');run('stage3_cost')

def freeze(kind,models,count):
 base=945120000 if kind=='PILOT' else 945200000
 books=[62,140] if kind=='PILOT' else [174,219,103,2814]
 fr=dict(kind=kind,models=models,count=count,books=books,source_seed=base,key_seed=base+10000,null_seed=base+20000,seeds_offset='100*IDS.index(model)+i',model_and_solver_files=frozen_files(),binary_sha256=sha(G/'census945.dylib'),null_binary_sha256=sha(G/'null904.dylib'),lm_sha256=sha(G/'lm27.npy'),sources_sha256=sha(R/'SOURCES.json'),a27_v3_sha256=sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'),source='Unchanged934/938/943 map-framed word windows:9 bodies,1027 characters,36 exact forks,18 copied34-character pairs at nonzero offsets; no source coordinates in solver.',key_domain=DOMAIN,budget='120 seconds per full-domain native census,10000 legal candidates, one numerical worker,75 total summed machine minutes, continuation deadline22:47:21Z.',solver='Exact exhaustive nominal(u,v,q) with all naming parameters paid; legality then unchanged A27v3, descending T-only4gram, numeric-key ties. Every call independently recounted with direct key reconstruction and face-position decoder. No language pruning in native engine.',null='Unchanged759 native kernel and904/930 wrapper; synthetic masks additionally protect all18 planted copy pairs and borders. Eye uses unchanged938/943 detector-only mask. Certify all actual detected parent spans, borders, no-doubles, histograms, forks and nonidentity before search. Failure blocks, no replacement.',success='PILOT2/2; GATE>=3/4 fresh plants at>=98%, every residual certified by both legal keys independently reencrypting identical1027 ciphertext; exact all-body replay; unique plaintext classes require exact. All matched nulls must have no v3 admission/readable text. Caps fail. All production outputs globally sealed before answer grading.',before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/f'{kind}_FREEZE.json',fr)
 if kind=='GATE':
  for m in models:
   (R/f'GATE_M62_{m}.md').write_text('# Marathon62 '+m+' owner gate\n\n'+json.dumps(fr,indent=2)+'\n\nThis binding is frozen before generation. The owner98% plus proven-equivalence rule is unchanged; passing authorizes one Stage5 Eye run only after a committed and pushed Eye freeze.\n')
 return fr

def build(kind,fr):
 plans=[];certs=[];commitments=[]
 for m in fr['models']:
  mi=IDS.index(m)
  for i,bid in enumerate(fr['books']):
   label=f'{kind}_{m}_{i}';source=map_packet(bid,fr['source_seed']+100*mi+i);key=key_for(fr['key_seed']+100*mi+i);ct=encode(m,key,source['plaintext'])
   assert all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n]) for b,s,c,t,n in source['pairs'])
   null,cert=null904(ct,fr['null_seed']+100*mi+i,source['pairs']);certs.append(dict(label=label,certificate=cert));assert null is not None,('NULL_BUILD_BLOCKED',label,cert)
   # Additional explicit source windows are certified, independently of detector spans.
   assert all(pattern(null[b][s:s+n])==pattern(null[c][t:t+n]) for b,s,c,t,n in source['pairs'])
   write(G/'answers'/f'{label}.json',dict(key=key,source=source))
   for suffix,cipher in [('',ct),('_NULL',null)]:
    name=label+suffix;write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=cipher));plans.append(name)
   commitments.append(dict(label=label,plant_sha256=digest(ct),null_sha256=digest(null),answer_sha256=sha(G/'answers'/f'{label}.json'),book=bid,seed=source['source_seed']))
 write(R/f'{kind}_NULL_CERTIFICATES.json',dict(rows=certs,all_before_search=True));write(R/f'{kind}_INPUT_COMMITMENT.json',dict(rows=commitments,all_before_search=True))
 return plans

def output_all(kind,plans):
 seals=[]
 for label in plans:
  target=G/'outputs'/f'{label}.json';assert not target.exists(),'No repeated frozen production call'
  out=solve(read(G/'inputs'/f'{label}.json'));write(target,out);seals.append(dict(label=label,sha256=sha(target)))
 write(R/f'{kind}_OUTPUT_SEAL.json',dict(rows=seals,before_any_answer_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def grade(kind,fr):
 for row in read(R/f'{kind}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{row["label"]}.json')==row['sha256']
 result=[];recounts=[];certificates=[]
 for m in fr['models']:
  cases=[]
  for i in range(fr['count']):
   label=f'{kind}_{m}_{i}';packet=read(G/'inputs'/f'{label}.json');out=read(G/'outputs'/f'{label}.json');null=read(G/'outputs'/f'{label}_NULL.json')
   for suffix,o in [('',out),('_NULL',null)]:recounts.append(dict(input_label=label+suffix,**compare(read(G/'inputs'/f'{label+suffix}.json'),o)))
   ans=read(G/'answers'/f'{label}.json');pt=ans['source']['plaintext'];sel=out['candidates'][out['selected']] if out['selected'] is not None else None
   correct=sum(a==b for a,b in zip(flatten(pt),flatten(sel['plaintext']))) if sel else 0
   residual=[];equivalence=False
   if sel:
    assert encode(m,sel['key'],sel['plaintext'])==packet['ciphertext']
    assert encode(m,ans['key'],pt)==packet['ciphertext']
    assert decode(m,sel['key'],packet['ciphertext'])==sel['plaintext']
    residual=[[b,t,a,z] for b,(body,got) in enumerate(zip(pt,sel['plaintext'])) for t,(a,z) in enumerate(zip(body,got)) if a!=z]
    equivalence=True;certificates.append(dict(label=label,planted_key=ans['key'],recovered_key=sel['key'],correct=correct,residual_positions=residual,all_remaining_differences_share_one_certified_ciphertext_equivalence_class=True,independent_reencryption_of_both=True,ciphertext_sha256=digest(packet['ciphertext'])))
   qualifies=correct>=1007 and equivalence and out['status']=='EXHAUSTIVE'
   cases.append(dict(case=i,correct=correct,qualifies=qualifies,legal=out['legal'],admitted=len(out['accepted_indices']),null_legal=null['legal'],null_admitted=len(null['accepted_indices']),null_empty=not null['accepted_indices'],selected_key=sel['key'] if sel else None,equivalence_certified=equivalence,caps=int(out['status']!='EXHAUSTIVE')+int(null['status']!='EXHAUSTIVE')))
  passes=sum(c['qualifies'] for c in cases);ok=passes>=(2 if kind=='PILOT' else 3) and all(c['null_empty'] and not c['caps'] for c in cases)
  result.append(dict(model=m,label=('PILOT_RECOVERS' if ok else 'PILOT_FAILS') if kind=='PILOT' else ('GATE_PASSES' if ok else 'GATE_FAILS'),plant_passes=passes,cases=cases))
 write(R/f'{kind}_RESULTS.json',dict(rows=result));write(R/f'{kind}_RECOUNTS.json',dict(rows=recounts));write(R/f'{kind}_EQUIVALENCE_CERTIFICATES.json',dict(rows=certificates))
 return result

def pilots():
 checkpoint('stage3_pilots_start');models=[r['model'] for r in read(R/'COST.json')['rows'] if r['label']=='COST_READY'];fr=freeze('PILOT',models,2);plans=build('PILOT',fr);output_all('PILOT',plans);rows=grade('PILOT',fr)
 checkpoint('stage3_pilots_complete',labels={r['model']:r['label'] for r in rows});run('stage3_pilots')

def equivalence():
 checkpoint('stage3_equivalence_start');models=[r['model'] for r in read(R/'PILOT_RESULTS.json')['rows'] if r['label']=='PILOT_RECOVERS'];rows=[]
 # Carry up to4 in the predeclared IDS order; remaining pilots retain their outcomes.
 models=[m for m in IDS if m in models][:4]
 for i,a in enumerate(models):
  for b in models[i+1:]:
   witnesses=[]
   for source,target in [(a,b),(b,a)]:
    original=read(G/'inputs'/f'COST_{source}.json');packet=dict(model=target,ciphertext=original['ciphertext']);out=solve(packet);audit=compare(packet,out)
    witnesses.append(dict(source=source,target=target,legal=out['legal'],audit=audit,input_sha256=digest(packet)))
   assert any(w['legal']==0 for w in witnesses),('No inequivalence witness',a,b)
   rows.append(dict(models=[a,b],label='PROVABLY_INEQUIVALENT',witnesses=witnesses))
 write(R/'PAIRWISE_INEQUIVALENCE.json',dict(rows=rows,models_for_gates=models,scope='A legal A27/reset-framed ciphertext in one complete finite emitter class has no preimage under any legal key of the other. No language acceptance used for membership.'))
 checkpoint('stage3_complete',gate_models=models);run('stage3')

def gates():
 checkpoint('stage4_start');models=read(R/'PAIRWISE_INEQUIVALENCE.json')['models_for_gates'];fr=freeze('GATE',models,4);plans=build('GATE',fr);output_all('GATE',plans);rows=grade('GATE',fr)
 checkpoint('stage4_complete',labels={r['model']:r['label'] for r in rows});run('stage4')
if __name__=='__main__':globals()[sys.argv[1]]()
