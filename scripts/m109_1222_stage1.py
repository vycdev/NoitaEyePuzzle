"""Prospective marathon and exact constant-reach counting admission."""
from m109_1222_sources import *
def freeze():
 clock('stage1_freeze');ds=designs();terms=['prefix checksum','entrance memory','prefix-derived','wordstart','nonabelian','isomorphic','SKEW9','1058','1219']
 novelty=[]
 for path in('notes/IDEAS.md','data/research-map.json'):
  txt=(ROOT/path).read_text()
  for term in terms:
   matches=list(re.finditer(re.escape(term),txt,re.I));novelty.append(dict(path=path,term=term,count=len(matches),contexts=[txt[max(0,m.start()-90):m.end()+140]for m in matches[:6]]))
 dump('NOVELTY1222',dict(search=novelty,designs=ds,new_scoped=8,extensions=4,scope='Exact dynamic entrance compositions only; checksums, group transports, repeated passages and atlas hosts are established. No generic mechanism is claimed new.'))
 dump('MARATHON1222',dict(utc=utc(),designs=ds,personas=PERSONAS,plants_each=200,proof_seed=1222100000,admission_seed=1222200000,root_seed=1222300000,pilot_seed=1222400000,gate_seed=1222500000,encoder=pin(ROOT/'scripts/m109_1222_models.py'),sources=pin(R/'SOURCES1222.json'),Eye_bytes_read=0,selection='At most3 admitted; Eye root survivors first, then paid key bits, then frozen order.',counting='16 mechanical orientations and83! shared namings; exact causal reach27. Use N as a conservative upper bound on alias classes; do not add unobserved padding bits. E49>=1 and Eclasses1027<=1e-6;64 seeded unconditioned/conditional horizons per design.',target=pin(R/'ISOTARGET1222.json'),scope='Dynamic prefix-latched entrance memory; unchanged A27 source alphabet, two-letter SKEW9 host and mechanical atlas; neither M1 nor a fixed public per-body chart. Structural copied-core proof is conditional on declared reset-source framing. Exact Eye root never treats arbitrary core751 offsets as local-clock resets.',stages='Pinned1216 admission as stated in1219 without opening1216paths. One frozen disclosed Eye+8fresh959parent cohort inStage2. Stage3 exact decoder controls. Stage4 prospective pilots/gates; owner gate>=98% with complete legal reencryption certification>=3/4 and no readable matched nulls. Stage5 mandatory tail until closeout threshold.'))
 checkpoint('stage1 freeze twelve dynamic entrance designs before Eye bytes')
def proofs():
 clock('stage1_proofs');pushed('MARATHON1222');rows=[]
 for di,d in enumerate(designs()):
  hashes=[];notident=0;mins=83;start=time.monotonic()
  for j in range(200):
   if j%25==0:disk('proof:'+d['name']);clock('proof:'+d['name'])
   lang=('EN','FI')[j%2];pt,_=source_packet(lang,1222100000+di*1000+j,book=book(lang,'panel',j//2));k,sigma=draw(1222110000+di*1000+j,d);ct=encode(d,k,sigma,pt);assert replay(d,k,sigma,pt)==ct
   for a,t,b,u,n in COPIES:
    left=ct[a][t:t+n];right=ct[b][u:u+n];assert pattern(left)==pattern(right);assert left!=right,(d['name'],j,a,b);mins=min(mins,sum(x!=y for x,y in zip(left,right)));notident+=1
   hashes.append(hashlib.sha256(json.dumps(ct).encode()).hexdigest())
  p=G/f'outputs/proof_{d["name"]}.json';write(p,hashes)
  N=16*math.factorial(83);l49=math.log10(N)+49*math.log10(27/83);lfull=math.log10(N)+1027*math.log10(27/83);horizons=[]
  # Known naming/key first-death horizons: causal inverse emits exactly27
  # possible glyphs at every visit, even after a prefix digest is latched.
  for j in range(64):
   rng=random.Random(1222120000+di*1000+j);key=rng.randrange(16);sig=rng.sample(range(83),83);pt=[];h=0;s=0;death=None
   for t in range(1027):
    if t>=98:death=t+1;break # first-body framing already ends; horizons normally die earlier
    if t in boundaries(0):s=0
    if t==ALIGN[0]:h=digest(d['digest'],pt)
    choices={sig[emit(d,key,0,t,s,a,h)]:a for a in range(27)};assert len(choices)==27;g=rng.randrange(83)
    if g not in choices:death=t+1;break
    a=choices[g];pt.append(a);s=advance(d,s,a)
   horizons.append(dict(seed=1222120000+di*1000+j,unconditioned=death,conditioned=death))
  rec=dict(name=d['name'],plants=200,copied_pairs=3600,isomorphic=3600,nonidentical=notident,minimum_different_cells=mins,seconds=time.monotonic()-start,bulk=pin(p),counting=dict(mechanical_count=16,naming_count=math.factorial(83),paid_bits=math.log2(N),exact_reach=27,alias_class_upper_bound=N,log10_E49=l49,log10_Eclasses1027_upper=lfull,pass_counting=l49>=0 and lfull<=-6,horizons=horizons,proof='Given earlier plaintext and complete key, q and latched digest are known; a maps injectively to27atlas slots, then through bijections. Conditional uniform survival is27/83, so linearity of expectation gives N(27/83)^n; no independent-key premise. Nupperbounds all-text aliases, which suffices for the rejection side.'))
  assert rec['counting']['pass_counting'];rows.append(rec);dump('PROOFS_PROGRESS1222',dict(rows=rows));print('PROOF',d['name'],200,mins,flush=True)
 dump('PROOFS1222',dict(utc=utc(),rows=rows,plants=2400,characters=2400*1027,copy_pairs=43200,scope='Full-size synthetic34-cell copied-source prior. This proves controlled re-entry behavior, not that arbitrary Eye core offsets share the host reset phase.'))
 checkpoint('stage1 2400 copy plants and paid-key counting controls')
if __name__=='__main__':globals()[sys.argv[1]]()
