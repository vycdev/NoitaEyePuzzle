"""Prospective extra persona/proposal; never changes or regrades the original12."""
from m65_common import *
from m65_models import deck,order,drawkey,domain
from m65_source import packet
from m65_verify import certcheck,provenance
from m65_nulls import null904
from m65_readability import features,independent_features
from m65_search import array,tables as base_tables
from functools import lru_cache
import ctypes as C,numpy as np
M='MVX';LIB=None;TAB=None
B=list(range(0,54,2));O=[x for x in range(83)if x not in B]
def voice(h,a):return 0 if a==26 else(2*h+a//3+1)%3
@lru_cache(None)
def action(d,h,r):
 P=list(range(83));u=[1,5,-1][h]
 for group in [B,O]:
  for k,site in enumerate(group):P[site]=group[(u*k+3*r+d)%len(group)]
 return tuple(P[(i+1)%83]for i in range(83))
def encode(key,pt):
 u,v,d,q=key;D0=deck(u,v);A=order(u,v);out=[]
 for text in pt:
  D=D0[q:]+D0[:q];h=d%3;row=[]
  for c in text:
   a=ABC.index(c);r=A.index(a);row.append(D[2*r]);P=action(d,h,r);D=[D[i]for i in P];h=voice(h,a)
  out.append(row)
 return out
def decrypt(key,ct,inverse=False):
 u,v,d,q=key;D0=deck(u,v);A=order(u,v);out=[]
 for row in ct:
  D=D0[q:]+D0[:q];pos={y:i for i,y in enumerate(D)};h=d%3;text=[]
  for y in row:
   s=pos[y]if inverse else D.index(y)
   if s not in B:return None
   r=s//2;a=A[r];text.append(ABC[a]);P=action(d,h,r)
   if inverse:
    I={old:new for new,old in enumerate(P)};pos={y:I[s]for y,s in pos.items()}
   else:D=[D[i]for i in P]
   h=voice(h,a)
  out.append(''.join(text))
 return out
def arrays():
 global TAB
 if TAB is None:
  P,letters,*_=base_tables('CP9');A=array([[[action(d,h,r)for r in range(27)]for h in range(3)]for d in range(3)]);AI=np.ascontiguousarray(np.argsort(A,axis=-1),dtype=np.int32);TAB=P,letters,A,AI,array(B)
 return TAB
def library():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'supplementMVX.dylib'))
  for name in ['census963','recount963']:getattr(LIB,name).argtypes=[C.c_void_p]*5+[C.c_int]*3+[C.c_double]+[C.c_void_p]*3
 return LIB
def census(ct,reverse=False):
 P,letters,A,AI,bank=arrays();xs=array(flatten(ct));keys=np.empty((10000,4),np.int32);st=np.zeros(4,np.uint64);dep=np.zeros(9,np.int32);t=time.monotonic();f=library().recount963 if reverse else library().census963;n=f(xs.ctypes.data,P.ctypes.data,(A if reverse else AI).ctypes.data,bank.ctypes.data,letters.ctypes.data,3,4,10000,900.,keys.ctypes.data,st.ctypes.data,dep.ctypes.data);elapsed=time.monotonic()-t;charge('supp_MVX_'+('recount'if reverse else'census'),elapsed);assert not st[3]and st[0]==st[1]==181521
 return dict(domain=int(st[0]),visited=int(st[1]),legal=int(st[2]),keys=sorted(keys[:n].tolist()),depths=dep.tolist(),seconds=elapsed)
def solve(ct):
 o=census(ct);rev=census(ct,True);assert all(o[k]==rev[k]for k in ['domain','visited','legal','keys','depths']);rows=[];t=time.monotonic()
 for key in o.pop('keys'):
  pt=decrypt(key,ct);assert pt==decrypt(key,ct,True)and encode(key,pt)==ct;nums=[[ABC.index(c)for c in s]for s in pt];f=features(nums);fi=independent_features(nums);assert f['accepted_v3']==fi['accepted_v3'];assert all(abs(f[k]-fi[k])<1e-7 for k in fi if k!='accepted_v3');rows.append(dict(key=key,plaintext=pt,features=f))
 o.update(candidates=rows,accepted_indices=[i for i,c in enumerate(rows)if c['features']['accepted_v3']],independent_recount={k:v for k,v in rev.items()if k!='keys'},status='EXHAUSTIVE',cap=0);o['selected']=min(o['accepted_indices'],key=lambda i:(-rows[i]['features']['score'],rows[i]['key']))if o['accepted_indices']else None;charge('supp_MVX_physical_scoring',time.monotonic()-t);return o

def freeze():
 # Administrative registration only; no synthetic generator or numerical call.
 assert not(R/'SUPPLEMENT_PROPOSALS.json').exists()
 doc=dict(id=M,family='multi-voice',tag='FIRST_GATE',persona='Customs tariff classifier',nearest_IDEAS_row='IM27-WRH; IM61-A4; M65-MV3',bits=math.log2(181521),domain=181521,before_own_synthetic_generation=True,before_any_963_eye_fit=not(ROOT/'results/h3_a27_963_20261103/generated/eye_H3/RUN_STARTED.json').exists(),reason='Final catalogue audit found crystal space-group cataloguer overlaps the M61 crystallographer. Preserve that original role and all12 original results; add a genuinely distinct profession and one prospective complete model. This supplement is registered after original synthetic results but before its own data; it is not retroactively part of the first freeze.',model='Same paid(u,v,d,q)and cubic keyword face chart as original12;27²*3*83keys. Reader bank2r. Three-voice controller starts h=d mod3, resets0on space, otherwise h=(2h+floor(a/3)+1)mod3 using the actual decoded A27letter. On each ascending reader/nonreader group of size n, P maps rank k to u_h*k+3r+d modn, u_h=(1,5,-1). Emit D[2r], then D<-D o P o S with S(i)=i+1 mod83, then update voice. Each body resets.5is a unit mod27and56; every generator is bijective and bank-disjoint.',prediction=dict(labels='All83faces paid; orbit capability and observed occupancy distinguished.',doubles='Ppreserves bank/complement; S(bank)misses bank, so no adjacent equal emissions for any key.',flatness='Voice-selected affine rank multiplication distributes readers; record entropy/occupancy without fitting a cutoff.',openings='Same reset and injective readers preserve all36forks.',shifted='Preceding spaces synchronize voice state, so each copied34-character phrase applies the same product and transports by a fixed relative deck permutation.'),legality_extension_argument='A tariff classifier carries a small category-dependent balance rather than one fixed action per letter. The slope5voice changes rank trajectories beyond the original rotations/reflections, and the doubled balance retains a different history while a word boundary synchronizes copies. It may permit a consistent prefix where the prior literal generators die; that is a prospective finite-domain test, not a promise or a response to an Eye depth. No original model/seed/scorer is changed.',sources=read(R/'SOURCES.json')['stages'],seeds=dict(hard_source=963120000,hard_key=963130000,pilot_source=963401200,pilot_key=963411200,pilot_null=963421200,gate_source=963201200,gate_key=963211200,gate_null=963221200,eye_null=963900032,depth_null=963800800),solver='Whole181521-key integer census and separate reversed forward-deck recount, same frozen A27v3/4gram then numeric-key ranking;900s/call;10000capacity means incomplete. Source/book/key absent from solver.',owner_rule='Pilot2/2; gate>=3/4 at>=98% with every residual certified by complete legal exact reencryption; unique plaintext exact; every null0legalkeys. Every phase output sealed before grading. Four certified Eye nulls then one parent call if gate passes.16newreportnulls plus4controls for20-null per-body maxima.',files={str(p.relative_to(ROOT)):sha(p)for p in [Path(__file__),ROOT/'scripts/m65_supplement_native.cpp']},utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'SUPPLEMENT_PROPOSALS.json',doc);write(R/'PERSONA_AUDIT.json',dict(original_role_labels=4,strict_original_new_roles=3,overlap='Crystal space-group cataloguer / M61 crystallographer',preserved_original_freeze=True,supplement=M,new_persona=doc['persona'],strict_new_roles_after_supplement=4,original_new_formula_count=9,total_proposals=13,novelty_count_unchanged=True,scope='No original model or result is renamed/regraded. One separately preregistered FIRST_GATE model repairs the role quota.'))
 clock('supplement_prospective_freeze')
def stage2():
 t=time.monotonic();doc=read(R/'SUPPLEMENT_PROPOSALS.json')
 for p,h in doc['files'].items():assert sha(ROOT/p)==h
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m65_supplement_native.cpp','-o',str(G/'supplementMVX.dylib')],check=True)
 for d in range(3):
  for h in range(3):
   for r in range(27):
    P=action(d,h,r);assert sorted(P)==list(range(83))and not set(P[x]for x in B).intersection(B)
 from m65_stage2 import facts
 cases=[]
 for i,bid in enumerate(doc['sources']['hard']):
  src=packet(M,bid,doc['seeds']['hard_source']+i);key=drawkey(M,doc['seeds']['hard_key']+i);ct=encode(key,src['plaintext']);assert decrypt(key,ct)==decrypt(key,ct,True)==src['plaintext'];ff=facts(ct,src['pairs']);assert all(ff.values());assert provenance(src)==1027;write(G/'inputs'/f'SUPP_HARD_{i}.json',dict(model=M,ciphertext=ct));write(G/'answers'/f'SUPP_HARD_{i}.json',dict(key=key,source=src));cases.append(dict(case=i,book=bid,facts=ff,labels=len(set(flatten(ct)))))
 out=solve(read(G/'inputs/SUPP_HARD_0.json')['ciphertext']);assert any(c['key']==read(G/'answers/SUPP_HARD_0.json')['key']for c in out['candidates']);write(G/'outputs/SUPP_COST.json',out)
 from m65_inequivalence import previous62,previous61,previous938,previous930
 from m65_hist956_search import solve as cs,compare as cc
 from m65_hist953_search import solve as bs,compare as bc
 from m65_hist955_search import solve as gs,compare as gc
 from m65_hist958_search import solve as hs,compare as hc
 from m65_search import solve as ns,compare as nc
 targets=read(R/'INEQUIVALENCE.json')['historical_targets'];ct=read(G/'inputs/SUPP_HARD_0.json')['ciphertext'];rows=[]
 for family,m in targets:
  inp=dict(model=m,ciphertext=ct)
  if family=='62':z=previous62(m,ct)
  elif family=='61':z=previous61(m,ct)
  elif family=='938':z=previous938(m,ct)
  elif family=='930':z=previous930(m,ct)
  else:
   ss,co=(cs,cc)if family=='956'else(gs,gc)if family=='GX'else(hs,hc)if family=='958'else(bs,bc);o=ss(inp);z=dict(legal=o['legal'],audit=co(inp,o))
  assert z['legal']==0;rows.append(dict(target=family+'-'+m,**z))
 for m in read(R/'PROPOSALS.json')['rank']:
  inp=dict(model=m,ciphertext=ct);o=ns(inp);a=nc(inp,o);assert o['legal']==0;rows.append(dict(target='M65-'+m,legal=0,audit=a))
 write(R/'SUPPLEMENT_HARD_INEQUIVALENCE.json',dict(label='HARD_FACTS_PASS',cases=cases,cost=out['seconds'],rows=rows,zero_preimages=len(rows),source_key=read(G/'answers/SUPP_HARD_0.json')['key'],ciphertext_sha256=digest(ct)));elapsed=time.monotonic()-t;assert read(R/'STAGES.json')['stage2']['seconds']+elapsed<2100;clock('supplement_stage2_checkpoint',seconds=elapsed)

def phase(kind):
 doc=read(R/'SUPPLEMENT_PROPOSALS.json');pilot=kind=='PILOT';books=doc['sources']['pilot'if pilot else'gate'];prefix='pilot'if pilot else'gate';fr=dict(kind=kind,model=M,books=books,seeds={k:v for k,v in doc['seeds'].items()if k.startswith(prefix)},model_sha256=sha(__file__),binary_sha256=sha(G/'supplementMVX.dylib'),before_generation=True,owner_rule=doc['owner_rule'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat());write(R/f'SUPPLEMENT_{kind}_FREEZE.json',fr);names=[];certs=[]
 for i,bid in enumerate(books):
  src=packet(M,bid,doc['seeds'][prefix+'_source']+i);key=drawkey(M,doc['seeds'][prefix+'_key']+i);ct=encode(key,src['plaintext']);validate_framing(ct);assert decrypt(key,ct,True)==src['plaintext'];nn,cert=null904(ct,doc['seeds'][prefix+'_null']+i,src['pairs']);assert nn is not None;certcheck(ct,nn,cert,src['pairs']);name=f'SUPP_{kind}_{i}';write(G/'answers'/f'{name}.json',dict(key=key,source=src));certs.append(cert)
  for suffix,cc in[('',ct),('_NULL',nn)]:label=name+suffix;write(G/'inputs'/f'{label}.json',dict(model=M,ciphertext=cc));names.append(label)
 write(R/f'SUPPLEMENT_{kind}_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True));seals=[]
 for name in names:
  p=G/'outputs'/f'{name}.json';assert not p.exists();o=solve(read(G/'inputs'/f'{name}.json')['ciphertext']);write(p,o);seals.append(dict(label=name,sha256=sha(p)))
 write(R/f'SUPPLEMENT_{kind}_OUTPUT_SEAL.json',dict(rows=seals,all_before_grading=True));cases=[];equiv=[]
 for i,bid in enumerate(books):
  name=f'SUPP_{kind}_{i}';o=read(G/'outputs'/f'{name}.json');no=read(G/'outputs'/f'{name}_NULL.json');a=read(G/'answers'/f'{name}.json');ct=read(G/'inputs'/f'{name}.json')['ciphertext'];sel=o['candidates'][o['selected']]if o['selected']is not None else None;correct=sum(x==y for x,y in zip(''.join(sel['plaintext']),''.join(a['source']['plaintext'])))if sel else 0;residual=[]
  if sel:
   residual=[[b,j,x,y]for b,(xx,yy)in enumerate(zip(a['source']['plaintext'],sel['plaintext']))for j,(x,y)in enumerate(zip(xx,yy))if x!=y];assert encode(a['key'],a['source']['plaintext'])==encode(sel['key'],sel['plaintext'])==ct;equiv.append(dict(case=i,planted_key=a['key'],selected_key=sel['key'],correct=correct,residual=residual,all1027_reencrypt=True))
  unique=len({digest(c['plaintext'])for c in o['candidates']})==1;ok=bool(sel and correct>=1007 and(not unique or not residual));cases.append(dict(case=i,book=bid,correct=correct,qualifies=ok,null_legal=no['legal'],discriminates=any(x<n for x,n in zip(no['depths'],L)),legal=o['legal'],admitted=len(o['accepted_indices'])))
 passed=sum(c['qualifies']for c in cases)>=(2 if pilot else 3)and all(c['null_legal']==0 for c in cases)and(not pilot or all(c['discriminates']for c in cases));label=('PILOT_RECOVERS'if passed else'PILOT_FAILS')if pilot else('GATE_PASSES'if passed else'GATE_FAILS');out=dict(model=M,label=label,plant_passes=sum(c['qualifies']for c in cases),cases=cases,equivalence=equiv);write(R/f'SUPPLEMENT_{kind}_RESULT.json',out);clock('supplement_'+kind.lower()+'_checkpoint',label=label);return passed

def push(title):
 subprocess.run(['git','add','--','scripts/m65_supplement.py','scripts/m65_supplement_native.cpp',str(R)],check=True);subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','commit','-m',title],check=True)
 for i in range(8):
  p=subprocess.run(['git','push','origin','main'],capture_output=True,text=True)
  if not p.returncode:return subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
  subprocess.run(['git','pull','--rebase','--autostash','origin','main'],check=True,stdout=subprocess.DEVNULL)
 raise RuntimeError('PUSH_BLOCKED')
def eye():
 doc=read(R/'SUPPLEMENT_PROPOSALS.json');subprocess.run(['git','fetch','origin','main'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);assert json.loads(subprocess.check_output(['git','show','origin/main:results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json']))['label']=='FRAMING_SOUND';protocol=dict(model=M,gate_sha256=sha(R/'SUPPLEMENT_GATE_RESULT.json'),source_sha256=sha(__file__),binary_sha256=sha(G/'supplementMVX.dylib'),null_seeds=list(range(963900032,963900036)),depth_seeds=list(range(963800800,963800816)),same_owner_rule_and_frozen_solver=True,one_parent_call=True,any_legal_key_is_candidate=True,all_four_certificates_before_search=True,packet_sha256=read(R/'PINS.json')['packet_sha256'],prior='Original12 synthetic outcomes known before supplement; no Eye fit informed this proposal. Same-executor procedural separation. Original12 results are preserved.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat());p=R/'EYE_RUN963_M65_SUPPLEMENT.md';p.write_text('# MVX supplemental single Eye protocol\n\n'+json.dumps(protocol,indent=2)+'\n');commit=push('Freeze owner-gated MVX persona supplement Eye attempt');write(R/'SUPPLEMENT_FREEZE_PUSHED.json',dict(commit=commit))
 raw=(ROOT/read(R/'PINS.json')['packet_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==protocol['packet_sha256'];ct=json.loads(raw)['ciphertext'];certs=[];nulls=[]
 for seed in protocol['null_seeds']:
  nn,cert=null904(ct,seed);assert nn is not None;certcheck(ct,nn,cert);nulls.append(nn);certs.append(cert)
 write(R/'SUPPLEMENT_EYE_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True));seals=[];controls=[]
 for i,nn in enumerate(nulls):
  o=solve(nn);name=f'SUPP_EYE_CONTROL{i}';write(G/'outputs'/f'{name}.json',o);seals.append(dict(label=name,sha256=sha(G/'outputs'/f'{name}.json')));controls.append(o)
 if any(x['legal']for x in controls):write(R/'SUPPLEMENT_EYE_RESULT.json',dict(model=M,label='NULL_ACCEPTS',eye_calls=0));return
 assert not(R/'SUPPLEMENT_EYE_STARTED.json').exists();write(R/'SUPPLEMENT_EYE_STARTED.json',dict(commit=commit,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));o=solve(ct);write(G/'outputs/SUPP_EYE_PARENT.json',o);seals.append(dict(label='SUPP_EYE_PARENT',sha256=sha(G/'outputs/SUPP_EYE_PARENT.json')));out=dict(model=M,label='EYE_CANDIDATE'if o['legal']else'EYE_EMPTY',eye_calls=1,legal=o['legal'],depths=o['depths'],nulls=[dict(seed=seed,legal=z['legal'],depths=z['depths'])for seed,z in zip(protocol['null_seeds'],controls)]);write(R/'SUPPLEMENT_EYE_RESULT.json',out)
 if o['legal']:(R/'SUPPLEMENT_EYE_CANDIDATE.md').write_text(json.dumps(o['candidates'],indent=2)+'\n');return
 report=[];reportcert=[]
 for i,seed in enumerate(protocol['depth_seeds']):
  nn,cert=null904(ct,seed);assert nn is not None;certcheck(ct,nn,cert);z=solve(nn);name=f'SUPP_DEPTH_{i}';write(G/'outputs'/f'{name}.json',z);seals.append(dict(label=name,sha256=sha(G/'outputs'/f'{name}.json')));report.append(dict(seed=seed,legal=z['legal'],depths=z['depths']));reportcert.append(cert)
 combined=report+out['nulls'];mx=[max(x['depths'][b]for x in combined)for b in range(9)];write(R/'SUPPLEMENT_DEPTH_RESULT.json',dict(model=M,eye_depths=o['depths'],null_max=mx,above_every_null_bodies=[b for b in range(9)if o['depths'][b]>mx[b]],nulls=combined,report_only=True));write(R/'SUPPLEMENT_DEPTH_NULL_CERTIFICATES.json',dict(rows=reportcert));write(R/'SUPPLEMENT_EYE_OUTPUT_SEAL.json',dict(rows=seals));clock('supplement_eye_checkpoint',label=out['label'])
def run():
 assert read(ROOT/'results/h3_a27_963_20261103/SUMMARY.json')['label']=='EYE_EMPTY';assert any(json.loads(x)['stage']=='marathon65_complete'for x in(R/'CLOCK.jsonl').read_text().splitlines());t=time.monotonic();before=used()
 try:
  stage2()
  if phase('PILOT')and phase('GATE'):eye()
  write(R/'SUPPLEMENT_COMPLETE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seconds=time.monotonic()-t))
 finally:charge('supplement_unmetered_overhead',max(0,time.monotonic()-t-(used()-before)))
if __name__=='__main__':globals()[sys.argv[1]]()
