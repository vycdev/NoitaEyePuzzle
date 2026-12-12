"""Reproduce the paired development summaries without loading the fresh evaluator."""
import json
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parents[3]/'results/work/W533'


def read(name):
    return json.loads((root/(name+'.json')).read_bytes())


def rows():
    for lang in ['EN','FI']:
        for start in [17,21]:
            block=f'{lang}_{start}'
            ref=read('paired_'+block)['cases']
            opening=read('opening_'+block)['cases']
            assert len(ref)==len(opening)==128
            for b,o in zip(ref,opening):
                (u,v),h=b['key']
                summary=Counter(total=1,shared=int(o['plaintext_shared']),full=int(o['full']),
                                exceptions=int(o['repairs']>0),repairs=o['repairs'])
                if o['full']:
                    prior=b['arms'][1].get('credit',False)
                    summary['prior']=int(prior)
                    credit=False
                    if 'selected' in o:
                        (s,t),z=o['selected']
                        credit=o['errors']<=20
                        summary.update(relative=int(s-t==u-v),absolute=int((s,t)==(u,v)),
                                       exact=int(o['errors']==0),credit=int(credit))
                    else:
                        summary['abstain']=1
                    summary['gain' if credit and not prior else 'loss' if prior and not credit else 'same']=1
                yield lang,'zero' if min(u,v)==0 else 'positive',summary


if __name__=='__main__':
    data=list(rows())
    for name in ['EN','FI','zero','positive','total']:
        print(name,sum((r for l,g,r in data if name in (l,g,'total')),Counter()))
    print('CPU',sum(read(f'opening_{l}_{b}')['cpu'] for l in ['EN','FI'] for b in [17,21]))
