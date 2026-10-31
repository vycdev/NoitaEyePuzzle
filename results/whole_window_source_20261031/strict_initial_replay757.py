"""Preserve/replay the historical failed fixture; zero fresh-control credit."""
import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
import random
r=random.Random(757000321);prefix=next(stream(G/'instrument/packets.jsonl'))['S'];S=[[r.randrange(83) for _ in range(n)] for n in L]
for i in range(9):S[i][:OPEN[i]+1]=prefix[i][:OPEN[i]+1]
truth=[]
for members,starts in [([0,1],[50,55]),([3,4,5],[40,45,50]),([6,7,8],[60,64,68])]:
 tokens=[j%10 for j in range(28)]
 for k,(i,t) in enumerate(zip(members,starts)):
  perm=list(range(83));r.shuffle(perm);S[i][t:t+28]=[perm[a] for a in tokens];S[i][t-1]=perm[5+k];S[i][t+28]=perm[k]
 for k,j in itertools.combinations(range(len(members)),2):truth.append(dict(i=members[k],j=members[j],start=starts[k],other_start=starts[j],length=28))
H=Slow.slow_detect(S);c=components_bfs(H);got=[sum(map(len,c)),len(c),sum(len(v)-1 for v in c)];assert got==load(P/'STRICT_FIXTURE_INITIAL_FAILURE.json')['detected_RJM']==[269,21,248]
save('strict_initial_failed_fixture.json',dict(seed=757000321,S=S,H=H,declared_truth=truth,detected_RJM=got,not_regraded=True),G)
save('STRICT_INITIAL_REPLAY.json',dict(status='HISTORICAL_FAILED_ATTEMPT_REPLAYED',seed=757000321,detected_RJM=got,original_failed_values_exact=True,not_regraded=True,no_fresh_control_credit=True,bulk_sha256=sha(G/'strict_initial_failed_fixture.json')))
