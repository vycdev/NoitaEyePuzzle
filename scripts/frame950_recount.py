"""Independent saved-output recount: no native engine, generator or gate imports."""
from frame950_common import *
from frame950_model import framed

V3CACHE={}
def independent_v3(pt):
 ident=digest(pt)
 if ident in V3CACHE:return V3CACHE[ident]
 import numpy as np
 words=[(G/f'v3/text{b}.txt').read_text().split()for b in [11,84]];counts=collections.Counter(x for line in words for x in line);pairs=collections.Counter(pair for line in words for pair in zip(line,line[1:]));total=sum(counts.values());vocab=len(counts);lp=np.load(G/'v3/lm27.npy');cal=read(ROOT/'results/a27_speed_20261102/CALIBRATION.json')['rules']['27'];rule=read(ROOT/'results/a27_speed_20261102/READABILITY_FREEZE.json')['rules']['27']
 score=0.;ucost=0.;oov=0;llr=0.;npairs=0;asc=0;ntri=0;repeats=0
 for body in pt:
  data=np.asarray(body,np.int64);ix=((data[:-3]*27+data[1:-2])*27+data[2:-1])*27+data[3:];score+=float(lp[ix].sum());closed=[w for w in ''.join(ABC[x]for x in body).split(' ')[1:-1]if w]
  for w in closed:
   c=counts.get(w,0);ucost+=math.log((total+.1*(vocab+1))/(c+.1))
   if c==0:oov+=len(w)
  triples=list(zip(closed,closed[1:],closed[2:]));ntri+=len(triples);repeats+=len(triples)-len(set(triples))
  for a,b in zip(closed,closed[1:]):
   npairs+=1;asc+=a<=b;p=(counts.get(b,0)+.1)/(total+.1*(vocab+1));llr+=math.log((pairs.get((a,b),0)+rule['alpha']*p)/(counts.get(a,0)+rule['alpha'])/p)
 ok=bool(score>=cal['ngram_floor']and ucost+2*oov<=cal['word_ceiling']and llr/max(1,npairs)>=rule['llr_floor']and repeats/max(1,ntri)<=rule['repeat_ceiling']and asc/max(1,npairs)<=rule['ascending_ceiling']);V3CACHE[ident]=ok;return ok

ISOCACHE={}
def discover_parent(parent):
 ident=digest(parent)
 if ident in ISOCACHE:return ISOCACHE[ident]
 ns=list(map(len,parent));cut=[0]*9;hits=[]
 for j in range(1,9):
  for i in range(j):
   n=0
   while n<min(ns[i],ns[j])and parent[i][n]==parent[j][n]:n+=1
   cut[j]=max(cut[j],n)
 for i in range(9):
  for j in range(i+1,9):
   for delta in range(24-ns[i],ns[j]-23):
    lo=max(cut[i],cut[j]-delta);hi=min(ns[i],ns[j]-delta);left=lo;f=[-1]*83;g=[-1]*83;seen=[-1]*83
    def emit(a,z):
     n=z-a
     if n<24:return
     aa=parent[i][a:z];bb=parent[j][a+delta:z+delta]
     if n-len(set(aa))>=3 and 4*sum(x==y for x,y in zip(aa,bb))<=n:hits.append((i,j,a,z,a+delta,z+delta))
    for x in range(lo,hi):
     a=parent[i][x];b=parent[j][x+delta];newleft=left
     if f[a]>=0 and f[a]!=b:newleft=max(newleft,seen[a]+1)
     if g[b]>=0 and g[b]!=a:newleft=max(newleft,seen[g[b]]+1)
     if newleft>left:
      emit(left,x)
      for y in range(left,newleft):
       aa=parent[i][y]
       if seen[aa]==y:g[f[aa]]=-1;f[aa]=-1;seen[aa]=-1
      left=newleft
     f[a]=b;g[b]=a;seen[a]=x
    emit(left,hi)
 ISOCACHE[ident]=hits;return hits

def recertify_null(parent,cipher,v):
 assert list(map(len,parent))==lengths(v)==list(map(len,cipher));assert parent!=cipher
 assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,cipher));assert all(a!=b for body in cipher for a,b in zip(body,body[1:]));assert sum(a!=b for a,b in zip(sum(parent,[]),sum(cipher,[])))>=30
 baseold=[x[1:]if v.get('keep0')else x for x in parent];basenew=[x[1:]if v.get('keep0')else x for x in cipher]
 for b,m in enumerate([24,24,24,5,9,5,20,20,20]):assert baseold[b][:m+1]==basenew[b][:m+1]
 total=0
 for original,changed,extended in [(baseold,basenew,False)]+([(parent,cipher,True)]if v.get('keep0')else[]):
  for i,j,a,z,b,w in discover_parent(original):
   total+=1;f={};g={}
   for x,y in zip(changed[i][a:z],changed[j][b:w]):assert f.setdefault(x,y)==y and g.setdefault(y,x)==x
   for q,t in [(i,a-1),(i,z),(j,b-1),(j,w)]:
    if 0<=t<len(original[q]):assert original[q][t]==changed[q][t]
   if extended:assert original[i][a:z]==changed[i][a:z]and original[j][b:w]==changed[j][b:w]
 if v.get('keep0'):assert all(a[0]==b[0]for a,b in zip(parent,cipher))
 return total

def verify_output(inp,out,rule,v):
 labels=inp['labels'];expected=sum(math.comb(27+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])),6)for r,m,o in labels);assert expected==out['total'];assert out['stats']['capped']or out['stats']['tested']==expected
 seen=set();textset=set();chars=0
 for h in out['hits']:
  if rule=='B2':assert bool(h['accepted_v3'])==independent_v3(h['plaintext']),'V3_RECOUNT_DISAGREEMENT'
  ident=(tuple(h['key']),tuple(h['advance']));assert ident not in seen;seen.add(ident);k=h['key'];adv=h['advance'];assert len(k)==8 and all(type(x)is int for x in k);assert len(adv)==len(v['groups'])and all(x in[0,1]for x in adv)
  if v['offsets']=='zero':assert not any(adv)
  if v['offsets']=='common':assert len(set(adv))==1
  route=ROUTES.index(tuple(sorted(range(6),key=lambda j:(k[j],j))));assert[route,k[6],k[7]]in labels
  assert all(0<=a<27 for a in k[:6]) and 1<=k[6]<83 and 0<=k[7]<83
  ct,depth=framed(h['plaintext'],k,rule,v,h['advance']);assert ct==inp['ciphertext'];textset.add(digest(h['plaintext']));chars+=sum(map(len,h['plaintext']))
 return dict(keys=len(seen),texts=len(textset),reencrypted_characters=chars,expected_words=expected)

def main():
 results=read(R/'GATE_RESULTS.json');gate=[];eye=[];totalchars=0;null_certificates=0;null_isomorphs=0
 for c in results['cells']:
  rule=c['rule'];v=V[c['variant']];ident=c['cell'];rows=[]
  for sr in read(R/f'GATE_SEAL950_{ident}.json')['outputs']:
   for field in ['input','answer','output']:assert sha(R/sr[field])==sr[field+'_sha256']
   inp=read(R/sr['input']);answer=read(R/sr['answer']);out=read(R/sr['output'])
   if sr['kind']=='NULL':null_isomorphs+=recertify_null(answer['parent'],inp['ciphertext'],v);null_certificates+=1
   verified=verify_output(inp,out,rule,v);totalchars+=verified['reencrypted_characters'];accept=sorted((h for h in out['hits']if h.get('accepted_v3',True)),key=lambda h:(h['key'],h['advance']));r=dict(kind=sr['kind'],keys=verified['keys'],capped=bool(out['stats']['capped']))
   if sr['kind']=='PLANT':
    truth=sum(answer['plaintext'],[]);selected=sum(accept[0]['plaintext'],[])if accept else[];correct=sum(a==b for a,b in zip(truth,selected));r.update(correct=correct,passed=bool(accept)and correct/len(truth)>=.98,exact=correct==len(truth))
   else:r['passed']=not r['keys']and not r['capped']
   rows.append(r)
  plants=[r for r in rows if r['kind']=='PLANT'];nulls=[r for r in rows if r['kind']=='NULL'];label='INCOMPLETE'if any(r['capped']for r in rows)else'NULL_ACCEPTS'if any(r['keys']for r in nulls)else'GATE_PASSES'if sum(r['passed']for r in plants)>=3 else'GATE_FAILS';assert label==c['label'];assert[r['correct']for r in plants]==c['plants_correct'];assert[r['keys']for r in nulls]==c['null_keys'];gate.append(dict(cell=ident,label=label,plants_passed=sum(r['passed']for r in plants),plants_exact=sum(r['exact']for r in plants),null_keys=[r['keys']for r in nulls]))
 if(R/'EYE_RESULTS.json').exists():
  for c in read(R/'EYE_RESULTS.json')['results']:
   v=V[c['variant']];rule=c['rule'];cases=[]
   for sr in c.get('outputs',[]):
    assert sha(R/sr['path'])==sr['sha256'];out=read(R/sr['path']);inp=read(G/f'eye/inputs/{sr["name"]}_SEARCH.json')
    if sr['kind']=='NULL':
     framed_raw=read(G/'eye/RAW_FRAMED.json');parent=framed_raw['keep0'if v.get('keep0')else'base'];null_isomorphs+=recertify_null(parent,inp['ciphertext'],v);null_certificates+=1
    verified=verify_output(inp,out,rule,v);totalchars+=verified['reencrypted_characters'];assert verified['keys']==sr['keys'];cases.append(dict(kind=sr['kind'],**verified))
   if c['label']=='EYE_EMPTY':assert len(cases)==5 and all(x['keys']==0 for x in cases[:4])and c['accepted_keys']==0
   eye.append(dict(cell=c['cell'],label=c['label'],cases=cases))
 pins=read(R/'PINS.json')['files'];assert all(sha(ROOT/p)==rec['sha256']for p,rec in pins.items())
 write(R/'RECOUNT.json',dict(label='PASS',gate_cells=gate,eye_cells=eye,reencrypted_characters=totalchars,unchanged_source_pins=len(pins),gate_case_count=sum(len(c['rows'])for c in results['cells']),all_output_hashes=True,independently_recertified_nulls=null_certificates,independently_checked_isomorphs=null_isomorphs,independent_python_deck_pull_reencryption=True,independent_B2_v3_acceptance=True,full_unknown_rank_counts_closed_form=True,scope='Recounts saved complete outputs and exact coverage. Finite reduced-domain controls support omission-freedom; no independent all-Eye exhaustive engine replay. Depth is an observed achievable-prefix lower bound, not a global maximum.'))
if __name__=='__main__':stage('stage6_independent_recount',main)
