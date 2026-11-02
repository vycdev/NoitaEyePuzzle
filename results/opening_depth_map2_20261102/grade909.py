"""Saved-count-only labels and conservative confidence intervals."""
import itertools,json,math,pathlib
P=pathlib.Path(__file__).resolve().parent
ARMS=['ROOT_SIZES','ROOT_PARTITION','FULL_TOPOLOGY']
def kl(x,p):
    return (x*math.log(x/p) if x else 0)+((1-x)*math.log((1-x)/(1-p)) if x<1 else 0)
def mean_interval(k,n):
    x=k/n;cut=math.log(6/.05)/n
    if k==0:lo=0.
    else:
        a,b=1e-300,x
        for _ in range(80):
            m=(a+b)/2
            if kl(x,m)>cut:a=m
            else:b=m
        lo=(a+b)/2
    if k==n:hi=1.
    else:
        a,b=x,1-1e-16
        for _ in range(80):
            m=(a+b)/2
            if kl(x,m)>cut:b=m
            else:a=m
        hi=(a+b)/2
    return [lo,hi]
def recovery(arm,base,target):
    aa,bb,tt=[v['MAPW']/v['n'] for v in [arm,base,target]];gap=tt-bb
    intervals=[mean_interval(v['MAPW'],v['n']) for v in [arm,base,target]]
    lower,upper=None,None
    if gap>0 and intervals[2][0]>intervals[1][1]:
        ratios=[(a-b)/(t-b) for a,b,t in itertools.product(*intervals)]
        lower,upper=min(ratios),max(ratios)
    return dict(share=aa,baseline_share=bb,target_share=tt,gap=gap,absolute_gain=aa-bb,gap_fraction=(aa-bb)/gap if gap>0 else None,fraction_interval_95pct=[lower,upper],mean_rectangle_95pct=intervals)
def decide(factorial,arms,prices,controls=True,complete=True):
    if not controls:return dict(label='FAILED_CONTROL',reason='integrity/positive control failure')
    if not complete:return dict(label='INCOMPLETE')
    ft=factorial['tables'];at=arms['tables']['component_main']
    if any(v['MAPW']>2 for table in [ft,at] for k,v in table.items() if k.endswith('_NULL')):
        return dict(label='FAILED_CONTROL',reason='a graded null arm exceeds2/1024')
    curves={};cheap=[];scoped=[]
    for arm in ARMS:
        curves[arm]={};price=prices['components'][arm];pb=price['total_bits_interval_95pct_family'];under6=pb[1] is not None and pb[1]<=6
        for source in ['C1','G3L']:
            a=at[arm+':'+source];b=ft['TGEN_DGEN:'+source];t=ft['TEYE_DGEN:'+source]
            rec=recovery(a,b,t);rec['languages']={lang:recovery(a['languages'][lang],b['languages'][lang],t['languages'][lang]) for lang in ['en','fi']}
            rec.update(tree_supplied=False,depths_supplied=False,topology_component_supplied=arm,MAPW=a['MAPW'],n=a['n'],null_MAPW=at[arm+':'+source+'_NULL']['MAPW'])
            def passes(x):
                lower=x['fraction_interval_95pct'][0]
                return x['gap_fraction'] is not None and x['gap_fraction']>=.5 and lower is not None and lower>.25 and x['share']>=.082
            both=all(x['gap_fraction'] is not None and x['gap_fraction']>=.25 for x in rec['languages'].values())
            if under6 and passes(rec) and both:cheap.append(dict(arm=arm,source=source))
            for lang,x in rec['languages'].items():
                if under6 and passes(x):scoped.append(dict(arm=arm,source=source,language=lang))
            curves[arm][source]=rec
    dear=True;under10=[]
    for arm in ARMS:
        price=prices['components'][arm];lo,hi=price['total_bits_interval_95pct_family']
        if lo<10 and (hi is None or hi>=10):dear=False
        if hi is not None and hi<10:
            under10.append(arm)
            for rec in curves[arm].values():
                upper=rec['fraction_interval_95pct'][1]
                dear &= rec['gap_fraction'] is not None and rec['gap_fraction']<.25 and upper is not None and upper<.5
    dear &= bool(under10) and all(x['gap_fraction'] is not None and x['gap_fraction']>=.5 for x in curves['FULL_TOPOLOGY'].values())
    label='MAP_CHEAP' if cheap else 'MAP_CHEAP_SCOPED' if scoped else 'MAP_DEAR' if dear else 'MAP_PRICED'
    return dict(label=label,curves=curves,cheap_witnesses=cheap,scoped_witnesses=scoped,dear_qualifies=bool(dear),under10_components=under10,confidence_method='three-proportion simultaneous Chernoff-KL rectangle, union-bound95%, fractional-linear extrema; independent blocks, fixed nonidentical book schedule allowed')
def run():
    f=json.loads((P/'FACTORIAL.json').read_text());a=json.loads((P/'ARMS.json').read_text());p=json.loads((P/'PRICES.json').read_text())
    out=decide(f,a,p,controls=f['controls_pass'] and a['controls_pass'])
    (P/'DECISION909.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='curves'}))
if __name__=='__main__':run()
