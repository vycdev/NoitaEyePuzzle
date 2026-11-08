"""Ordered absorbing tail: next E1 depth, E4 group census, fresh whole-packet R."""
from sp1198_tree import *
from sp1198_stage4 import census
from sp1198_controls import grade,physical

def nextdepth(group):
 cases=read(G/f'outputs/census_{group}_state.json')['cases'];depths=[]
 for c in cases:
  if not c['parts']:depths.append(1);continue
  o=read(ROOT/c['parts'][-1]['output']['path']);depths.append(o['completed_depth']+1)
 return min(20,max(depths))

def main():
 clock('stage5_start');end=DEADLINE-dt.timedelta(minutes=20);write(R/'TAIL_PLAN1198.json',dict(before_tail=True,research_end=end.isoformat(),order=['extend E1 census one depth','E4/W4/E5 census','fresh1800secondwholepacketR alternatingEnglishFinnish'],when_short='If fewer than1800seconds plus source/close overhead remain, continue exact census in equal time slices rather than shortening a prescribed whole-packet call.'))
 # One-depth extensions mean all packets receive the same target and same cap.
 remaining=lambda:(end-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining()>650:census('E1',nextdepth('E1'),min(180,max(10,(remaining()-200)/10)),'tail_a')
 if remaining()>650:census('E4',3,min(180,max(10,(remaining()-200)/10)),'tail_b')
 i=0
 while remaining()>1950:
  books=read(R/'SOURCES1198.json')['books'];book=books[i%2];tag=f'tail_R_{i}';ip=G/f'inputs/{tag}_build.json';op=G/f'outputs/{tag}_build.json';write(ip,dict(name='LP',seed=1198106000+i,book=book['book'],tag=tag));assert child('scripts/sp1198_source.py',[ip,op],120,tag+'_source')['reason']=='EXIT';p=read(op);ct=read(ROOT/p['input']['path'])['ct']
  # The whole-packet R call has no supplied crib. Its internal opening guesses
  # use the controlled persistent tree, interleaved q/action probes and shared
  # nogoods; every cell of every body participates in propagation.
  # No answer is opened until this whole-packet output is sealed.
  o=treecall(dict(model=host('LP'),ct=ct,mode=0,B=8,depth=12,F_MAX=0,**read(G/'inputs/branch_order.json')),1800,tag);a=read(ROOT/p['answer']['path']);g=dict(success=False,correct=None,readable=False)
  if o.get('full_key'):
   k=o['full_key'];physical(a['model'],ct,k['sigma'],k['h'],k['plaintext']);correct=sum(x==y for x,y in zip(sum(a['plaintext'],[]),sum(k['plaintext'],[])));assert replay(a['model'],a['plaintext'],a['sigma'],a['h'])==ct;g=dict(success=correct>=1007,correct=correct,residuals=1027-correct,equivalence_certified=True,exact_reencryption=True)
  with (R/'TAIL_R1198.jsonl').open('a') as f:f.write(json.dumps(dict(case=i,language=book['language'],plant=p,output=o['output'],seal=o['seal'],seconds=o['monitor']['seconds'],status=o['status'],method='No-hint whole-packet S tree, B8 interleaved probes, no beam, shared opening nogoods',nogoods=len(o.get('nogoods',[])),ng_hits=o.get('ng_hits',0),bounded_nodes=o.get('bounded_nodes'),naming_steps=o.get('naming_steps'),letter_steps=o.get('letter_steps'),grade=g))+'\n')
  checkpoint(f'stage5 sealed fresh {book["language"]} no-crib R1800s owner-rule grade');i+=1
 wave=0
 while remaining()>45:
  budget=min(120,max(5,(remaining()-25)/5));group='E1' if wave%2==0 else 'E4';census(group,nextdepth(group),budget,f'tail_census{wave}');wave+=1
 clock('research_complete',unused_to_hard_limit=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds());write(R/'RESEARCH_COMPLETE1198.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),unused_to_hard_limit=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds(),full_R_calls=i,extra_census_waves=wave));checkpoint('stage5 absorbing tail complete closeout reserve')
if __name__=='__main__':main()
