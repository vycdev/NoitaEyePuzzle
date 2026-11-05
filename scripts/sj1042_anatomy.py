"""Replay original v3 on every frozen synthetic class and length."""
from sj1042_common import *
from sj1042_legacy import Legacy,build
import numpy as np
def main():
    clock('stage1_anatomy_begin')
    build();summaries=[];allrows=[]
    for A in [27,30]:
        old=Legacy(A);packet=G/'packets'/f'pilot_A{A}.jsonl';rows=[]
        for line in packet.open():
            r=json.loads(line);f=old.score(r['text']);rows.append({k:v for k,v in r.items() if k!='text'}|dict(v3=f))
        out=G/f'v3_A{A}_scores.jsonl'
        with out.open('w') as f:
            for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
        for N in [110,300,1027]:
            for kind in ['P','S1','S2','S3','S4','S5','S6','S7']:
                sub=[r for r in rows if r['length']==N and r['kind']==kind];n=len(sub);k=sum(r['v3']['accepted'] for r in sub)
                s=dict(A=A,length=N,kind=kind,accepted=k,n=n,acceptance=k/n,wilson95=wilson(k,n),
                  failures=dict(collections.Counter(x for r in sub for x in r['v3']['failures'])),
                  features={key:np.quantile([r['v3'][key] for r in sub],[0,.05,.5,.95,1]).tolist() for key in ['character','word_cost','llr','repeat','ascending']})
                summaries.append(s)
        allrows.extend(rows)
    write(R/'V3_ANATOMY1042.json',dict(status='COMPLETE',summaries=summaries,
      score_seals=[pin(G/f'v3_A{A}_scores.jsonl') for A in [27,30]],
      caveat='Literal unscaled917 rule; single-body length transfer is descriptive. A30 is the original917 A30 rule, not the unsuccessful929 proposed v4.',
      readable_controls='P and S7 are reportable real-book controls; no Eye input or puzzle decryption.'))
    # Independent scalar reference copied in memory; historical module import is never executed.
    import shutil
    tmp=G/'legacy_replay';(tmp/'books').mkdir(parents=True,exist_ok=True)
    for b in [11,84]:shutil.copyfile(G/'books'/f'legacy_A27_{b}.txt',tmp/'books'/f'text{b}.txt')
    shutil.copyfile(G/'models/legacy27.npy',tmp/'lm27.npy')
    path=ROOT/'scripts/hy1019_v3.py';code=path.read_text().replace('from hy1019_common import *','')
    ns=dict(__name__='sj1042_in_memory_reference',ALPH=ABC,L=[98,102,117,101,136,123,118,119,113],PG=tmp,G=tmp,ROOT=ROOT,math=math,read=read)
    exec(compile(code,str(path),'exec'),ns);old=Legacy(27);maxerr=0.;checked=0
    packet=[json.loads(x) for x in (G/'packets/pilot_A27.jsonl').open()]
    selected=[r for r in packet if r['index']<3]
    for r in selected:
        pt=[[ABC[27].index(c) for c in r['text']]];a=old.score(r['text']);b=ns['independent_features'](pt)
        values=[abs(a['character']-b['score']),abs(a['word_cost']-b['unigram_cost']-2*b['oov_chars']),abs(a['llr']-b['llr']),abs(a['repeat']-b['repeat_trigram_fraction']),abs(a['ascending']-b['ascending_pair_fraction'])]
        maxerr=max(maxerr,max(values));assert max(values)<1e-8 and a['accepted']==b['accepted_v3'];checked+=1
    write(R/'V3_REPLAY_CHECK1042.json',dict(status='PASS',reference=pin(path),rows=checked,maximum_error=maxerr,historical_imports_executed=False))
    clock('stage1_complete',rows=len(allrows),independent_legacy_checks=checked)
    for s in summaries:
        if s['length']==1027:print(s['A'],s['kind'],f'{s["accepted"]}/{s["n"]}',flush=True)
if __name__=='__main__':main()
