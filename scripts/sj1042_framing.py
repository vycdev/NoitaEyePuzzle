"""Posthoc nine-body reset sensitivity; no refit and no heldout scoring."""
from sj1042_common import *
from sj1042_judge import Judge
from sj1042_legacy import Legacy
L=[98,102,117,101,136,123,118,119,113]
def main():
    clock('posthoc_framing_begin');rows=[]
    for A in [27,30]:
        judge=Judge(A);legacy=Legacy(A)
        for r in map(json.loads,(G/'packets'/f'pilot_A{A}.jsonl').open()):
            if r['length']!=1027:continue
            bodies=[];p=0
            for n in L:bodies.append(r['text'][p:p+n]);p+=n
            z=judge.evaluate(bodies);v=legacy.score(bodies)
            rows.append(dict(id=r['id'],A=A,kind=r['kind'],v3_accepted=v['accepted'],v5_diagnostic_accepted=z['diagnostic_acceptance'],
                 v5_score=z['contrast_score'],v5_rank=z['decoder_salad_tail_rank'],authority=z['status']))
    summaries=[]
    for A in [27,30]:
        for kind in ['P','S1','S2','S3','S4','S5','S6','S7']:
            sub=[r for r in rows if r['A']==A and r['kind']==kind];summaries.append(dict(A=A,kind=kind,n=len(sub),v3_accepted=sum(r['v3_accepted'] for r in sub),v5_accepted=sum(r['v5_diagnostic_accepted'] for r in sub)))
    write(R/'FRAMING_ANATOMY1042.json',dict(status='POSTHOC_DIAGNOSTIC_ONLY',lengths=L,rows=rows,summaries=summaries,
        scope='Existing calibration-pilot1027strings split into original nine body lengths, preserving every character. No new sample, rule, threshold, validation, or grade. This isolates reset sensitivity but does not reproduce every historical planted-source seam.'))
    clock('posthoc_framing_complete',rows=len(rows))
    for r in summaries:print(r)
if __name__=='__main__':main()
