"""Post-benchmark information and equivalence diagnostics; synthetic answers only."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
from bombe_data_20261029 import OPEN,independent_encode

def rename_map(true,known,A):
 m={}
 for p,q in zip(true,known):
  for a,b in zip(p,q):
   if a in m and m[a]!=b:return None
   m[a]=b
 if len(set(m.values()))!=len(m):return None
 unused=[a for a in range(A) if a not in m.values()]
 for a in range(A):
  if a not in m:m[a]=unused.pop(0)
 return [m[a] for a in range(A)]

def audit(suite):
 plants=read(GEN/f'{suite}_plants.json');inputs=read(OUT/f'B_{suite.upper()}_INPUTS.json');rows=[];witnesses=[]
 for item in inputs['rows']:
  p=plants[item['packet']];cases=read(GEN/(item['stem']+'.cases.json'));rr=[json.loads(x) for x in (GEN/(item['stem']+'.out.jsonl')).read_text().splitlines()]
  for i,(c,r) in enumerate(zip(cases,rr)):
   if c['kind']=='true':continue
   m=rename_map(p['plaintext'],c['known'],p['A'])
   if m is None:continue
   assert any(a!=b for a,b in enumerate(m));assert r['status']=='NOT_REFUTED',('FALSE_REJECTION_EQUIVALENT',item,i)
   rows.append(dict(level=item['level'],kind=c['kind'],packet=item['packet'],case=i))
   if sum(w['level']==item['level'] for w in witnesses)<2:
    k={'phi':p['key']['phi'],'read':[0]*p['A'],'dest':[0]*p['A']}
    for a,b in enumerate(m):k['read'][b]=p['key']['read'][a];k['dest'][b]=p['key']['dest'][a]
    alternative=[[m[a] for a in row] for row in p['plaintext']]
    assert [independent_encode(row,k) for row in alternative]==p['ciphertext']
    assert all(row[:len(c['known'][j])]==c['known'][j] for j,row in enumerate(alternative))
    witnesses.append(dict(level=item['level'],kind=c['kind'],packet=item['packet'],case=i,map=m,key=k,independent_reencrypted_characters=1027))
 summary=[]
 singles=read(OUT/f'B_{suite.upper()}_SINGLE.json')['summary']
 for row in singles:
  if row['kind']=='true':continue
  n=sum(r['level']==row['level'] and r['kind']==row['kind'] for r in rows)
  summary.append(dict(level=row['level'],kind=row['kind'],n=row['n'],certified_full_ciphertext_renaming_alternatives=n,fraction=n/row['n'],sound_rejection_rate_ceiling=1-n/row['n']))
 put(OUT/f'B_{suite.upper()}_EQUIVALENCE.json',dict(summary=summary,witnesses=witnesses,proof='A bijection m of letter names gives read_new[m(a)]=read_old[a],dest_new[m(a)]=dest_old[a],phi unchanged. All legality axioms and every action are unchanged at each step after renaming plaintext. Thus ALL1027 ciphertext characters agree, not just the crib. Every counted partial map extends injectively to a full bijection. Sample complete keys independently replay1027characters each.',clock=clock(suite+' equivalent-crib audit checkpoint')))
 return summary

def example():
 from bombe_check_20261029 import Checker,menu
 x=read(OUT/'B_BENCHMARK_SINGLE.json');ex=min(x['examples'],key=lambda e:len(e['result']['trace']));ps=read(GEN/'benchmark_plants.json');i=int(ex['stem'].rsplit('_',1)[1]);p=ps[i];known=ex['known'];ct=[r[:len(k)] for r,k in zip(p['ciphertext'],known)];proof=Checker(p['A'],0);rules=menu(known,ct,p['A'],0);steps=[]
 for ruleid in ex['result']['trace']:
  opts=[e for e in rules[ruleid] if proof.viable(e)>=0]
  if len(opts)==1:proof.viable(opts[0],True);steps.append(dict(rule=ruleid,forced_equality=list(opts[0])))
  else:assert not opts;steps.append(dict(rule=ruleid,empty_menu=[list(e) for e in rules[ruleid]]))
 put(OUT/'B_TRACE_EXAMPLE.json',dict(A=p['A'],law=0,known=known,ciphertext=ct,trace=ex['result']['trace'],steps=steps,variable_ids='phi[c]=c;read[a]=83+a;dest[a]=83+A+a. Equality[x,y,d] means value(x)=value(y)+d mod83.',check=Checker(p['A'],0).check(known,ct,ex['result']['trace'])))

def aggregate():
 single=read(OUT/'B_BENCHMARK_SINGLE.json')['summary'];six=read(OUT/'B_BENCHMARK_SIX.json')['rows'];rows=[]
 for level in ['opening','16','24','32']:
  rr=[r for r in single if r['level']==level and r['kind']!='true'];n=sum(r['n'] for r in rr);rejected=sum(r['rejected'] for r in rr);mean=sum(r['latency_us']['mean']*r['n'] for r in rr)/n;speed=1e6/mean;ss=next(r for r in six if r['level']==level and r['kind']=='all')['guesses_per_s']
  tr=next(r for r in single if r['level']==level and r['kind']=='true')
  rows.append(dict(level=level,n=n,rejected=rejected,rejection_rate=rejected/n,undecided_fraction=1-rejected/n,single_guesses_per_s=speed,six_guesses_per_s=ss,bank100000_single_s=100000/speed,bank10000000_single_s=1e7/speed,bank100000_six_s=100000/ss,bank10000000_six_s=1e7/ss,if_survivors_each_cost180s_six_bank100000_days=100000*(1-rejected/n)*180/6/86400,true_crib_forced_phi_component=tr['phi_max_component'],true_crib_phi_equalities=tr['phi_equalities'],true_crib_largest_component_information_lower_bound_bits=tr['phi_information_lower_bound_bits']))
 put(OUT/'B_COST_AND_INFORMATION.json',dict(rows=rows,labelling_bits=math.lgamma(84)/math.log(2),rotation_gauge_bits=math.log2(83),information_meaning='For largest forced component of k card coordinates, fixing relative positions alone eliminates log2(82!/(83-k)!) bits from83! labelings. This is a certified LOWER BOUND from this propagator only, not entropy estimated from the complete crib or a count of globally feasible keys. Absolute positions retain the83-fold rotation gauge. Reader/destination constraints can carry additional information not counted here.',clock=clock('stage3 cost/information checkpoint')))
 current=read(OUT/'B_COST_AND_INFORMATION.json');ps=read(GEN/'benchmark_plants.json');same=sum(p['plaintext'][0][0]==p['plaintext'][0][1] for p in ps)
 current['first_two_events_only']=dict(same_first_two_letters=same,different_first_two_letters=len(ps)-same,same_letter_bits=math.log2(82),different_letter_bits=math.log2(82/80),mean_lower_bound_bits=(same*math.log2(82)+(len(ps)-same)*math.log2(82/80))/len(ps),proof='At t0 r[a0]=phi[c0]. Nonadjacent readers force the t1 card undisturbed, so r[a1]=phi[c1]+1. Same letters fix relative card offset; different letters retain80/82nonzero offsets. This is only an information lower bound.')
 put(OUT/'B_COST_AND_INFORMATION.json',current)
 print(json.dumps(rows),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='audit':print(json.dumps(audit(sys.argv[2])),flush=True)
 elif sys.argv[1]=='aggregate':aggregate()
 elif sys.argv[1]=='example':example()
