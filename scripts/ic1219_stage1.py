"""Prospective public entrance-chart freeze, then synthetic separation proofs."""
from ic1219_models import *
from ic1219_sources import source_packet
COPIES=[(a,ALIGN[a],b,ALIGN[b],34) for group in (range(3),range(3,9)) for a,b in itertools.combinations(group,2)]
def freeze():
 clock('stage1_freeze');ds=designs();ledger=(ROOT/'notes/IDEAS.md').read_text();mp=(ROOT/'data/research-map.json').read_text();terms=['CYCLE41_42','CYCLE27_28_28','isomorphic','body-specific','body permutation','suffix atlas','41,42','27,28,28'];search=[]
 for term in terms:
  hits=[]
  for path,text in [('notes/IDEAS.md',ledger),('data/research-map.json',mp)]:
   for m in re.finditer(re.escape(term),text,re.I):hits.append(dict(path=path,context=text[max(0,m.start()-100):m.end()+160]))
  search.append(dict(term=term,hits=hits[:30],count=len(hits)))
 dump('NOVELTY1219',dict(search=search,scope='No claim that public permutations or copied-text inference are new; only two specified mixed-cycle entrance compositions are scoped new against the ledger/map. Others are extensions.'))
 f=dict(name='ISOCOPY1219',utc=utc(),hosts=ds,plants_before_freeze=0,Eye_parses_before_freeze=0,base_pins=pin(R/'PINS1219.json'),encoder=pin(ROOT/'scripts/ic1219_models.py'),sources=pin(R/'SOURCES1219.json'),admission=pin(ROOT/'results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json'),proof_seed=1219100000,proof_n_each=200,extra_bits_exact='All charts are completely public:1 choice=log2(1)=0 added mechanical bits. Inherited16orientations=4bits unchanged. No new naming/key freedom.',copy_proof='At equal copied offset, identical plaintext plus common memory/clock reset gives the same parent physical site z. New outputs are sigma(T_a(z)),sigma(T_b(z)), related by sigma o T_b o inverse(T_a) o inverse(sigma), a fixed bijection independent of offset. Relative charts are derangements on83sites for every within-group body pair, so every paired position differs. This proves isomorphic and nonidentical for every legal key and plaintext, beyond200checks.',chart_definitions=dict(SHIFT='z+(b+1) mod83',SQUARE='z+(b+1)^2 mod83',REFLECT='-z+(b+1) mod83',TRIANGLE='z+(b+1)(b+2)/2 mod83',CYCLE41_42='Power b+1 of disjoint cycles [0..40],[41..82]',CYCLE27_28_28='Power b+1 of disjoint cycles [0..26],[27..54],[55..82]'),selection='Retain at most3 admitted: Eye SURVIVES first, UNKNOWN next, REJECTS last; then fewest extra bits; then frozen design order. Do not change based on plant recovery.',root='NEW implementation: unary occupied-image inverse naming, Hall matching, copied-core partial bijection and exact design-predicted conjugate maps; redteam unmodified1216BUTTERFLY/SADDLE againstROOT1216 first. Sound relaxations only; no decoder call on unmodified hosts.',stages='Stage2 disclosed Eye/8parent screen only after freeze pushed. Stage3 exact controls/pilots. Stage4 own gate freeze before fresh4+4; powered requires two exact plants and nullUNSAT. One3600s Eye R perPASS afterFREEZE1219; stage5 one1800s legality Eye and2parents for admitted/unretained. Synthetic fitting only.')
 dump('ISOCOPY1219',f);checkpoint('stage1 freeze six public isomorphic-copy entrance designs')
def proofs():
 clock('stage1_proofs');assert subprocess.check_output(['git','show','origin/main:results/isocopy_1219_20261109/ISOCOPY1219.json'])==(R/'ISOCOPY1219.json').read_bytes();ds=read(R/'ISOCOPY1219.json')['hosts'];rows=[];books=read(R/'SOURCES1219.json')['books']
 for d in ds:
  n=0
  for j in range(200):
   lang=('EN','FI')[j%2];book=next(x['book'] for x in books if x['language']==lang and x['role']=='panel');pt,_=source_packet(lang,1219100000+j,book=book);k,s=draw(1219110000+j,d);ct=encode(d,k,s,pt);assert replay(d,k,s,pt)==ct
   for a,t,b,u,ln in COPIES:
    left=ct[a][t:t+ln];right=ct[b][u:u+ln];assert pattern(left)==pattern(right) and all(x!=y for x,y in zip(left,right))
   n+=1
  # Fixed physical-key witness, no claim that a single output separates all keys.
  witnesses=[];pt=[[0]*n for n in L];base=next(x for x in read(ROOT/'results/atlascarry_1217_20261109/HYBRIDS1217.json')['hosts'] if x['name']==d['parent'])
  for other in [base]+[x for x in ds if x['name']!=d['name']]:
   found=None
   for k in range(16):
    for b in range(9):
     for off in range(34):
      t=ALIGN[b]+off
      for a in range(27):
       z=physical(d,k,b,t,0,a);w=physical(other,k,b,t,0,a)
       if z!=w:found=dict(against=other['name'],key=k,sigma='identity',body=b,cell=t,state=0,letter=a,own=z,other=w,kind='Exact conditional transition witness; reachable state0 from all-space or letter0 preceding reset.');break
      if found:break
     if found:break
    if found:break
   assert found,(d,other);witnesses.append(found)
  rows.append(dict(name=d['name'],plants=n,pairs_per_plant=18,all_isomorphic=True,all_paired_glyphs_nonidentical=True,separation=witnesses));print('PROOF',d['name'],n,flush=True)
 dump('PROOFS1219',dict(utc=utc(),rows=rows,cells=6*200*1027,scope='Universal algebraic copy proof plus200fresh natural synthetic plants per design; separation witnesses compare exact named transition systems, not broad family disjointness.'))
 with (ROOT/'notes/ISOCOPY_20261109.md').open('a') as f:f.write('\nStage1 freezes six designs (two scoped new mixed-cycle compositions, four extensions), all with zero extra mechanical bits. At each copied entrance the new chart is selected and persists through the suffix; inherited state/clock reset, atlas, stencil, framing and S2 plaintext ties remain. The fixed glyph map is sigma T_b T_a^-1 sigma^-1. PROOFS1219 records200fresh plants per design and exact transition witnesses against parent and all other designs.\n')
 checkpoint('stage1 six designs copy proofs and separating witnesses')
if __name__=='__main__':globals()[sys.argv[1]]()
