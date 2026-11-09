"""Compare the one-sweep earliest-death algorithm with every literal prefix."""
from cs1213_stage1 import *
from cs1213_models import rankperm

def main():
 c=designs(2)[0];c=json.loads(json.dumps(c));c.update(periods=[13],ranks=[0],multipliers=[1],powers=[1],shifts=[0,1],body_offsets=[[0]for _ in L]);key,sig=draw(1213090900,c);key.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9);sig=list(range(83));rng=random.Random(1213090901);pt=[[rng.randrange(27)for _ in range(70)]];ct=encode(c,key,sig,pt)
 masks=[{rankperm((24+2*v)%13)[a]for a in range(1,28)}for v in range(7)];masks2=[{rankperm((25+2*v)%13)[a]for a in range(1,28)}for v in range(7)];u=set.union(*masks)&set.union(*masks2);joint=set.union(*[a&b for a,b in zip(masks,masks2)]);x=min(u-joint);bad=[ct[0].copy()];bad[0][24]=bad[0][25]=x;rows=[];jobs=[]
 for tag,cc in [('valid',ct),('fault',bad)]:
  spec=dict(config=c,ct=cc,sigma=sig);ip=G/f'inputs/frontier_{tag}.txt';ip.write_text(serialize(spec,30));jobs.append(('frontier_'+tag,[str(G/'core_fast'),str(ip),str(G/f'outputs/frontier_{tag}.json'),'256','-2'],35));batch=G/f'inputs/prefix_all_{tag}.txt';batch.write_text('71\n'+''.join(f'256 {h}\n'+serialize(spec,30)for h in range(71)));jobs.append(('prefix_all_'+tag,[str(G/'core_fast'),str(batch),str(G/f'outputs/prefix_all_{tag}.jsonl'),'-4'],90))
 wave(jobs,'frontier_exact_prefix_control')
 for tag in ('valid','fault'):
  prefix=[json.loads(s)for s in(G/f'outputs/prefix_all_{tag}.jsonl').read_text().splitlines()];assert len(prefix)==71;flags=[o['surviving_tuples']>0 for o in prefix];assert flags==sorted(flags,reverse=True);earliest=next((h for h,ok in enumerate(flags)if not ok),71);fast=read(G/f'outputs/frontier_{tag}.json');assert fast['earliest_last_candidate_death']==earliest;assert fast['surviving_tuples']==prefix[-1]['surviving_tuples'];rows.append(dict(case=tag,earliest_death=earliest,complete_AF_tuples=2,prefixes=71,counts_equal=True))
 dump('FRONTIER_CONTROLS1213',dict(utc=utc(),status='PASS',rows=rows,proof='Canonical body order is fixed by the original public lengths. Adding observations only removes per-body options/domains, adds reset equalities and strengthens Hall constraints, so this necessary filter is monotone. A tuple rejected at the currentbest+1 prefix cannot survive the full packet. A surviving tuple binary-searches its own deepest prefix; taking the maximum over the full AF menu gives the exact last-candidate death for this filter. All142prefix decisions on two complete reduced AF menus agree with the one-sweep algorithm.'))
if __name__=='__main__':main()
