"""Post-pilot truth-path diagnostics, not a recovery attempt or gate credit."""
from fl1024_common import *
from fl1024_physical import encrypt
from fl1024_controls import parse,verify
from fl1024_pilot import hard_jobs,answer_for,fixed_input

def restricted(src,name,ans):
 z=Path(src).read_text().split();end=10
 for _ in range(4):n=int(z[end]);end+=n+1
 z[4]='30';z[7]='6';z=z[:10]+[str(v)for k in ans['w']for v in [1,k]]+z[end:]+list(map(str,ans['q']))
 p=G/'inputs'/f'{name}.in';p.write_text(' '.join(z)+'\n');return p

def main():
 clock('anatomy_start');rows=[]
 for job in hard_jobs():
  ans=answer_for(job);A=job['A'];name=job['id'];src=(G/'inputs'/f'AN_{name}_ROOT.in' if (G/'inputs'/f'AN_{name}_ROOT.in').exists()else fixed_input(job['job'],f'AN_{name}_ROOT',30))if'job'in job else job['input'];p=parse(src)
  assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==p['ct'];assert all(a<0 or ans['text'][b][t]==a for b,r in enumerate(p['crib'])for t,a in enumerate(r))
  for v in ['L','S']:
   tag=f'AN_{v}_{name}';ip=restricted(src,tag,ans);s,hs=execute(tag,ip,variant=v,A=A,cap=30);verify(hs,ip,A);assert any(h['text']==ans['text']for h in hs),'truth path failed'
   trace=[z for z in records(G/'outputs'/f'{tag}.jsonl')if z.get('trace')];ranks=[z['rank']for z in trace]
   rows.append(dict(book=name,A=A,variant=v,bindings=len(trace),nonfirst=sum(r>1 for r in ranks),sum_rank_minus_one=sum(r-1 for r in ranks),max_rank=max(ranks,default=0),first_nonfirst_depths=[z['named']for z in trace if z['rank']>1],depth57_60=[z for z in trace if 57<=z['named']<=60],trace=trace,truth_forced=True,keyword_supplied=ans['w'],search_credit=False,output_sha256=s['output_sha256']))
 write(G/'ANATOMY_DETAILS1024.json',rows);write(R/'ANATOMY1024.json',dict(rows=[{k:v for k,v in r.items()if k!='trace'}for r in rows],details_sha256=sha(G/'ANATOMY_DETAILS1024.json'),interpretation='Ranks are conditional on the exact planted path and original MRV frontier. They do not establish rank of a complete plaintext globally. L discrepancy counts nonfirst bindings; large nonfirst counts can explain an order bottleneck even when model ranks mostly favor truth. All paths receive truth key and keyword and earn zero recovery credit.'))
 clock('anatomy_done')
if __name__=='__main__':main()
