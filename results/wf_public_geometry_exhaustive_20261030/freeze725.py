from common725 import *
from report725 import VERDICTS,ORDER
clock('stage3_freeze_before')
assert read(D/'CONTROLS.json')['status']=='PASS'
assert read(D/'FULL_PIPELINE_CONTROLS.json')['status']=='PASS'
def balanced(base,n):
    en=[];fi=[];t=base
    while len(en)<n or len(fi)<n:
        v=en if t%9<3 else fi
        if len(v)<n:v.append(t)
        t+=1
    return en+fi
trials=balanced(725200000,2)
gate=[{'id':i,'role':'gate','kind':'plant','geometry':'WF11','trial':t} for i,t in zip(ORDER,trials)]
coverage=[{'id':'coverage_'+cell,'role':'coverage','kind':'plant','geometry':cell,'trial':725300000+i} for i,cell in enumerate(IDS) if cell!='WF11']
nulltrials=balanced(725400000,8)
nulljobs=[{'id':kind+'_'+str(j+1),'role':'null','kind':kind,'geometry':'WF11','trial':t} for kind in ('K0','protected') for j,t in enumerate(nulltrials)]
uniform=[{'id':'uniform_'+str(j+1),'role':'null','kind':'uniform','trial':725500000+j} for j in range(16)]
pilot=[{'id':'timing_pilot_excluded','role':'pilot','kind':'plant','geometry':'WF11','trial':725100000}]
allocation={'pilot':pilot,'gate':gate,'coverage':coverage,'null_factory':nulljobs,'null_uniform':uniform}
save(D/'ALLOCATION.json',allocation)
files=[p for p in D.iterdir() if p.suffix in ('.py','.cpp','.cjs') or p.name in ('THEORY.md','THEORY.json','INPUT_AUTHENTICATION.json','CONTROLS.json','COMPLETENESS.json','FULL_PIPELINE_CONTROLS.json','REPAIR_LOG.json','ALLOCATION.json')]
files += [G/'solver725',G/'geometry.json',G/'geometry.txt']
pins=[{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)]
save(D/'PROTOCOL.json',{
 'stage':'committed before excluded timing pilot and every gate/coverage/null draw',
 'start_utc':START.isoformat(),'hard_cap_seconds':10800,'delivery_reserve_seconds':1200,
 'catalogue':IDS,'legal_alphabet_range':[1,41],'three_anchor_subfamily_range':[3,41],
 'canonical_A':'1+largest decoded reader index; unobserved higher alphabet extensions represented by rule, not enumerated',
 'frozen_solver':'one serial compiled C++ DFS over affine roots and first-use selector choices; exact fixed-selector frontier propagation, original body DFS order for branch ties; no language scoring',
 'case_seconds':300,'coverage_case_seconds':10,'timing_pilot_seconds':300,'stage3_seconds':2400,
 'budget_clock':'end-to-end solver process wall time, charged as awake on stated nonsleeping host; internal timer also reported',
 'source':'unchanged completed632/644/661 TB3 over A+BE3 used by703; appended export adapter only; EDIT_NAMESPACE725000000; nine pinned public books',
 'alphabet_order':{'EN':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','FI':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '},
 'framing':{'lengths':LENGTHS,'pair_prefix_lengths':PREFIX,'reset':'every body original key state','emit':'before update; Dprime=D o S o T'},
 'pass_rule':'at least3of4 gate cases complete in300s with every returned candidate >=98% correct and every candidate independently physically reencrypting all bodies under a legal key; unused selector bits free. All48 nulls must complete with0 accepted keys and0 readable text. No best-candidate selection using answers.',
 'verdict_first_match':VERDICTS,
 'nulls':{'K0':16,'protected_WF11':16,'uniform_random_no_double_groups':16,'lengths':LENGTHS,'K0_and_protected':'matched TB3 source trials; inherited661K0 and protected-block sampler','uniform':'independent bodies, Python Random(namespace seed), each next face uniform among82 different faces','accepted_key_margin':0,'bound_scope':'rigorous uniform-null union bound only; margin0 deliberately conservative for structured nulls'},
 'null_language_score':'report725.language_score, common-pair fraction>=.55 and space share[.05,.30]; report-only, any accepted null independently triggersNULL_ACCEPTS even below threshold',
 'output_seal':'all4gate outputs serialized and SHA256 sealed before evaluator opens gate answers; solver receives numeric ciphertext only; separate compiled consumer cannot import factory or evaluator',
 'coverage':'39fresh other geometry cells, full catalogue blind,10s each; all misses/caps explicitly listed; no gate credit',
 'validation':'every planted packet independently physically encodes/decodes; all4gate+first4coverage seed-regenerated; gate table reconstructed in empty directory; second compiled build recounts2uniform nulls',
 'eye_access':'no Eye array or Eye receipt or target hash file opened/hashed; incidental historical digest in source-code discovery documented inINPUT_AUTHENTICATION; Eye run forbidden in this step',
 'scoreboard':'zero weight, zero Eye bits removed; solver result only','allocation':allocation,'pins':pins})
clock('stage3_freeze_checkpoint')
