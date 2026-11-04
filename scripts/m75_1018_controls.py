"""Complete reduced puzzle-key sets, with separate physical-card enumeration."""
from m75_1018_search import *
def main():
    clock('stage2_controls_before');actions,table=reduced_actions();allrows=[]
    for pi,proposal in enumerate(list(IDS)[1:]):
        rng=random.Random(1018000000+pi);cases=[];rows=[]
        for i in range(12):
            for attempt in range(100000):
                w=list(rng.choice(list(actions)));q=list(range(6));rng.shuffle(q)
                if proposal=='ANCHOR8'or proposal=='ORDER12':q=list(range(6))
                elif proposal=='AFFINE6':
                    a=rng.choice([1,5]);b=rng.randrange(6);q=[(a*y+b)%6 for y in range(6)]
                x=[rng.randrange(2)for _ in range(5)];y=x[:1]+[rng.randrange(2)for _ in range(4)]
                ct=red_encode(w,q,[x,y],actions)
                if x[1]!=y[1]and ct[0][3]==ct[1][3]and x[3]!=y[3]:break
            else:raise AssertionError('No reduced transported return')
            known=[x[:],y[:]]
            for b in range(2):
                for t in [1,2,3]:known[b][t]=-1
            ties=[]
            if proposal in ['COPY','SCATTER']:
                ties=[(0,t,1,u)for t in range(5)for u in range(5)if x[t]==y[u]][:4]
                if i%4==3:ties.append((0,3,1,3)) # Deliberately false source premise.
            if i%3==2:ct[1][-1]=(ct[1][-1]+1)%6
            truth=oracle(ct,known,actions)
            bs,bh=run(f'C_{proposal}_{i:02}_BASE',ct,known,2,N=6,cap=10,mode=1,table=table,rt=3,deadline=7200)
            assert bs['exhaustive']and{sig(h)for h in bh}==truth
            expected={v for v in truth if predicate(dict(w=list(v[0]),q=list(v[1]),text=v[2]),proposal,ties)}
            ss,hs=run(f'C_{proposal}_{i:02}',ct,known,2,proposal,N=6,cap=10,mode=1,table=table,rt=3,ties=ties,deadline=7200)
            assert ss['exhaustive']and{sig(h)for h in hs}==expected,(proposal,i,len(expected),len(hs))
            rows.append(dict(case=i,baseline_keys=len(truth),restricted_keys=len(expected),complete_set_equal=True,baseline_name=bs['name'],name=ss['name'],ties=ties))
            cases.append((ct,known,ties,expected))
        faults={}
        for fault in [1,2,3]:
            faults[str(fault)]=False
            for i,(ct,known,ties,expected)in enumerate(cases):
                ss,hs=run(f'F_{proposal}_{fault}_{i:02}',ct,known,2,proposal,N=6,cap=10,mode=1,fault=fault,table=table,rt=3,ties=ties,deadline=7200)
                if{sig(h)for h in hs}!=expected:faults[str(fault)]=True;break
            assert faults[str(fault)],(proposal,fault)
        allrows.append(dict(proposal=proposal,comparisons=rows,faults_caught=faults,passed=True));write(R/'CONTROLS1018.json',dict(proposals=allrows,passed=len(allrows)==6,complete_set_comparisons=sum(len(x['comparisons'])for x in allrows),fault_types={'1':'missing reset','2':'postfork ciphertext equality replaced by plaintext equality','3':'reversed permutation composition'}))
        clock('stage2_controls_proposal_done',proposal=proposal,cases=12,faults=3)
    clock('stage2_controls_done',cases=72,faults=18)
if __name__=='__main__':main()
