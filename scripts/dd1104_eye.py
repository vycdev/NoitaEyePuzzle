"""Once-only frozen Eye legality domains; never source/naming selection."""
from dd1104_runtime import *
from dd1104_seeded import conditioned
from dd1104_source import make_null,build_detectors
import dd1104_independent as independent
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
RECIPES=['PORT10','TOPDECK','BANK2','H27','PORT7','BANK1']

def pushed(path):
 rel=str(Path(path).relative_to(ROOT));assert subprocess.check_output(['git','show','HEAD:'+rel])==Path(path).read_bytes()
 assert subprocess.check_output(['git','show','origin/main:'+rel])==Path(path).read_bytes()

def freeze():
 clock('stage3_freeze_before');assert read(R/'PILOT1104.json')['status']in ['PASS','DOMAIN_WEAK'];pushed(R/'DOMAIN1104.json');f=read(R/'DOMAIN1104.json')
 files=['scripts/dd1104_eye.py','scripts/dd1104_independent.py','scripts/dd1104_runtime.py','scripts/dd1104_source.py','scripts/rt1065_screen.py','scripts/m86_1084_nulls.py','scripts/rt1065_native.cpp','scripts/m61_core751.cpp']
 write(R/'EYE_LEGALITY_FREEZE1104.json',dict(status='FROZEN_BEFORE_EYE_ACCESS',recipes=RECIPES,recipe_parameters=[recipe(name)for name in RECIPES],domain=pin(R/'DOMAIN1104.json'),domain_binary=f['domain_binary'],stage2=pin(R/'PILOT1104.json'),packet_sha256_metadata_only=PACKET_SHA,raw_sha256_metadata_only='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',raw_path='data/derived/messages.json',framing='933:canonicalbodyorder,dropfirstheaderglyph,bodyresets,no reversal,nootherphase.',null_seeds=read(R/'RESERVATIONS1104.json')['seeds']['Eye_nulls'],null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),null_rule='Strict1084firstaccepted deterministic block shuffle;alloriginaldetectedspans+borders,forks,first49E1/W1,histograms,lengths,nodoubleslocked;>=30changesandnonrename. No recovery-outputconditioning.',scope='Legality only:no naming search,no naming selection,no selector,no source text output. All six recipes and four strictnulls receive the same domain calculation. OPEN means necessary-domain survival only. Dead recipes require independently certified deletion-minimal fact cores.',core_rule='Prefer shortest independent unary2fact core; otherwise unaryHallcore minimized by deletion; verify domainEMPTY on the isolated facts and OPEN after each single deletion, plus independent literal reachability/Hall and physical one-card DP for sameglyphcores. No reading alternative framing.',files=[pin(ROOT/p)for p in files],PORT10_opening_rule='Condition the frozen whole-message domain on each729rankpair at offsets0and1ofallbodies. List only surviving pairs,never source sequences beyond these hypotheses.',gate_rule='Stage4freshowner gate required before any Eye tree;no Eye text from this legality census.'))
 clock('stage3_freeze_complete');checkpoint('stage3 freeze six-recipe Eye legality and strictnull seeds before input')

def run():
 clock('stage3_legality_before');fp=R/'EYE_LEGALITY_FREEZE1104.json';pushed(fp);f=read(fp)
 for p in f['files']:assert sha(ROOT/p['path'])==p['sha256']
 guard=R/'EYE_LEGALITY_ACCESS1104.json';assert not guard.exists(),'ONE_EYE_LEGALITY_CENSUS';write(guard,dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 raw=(ROOT/f['raw_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==f['raw_sha256_metadata_only'];x=json.loads(raw)['messages'];ct=[x[name]['values'][1:]for name in NAMES];assert list(map(len,ct))==L and structural(ct)['forks']==36 and structural(ct)['mask49']
 dest=G/'inputs/Eye.json';write(dest,dict(ciphertext=ct));assert sha(dest)==PACKET_SHA
 build_detectors();packets=[('Eye',ct)];nulls=[]
 for i,seed in enumerate(f['null_seeds']):
  child,cert=make_null(recipe('PORT10'),ct,seed,truth=None);p=G/f'inputs/Eye_null{i}.json';write(p,dict(ciphertext=child));cp=G/f'inputs/Eye_null{i}_certificate.json';write(cp,cert);packets.append((f'null{i}',child));nulls.append(dict(i=i,seed=seed,input=pin(p),certificate=pin(cp),changes=cert['changes']))
 write(R/'EYE_NULL_SEAL1104.json',dict(parent=pin(dest),nulls=nulls,before_domain_calls=True))
 rows=[]
 for label,packet in packets:
  for name in RECIPES:
   clock('stage3_recipe_before',packet=label,recipe=name);m=recipe(name);d=Domain(m,packet).run();s=d.summary();core=None;core_receipt=None;pairs=None;tick=time.monotonic()
   if d.fail:
    im=independent.public_model(name);assert im['bank']==m['bank']and im['actions']==m['actions'];facts,method=independent.minimal_core(im,packet)
    assert facts is not None,'DOMAIN_DEAD_WITHOUT_INDEPENDENT_CORE'
    isolated=Domain(m,packet,facts={(b,t)for b,t,g in facts}).run();assert isolated.fail
    for j in range(len(facts)):
     remainder=facts[:j]+facts[j+1:];q=Domain(m,packet,facts={(b,t)for b,t,g in remainder}).run();assert not q.fail,'CORE_NOT_DOMAIN_DELETION_MINIMAL'
    certificate=independent.verify_core(im,packet,facts)
    if set(facts)=={(2,31,22),(4,30,22)}:kind='F'
    elif set(facts)=={(4,66,1),(4,126,1)}:kind='F2'
    else:kind='F3'
    core=dict(kind=kind,facts=[dict(body=NAMES[b],body_index=b,position=t,glyph=g)for b,t,g in facts],method=method,deletion_minimal=True,independent_physical_single_card=certificate['physical_one_card_empty']is not None)
    p=G/f'outputs/core_{label}_{name}.json';write(p,dict(core=core,domain_isolated=isolated.summary(),independent_certificate=certificate));core_receipt=pin(p)
   elif name=='PORT10':
    pairs=[]
    for pair in itertools.product(range(27),repeat=2):
     q=conditioned(d,pair)
     if not q.fail:pairs.append(list(pair))
   p=G/f'outputs/domain_{label}_{name}.json';write(p,s)
   rows.append(dict(packet=label,recipe=name,verdict='EYE_DOMAIN_DEAD'if d.fail else'EYE_DOMAIN_OPEN',domain=pin(p),domain_summary={k:v for k,v in s.items()if k not in ['naming_domains']},core=core,core_certificate=core_receipt,surviving_opening_pairs=pairs,surviving_pair_count=len(pairs)if pairs is not None else None,core_and_pair_seconds=time.monotonic()-tick))
   clock('stage3_recipe_complete',packet=label,recipe=name,verdict=rows[-1]['verdict'])
 write(R/'EYE_DOMAIN1104.json',dict(rows=rows,legality_only=True,no_naming_selection=True,no_selector=True,no_text_output=True,null_interpretation='Nulls dying alike means legality shared with strictnull law,not evidence for a cipher,not independent significance.',input=pin(dest),null_seal=pin(R/'EYE_NULL_SEAL1104.json')))
 write(guard,dict(status='SEALED',Eye_censuses=1,null_censuses=4,recipe_calls=len(rows)));clock('stage3_complete',dead=sum(z['verdict']=='EYE_DOMAIN_DEAD'for z in rows));checkpoint('stage3 sealed legality census and independent minimal cores')
if __name__=='__main__':globals()[sys.argv[1]]()
