"""Independent saved-output recount: no native engine, generator or gate imports."""
from frame950_common import *
from frame950_model import framed

def verify_output(inp,out,rule,v):
 labels=inp['labels'];expected=sum(math.comb(27+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])),6)for r,m,o in labels);assert expected==out['total'];assert out['stats']['capped']or out['stats']['tested']==expected
 seen=set();textset=set();chars=0
 for h in out['hits']:
  ident=(tuple(h['key']),tuple(h['advance']));assert ident not in seen;seen.add(ident);k=h['key'];route=ROUTES.index(tuple(sorted(range(6),key=lambda j:(k[j],j))));assert[route,k[6],k[7]]in labels
  assert all(0<=a<27 for a in k[:6]) and 1<=k[6]<83 and 0<=k[7]<83
  ct,depth=framed(h['plaintext'],k,rule,v,h['advance']);assert ct==inp['ciphertext'];textset.add(digest(h['plaintext']));chars+=sum(map(len,h['plaintext']))
 return dict(keys=len(seen),texts=len(textset),reencrypted_characters=chars,expected_words=expected)

def main():
 results=read(R/'GATE_RESULTS.json');gate=[];eye=[];totalchars=0
 for c in results['cells']:
  rule=c['rule'];v=V[c['variant']];ident=c['cell'];rows=[]
  for sr in read(R/f'GATE_SEAL950_{ident}.json')['outputs']:
   for field in ['input','answer','output']:assert sha(R/sr[field])==sr[field+'_sha256']
   inp=read(R/sr['input']);answer=read(R/sr['answer']);out=read(R/sr['output']);verified=verify_output(inp,out,rule,v);totalchars+=verified['reencrypted_characters'];accept=sorted((h for h in out['hits']if h.get('accepted_v3',True)),key=lambda h:(h['key'],h['advance']));r=dict(kind=sr['kind'],keys=verified['keys'],capped=bool(out['stats']['capped']))
   if sr['kind']=='PLANT':
    truth=sum(answer['plaintext'],[]);selected=sum(accept[0]['plaintext'],[])if accept else[];correct=sum(a==b for a,b in zip(truth,selected));r.update(correct=correct,passed=bool(accept)and correct/len(truth)>=.98,exact=correct==len(truth))
   else:r['passed']=not r['keys']and not r['capped']
   rows.append(r)
  plants=[r for r in rows if r['kind']=='PLANT'];nulls=[r for r in rows if r['kind']=='NULL'];label='INCOMPLETE'if any(r['capped']for r in rows)else'NULL_ACCEPTS'if any(r['keys']for r in nulls)else'GATE_PASSES'if sum(r['passed']for r in plants)>=3 else'GATE_FAILS';assert label==c['label'];assert[r['correct']for r in plants]==c['plants_correct'];assert[r['keys']for r in nulls]==c['null_keys'];gate.append(dict(cell=ident,label=label,plants_passed=sum(r['passed']for r in plants),plants_exact=sum(r['exact']for r in plants),null_keys=[r['keys']for r in nulls]))
 if(R/'EYE_RESULTS.json').exists():
  for c in read(R/'EYE_RESULTS.json')['results']:
   v=V[c['variant']];rule=c['rule'];cases=[]
   for sr in c.get('outputs',[]):
    assert sha(R/sr['path'])==sr['sha256'];out=read(R/sr['path']);inp=read(G/f'eye/inputs/{sr["name"]}_SEARCH.json');verified=verify_output(inp,out,rule,v);totalchars+=verified['reencrypted_characters'];assert verified['keys']==sr['keys'];cases.append(dict(kind=sr['kind'],**verified))
   if c['label']=='EYE_EMPTY':assert len(cases)==5 and all(x['keys']==0 for x in cases[:4])and c['accepted_keys']==0
   eye.append(dict(cell=c['cell'],label=c['label'],cases=cases))
 pins=read(R/'PINS.json')['files'];assert all(sha(ROOT/p)==rec['sha256']for p,rec in pins.items())
 write(R/'RECOUNT.json',dict(label='PASS',gate_cells=gate,eye_cells=eye,reencrypted_characters=totalchars,unchanged_source_pins=len(pins),gate_case_count=sum(len(c['rows'])for c in results['cells']),all_output_hashes=True,independent_python_deck_pull_reencryption=True,full_unknown_rank_counts_closed_form=True,scope='Recounts saved complete outputs and exact coverage. Finite reduced-domain controls support omission-freedom; no independent all-Eye exhaustive engine replay. Depth is an observed achievable-prefix lower bound, not a global maximum.'))
if __name__=='__main__':stage('stage6_independent_recount',main)
