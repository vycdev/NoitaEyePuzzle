"""Post-pilot source-copy anatomy; never changes the frozen judge or labels."""
from sj1042_common import *
import numpy as np
def index(source):
    out=collections.defaultdict(list)
    for p in range(0,len(source)-23,4):out[source[p:p+24]].append(p)
    return out
def longest(text,source,ix):
    best=0;seen={}
    for i in range(len(text)-23):
        for p in ix.get(text[i:i+24],[]):
            d=p-i
            if seen.get(d,-1)>i:continue
            lo=i;left=p;hi=i+24;right=p+24
            while lo>0 and left>0 and text[lo-1]==source[left-1]:lo-=1;left-=1
            while hi<len(text) and right<len(source) and text[hi]==source[right]:hi+=1;right+=1
            seen[d]=hi;best=max(best,hi-lo)
            if best==len(text):return best
    return best
def main():
    clock('posthoc_copy_anatomy_begin');rows=[]
    models=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json')
    for A in [27,30]:
        books=[b for b in read(R/'RESERVATIONS1042.json')['books'] if b['A']==A and b['role']=='calibration']
        sources={b['book']:Path(b['normalized']['path']).read_text()[b['reference_end']:] for b in books}
        sources['decoder_training_books']=' '.join(Path(b['path']).read_text() for b in models['books'] if b['A']==A)
        idx={k:index(s) for k,s in sources.items()}
        selected={r['id']:r for r in map(json.loads,(G/f'pilot_A{A}_selected_scores.jsonl').open())}
        for r in map(json.loads,(G/'packets'/f'pilot_A{A}.jsonl').open()):
            if r['length']!=1027 or r['kind'] not in ['P','S2','S3']:continue
            source=r['book'] if r['kind']=='P' or r.get('adversary_training')=='source_phase_slice' else 'decoder_training_books'
            n=longest(r['text'],sources[source],idx[source]);rows.append(dict(id=r['id'],A=A,kind=r['kind'],book=r['book'],source=source,
                diagnostic_accepted=selected[r['id']]['accepted'],longest_exact_source_run=n,fraction=n/1027))
    assert all(r['longest_exact_source_run']==1027 for r in rows if r['kind']=='P')
    groups=[]
    for A,kind,source in sorted({(r['A'],r['kind'],'same_book' if isinstance(r['source'],int) else r['source']) for r in rows}):
        sub=[r for r in rows if r['A']==A and r['kind']==kind and ('same_book' if isinstance(r['source'],int) else r['source'])==source]
        groups.append(dict(A=A,kind=kind,source=source,n=len(sub),accepted=sum(r['diagnostic_accepted'] for r in sub),
          longest_run_quantiles=np.quantile([r['longest_exact_source_run'] for r in sub],[0,.5,1]).tolist(),
          at_least_half_verbatim=sum(r['fraction']>=.5 for r in sub),at_least98pct_verbatim=sum(r['fraction']>=.98 for r in sub)))
    write(R/'COPY_ANATOMY1042.json',dict(status='POSTHOC_DESCRIPTIVE_ONLY',rows=rows,groups=groups,
       algorithm='24character anchors every4source positions, then exact extension in both directions. Every match>=27characters has an anchor; shorter matches may be missed. All64P controls recover their full1027character source run.',
       scope='Calibration pilot only; no heldout candidate generation, scoring, retuning, or label replacement. A copied prose span is evidence about adversary construction, not a cipher result.'))
    clock('posthoc_copy_anatomy_complete',rows=len(rows))
    for g in groups:print(g,flush=True)
if __name__=='__main__':main()
