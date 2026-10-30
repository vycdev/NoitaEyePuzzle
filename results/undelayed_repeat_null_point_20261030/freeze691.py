"""Freeze exact trial allocations and definitions before any fresh draw."""
import datetime,hashlib,json,pathlib
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';G.mkdir(exist_ok=True)
roles=('K0','K0_NULL','R_8_0','R_8_0_NULL')
def balanced(base,n):
    v=[[],[]]
    while min(map(len,v))<n//2:
        k=int(base%9>=3)
        if len(v[k])<n//2:v[k].append(base)
        base+=1
    return [t for p in zip(*v) for t in p]
def main():
    all_ids={}
    for stage,base,n in [('control',691300000,16),('timing',691100000,64),('main',691200000,4096)]:
        ids=balanced(base,n);all_ids[stage]=ids
        jobs=[{'trial':t,'id':a,'stage':stage} for t in ids for a in roles]
        (G/(stage+'_jobs.json')).write_text(json.dumps(jobs,sort_keys=True,separators=(',',':'))+'\n')
        for group in (ids[::2],ids[1::2]):
            counts={x:sum(t%9==x for t in group) for x in set(t%9 for t in group)}
            assert max(counts.values())-min(counts.values())<=1
    assert len(set(sum(all_ids.values(),[])))==sum(map(len,all_ids.values()))
    files=['factory691.cjs','runner691.cjs','scorer691.py','consumer691.py','controls691.py']
    hashes={f:hashlib.sha256((D/f).read_bytes()).hexdigest() for f in files}
    value={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_rail_namespace':691000000,'stage_trial_ids':all_ids,'roles':roles,'inputs':'nine public books and authenticated 661 factory closure','graph':'only canonical cross-body passage aligned positions on 1027 nodes','Q':'R>=363 and J>=111 and M>=252','C':'five floors 18/13/69/119/25 with closure UNKNOWN and triangle conflict excluded; S2 inclusive 45..95; lag occupancy 1..4<=6/144 and 5..8>=8/144','E':'C and Q','null':'2048 proposals and 100000 residual attempts per body; cap recorded; no retries','completion':'allocated denominators; observed lower and all caps successful upper; exact-binomial endpoint envelope; paired discordant completion extrema; Holm two pooled E tests','budget':'twice measured projected remaining cost plus 1200s <=5400s and remaining hard cap','code_sha256':hashes}
    (D/'FREEZE_691.json').write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
