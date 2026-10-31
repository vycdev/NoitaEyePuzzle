import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
from independent758 import recount
from place_fast752 import fast_filter as native_filter
clock('pre_fresh_independent_before');t=time.monotonic();checked=[];quota=collections.Counter()
for p in stream(Q/'generated/main/packets.jsonl'):
 if p['control']or p['machine']not in('K0','R_6_3'):continue
 tag=(p['machine'],p['language'])
 if quota[tag]>=4:continue
 a=features(p['S'],p['H']);b=recount(p['S'],p['H']);assert[(e['i'],e['j'],e['c'],e['x'])for e in a]==[(e['i'],e['j'],e['c'],e['x'])for e in b]
 assert verify(p)==1027;quota[tag]+=1;checked.append(dict(trial=p['trial'],machine=p['machine'],language=p['language'],events=len(a),feature_hash=objsha([e['x']for e in a])))
 if len(checked)==16:break
for w in(0,1):
 for fam in('BIN','SHIFT'):
  wanted=relocate(V.S.getplan(w)['sites'],fam,rng('filter_precontrol',w,fam));assert fast_filter(wanted)==native_filter(wanted)
s=load(P/'AUTHENTICATION.json');s['pins'] += [dict(path=str(q.relative_to(ROOT)),sha256=sha(q),bytes=q.stat().st_size)for q in[Q/'place_fast752.py',Q/'filter752.cpp',Q/'generated/filter752.dylib',ROOT/'results/eye_map_source_20261030/generated/gibbs747.dylib']];save('AUTHENTICATION.json',s)
r=load(P/'REPAIRS.json');r['preblock_no_value'] += ['Initial Stage0 Python launch stalled before clock/value output; own session interrupted with Ctrl-C, restarted through the same isolated pipe command.','Large apply_patch request stalled without creating its target; cancelled before values and authored the same implementation through a quoted shell heredoc.'];save('REPAIRS.json',r)
s=load(P/'CONTROL_LEDGER.json');s['repairs']=r;save('CONTROL_LEDGER.json',s);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
save('PRE_FRESH_INDEPENDENT.json',dict(status='PASS',blocks=checked,physical_characters=16432,native_filter_equal_cases=4,production_vs_separate_BFS=True));checkpoint('prevalidation',t,status='PASS',balanced_blocks=16)
