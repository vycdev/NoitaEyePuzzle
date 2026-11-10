"""Independent integer/path replay of the stopped CYCLEFIT oracle experiment."""
from cf1280_common import *

def inv(p):
    out=[0]*len(p)
    for x,y in enumerate(p):out[y]=x
    return out

def quantile(vals,p):
    s=sorted(vals);q=(len(s)-1)*p;k=int(q)
    return s[k]+(s[min(k+1,len(s)-1)]-s[k])*(q-k)

def run():
    clock('verification_before')
    protocol=read(R/'PROTOCOL.json');rows=read(R/'ORACLE.json');geometry=read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')
    for p in protocol['code_pins']+protocol['generator_pins']+[protocol['geometry'],protocol['sources']]:assert pin(ROOT/p['path'])==p
    counts=collections.Counter();depths=collections.defaultdict(lambda:collections.Counter());packet_checks=[]
    for row in rows:
        for f in (row['packet'],row['answer']):assert pin(ROOT/f['path'])==f
        solver=read(ROOT/row['packet']['path']);answer=read(ROOT/row['answer']['path'])
        ct=solver['ciphertext'];pt=answer['plaintext'];deck=answer['reset_deck'];moves=answer['moves'];coordinate=inv(deck)
        # A separate physical card-location implementation, no imported encoder.
        push=[inv(u) for u in moves];allpaths=[];untouched=[]
        for body,text in enumerate(pt):
            loc=inv(deck);paths=[loc[:]];clean_hist=[set(range(83))];touched=set()
            for t,a in enumerate(text):
                y=loc.index(3*a);assert y==ct[body][t]
                # Push all physical cards and record conjugated T support.
                loc=[push[a][v] for v in loc];paths.append(loc[:])
                support={r for r in range(83) if (moves[a][r]-1)%83!=r}
                touched|={(r+t+1)%83 for r in support};clean_hist.append(set(range(83))-touched)
                counts['physical_characters']+=1
            allpaths.append(paths);untouched.append(clean_hist)
        # Rebuild distinct arrows independently, score by traversing Z^delta.
        succ=[deck[(coordinate[x]+1)%83] for x in range(83)]
        powers=[list(range(83))]
        for k in range(1,83):powers.append([succ[v] for v in powers[-1]])
        fit=0;arrows=0;wins=[]
        for w in solver['detected_windows']:
            pairs={(ct[w['i']][w['s']+k],ct[w['j']][w['t']+k]) for k in range(w['n'])}
            d=(w['t']-w['s'])%83
            fit+=sum(powers[d][x]==y for x,y in pairs);arrows+=len(pairs)
        assert fit==row['oracle_fit'] and arrows==row['arrows']
        # Regenerate every random cycle using the frozen RNG, but independently
        # evaluate by walking its successor rather than coordinate differences.
        import numpy as np
        rng=np.random.default_rng(1280199000000+row['seed']);nullscores=[]
        for ni in range(199):
            order=list(map(int,rng.permutation(83)));zz={order[k]:order[(k+1)%83] for k in range(83)}
            pp=[list(range(83))]
            for k in range(1,83):pp.append([zz[x] for x in pp[-1]])
            val=0
            for w in solver['detected_windows']:
                pairs={(ct[w['i']][w['s']+k],ct[w['j']][w['t']+k]) for k in range(w['n'])}
                val+=sum(pp[(w['t']-w['s'])%83][x]==y for x,y in pairs)
            nullscores.append(val)
        assert nullscores==row['null_scores']
        assert quantile(nullscores,.95)==row['null_q95']
        assert (fit>quantile(nullscores,.95))==row['win']
        counts['random_cycle_scores']+=199;counts['oracle_scores']+=1;counts['observed_arrows']+=arrows
        # Fixed nominal entrances, not outcome-selected detector windows. These
        # are descriptive algebra checks, not a substitute gate/scorer.
        for w in geometry['S3']['windows']:
            i,j,s,t=w['i'],w['j'],w['s'],w['t'];d=t-s
            clean=untouched[i][s]&{(v-d)%83 for v in untouched[j][t]}
            exact=set()
            for v in range(83):
                # N(v) sits at slot r in the left deck; the right card at r
                # must be N(v+delta) for exact agreement with the baseline.
                x=deck[v];r=allpaths[i][s][x];y=allpaths[j][t].index(r)
                if y==deck[(v+d)%83]:exact.add(v)
                if v in clean:assert y==deck[(v+d)%83]
                counts['nominal_card_equations']+=1
            key=row['language']+'_'+row['law'];a=depths[key]
            a['card_window_denominator']+=83;a['untouched_cards']+=len(clean);a['exact_cards']+=len(exact);a['windows']+=1
        packet_checks.append(dict(tag=row['tag'],oracle=fit,arrows=arrows,null_q95=row['null_q95'],verified=True))
    for a in depths.values():
        a['untouched_fraction']=a['untouched_cards']/a['card_window_denominator'];a['exact_fraction']=a['exact_cards']/a['card_window_denominator']
    dump('REPLAY',dict(all_passed=True,counts=counts,fixed_nominal_depths=depths,packets=packet_checks,limits='Post-gate descriptive replay; no replacement scorer or fresh validation. Untouched sufficiency holds for the physical entrance map; a spurious detected arrow need not equal that map. No raw Eye array loaded.'))
    clock('verification_checkpoint',all_passed=True,counts=counts)
if __name__=='__main__':run()
