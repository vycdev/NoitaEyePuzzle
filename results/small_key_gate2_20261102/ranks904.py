"""Post-seal pre-readability rank diagnostic, no regrading or threshold change."""
from runtime904 import *
def run():
 seal=read(R/'PILOT_SEAL.json');assert len(seal['outputs'])==24
 checkpoint('stage3_rank_diagnostic_before');t=time.monotonic();native=Native(False);rows=[]
 for m in read(G/'pilot_INPUTS.json'):
  if not m['case'].endswith('_PLANT'):continue
  q=read(R/m['path']);truth=read(G/f'pilot_sealed_answers/{q["case"]}.json');s=native.search(q['ciphertext'],q['A'],q['fixed'],cap=600,bound=-1e290)
  r=dict(case=q['case'],A=q['A'],found=s['found'],capped=s['capped'],tested_words=s['tested_words'],seconds=s['seconds']+s['label_filter']['seconds'],best_is_truth=s['best_key']==truth['key'],true_key_rank=1 if not s['capped'] and s['best_key']==truth['key'] else None,best_score=s['score'],true_score=features(truth['plaintext'],q['A'])['score'])
  rows.append(r);print('rank',r['case'],r['true_key_rank'],'legal',r['found'],flush=True)
 write(R/'PILOT_RANKS.json',dict(rows=rows,scope='same four-unknown-symbol pilot width, both language prunes removed after cohort seal; diagnosis only, no regrading',seconds=time.monotonic()-t));charge('stage3_postseal_rank_diagnostic',time.monotonic()-t);checkpoint('stage3_ranks_complete',ranks=[r['true_key_rank'] for r in rows])
if __name__=='__main__':run()
