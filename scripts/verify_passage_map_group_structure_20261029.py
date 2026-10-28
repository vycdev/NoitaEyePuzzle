"""Independent finite-word and group-degree checks, exact allowlisted input paths."""
import os,json,itertools,subprocess,random,time,sys
from passage_map_group_structure_20261029 import ROOT,OUT,GEN,read,put,pin,clock

def run_cpp(H):
 fields=[str(1),str(len(H))]
 for h in H:
  v=[h['i'],h['j'],h['start'],h['end'],h['offset'],h.get('packet',0),int(h['ae']),len(h['arrows'])]+[x for p in h['arrows'] for x in p]
  fields.append(' '.join(map(str,v)))
 return json.loads(subprocess.check_output([str(GEN/os.environ.get('NOITA_STATS_BINARY','mapstats'))],input=('\n'.join(fields)+'\n').encode()))
def brute(H):
 es=[]
 for h in H:
  d=dict(h['arrows']);inv={y:x for x,y in d.items()}
  es.extend([(d,h['i'],h['j'],h['start'],h['end'],h['offset'],h['packet'],not h['ae']),(inv,h['j'],h['i'],h['start']+h['offset'],h['end']+h['offset'],-h['offset'],h['packet'],not h['ae'])])
 maps={tuple(range(83))};exmaps=set();ids=extra=0;counts=[0]*4
 for length in range(1,5):
  for word in itertools.product(range(len(es)),repeat=length):
   d={x:x for x in range(83)}
   for k in word:d={x:es[k][0][y] for x,y in d.items() if y in es[k][0]}
   ex=any(es[k][7] for k in word)
   if len(d)>=10:
    sig=tuple(d.get(x,-1) for x in range(83));maps.add(sig)
    if ex:exmaps.add(sig)
   if len(d)<3 or any(x!=y for x,y in d.items()):continue
   if any((a^1)==b for a,b in zip(word,word[1:])):continue
   steps=[es[k] for k in word];shift=0;lo=-10**6;hi=10**6
   for e in steps:lo=max(lo,e[3]-shift);hi=min(hi,e[4]-shift);shift+=e[5]
   positional=(all(a[2]==b[1] and a[6]==b[6] for a,b in zip(steps,steps[1:])) and steps[0][1]==steps[-1][2] and shift==0 and lo<hi)
   if not positional:ids+=1;extra+=ex;counts[length-1]+=1
 return dict(identity_words_all=ids,identity_words_extra=extra,distinct_maps_ge10_all=len(maps),distinct_maps_ge10_extra=len(exmaps),identity_by_length=counts)
def finite():
 clock('independent exhaustive finite-word audit before control summary');rng=random.Random(202610295555);rows=[]
 for trial in range(48):
  H=[]
  for j in range(1+trial%3):
   xs=rng.sample(range(16),8+trial%6);ys=rng.sample(range(16),len(xs))
   if trial%4==0:ys=xs[1:]+xs[:1]
   H.append(dict(i=j%2,j=(j+1)%2,start=0,end=24,offset=0,packet=trial,ae=j==0,arrows=list(map(list,zip(xs,ys)))))
  c=run_cpp(H);b=brute(H);assert all(c[k]==v for k,v in b.items()),(trial,b,{k:c[k] for k in b});rows.append(dict(trial=trial,maps=len(H),**b))
 put(OUT/'FINITE_WORD_AUDIT.json',dict(cases=len(rows),all_exact=True,rows=rows,production=pin(ROOT/'scripts/passage_map_group_structure_20261029.cpp'),clock=clock('independent finite-word audit checkpoint')))
 # Independently verify the saved interrupted prefix against the optimized replay.
 old=GEN/'random_stats_original_prefix.jsonl';new=GEN/'random_stats.jsonl'
 if old.exists() and new.exists():
  a=old.read_text().splitlines();b=new.read_text().splitlines();v1=GEN/'random_stats_frozen_v1.jsonl'
  assert v1.exists() and v1.read_text().splitlines()[:len(a)]==a
  assert all(all(json.loads(y).get(k)==v for k,v in json.loads(x).items()) for x,y in zip(a,b))
  put(OUT/'OPTIMIZATION_REPLAY.json',dict(prefix_rows=len(a),byte_exact_against_complete_v1=True,primary_fields_exact_in_annotated_v2=True,original_prefix=pin(old),note='Own slow worker interrupted using its tool session, then identical frozen inputs replayed with an allocation-free implementation. No samples replaced. V2 adds identity-provenance fields only. A failed exact-name pkill attempt could not enumerate processes; no process was touched by it.'))
 print('finite word audit48/48',flush=True)
def degree():
 def prime(n):return n>=2 and all(n%d for d in range(2,int(n**.5)+1))
 pp=[]
 for p in range(2,83):
  if prime(p):
   n=p
   while n<=82:pp.append(n);n*=p
 pp=sorted(set(pp));hits=[];brackets=[]
 for d in range(2,7):
  vals=[(q,sum(q**k for k in range(d))) for q in range(2,83)]
  hits.extend((q,d,n) for q,n in vals if q in pp and n==83)
  lower=max(((q,n) for q,n in vals if n<=83),default=None)
  upper=min(((q,n) for q,n in vals if n>83),default=None)
  brackets.append(dict(d=d,lower=lower,upper=upper))
 assert prime(83) and not hits
 put(OUT/'DEGREE83_PROOF.json',dict(prime_83=True,trial_prime_divisors=[2,3,5,7],residues=[83%p for p in [2,3,5,7]],q_bound=82,d_bound=6,bounds='q>=2 and d>=7 imply sum>=127>83; q>=83,d>=2 imply sum>=84>83.',prime_powers_q=pp,projective_matches=hits,integer_brackets=brackets,only_integer_q_d_match=[82,2],q82_not_prime_power='82=2*41',classification_source='Jones and Zvonkin, Groups of prime degree and the Bateman-Horn Conjecture, section1, arXiv2106.00346v2, https://arxiv.org/html/2106.00346v2#S1',classification='Transitive subgroups of S83 are affine subgroups (containing translations), A83, or S83. This says nothing unconditional about arbitrary partial maps or intransitive completions.',clock=clock('degree83 theorem checkpoint')))
if __name__=='__main__':{'finite':finite,'degree':degree}[sys.argv[1]]()
