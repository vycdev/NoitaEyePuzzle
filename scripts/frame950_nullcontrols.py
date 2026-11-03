from frame950_parents import *
def main():
 rows=[]
 for vi,v in enumerate(VARIANTS):
  if v.get('same'):continue
  seed=950099150+vi*100;parent=standin(seed,v);rng=random.Random(seed+1);off=int(v.get('keep0',False));cycle=rng.sample(range(83),12);seq=[cycle[i%12]for i in range(32)];perm=list(range(83));rng.shuffle(perm);mapped=[perm[x]for x in seq]
  for b,s,values in [(0,40+off,seq),(1,50+off,mapped)]:
   # Keep the synthetic block and adjust adjacent free faces only if required.
   parent[b][s:s+32]=values
   if parent[b][s-1]==values[0]:parent[b][s-1]=next(c for c in range(83)if c not in(values[0],parent[b][s-2]))
   if parent[b][s+32]==values[-1]:parent[b][s+32]=next(c for c in range(83)if c not in(values[-1],parent[b][s+33]))
  out,cert=structural(parent,seed+2,v);assert cert['isomorphs']>=1;assert cert['changed']>=30
  rows.append(dict(variant=v['id'],parent_seed=seed,**cert));write(G/f'nullcontrols/{v["id"]}.json',dict(parent=parent,ciphertext=out,certificate=cert))
 from frame950_v3 import accepted
 from frame950_sources import natural,BIDS
 samples=[]
 for j,b in enumerate(BIDS):
  pt,prov=natural(b,950099800+j,V['K0']);samples.append(dict(book=b,v3_acceptance=accepted(pt),characters=sum(map(len,pt))))
 write(R/'NULL_CONTROLS.json',dict(label='PASS',rows=rows,explicit_synthetic_rich_isomorph_blocks=True,all_framed_blocks_certified=True,v3_smoke=samples,v3_pins={str(p.relative_to(ROOT)):sha(p)for p in(G/'v3').glob('*')if p.is_file()},scope='K0 detector extends to original c0; newly detected full-framed blocks/borders held literally fixed in addition to unchanged base kernel. Before all gates; no selection by solver.'))
if __name__=='__main__':stage('stage2_null_extension_controls',main)
