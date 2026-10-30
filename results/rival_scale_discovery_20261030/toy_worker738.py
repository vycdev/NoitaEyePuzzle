import sys,time,json
from core738 import ROOT,save,read,clock,alignment,canon,split,find
from run732 import run_case
from fractions import Fraction
tag,k,arm,stage,cap=sys.argv[1:6]
n=int(sys.argv[6]) if len(sys.argv)>6 else 7
row=run_case(int(tag),n,4,int(k),arm,stage,float(cap),True)
if row['complete']:
    answer=read(f'generated/packets/{tag}.answer.json');cat=read(f'generated/packets/{tag}.catalogue.json')
    import collections
    truth=canon(x for b in answer['plaintext'] for x in b);lens=list(map(len,answer['plaintext']));allr=[]
    for entry in cat['rows']:
        if entry['plaintext']==truth:continue
        distance,naming=alignment(truth,entry['plaintext'],4)
        clocks=[]
        at=0
        for b,n in enumerate(lens):
            for t in range(n):
                if truth[at+t]!=naming[entry['plaintext'][at+t]]:clocks.append(t)
            at+=n
        allr.append(dict(changed=distance,beyond_root=any(t!=0 for t in clocks),clocks=sorted(set(clocks)),positive_source=Fraction(entry['A_weight'])>0))
    save(f'generated/packets/{tag}.all_rival_metrics.json',allr)
    def summary(rs):
        beyond=[r for r in rs if r['beyond_root']]
        return dict(rivals=len(rs),beyond_root=len(beyond),max_beyond_size=max((r['changed'] for r in beyond),default=None),
            beyond_size_histogram=dict(collections.Counter(str(r['changed']) for r in beyond)),
            clock_histogram=dict(collections.Counter(str(t) for r in beyond for t in r['clocks'])))
    row['all_legal']=summary(allr);row['all_positive']=summary([r for r in allr if r['positive_source']])
    exact=find(answer['key'],answer['plaintext'])
    row['mechanism_rivals']=[{k:v for k,v in r.items() if k not in ('key','plaintext','H')} for r in exact]
    save(f'generated/packets/{tag}.mechanism_witnesses.json',exact)
save(f'generated/packets/{tag}.row.json',row)
