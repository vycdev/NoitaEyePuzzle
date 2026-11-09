"""new1834/new2020 conservative key counting and paired death diagnostics."""
from m110_1228_models import *
def main():
    setup();clock('stage1_count');pushed('MARATHON1228');rows=[]
    for i,d in enumerate(designs()):
        N=d['mechanical_count']*d['naming_count'];l49=math.log10(N)+49*math.log10(27/83);lfull=math.log10(N)+1027*math.log10(27/83)
        horizons=[]
        for j in range(64):
            rng=random.Random(1228600000+1000*i+j);k,sig=draw(1228650000+i*1000+j,d);state=0;death=None
            for t in range(49):
                state=before(d,0,t,state);choices={sig[emit(d,k,0,t,state,a)]:a for a in range(27)};assert len(choices)==27
                g=rng.randrange(83)
                if g not in choices:death=t+1;break
                state=advance(d,0,t,state,choices[g])
            horizons.append(dict(seed=1228600000+1000*i+j,unconditioned=death,conditioned=death,censored_at49=death is None))
        rows.append(dict(name=d['name'],N=N,alias_class_upper_bound=N,mechanical_bits=d['paid_mechanical_bits'],naming_bits=d['paid_naming_bits'],
            exact_unrestricted_causal_reach=27,log10_E49=l49,log10_E1027_upper=lfull,passes_counting=l49>=0 and lfull<=-6,
            literal_exemption=d['route']=='c',horizons=horizons,
            proof='For any state/time the full83site atlas is a permutation and3*a+q is injective for27ranks. A public geometry-dependent phase remains a permutation. Optional final checksums and S3ties only lower continuation reach. Linearity, not independent key survival, yields the upper bound N*(27/83)^1027. The key-alias count is bounded by N, not asserted equal to it. Before49 there is no terminal restriction. No numeric glyph is conditioned by the label-invariant admission.'))
    dump('COUNTING1228',dict(utc=utc(),rows=rows,paired_diagnostics=768,source_fitting=False,Eye_bytes=0))
    checkpoint('stage1 paid-key counting and paired synthetic death horizons')
if __name__=='__main__':main()
