"""Disjoint-source English bigram training and frozen EM schedule."""
from em1170_common import *
import numpy as np
def main():
 source=read(R/'SOURCES1170.json');books=[x for x in source['books'] if x['role']=='LM_training'];counts=np.full((27,27),.25);unigram=np.full(27,.25)
 for b in books:
  text=(ROOT/b['normalized']['path']).read_text();seq=np.fromiter((ABC.index(c) for c in text),np.int64);unigram+=np.bincount(seq,minlength=27);counts+=np.bincount(27*seq[:-1]+seq[1:],minlength=729).reshape(27,27)
 pi=unigram/unigram.sum();lm=counts/counts.sum(axis=1,keepdims=True)
 tableonly='--table-only' in sys.argv;dest=G/'tmp/restored_lm.npz' if tableonly else G/'lm.npz';np.savez(dest,lm=lm,pi=pi,counts=counts)
 if tableonly:
  assert pin(dest)['sha256']==read(R/'LM_FREEZE1170.json')['table']['sha256']
  if (G/'lm.npz').exists():assert (G/'lm.npz').read_bytes()==dest.read_bytes()
  else:(G/'lm.npz').write_bytes(dest.read_bytes())
  return
 write(R/'LM_FREEZE1170.json',dict(status='FROZEN_BEFORE_ANY_1170_PLANT_OR_EXPOSED_PILOT',language='English A27',training_books=books,plant_books=read(R/'RESERVATIONS1170.json')['books'],LM='Bigram add0.25 each cell; unigram add0.25; no test-text update',table=pin(G/'lm.npz'),iterations=40,restarts=dict(K=4,C24=3,C12=3,R=3),em_seed=1170000000,initial_q='0.85 Dirichlet(1) +0.15 random point per letter',initial_E='row-normalized Gamma(5,1), independently per restart',schedule='counts power1 for updates0..9,1.15 for10..24,1.4 after25; q pseudocount1e-7; naming pseudocount.01 and20Sinkhorn row/column cycles',hard_decision='Exact bigram Viterbi using relaxed q/E; argmax r; maximum-weight one-to-one naming by Hungarian(-log E). Highest final observed-data likelihood restart; ties earliest. All restart candidates are sent in that order as soft exact-consumer hints, within one shared cap.',certifier='1167 exact chronological consumer unchanged propagation; soft preferred letter, coordinate and successor branch order only; full legal key and nine-body physical reencryption required. No proposal clamping.',true_start='Separate controls only; exact true q/E zeros retained and no pseudocount; never part of recovery',trigram='NOT_SELECTED: first evaluate the required bigram arm',caps=dict(pilot=600,ladder=600,R=900,null=300,control=120,control_rerun=600,memory_bytes=6*1024**3),code=[pin(ROOT/p) for p in ['scripts/em1170_hmm.py','scripts/em1170_viterbi.cpp','scripts/em1170_cert.cpp','scripts/em1170_cert.py']]))
if __name__=='__main__':main()
