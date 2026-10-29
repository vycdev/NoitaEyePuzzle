"""Post-seal physical verification and explicit equivalence certificates."""
import hashlib,itertools,json,math,subprocess,time,sys
from model import *

def verify_source(packet,out):
 p=packet['params'];s=out['source'];pre=s['pre'];pt=[row.copy() for row in pre]
 assert tree(pre)==p['prefix'];L=s['motif_length'];motif=s['motif'][:L]
 for i,start,off in zip([1,2],s['starts'],p['motif_offsets']):
  assert pre[i][start:start+L]==motif and pre[i][start+off:start+off+L]==motif
 for (fork,parent,children),chosen,tokens in zip(p['forks'],s['choices'],s['blocks']):
  for i in children[chosen]:pt[i][fork+1:fork+1+len(tokens)]=tokens
 assert pt==out['plaintext'];assert tree(pt)==p['prefix'];return True

def physical_check(packet,out):
 k=out['key'];n=k['n'];assert sorted(k['S'])==list(range(n))
 assert k['read']==sorted(set(k['read']))
 for a,U in enumerate(k['actions']):
  assert sorted(U)==list(range(n));assert k['read'][a] not in [U[x] for x in k['read']]
  T=list(range(n))
  for x,y in k['pairs'][a]:assert x!=y;T[x],T[y]=T[y],T[x]
  assert [k['S'][x] for x in T]==U
 assert encode(k,out['plaintext'])==packet['ciphertext'];assert decode(k,packet['ciphertext'])==out['plaintext']
 verify_source(packet,out)
 return sum(map(len,packet['ciphertext']))

def reachable(k):
 R=set(k['read'])
 while True:
  nxt=R|{U[x] for U in k['actions'] for x in R}
  if nxt==R:return R
  R=nxt

def same_function(k,l):
 if k['read']!=l['read']:return False
 R=reachable(k)
 return all(U[x]==V[x] for U,V in zip(k['actions'],l['actions']) for x in R)

clock('before_postseal_audit')
assert ROOT.joinpath('N11_RESULT.json').exists(),'Do not expose pilot answers before all outputs are sealed'
# Verify frozen bytes and generated packet/output seals before accessing answers.
for pin in json.loads(ROOT.joinpath('SOLVER_COMMITMENT.json').read_text())['pins']:
 assert hashlib.sha256(ROOT.joinpath(pin['path']).read_bytes()).hexdigest()==pin['sha256'],pin
manifest=json.loads(ROOT.joinpath('N11_INPUT_SEALS.json').read_text())['manifest']
for pin in manifest:assert hashlib.sha256(ROOT.joinpath(pin['input']).read_bytes()).hexdigest()==pin['sha256']
seals=[json.loads(s) for s in ROOT.joinpath('OUTPUT_SEALS.jsonl').read_text().splitlines()]
for pin in seals:assert hashlib.sha256(ROOT.joinpath(pin['path']).read_bytes()).hexdigest()==pin['sha256']
answer=json.loads(ROOT.joinpath('generated/N11_answers.json').read_text());physical=0;sourcechecks=0;equiv=[];altchecks=0;classchecks=0;selected_same_function=0;exhaustive_support=[]
for item in manifest:
 packet=json.loads(ROOT.joinpath(item['input']).read_text());out=json.loads(ROOT.joinpath(item['input'].replace('_input.json','_output.json')).read_text())
 if 'key' in out:
  physical+=physical_check(packet,out);sourcechecks+=1
  if item['kind']=='plant':selected_same_function+=same_function(answer[item['id']]['key'],out['key'])
 if item['kind']!='plant':continue
 truth=answer[item['id']];k=truth['key'];R=reachable(k);unused=sorted(set(range(k['n']))-R);count=math.factorial(len(unused));certs=[]
 # Enumerate the entire parametric rho family at this rung. rho fixes all
 # reader-reachable sites, so (rho*U)|R=U|R: equality for EVERY plaintext,
 # which is stronger than a finite packet replay.
 for permutation in itertools.permutations(unused):
  rho=list(range(k['n']))
  for x,y in zip(unused,permutation):rho[x]=y
  alt={**k,'S':[rho[x] for x in k['S']],'actions':[[rho[x] for x in U] for U in k['actions']]}
  assert same_function(k,alt);assert encode(alt,truth['plaintext'])==packet['ciphertext'];altchecks+=1
  for extras in itertools.combinations([x for x in range(k['n']) if x not in k['read']],k['n']//2-k['a']):
   assert class_certificate(alt,k['read']+list(extras));classchecks+=1
  if len(certs)<2:certs.append({'key':alt,'class_certificate':class_certificate(alt,alt['read']+unused[:k['n']//2-k['a']]) if len(unused)>=k['n']//2-k['a'] else class_certificate(alt,k['F'])})
 eq={'plant':item['id'],'reader_reachable_sites':sorted(R),'unreachable_count':len(unused),'exact_size_of_constructed_action_fiber':count,
 'class_fiber_per_action':class_count(packet['params']),'certified_total_equivalent_key_lower_bound':count*class_count(packet['params']),
 'certified_lower_bound_bits':math.log2(count*class_count(packet['params'])),'all_plaintext_equivalence':True,'full_equivalence_class_count':'UNKNOWN'}
 equiv.append(eq);save('generated/equivalence_'+item['id']+'.json',{'summary':eq,'example_certificates':certs})
# Small direct transposition support counts, separately implemented BFS.
for n,m in [(5,1),(5,2),(7,2)]:
 current={tuple(range(n))}
 for _ in range(m):
  nxt=set()
  for v in current:
   for x in range(n):
    for y in range(x+1,n):
     w=list(v);w[x],w[y]=w[y],w[x];nxt.add(tuple(w))
  current=nxt
 assert len(current)==transposition_domain(n,m)
 exhaustive_support.append({'n':n,'m':m,'enumerated_distinct_permutations':len(current)})
result={'verdict':'PASS','solver_commitment_unchanged':True,'all_input_and_output_seals_match':True,'output_seals':len(seals),
 'selected_complete_witness_characters_checked':physical,'selected_source_witnesses_checked':sourcechecks,
 'postseal_functionally_equivalent_selected_plants':selected_same_function,'equivalence_rows':equiv,
 'explicit_alternative_action_keys_checked':altchecks,'class_reconstructions_checked':classchecks,'tiny_transposition_support_checks':exhaustive_support,
 'note':'Equivalence witnesses use revealed synthetic truth only AFTER all pilot outputs sealed. They diagnose identifiability and provide zero recovery credit.'}
save('AUDIT.json',result);clock('postseal_audit_checkpoint');print(json.dumps(result))
