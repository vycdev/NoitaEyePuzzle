"""Exact projected natural-window join search for the admitted rotor puzzle."""
from em1133_core import *
from em1133_source import base_source,natural_fives
import urllib.request,unicodedata
# Read the old public fetch function definition only; no old module side effects.
defs(ROOT/'scripts/m94_1131_language.py',{'fetch_book'},globals())
def prepare_sources(phase,slot,need=2):
 res=read(R/'RESERVATIONS1133.json');inv=read(G/'freshness_inventory.json');prior=set(inv['ids']);hashes=set(inv['hashes']);rows=[];bad=[]
 for bid in res['reserved_ids'][slot:slot+60]:
  clock('source_preflight_before',phase=phase,book=bid);assert bid not in prior
  try:
   book=fetch_book(bid);assert not {book['raw']['sha256'],book['normalized']['sha256'],book['collapsed_sha256'],book['normalized_newline_sha256']}&hashes,'Prior hash collision';rows.append(book)
  except Exception as e:bad.append(dict(book=bid,error=repr(e)))
  write(R/f'{phase}_SOURCES1133.json',dict(books=rows,rejected=bad,used_ids=[b['book'] for b in rows],freshness='No ID/hash collision in audited accessible committed metadata. Missing/protected namespaces do not grant freshness assurance. Sources selected by title/language/length/format/hash, before any join outcome.'))
  if len(rows)==need:break
 assert len(rows)==need,'Public pre-reserved eligible source pool exhausted';res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in rows});write(R/'RESERVATIONS1133.json',res);return rows

def relative(words,prev,k,ss):
 words=np.asarray(words,dtype=np.int64);N=len(words);r=np.zeros((N,27),dtype=np.int64);p=np.full(N,prev,dtype=np.int64);emit=[];j=np.arange(27)[None,:];idx=np.arange(N)
 for d in range(5):
  a=words[:,d];emit.append(r[idx,a].copy());inc=np.where(j==a[:,None],1,1+(j+1)*(p[:,None]+1)+(a[:,None]+1)**2+k*j);r=(r+inc)%ss;p=a
 return np.array(emit).T,r

def projected_construct(k,seed,corpus,cap=120):
 tick=time.monotonic();model='EDGE_ROTORS';pt,prov=base_source(corpus,seed);domain=natural_fives(corpus);words=np.array([w for w,pos in domain],dtype=np.int64);ss=np.array(sizes(model));off=np.array([sum(ss[:a]) for a in range(27)]);N=len(words);idx=np.arange(N)
 cy,tr=encode(model,[k,1,0],pt,trace=True);left=cy[0];r24=np.array(tr[0][24][0]);r29=np.array(tr[0][29][0]);r32=np.array(tr[0][32][0]);r37=np.array(tr[0][37][0]);ph1,d1=relative(words,pt[1][23],k,ss);ph2,d2=relative(words,pt[0][31],k,ss)
 outputs=off[words]+(r24[words]+ph1)%ss[words];ok=np.all(outputs[:,:4]!=np.array(left[24:28]),axis=1)&(outputs[:,4]==left[28]);ok&=(words[:,0]!=pt[2][24]);dr=(r24+d1-r29)%ss
 needed=sorted(set(pt[0][29:32]));ok&=np.all(dr[:,needed]==0,axis=1);first=np.flatnonzero(ok);pairs=0;winner=None
 # Frozen seeded complete traversal. No natural-window random redraw.
 order=list(first);random.Random(seed).shuffle(order)
 suffix=sorted(set(pt[0][37:49]));target2=np.array(left[32:37])
 for wi in order:
  if time.monotonic()-tick>cap:return None,dict(status='CAPPED',cap=cap,seconds=time.monotonic()-tick,first_candidates=len(first),second_domains_tested=pairs,domain=N,seed=seed)
  entry=(r32+dr[wi])%ss;outputs=off[words]+(entry[words]+ph2)%ss[words];good=np.all(outputs[:,:4]!=target2[:4],axis=1)&(outputs[:,4]==target2[4]);end=(entry+d2-r37)%ss;good&=np.all(end[:,suffix]==0,axis=1);pairs+=N
  choices=np.flatnonzero(good)
  if len(choices):winner=(int(wi),int(choices[0]));break
 if winner is None:return None,dict(status='FINITE_PROJECTED_NATURAL_EMPTY',domain=N,first_candidates=len(first),second_pair_checks=pairs,all_candidates_exhausted=True,seed=seed,seconds=time.monotonic()-tick,scope='Only this frozen base source and its two five-gram substitutions, without a full-state rejoin requirement.')
 for start,wi in zip([24,32],winner):
  pt[1][start:start+5]=list(map(int,words[wi]));prov['windows'].append(dict(body=1,start=start,length=5,offset=domain[wi][1],bridge=True))
 out=literal2(model,[k,1,0],pt);assert out==encode(model,[k,1,0],pt);assert [a==b for a,b in zip(out[0][:49],out[1][:49])]==MASK;assert all(lcp(out[i],out[j])==f for i,j,f in TREE)
 assert all(pt[w['body']][w['start']:w['start']+w['length']]==[ALPH.index(c) for c in corpus[w['offset']:w['offset']+w['length']]] for w in prov['windows'])
 prov.update(status='PROJECTED_NATURAL_WITNESS',domain=N,first_candidates=len(first),second_pair_checks=pairs,winner=list(winner),seconds=time.monotonic()-tick,required_full_state_rejoin=False,seed=seed)
 return pt,prov

def controls():
 # Before fresh source applications: compare the affine phase transform
 # with independent literal paths for12reduced word domains, including all
 # candidate pairs. This is a projected bridge kernel audit.
 rng=random.Random(1133100010);rows=[]
 for i in range(12):
  k=i%4;words=np.array([list(w) for w in itertools.product([0,1],repeat=5)]);ss=np.array(sizes('EDGE_ROTORS'));prev=i%27;ph,delta=relative(words,prev,k,ss)
  prefix=[rng.randrange(27) for _ in range(3)]+[prev];_,tr=encode('EDGE_ROTORS',[k,1,0],[prefix],trace=True);entry=np.array(tr[0][-1][0]);off=np.array([sum(ss[:a]) for a in range(27)])
  for wi,w in enumerate(words):
   lit=literal2('EDGE_ROTORS',[k,1,0],[prefix+list(map(int,w))])[0][-5:];assert lit==list(off[w]+(entry[w]+ph[wi])%ss[w]);_,tr2=encode('EDGE_ROTORS',[k,1,0],[prefix+list(map(int,w))],trace=True);assert tuple((entry+delta[wi])%ss)==tr2[0][-1][0]
  # All32*32projected pair masks agree with the literal finite domain.
  fast=[list(off[w]+(entry[w]+ph[wi])%ss[w]) for wi,w in enumerate(words)];lit=[literal2('EDGE_ROTORS',[k,1,0],[prefix+list(map(int,w))])[0][-5:] for w in words]
  assert all([a==b for a,b in zip(x,y)]==[a==b for a,b in zip(lit[u],lit[v])] for u,x in enumerate(fast) for v,y in enumerate(fast));rows.append(dict(case=i,words=32,pairs=1024,passed=True))
 write(R/'PROJECTED_JOIN_CONTROLS1133.json',dict(cases=rows,disagreements=0))

def main():
 clock('stage2_natural_before');assert (R/'MASKSAT1133.json').exists();controls()
 write(R/'NATURAL_PROTOCOL1133.json',dict(before_source_fetch=True,model='EDGE_ROTORS',source_pool='RESERVATIONS1133 IDs slots0:60; first2eligible English prose, independent title/language/size/format/hash preflight',normalized_characters=25000,seeds=[1133100000,1133100001],mechanical_settings=[0,1,2,3],source_law='base_source1131 layout; exact distinct natural five-grams at24:29and32:37, every first-bridge candidate and second domain exhausted unless cap. Require only the projected mask/forks. No full-state rejoin.',cap_per_base_k_seconds=120,corpus_redraw=False))
 checkpoint('stage2 freeze projected natural-window search before fresh prose')
 books=prepare_sources('NATURAL',0);rows=[]
 for case,book in enumerate(books):
  corpus=(ROOT/book['normalized']['path']).read_text()[:25000]
  for k in range(4):
   pt,prov=projected_construct(k,1133100000+case,corpus);r=dict(case=case,k=k,book=book['book'],status=prov['status'],provenance=prov)
   if pt is not None:
    p=G/f'answers/natural_{case}_{k}.json';write(p,dict(model='EDGE_ROTORS',key=[k,1,0],plaintext=pt,ciphertext=encode('EDGE_ROTORS',[k,1,0],pt),provenance=prov));r['witness']=pin(p)
   rows.append(r);print('NATURAL',case,k,prov['status'],flush=True)
 write(R/'NATURAL1133.json',dict(rows=rows,exists=any(r['status']=='PROJECTED_NATURAL_WITNESS' for r in rows),Eye_reads=0));clock('stage2_complete');checkpoint('stage2 projected natural joins and finite search receipts')
if __name__=='__main__':main()
