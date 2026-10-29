"""Read-only replay of step270 sampler, with added timers, own outputs only."""
import json,math,subprocess,sys,time
from fractions import Fraction
from common import ROOT,REPO,save,clock,history,digest

def main():
    clock('stage1_profile_before');oracle=history();cases=[(7,197450000),(7,197450001),(9,270400000),(9,270400001),(11,270500000),(11,270500001)];rows=[]
    for i,(n,tag) in enumerate(cases):
        clock(f'profile_{tag}_before');p,ct,ans=oracle.make_case(n,4,tag)
        save(f'generated/solver/profile{tag}.input.json',dict(tag=tag,params=p,ciphertext=ct))
        save(f'generated/evaluator/profile{tag}.answer.json',ans)
        child=subprocess.run([sys.executable,'-B',str(ROOT/'profile289.py'),f'generated/solver/profile{tag}.input.json',f'profile{tag}','--cap','60','--seed',str(289000000+i)],capture_output=True,text=True,timeout=600)
        if child.returncode:raise RuntimeError(child.stderr)
        result=json.loads((ROOT/f'generated/solver/profile{tag}.output.json').read_text());stats=result['stats'];hits=stats['full_decode_hits'];draws=stats['draws']
        from scipy.stats import beta
        interval=[0 if hits==0 else beta.ppf(.025,hits,draws-hits+1),1 if hits==draws else beta.ppf(.975,hits+1,draws-hits)]
        row=dict(tag=tag,N=n,seconds=result['seconds'],stats=stats,proposals_per_second=draws/stats['seconds'],complete_hits_per_second=hits/stats['seconds'],conditional_consistent_prior_mass_estimate=hits/draws,conditional_mass_95_CP_interval=interval,unconditional_mass_estimate=hits/draws*p['a']/n,unconditional_mass_interval=[x*p['a']/n for x in interval],verification_seconds_per_distinct_hit=stats['verification_seconds']/max(1,stats['distinct_witnesses']),source_seconds_per_class=stats['scoring_seconds']/max(1,len(result['classes'])),classes=len(result['classes']),output_sha256=digest(ROOT/f'generated/solver/profile{tag}.output.json'))
        if n==7:
            from prefix import coefficient
            counts={}
            for line in (REPO/f'results/full_partition_scaling_20261029/generated/posterior/case{tag}.tsv').read_text().splitlines():
                state,_,count,*_=line.split('\t');counts[int(state)]=counts.get(int(state),0)+int(count)
            mass=sum(coefficient(7,s)*c for s,c in counts.items())*54/math.comb(7,3)
            row['exact_unconditional_consistent_prior_mass']=str(mass);row['exact_conditional_consistent_prior_mass']=str(mass*n/p['a']);row['exact_conditional_consistent_prior_mass_float']=float(mass*n/p['a'])
        rows.append(row);save('PROFILE.json',dict(rows=rows,checkpoint=clock(f'profile_{tag}_checkpoint')))
        print(json.dumps(row),flush=True)
    save('PROFILE.json',dict(status='COMPLETE',rows=rows,interval='95% pointwise Clopper-Pearson for iid conditional-prior proposals, instrumented-v1 RNG; not a simultaneous interval',checkpoint=clock('stage1_checkpoint')))
if __name__=='__main__':main()
