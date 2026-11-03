"""Independent saved-output recount; no engine/generator/gate imports."""
from naming951_common import *
from naming951_model import physical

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


def recertify(parent,ct,cert):
 assert list(map(len,parent))==list(map(len,ct))==L
 assert digest(parent)==cert['parent_sha256'];changed=sum(x!=y for x,y in zip(sum(parent,[]),sum(ct,[])));assert changed==cert['changed']and changed>=30
 assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,ct));assert all(x!=y for b in ct for x,y in zip(b,b[1:]))
 for b,n in enumerate([24,24,24,5,9,5,20,20,20]):assert parent[b][:n+1]==ct[b][:n+1]
 hits=discover_parent(parent);assert len(hits)==cert['isomorphs'],(len(hits),cert['isomorphs'])
 for i,j,a,z,b,w in hits:
  f={};g={}
  for x,y in zip(ct[i][a:z],ct[j][b:w]):assert f.setdefault(x,y)==y and g.setdefault(y,x)==x
  for q,t in [(i,a-1),(i,z),(j,b-1),(j,w)]:
   if 0<=t<L[q]:assert parent[q][t]==ct[q][t]
 return len(hits)

def closed_count(route,fixed,domain):
 ds=[0]
 for i in range(1,6):ds.append(ds[-1]+int(route[i-1]>route[i]))
 M=domain-1-ds[-1]
 if M<0:return 0
 supplied=[i for i,j in enumerate(route)if fixed[j]>=0]
 if not supplied:return math.comb(M+6,6)
 assert len(supplied)==1 and fixed[0]>=0
 d=supplied[0];v=fixed[route[d]]-ds[d]
 return math.comb(v+d,d)*math.comb(M-v+5-d,5-d)if 0<=v<=M else 0

def verify(ct,out,rule,family,fixed=None,domain=27):
 fixed=fixed or[-1]*6;menu={tuple(n['parameter']):n['map']for n in read(G/f'menu_{family}.json')};total=0;fulltotal=0;seen=set();chars=0
 for row in out['census']:
  assert tuple(row['parameter'])in menu;assert row['routes']==sorted(set(row['routes']))
  count=sum(closed_count(ROUTES[r],fixed,domain)for r in row['routes']);assert count==row['total'];total+=count;fulltotal+=sum(closed_count(ROUTES[r],[-1]*6,domain)for r in row['routes'])
 assert total==out['total']and fulltotal==out['fulltotal'];assert out['capped']or out['covered']==total
 for h in out['hits']:
  ident=(tuple(h['parameter']),tuple(h['word']));assert ident not in seen;seen.add(ident);assert menu[tuple(h['parameter'])]==h['map'];assert sorted(h['map'])==list(range(83))and nonaffine(h['map']);assert all(type(a)is int and 0<=a<domain for a in h['word'])
  for j,x in enumerate(fixed):assert x<0 or h['word'][j]==x
  canonical,ds=physical(27,rule,h['plaintext'],h['word']+[1,0]);assert [[h['map'][x]for x in b]for b in canonical]==ct;chars+=1027
  if rule=='B2'and'accepted_v3'in h:assert h['accepted_v3']==independent_v3(h['plaintext'])
 return dict(keys=len(seen),characters=chars,total=total,fulltotal=fulltotal)

def main():
 clock('stage5_recount_inputs');chars=0;certs=0;isos=0;rank_outputs=0;gate=[];eye=[];power=[]
 for c in read(R/'POWER_PILOT.json')['rows']:
  cases=[]
  for sr in c['cases']:
   assert sha(R/sr['path'])==sr['sha256'];packet=read(R/sr['path']);ct=packet['ciphertext'];ans=packet['answer'];out=packet['result']
   if sr['kind']=='NULL':isos+=recertify(ans['parent'],ct,ans['certificate']);certs+=1
   if out['status']=='LEGAL':
    w=out['word'];q=out['q'];route=[p for j in sorted(range(6),key=lambda j:(w[j],j))for p in range(j,83,6)];h=[-1]*83
    for label,site in enumerate(q):h[route[site]]=label
    canonical,_=physical(27,c['rule'],out['plaintext'],w+[1,0]);assert [[h[x]for x in b]for b in canonical]==ct;chars+=1027
   cases.append(out['status'])
  kept=sum(x!='EMPTY'for x in cases[:4]);rejected=sum(x=='EMPTY'for x in cases[4:]);label='DISCRIMINATING'if kept==4 and rejected>=3 else'NAMING_FREE_TOO_LOOSE';assert label==c['label']and kept==c['truth_kept']and rejected==c['nulls_rejected'];power.append(dict(rule=c['rule'],label=label,truth_kept=kept,nulls_rejected=rejected))
 for cell in read(R/'COST.json')['rows']:
  for sr in cell['cases']:
   assert sha(R/sr['output'])==sr['sha256'];p=read(R/sr['output']);ans=p['answer'];out=p['result']
   # Null pilot uses the plant's supplied coordinate, recovered from PLANT packet only as domain metadata.
   plantpath=G/f'cost/{cell["rule"]}_{cell["family"]}_PLANT.json';w=read(plantpath)['answer']['word'];vr=verify(p['ciphertext'],out,cell['rule'],cell['family'],fixed=[w[0]]+[-1]*5);rank_outputs+=1;chars+=vr['characters']
   if sr['kind']=='NULL':isos+=recertify(ans['parent'],p['ciphertext'],ans['certificate']);certs+=1
 seals=read(R/'GATE_SEAL.json')['outputs'];grades=read(R/'GATE_RESULTS.json');rows=[]
 for sr in seals:
  for field in ['input','answer','output']:assert sha(R/sr[field])==sr[field+'_sha256']
  inp=read(R/sr['input']);ans=read(R/sr['answer']);out=read(R/sr['output']);vr=verify(inp['ciphertext'],out,sr['rule'],sr['family']);rank_outputs+=1;chars+=vr['characters']
  if sr['kind']=='NULL':isos+=recertify(ans['parent'],inp['ciphertext'],ans['certificate']);certs+=1
  choices=sorted([h for h in out['hits']if h.get('accepted_v3',True)],key=lambda h:(h['parameter'],h['word']));texts={digest(h['plaintext'])for h in out['hits']};r=dict(cell=sr['cell'],kind=sr['kind'],keys=vr['keys'],capped=out['capped'])
  if sr['kind']=='PLANT':
   correct=sum(a==b for a,b in zip(sum(choices[0]['plaintext'],[]),sum(ans['plaintext'],[])))if choices else 0;exact=correct==1027;r.update(correct=correct,exact=exact,passed=bool(choices)and correct>=1007 and(len(texts)>1 or exact))
  else:r['passed']=not out['hits']and not out['capped']
  rows.append(r)
 for c in grades['cells']:
  rr=[x for x in rows if x['cell']==c['cell']];pp=[x for x in rr if x['kind']=='PLANT'];nn=[x for x in rr if x['kind']=='NULL'];success=sum(x['passed']for x in pp);label='INCOMPLETE'if any(x['capped']for x in rr)else'NULL_ACCEPTS'if any(x['keys']for x in nn)else'GATE_PASSES'if success>=3 else'GATE_FAILS';assert label==c['label']and[x['correct']for x in pp]==c['correct'];gate.append(dict(cell=c['cell'],label=label,plants_passed=success,plants_exact=sum(x['exact']for x in pp),null_keys=[x['keys']for x in nn]))
 eyedata=read(R/'EYE_RESULTS.json')
 for c in eyedata['results']:
  rr=[]
  for sr in c.get('outputs',[]):
   assert sha(R/sr['path'])==sr['sha256'];out=read(R/sr['path']);parent=read(G/'eye/BASE.json')['ciphertext']
   if sr['kind']=='NULL':
    p=read(G/f'eye/inputs/{c["cell"]}_NULL{sr["index"]}.json');ct=p['ciphertext'];isos+=recertify(parent,ct,p['certificate']);certs+=1
   else:ct=parent
   vr=verify(ct,out,c['rule'],c['family']);rank_outputs+=1;chars+=vr['characters'];assert vr['keys']==sr['keys'];rr.append(dict(kind=sr['kind'],**vr))
  if c['label']=='EYE_EMPTY':assert len(rr)==5 and all(x['keys']==0 for x in rr)
  eye.append(dict(cell=c['cell'],label=c['label'],cases=rr))
 pins=read(R/'PINS.json')['files'];assert all(sha(ROOT/p)==rec['sha256']for p,rec in pins.items())
 inv=read(R/'INVARIANTS.json');assert len(inv['rules'])==6 and all(x['encryptions']>=20000 and x['violations']==0 for x in inv['rules'])
 write(R/'RECOUNT.json',dict(label='PASS',gate_cells=gate,eye_cells=eye,power=power,reencrypted_characters=chars,independently_recertified_nulls=certs,independently_checked_isomorphs=isos,rank_outputs=rank_outputs,unchanged_source_pins=len(pins),all_output_hashes=True,closed_form_full_and_supplied_rank_counts=True,independent_python_deck_pull=True,independent_B2_v3=True,raw_reads=eyedata['raw_reads'],scope='Saved output re-encryption and counts; reduced tuple exactness supports the adapted engine. No independent exhaustive full-Eye replay. Observed joint-search prefixes are lower bounds on individual maxima.'))
if __name__=='__main__':stage('stage5_independent_recount',main)
