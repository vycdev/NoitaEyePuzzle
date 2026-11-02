"""Sealed map-framed ciphertext-only pilots/gate. Answers opened only after seal."""
from m60_common import *
from m60_models import encode,draw_key,inverse
from m60_source import fetch,null_from,certify_null
from m60_frame import map_packet
from m60_screen import passage_details
from m60_search import solve
from m60_nulls import null904
from m60_readability import independent_features
import subprocess,argparse

def build_null():
 cmd=['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/c1k1_eye_run930_detect.cpp'),str(ROOT/'scripts/c1k1_eye_run930_null759.cpp'),'-o',str(G/'null904.dylib')]
 subprocess.run(cmd,check=True,timeout=60)
 return dict(command=cmd,binary_sha256=sha(G/'null904.dylib'))

def freeze(cohort,models,books):
 pins=read(R/'PINS.json')
 for p,h in pins.items():assert sha(ROOT/p)==h
 relevant=['scripts/m60_models.py','scripts/m60_native.cpp','scripts/m60_search.py','scripts/m60_frame.py','scripts/m60_campaign.py','scripts/m60_nulls.py','scripts/m60_readability.py','results/marathon60_20261102/FRAMING_CLARIFICATION.md']
 sourceids=[11,84,98,161,105,60,62,209,421]
 assert not set(books)&set(sourceids)
 stage=dict(cohort=cohort,models=models,books=books,source_seed=(934101000 if cohort=='PILOT' else 934200000),key_seed=(934111000 if cohort=='PILOT' else 934210000),null_seed=(934121000 if cohort=='PILOT' else 934220000),pins={p:sha(ROOT/p) for p in relevant},binary_sha256=sha(G/'census60.dylib'),null_binary_sha256=sha(G/'null904.dylib'),lm_sha256=sha(G/'lm27.npy'),rules_sha256=pins['results/small_key_longjob_20261102/READABILITY_V3.md'],zero_crib=True,cap_seconds=120,capacity=10000,null_kernel='Unchanged904/759, actual certificate before search. K927 only if904 cannot run; disclose loss of late-block protection.',rule='All outputs sealed before answer reveal. Every plant>=98% and every residual exact ciphertext-equivalent under legal recovered key; pilot2/2, gate>=3/4; exact all-body re-encryption;0 readable nulls;0 caps. Unique plaintext class needs exact recovery.',report_only_map_test='Count full legal-key decodes agreeing in all18 source-passage pairs; never use for pruning/ranking.',blindness='Same executor procedural input separation only, not OS enforced.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_generation=True)
 write(R/f'{cohort}_FREEZE.json',stage);return stage

def prepare(cohort,models,books,fr):
 manifest=[];certs=[];parents=[]
 for mi,m in enumerate(models):
  for i,bid in enumerate(books):
   source=map_packet(bid,fr['source_seed']+i);key=draw_key(m,random.Random(fr['key_seed']+mi*10000+i));ct=encode(m,key,source['plaintext']);validate_framing(ct)
   assert inverse(m,key,ct)==source['plaintext']
   details=passage_details(ct,source['pairs']);rich=sum(d['strong_isomorph'] for d in details)
   # Preserve the entire measured isomorph map, not just the intended parents.
   null,cert=null904(ct,fr['null_seed']+mi*10000+i);fallback=False
   if null is None:
    null,tries=null_from(ct,fr['null_seed']+mi*10000+i);cert=dict(**certify_null(ct,null),original904_failure=cert,tries=tries);fallback=True
   if not fallback:
    after=passage_details(null,source['pairs'])
    for old,new in zip(details,after):
     oldset={(z['length'],z['within_passage_start'],z['strength'],z['literal_fraction']) for z in old['matches'] if z['strong']}
     newset={(z['length'],z['within_passage_start'],z['strength'],z['literal_fraction']) for z in new['matches']}
     assert oldset<=newset,'null erased planted cipher isomorph'
    cert['all_explicit_planted_repeat_rich_cipher_isomorphs_preserved']=True
   label=f'{cohort}_R2_{m}_{i}';cert.update(label=label,fallback_K927=fallback,certified_before_any_search=True);certs.append(cert)
   answer=dict(key=key,**source);write(G/'answers'/f'{label}.json',answer)
   for kind,x in [('PLANT',ct),('NULL',null)]:
    name=f'{label}_{kind}';path=G/'inputs'/f'{name}.json';write(path,dict(label=name,model=m,ciphertext=x))
    manifest.append(dict(label=name,input_sha256=sha(path),report_pairs=source['pairs']))
   parents.append(dict(model=m,index=i,book=bid,key_commitment=digest(key),answer_sha256=sha(G/'answers'/f'{label}.json'),source_class_sizes=source['source_class_sizes'],pair_trials=18,cipher_rich_pairs=rich,cipher_isomorph_pairs=sum(x['equality_isomorph'] for x in details),details=details,source_provenance=source['windows']))
 write(R/f'{cohort}_NULL_CERTIFICATES.json',dict(rows=certs))
 write(G/f'{cohort}_parent_provenance.json',parents)
 write(R/f'{cohort}_INPUT_COMMITMENT.json',dict(inputs=manifest,parents=[{k:v for k,v in p.items() if k not in ['details','source_provenance']} for p in parents],null_certificates_sha256=sha(R/f'{cohort}_NULL_CERTIFICATES.json'),provenance_sha256=sha(G/f'{cohort}_parent_provenance.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 return manifest

def execute(cohort,manifest):
 seals=[]
 for row in manifest:
  label=row['label'];ip=G/'inputs'/f'{label}.json';assert sha(ip)==row['input_sha256']
  packet=read(ip);out=solve(packet,report_pairs=row['report_pairs']);path=G/'outputs'/f'{label}.json';write(path,out)
  seals.append(dict(label=label,sha256=sha(path),status=out['status'],seconds=out['seconds']))
 write(R/f'{cohort}_OUTPUT_SEAL.json',dict(rows=seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_answer_reveal=True))

def grade(cohort,models,books):
 seals=read(R/f'{cohort}_OUTPUT_SEAL.json');start=datetime.datetime.now(datetime.timezone.utc).isoformat();rows=[];summaries={}
 for m in models:
  own=[]
  for i,bid in enumerate(books):
   label=f'{cohort}_R2_{m}_{i}';answer=read(G/'answers'/f'{label}.json');pt=answer['plaintext'];calls=[]
   for kind in ['PLANT','NULL']:
    name=f'{label}_{kind}';path=G/'outputs'/f'{name}.json';assert sha(path)==next(r['sha256'] for r in seals['rows'] if r['label']==name)
    out=read(path);ct=read(G/'inputs'/f'{name}.json')['ciphertext']
    for j in out['accepted_indices']:
     c=out['candidates'][j];assert encode(m,c['key'],c['plaintext'])==ct
     ff=independent_features(c['plaintext']);assert ff['accepted_v3']==c['features']['accepted_v3']
     assert max(abs(ff[k]-c['features'][k]) for k in ff if isinstance(ff[k],(int,float)) and not isinstance(ff[k],bool))<1e-7
    if out['selected'] is None:correct=0;residuals=[];equivalent=False;original=False
    else:
     c=out['candidates'][out['selected']];residuals=[[b,t] for b in range(9) for t in range(L[b]) if c['plaintext'][b][t]!=pt[b][t]];correct=1027-len(residuals);equivalent=encode(m,c['key'],c['plaintext'])==ct;original=c['key']==answer['key']
    passed=correct/1027>=.98 and equivalent and out['status']=='EXHAUSTIVE'
    r=dict(model=m,index=i,kind=kind,status=out['status'],correct=correct if kind=='PLANT' else None,accuracy=correct/1027 if kind=='PLANT' else None,qualifies=passed if kind=='PLANT' else None,residuals=residuals if kind=='PLANT' else None,entire_ciphertext_equivalent=equivalent if kind=='PLANT' else None,nontrivial_plaintext_class_witness=equivalent and bool(residuals) if kind=='PLANT' else None,selected_original_key=original if kind=='PLANT' else None,legal_keys=out['stats']['full_legal'],readable=len(out['accepted_indices']),repeated_plaintext_agreement_keys=out['stats']['repeated_plaintext_agreement_keys'],true_key_only_legal_agreement_key=(out['stats']['repeated_plaintext_agreement_keys']==1) if kind=='PLANT' else None,seconds=out['seconds'],selected_key=out['candidates'][out['selected']]['key'] if out['selected'] is not None else None)
    rows.append(r);calls.append(r)
   own.extend(calls)
  pp=[r for r in own if r['kind']=='PLANT'];nn=[r for r in own if r['kind']=='NULL'];q=sum(r['qualifies'] for r in pp);caps=sum(r['status']!='EXHAUSTIVE' for r in own);nr=sum(r['readable'] for r in nn)
  label=('PILOT_RECOVERS' if q==2 and nr==0 and caps==0 else 'PILOT_FAILS') if cohort=='PILOT' else ('GATE_PASSES' if q>=3 and nr==0 and caps==0 else 'GATE_FAILS')
  if caps:label='INCOMPLETE'
  summaries[m]=dict(label=label,qualifying=q,plants=len(pp),correct=[r['correct'] for r in pp],accuracy=[r['accuracy'] for r in pp],null_readable=[r['readable'] for r in nn],caps=caps,true_key_only_agreement=[r['true_key_only_legal_agreement_key'] for r in pp])
 write(R/f'{cohort}_RESULT.json',dict(summaries=summaries,rows=rows,grade_started_utc=start,all_outputs_sealed_utc=seals['utc'],same_executor_procedural_separation=True,readable_source='Synthetic public-book text only; no Eye read.'))
 return summaries

def run(cohort):
 checkpoint(f'{cohort.lower()}_before_stage');begin=time.monotonic()
 if cohort=='PILOT':
  assert read(R/'NATIVE_CONTROLS.json')['pass_controls'];models=[r['model'] for r in read(R/'COST.json')['rows'] if r['label']=='COST_READY'];books=[120,514]
 else:
  good=[m for m,s in read(R/'PILOT_RESULT.json')['summaries'].items() if s['label']=='PILOT_RECOVERS'];assert good
  models=[next(m for m in read(R/'SCREEN.json')['pilot_selected'] if m in good)];books=[64317,67138,67969,68449]
  assert 12600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>=4500
 assert models
 source_rows=[fetch(bid) for bid in books];write(R/f'{cohort}_SOURCES.json',dict(rows=source_rows,disjoint_from_927_930_933=True))
 if cohort=='PILOT':write(R/'NULL_BUILD.json',build_null())
 fr=freeze(cohort,models,books)
 if cohort=='GATE':
  doc=(ROOT/'results/c1k1_keygate_20261102/GATE_C1K1_A27.md').read_text()
  # Preserve the930 template verbatim as an appendix; binding replacements are explicit.
  text='# Frozen Marathon60 four-plant gate — step934\n\nBinding changes to930: model='+models[0]+'; the finite key domain and emission law are exactly PROPOSALS plus m60_models, without crib. Use the five-class18-pair maximum-five map frame in m60_frame.py and FRAMING_CLARIFICATION. Source books/seeds/pins and nulls in GATE_FREEZE.json, frozen before generation. All other owner success, output-seal, A27v3 and904 T-only ranking,120s/call and10,000-buffer UNKNOWN rules remain unchanged. The904/759 map-preserving null is used for both this gate and later Eye run, as required by934. Four plants and four nulls, one worker, no regeneration after decode, >=3/4 at98% plus exact legal ciphertext-equivalence certificates,0 readable nulls,0 caps; unique plaintext class needs exact recovery. Independent full-key recount and all admitted physical replays are mandatory before a pass is usable. Hard end23:18:48UTC,60 machine-minute whole-run cap. Same-executor procedural answer separation only. NO Eye read or run is authorized in this step.\n\nThe inherited930 template below is historical where the explicit bindings above replace model, map plants, books/seeds, map-matched null and whole-run budget.\n\n---\n\n'+doc
  (R/'GATE_M60_A27.md').write_text(text);fr['gate_document_sha256']=sha(R/'GATE_M60_A27.md');write(R/'GATE_FREEZE.json',fr)
 manifest=prepare(cohort,models,books,fr);checkpoint(f'{cohort.lower()}_inputs_certified_before_search',inputs=len(manifest))
 execute(cohort,manifest);checkpoint(f'{cohort.lower()}_all_outputs_sealed',calls=len(manifest))
 summaries=grade(cohort,models,books);seconds=time.monotonic()-begin;charge(f'{cohort.lower()}_source_null_search_grade',seconds);checkpoint(f'{cohort.lower()}_complete',summaries=summaries,seconds=seconds)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('cohort',choices=['pilot','gate']);args=parser.parse_args();run(args.cohort.upper())
