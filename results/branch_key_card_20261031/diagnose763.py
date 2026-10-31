print('DIAG763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
print('newEye',canon(rank(sites=B.SITES)),canon(slow_rank(sites=B.SITES)),flush=True)
native();vv=collections.defaultdict(list)
for q in stream(ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
 if q['control']or q['id']not in ('K0','K0_LOW','R_6_3')or len(vv[q['id']])>=300:continue
 vv[q['id']].append(rank(q['S']))
 if all(len(vv[a])==300 for a in ('K0','K0_LOW','R_6_3')):break
print('newprose',canon({a:dict(rank=[statistics.median(r['rank_bins'][k]for r in v)for k in range(5)],E8=statistics.median(r['rank_E8']for r in v))for a,v in vv.items()}),flush=True)
for c in range(3,40):
 ev=[e for e in B.events(sites=B.SITES)if e['c']==c];raw=[dict(e,i=i,j=j)for e in ev for i,j in e['aliases']];a=rank_edges(ev);b=rank_edges(raw)
 if a!=b:print('eyealias',c,canon(ev),a,b,flush=True)
