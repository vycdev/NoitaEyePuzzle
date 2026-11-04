"""Post-seal independent null, source, grade and seal audit; no solver access."""
from m72_1002_common import *
from m72_1002_physical import encrypt

def check_null(parent,null,cert,extra=()):
 p=flatten(parent);n=flatten(null);mask=set();fixed={OFF[b]+j for b in range(9)for j in range(OPEN[b]+1)};blocks=cert['blocks'];perm=cert['permutation']
 assert sorted(perm)==list(range(83));validate_framing(parent);validate_framing(null)
 assert list(map(len,null))==L and set(n)==set(range(83));assert all(a!=b for row in null for a,b in zip(row,row[1:]));assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,null))
 spans=[(h['i'],h['s'],h['j'],h['u'],h['n'])for h in blocks]+list(extra)
 for a,s,b,t,length in spans:
  assert pattern(parent[a][s:s+length])==pattern(parent[b][t:t+length]);assert pattern(null[a][s:s+length])==pattern(null[b][t:t+length])
  for body,start in [(a,s),(b,t)]:
   mask.update(OFF[body]+k for k in range(start,start+length))
   for k in [start-1,start+length]:
    if 0<=k<L[body]:fixed.add(OFF[body]+k)
 for h in blocks:
  a=null[h['i']][h['s']:h['t']];b=null[h['j']][h['u']:h['v']];assert len(a)-len(set(a))==h['rich']and sum(x==y for x,y in zip(a,b))==h['literal']
 assert all(n[i]==p[i]for i in fixed);assert all(n[i]==perm[p[i]]for i in mask)
 free=set(range(1027))-mask-fixed;changed=sum(a!=b for a,b in zip(p,n));changed_free=sum(p[i]!=n[i]for i in free);assert changed>=30 and changed_free>=max(1,len(free)//10)
 assert digest(parent)==cert['parent_sha256']and digest(null)==cert['null_sha256'];assert changed==cert['changed_positions']
 return dict(seed=cert['seed'],changed=changed,changed_free=changed_free,free=len(free),blocks=len(blocks),passed=True)

def main():
 clock('stage5_seals_and_nulls_before');input_seals=[];nulls=[];sourcechars=0;ggrades=[]
 from m72_1002_plants import PAIRS
 for phase in ['POWER','GATE']:
  seal=read(R/f'{phase}_INPUT_SEAL1002.json')
  for row in seal['plants']:
   A,i=row['A'],row['plant'];ip=G/'inputs'/f'{phase}_A{A}_{i}.json';ap=G/'answers'/f'{phase}_A{A}_{i}.json';mp=G/f'{phase}_menu_A{A}_{i}.json'
   assert sha(ip)==row['input_sha256']and sha(ap)==row['answer_sha256']and sha(mp)==row['menu_sha256'];ct=read(ip)['ct'];ans=read(ap);assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==ct
   validate_framing(ans['text']);validate_framing(ct)
   for b,s,c,t,n in PAIRS:assert ans['text'][b][s:s+n]==ans['text'][c][t:t+n]and pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])
   input_seals.append(dict(phase=phase,A=A,plant=i,answer_sha256=sha(ap),passed=True))
   if phase=='GATE':
    np=G/'inputs'/f'GATE_NULL_A{A}_{i}.json';assert sha(np)==row['null_sha256'];nn=read(np);nulls.append(check_null(ct,nn['ct'],nn['certificate'],PAIRS))
    source=ans['source'];book=(G/'books'/f'A{A}_{ans["book"]}.txt').read_text();pt=[[None]*n for n in L]
    for w in source['windows']:
     part=book[w['offset']:w['offset']+w['length']];assert len(part)==w['length']
     for j,c in enumerate(part):
      b,s=w['body'],w['start']+j;assert pt[b][s]in(None,c);pt[b][s]=c
    assert [''.join(s)for s in pt]==source['text'];assert [[ALPH[A].index(c)for c in s]for s in pt]==ans['text'];sourcechars+=1027
 # Re-evaluate selected witness accuracy directly from sealed call outputs.
 calls=read(G/'GATE_calls.json')
 for row in read(R/'GATE_RESULT1002.json')['rows']:
  A,i=row['A'],row['plant'];ans=read(G/'answers'/f'GATE_A{A}_{i}.json');hh=[]
  for s in calls:
   if s['A']==A and s['plant']==i and s['phase']=='GATE'and s['kind']=='real':hh += [json.loads(z)for z in (G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1]
  h=min(hh,key=lambda x:(x['w'],x['q']))if hh else None;correct=sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y))if h else 0;assert correct==row['correct']
  controls=[s for s in calls if s['A']==A and s['plant']==i and(s['phase']=='GATE_NULL'or s['kind']!='real'or s['index']!=ans['hidden'])];control_ok=all(s['exhaustive']and not s['hits']for s in controls);passed=bool(h)and correct>=1007 and control_ok;assert passed==row['passed'];ggrades.append(dict(A=A,plant=i,correct=correct,passed=passed,controls_ok=control_ok))
 for arm in read(R/'GATE_RESULT1002.json')['arms']:
  rr=[x for x in ggrades if x['A']==arm['A']];assert arm['recoveries']==sum(x['passed']for x in rr);assert arm['passed']==(len(rr)==4 and sum(x['passed']for x in rr)>=3 and all(x['controls_ok']for x in rr))
 # Every Eye output seal is checked without opening the original parent again.
 if (R/'EYE_RESULT1002.json').exists():
  parent=read(G/'EYE_INPUT.json')['ciphertext']
  for arm in read(R/'EYE_RESULT1002.json')['arms']:
   A=arm['A'];seal=read(R/f'EYE_A{A}_OUTPUT_SEAL1002.json');p=G/f'EYE_A{A}_calls.json';assert sha(p)==seal['calls_sha256'];rr=read(p);assert len(rr)==seal['calls']==arm['calls'];assert digest({s['name']:s['output_sha256']for s in rr})==seal['outputs_digest']
   for i in range(4):
    x=read(G/'inputs'/f'EYE_NULL_A{A}_{i}.json');assert x['certificate']['seed']==1002900000+4*(0 if A==27 else 1)+i;nulls.append(check_null(parent,x['ct'],x['certificate']))
   actual=[x for x in rr if x['phase']=='EYE'];assert len({(x['kind'],x['index'])for x in actual})==len(actual)
   firstactual=min((j for j,x in enumerate(rr)if x['phase']=='EYE'),default=len(rr));assert all(x['phase']=='EYE_NULL'for x in rr[:firstactual]);assert not actual or len(rr[:firstactual])==4*sum(len(v)for v in read(G/f'menu_A{A}.json').values())
   assert arm['keys']==sum(s['hits']for s in rr)and arm['caps']==sum(not s['exhaustive']for s in rr)
 # Bind every stored scientific call to the frozen parent and exact menu.
 from m72_1002_recount import parse
 bound=0
 for phase in ['POWER','GATE','EYE_A27']:
  path=G/f'{phase}_calls.json'
  if not path.exists():continue
  rr=read(path);cache={}
  for row in rr:
   A,i=row['A'],row['plant'];kind=row['phase'];key=(kind,A,i)
   if key not in cache:
    if kind.startswith('EYE'):
     expected_parent=read(G/'EYE_INPUT.json')['ciphertext']if kind=='EYE'else read(G/'inputs'/f'EYE_NULL_A{A}_{i}.json')['ct'];menu=read(G/f'menu_A{A}.json')
    else:
     parentphase='POWER'if kind=='POWER'else'GATE';expected_parent=read(G/'inputs'/f'{kind}_A{A}_{i}.json')['ct'];menu=read(G/f'{parentphase}_menu_A{A}_{i}.json')
    cache[key]=(expected_parent,menu)
   expected_parent,menu=cache[key];entry=menu[row['kind']][row['index']];a,ct,crib,domains=parse(G/'inputs'/(row['name']+'.in'));assert a==A and ct==expected_parent;assert crib==[[ALPH[A].index(c)for c in t]for t in entry['prefixes']];assert domains==[list(range(A)),list(range(A)),[0],[0]];bound+=1
 for b in read(R/'FRESHNESS1002.json')['chosen']:
  assert sha(G/'books'/f'pg{b["book"]}.txt')==b['raw_sha256'];assert sha(G/'books'/f'A{b["A"]}_{b["book"]}.txt')==b['plant_text_sha256']
 write(R/'AUDIT1002.json',dict(passed=True,input_answer_menu_seals=input_seals,independent_null_checks=nulls,source_provenance_characters=sourcechars,bound_calls=bound,gate_grades=ggrades,eye_output_seals=True,eye_original_packet_second_read=False,scientific_solver_imported=False))
 clock('stage5_seals_and_nulls_checkpoint',passed=True,nulls=len(nulls),source_characters=sourcechars)
if __name__=='__main__':main()
