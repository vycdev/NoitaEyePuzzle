from sp1083_source import *
def main():
 clock('source_controls_before');rows=[]
 for m in ['CYL7','MATRIX9']:
  ins=read(ROOT/f'results/marathon85_1079_20261105/{m}_free_pilot_INPUT_SEAL1079.json');books=read(ROOT/f'results/marathon85_1079_20261105/{m}_free_pilot_SOURCE1079.json')['books']
  for c,b in zip(ins['cases'],books):
   ans=read(ROOT/c['answer']['path']);q=ans['key'];old=ans['plaintext'];seed=c['seed'];corpus=(ROOT/b['normalized']['path']).read_text();new,prov=source_join(table(m),q,seed,corpus);assert new==old;rows.append(dict(machine=m,i=c['i'],seed=seed,plaintext_and_join_exact=True))
 wide=[]
 for kind in ['FI29','EN32']:
  A=len(ALPHABETS[kind]);rng=random.Random(1083000300+A)
  for m in ['CYL7','MATRIX9']+[f'P{k}'for k in range(5,13)]:
   T=table(m,A=A);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(A)for _ in range(n)]for n in L];cs=[(r[0]-s)%83 for s,r in enumerate(T)];w=dict(key=q,naming=sig,c=cs);ct=encode(T,q,pt,sig);assert ct==forward(w,pt);p=G/'outputs'/f'widecontrol_{m}_{kind}.json';write(p,dict(witness=w,plaintext=pt,ciphertext=ct));wide.append(dict(kind=kind,machine=m,source_row_width=A,injective=all(len(set(r))==A for r in T),roundtrip=pin(p)))
 write(R/'SOURCE_CONTROLS1083.json',dict(historical_join_replays=rows,wider_fullkey_controls=wide));clock('source_controls_complete');checkpoint('replay eight historical source joins and twenty wider alphabet roundtrips')
if __name__=='__main__':main()
