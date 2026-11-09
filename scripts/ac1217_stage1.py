"""Freeze letter-memory hybrids and exact encoder separation certificates."""
from ac1217_models import *
def old_namespace():
 ns=globals().copy();defs(ROOT/'scripts/m108_1216_models.py',{'cls','context','advance','before','emit','encode'},ns);return ns
def main():
 clock('stage1_start');disk('stage1');assert read(R/'STAGE0_1217.json')['status']=='PASS';ds=designs();old=old_namespace();proofs=[]
 # Fixed deterministic separating inputs are algebraic encoder tests, not corpus plants.
 for j,d in enumerate(ds):
  others=[(h['name'],h,encode)for h in ds if h['name']!=d['name']]
  original=next(h for h in read(ROOT/'results/marathon108_1216_20261109/HOSTS1216.json')['hosts']if h['index']==d['index'])
  others.append((original['name'],original,old['encode']))
  for name,h,enc in others:
   found=None
   for probe in range(100):
    # Probe0..99 is a public finite arithmetic word, no sampled natural source.
    pt=[[(a*a+(probe+1)*a+probe//3+(a//(probe%5+1)))%27 for a in range(80)]]
    candidate=encode(d,0,list(range(83)),pt);pat=pattern(candidate[0]);fail=[]
    for k in range(16):
     other=enc(h,k,list(range(83)),pt)
     if pattern(other[0])==pat:fail.append(k)
    if not fail:
     pairs=[]
     for k in range(16):
      other=enc(h,k,list(range(83)),pt)[0]
      pair=next((a,b)for a in range(80)for b in range(a+1,80)if(candidate[0][a]==candidate[0][b])!=(other[a]==other[b]))
      pairs.append(dict(other_orientation=k,cells=list(pair),hybrid_equal=candidate[0][pair[0]]==candidate[0][pair[1]],other_equal=other[pair[0]]==other[pair[1]]))
     found=dict(hybrid=d['name'],against=name,hybrid_orientation=0,probe=probe,plaintext=pt[0],witnesses=pairs,scope='Same named plaintext; equality-pattern difference for every other orientation and every shared injective naming. Not a disjoint ciphertext-language theorem.');break
   assert found is not None,('NO_SEPARATOR',d['name'],name);proofs.append(found)
 # Old AF CARRY has forced inequality at these copied-core cells for all legal keys.
 oldc=read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json')['model'];assert oldc['body_offsets'][5]==[0]and oldc['body_offsets'][6]==[0]
 def chart(b,z):
  e=2*b+1
  while math.gcd(e,82)!=1:e+=1
  return(pow((z+3*b)%83,e,83)+b*b)%83
 assert all(chart(5,z)!=chart(6,z)for z in range(83))
 for d in ds:
  pt=[[0]*n for n in L];ct=encode(d,0,list(range(83)),pt);assert ct[5][ALIGN[5]+1]==ct[6][ALIGN[6]+1]
 ledger=(ROOT/'notes/IDEAS.md').read_text();mp=(ROOT/'data/research-map.json').read_text();terms=['BILINEAR9','SKEW9','p+2*r+p*r','p+2*r+r*r'];novel={t:dict(ledger_hits=ledger.count(t),map_hits=mp.count(t))for t in terms};assert all(x['ledger_hits']==x['map_hits']==0 for x in novel.values())
 dump('SEPARATION1217',dict(rows=proofs,old_CARRY=dict(cells=[[5,55],[6,57]],old_all83_raw_sites_unequal=True,hybrid_equal=True,proof='Constant named text has same prior letter, same local clock1 and zero fixed offsets for old bodies5/6. Old charts differ at every raw site; all new atlases use the identical local1 image with identical letter memory. Injective naming preserves equality/inequality.',old_freeze=pin(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json')),novelty=novel,novelty_scope='Two exact residue-pair context polynomials on frozen atlases are new in the checked index; finite-memory and bilinear-feedback primitives already occur in IM16 and feedback notes, so no broad novelty claim.'))
 freeze=dict(name='HYBRIDS1217',utc=utc(),hosts=ds,proposals=len(ds),new_laws=2,extra_bits_each=0,retention='At most3 admitted hybrids: EyeSURVIVES first, then fewer extra mechanical bits, then proposal order. If all admitted EyeREJECTS, retain none and go Stage5.',admission=pin(ROOT/'results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json'),separation=pin(R/'SEPARATION1217.json'),source=pin(R/'SOURCES1217.json'),no_plants_generated=True,Eye_parsed=False,qualification='Full independent ternary tau for27letters costs27log2(3)=42.7939875bits and violates20extra-bit ceiling. Plain CARRY here is previous-letter memory with fixed public tau[a]=a mod3; it is an explicitly restricted CARRY extension, not the old full fitted-table family.',root_exposure='Stage2 disclosed design selection on framed Eye plus eight sealed1209parents, not held-out evidence. Stage4 recovery only after fresh owner gate. Stage5 exact legality separately authorized by owner prompt.')
 dump('HYBRIDS1217',freeze)
 with(ROOT/'notes/ATLASCARRY_20261109.md').open('a')as f:f.write('\nStage1 freezes seven hybrids: plain fixed-table CARRY on five different admitted Eye-surviving1216atlases, plus two scoped new two-letter residue laws. Every hybrid pays4orientation bits, zero extra bits, and83! naming. Exact equality-pattern separators cover every other orientation against each other and its unmodified parent. A universal chart inequality separates old-host CARRY. Full fitted27-entry tau is explicitly excluded by the20bit ceiling.\n')
 checkpoint('stage1 seven hybrid hosts and exact separation freeze')
if __name__=='__main__':main()
