"""Post-seal separation of direct tie propagation and free-letter inference.

Descriptive only: no new settings, threshold, puzzle fit or gate regrading.
"""
from pt1270_soft import *

def main():
    assert (R/'SEAL_PILOT.json').exists() and (R/'PILOT.json').exists()
    rows=[]
    for lang in ('EN','FI'):
        base='pilot_'+lang;pt=read(G/'inputs'/(base+'_true.json'));pn=read(G/'inputs'/(base+'_none.json'))
        Q,cells,groups,clamped=letter_initial(pt)
        truth=read(G/'answers'/(base+'.json'))['plaintext']
        probs={kind:np.load(G/'outputs'/(base+'_'+kind+'.json.letters.npz')) for kind in ('true','none')}
        rowsplit={}
        for name,known in [('tie_clamped',True),('still_free',False)]:
            positions=[(b,t) for b,row in enumerate(pt['crib']) for t,v in enumerate(row) if v is None and (cells[b][t] in clamped)==known]
            counts={kind:sum(int(np.argmax(probs[kind][str(b)][t]))==truth[b][t] for b,t in positions) for kind in ('true','none')}
            rowsplit[name]=dict(positions=len(positions),correct=counts,accuracy={k:v/len(positions) for k,v in counts.items()})
        rows.append(dict(language=lang,**rowsplit))
    dump('PILOT_PROPAGATION',dict(utc=utc(),rows=rows,scope='Posthoc descriptive split of the frozen pilot denominator. Direct tie clamping is part of the declared main score; this split changes no grade or gate and runs no solver.'))
    print(json.dumps(rows,indent=2),flush=True)
if __name__=='__main__':main()
