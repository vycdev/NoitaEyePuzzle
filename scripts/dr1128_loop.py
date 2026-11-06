"""Core-guided puzzle-codebook loop with independently checked fact learning."""
import sys
sys.dont_write_bytecode = True
from dr1128_solver import *
def run_loop(ct,label,rung='G1',budget=360,seed_facts=None,score=True,witness_P=None):
    assert read(R/'CONTROLS1128.json')['status']=='PASS','FAILED_CONTROL_STOP'
    began=time.monotonic();learned={tuple(f['edge']):dict(f) for f in seed_facts or []}
    observed={tuple(f['edge']):f for f in physical_facts(ct)}
    assert set(learned)<=set(observed),'SEED_FACT_NOT_IN_PACKET'
    iterations=[];seen=set();sums=dict(master=0.,census=0.,extractor=0.);verdict='CAPPED';target=None
    def left():return max(0.,budget-(time.monotonic()-began))
    def persist():
        out=dict(verdict=verdict,rung=rung,iterations=iterations,iteration_count=len(iterations),budget=budget,seconds=time.monotonic()-began,timing=sums,learned_facts=list(learned.values()),learned_fact_count=len(learned),target=target)
        write(G/f'outputs/{label}.loop.json',out);return out
    while left()>14:
        i=len(iterations);fs=list(learned.values());spec=dict(n=83,A=27,B=9,rung=rung,facts=fs)
        cap=min(120,max(.01,left()-12))
        if i==0 and witness_P is not None:
            # A checked Stage2 witness is a proposal, never a frozen key.
            P=witness_P;assert sorted(P)==list(range(83)) and P[0]==0
            if rung=='G1':assert P==permutation(P[1:28])
            m=dict(status='SAT',witnesses=[dict(P=P)],source='CHECKED_STAGE2_PROPOSAL');master_seconds=0.
        else:
            m,mr=master(spec,f'{label}_it{i}_master',cap);master_seconds=mr['seconds'];sums['master']+=master_seconds
        row=dict(iteration=i,master_status=m['status'],master_seconds=master_seconds,master_fact_count=len(fs),master_variables=m.get('model_variables'),master_constraints=m.get('model_constraints'));iterations.append(row);persist()
        if m['status']=='UNSAT':
            if left()<14:break
            z,zr=master(spec,f'{label}_it{i}_second',max(.01,min(60,left()-12)),'z3');sums['master']+=zr['seconds'];row['second_checker']=z
            verdict='CLASS_DEAD' if z['status']=='UNSAT' else 'CAPPED';persist();break
        if m['status']!='SAT':break
        P=m['witnesses'][0]['P'];D=P[1:28];row['D']=D;row['P']=P
        if tuple(P) in seen:row['stop_reason']='REPEATED_MASTER_PERMUTATION';break
        seen.add(tuple(P))
        if left()<14:break
        c,cr=census(P,D,ct,f'{label}_it{i}_census',max(.01,min(25,left()-12)),score=score,count_only=not score);sums['census']+=cr['seconds'];row.update(census_status=c['status'],census_keys=c['accepted_keys'],census_seconds=cr['seconds'],census_output=pin(G/f'outputs/{label}_it{i}_census.json'));persist()
        if c['status']!='COMPLETE':break
        if c['accepted_keys']:
            verdict='OPEN';target=dict(P=P,D=D,census=c);persist();break
        if left()<14:break
        e=extract(P,D,physical_facts(ct),f'{label}_it{i}_extract',max(.01,min(60,left()-12)));sums['extractor']+=e['seconds'];write(G/f'outputs/{label}_it{i}_core.json',e)
        row.update(extractor_status=e['status'],extractor_seconds=e['seconds'],learned_subset_size=len(e.get('facts',[])),extractor_calls=e.get('calls',[]))
        if e['status']!='CERTIFIED':row['stop_reason']='UNVERIFIED_REFUTATION_NOT_LEARNED';persist();break
        for f in e['facts']:
            assert tuple(f['edge']) in observed,'LEARNED_FACT_NOT_IN_PACKET'
            learned.setdefault(tuple(f['edge']),f)
        row['master_fact_count_after']=len(learned);row['facts_learned']=len(learned)-row['master_fact_count'];persist()
        if not row['facts_learned']:row['stop_reason']='NO_NEW_CERTIFIED_FACTS';break
    return persist()
if __name__=='__main__':
    x=read(sys.argv[1]);print(json.dumps(run_loop(x['ciphertext'],sys.argv[2],x.get('rung','G1'),float(sys.argv[3]),x.get('seed_facts'),bool(x.get('score',True)),x.get('witness_P'))))
