from m69_986_common import *
from m69_986_native import Native
import m69_986_reference as V
import m69_986_source as S

def main():
 clock('prefix_filter_before');eng=Native();rows=[]
 for j,q in enumerate(read(R/'PROPOSALS986.json')['proposals']):
  for i in range(4):
   src=S.packet('A27',4980,986160000+100*j+i);s=random.Random(986161000+100*j+i).randrange(q['seed_begin']+1,q['seed_end']-1);ct=V.codec(j,s,src['plaintext']);expected=[t for t in range(s-1,s+2)if V.codec(j,t,ct,True)is not None];z=eng.sweep(j,ct,s-1,s+2);assert z['hits']==expected and s in z['hits'];assert sum(z['depth_histogram'].values())==3 and z['depth_histogram'].get('1027',0)==len(z['hits']);rows.append(dict(proposal=j,seed=s,range=[s-1,s+2],expected=expected,hits=z['hits']))
 write(R/'PREFIX_FILTER_CONTROLS.json',dict(label='PASS',rows=rows,exact_seed_set_agreement=True,binary_sha256=sha(G/'sweep.dylib'),production_sha256=sha(ROOT/'scripts/m69_986_sweep.cpp')))
 clock('prefix_filter_checkpoint',cases=len(rows))
if __name__=='__main__':stage('prefix_filter',main)
