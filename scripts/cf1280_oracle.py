"""Frozen cycle-consensus oracle gate on fresh synthetic Noita practice plants."""
from cf1280_common import *
import numpy as np

def arrows(ct,windows,holes=()):
    """One vote per distinct arrow per detected window; windows retain weights."""
    holes=set(map(tuple,holes));out=[];meta=[]
    for wi,w in enumerate(windows):
        pairs=set()
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a in holes or b in holes:continue
            pairs.add((ct[a[0]][a[1]],ct[b[0]][b[1]]))
        assert len({a for a,b in pairs})==len(pairs)==len({b for a,b in pairs})
        d=w['t']-w['s']
        out.extend((x,y,d,wi) for x,y in sorted(pairs))
        meta.append(dict(window=wi,arrows=len(pairs),delta=d,s=w['s'],t=w['t']))
    return np.array(out,dtype=np.int64).reshape((-1,4)),meta

def score(coords,arr):
    return int(np.count_nonzero((coords[arr[:,1]]-coords[arr[:,0]]-arr[:,2])%len(coords)==0))

def inverse(order):
    p=np.empty(len(order),dtype=np.int64);p[order]=np.arange(len(order));return p

def nulls(arr,n,seed,count=199):
    rng=np.random.default_rng(seed)
    return [score(inverse(rng.permutation(n)),arr) for _ in range(count)]

def theory_trace(answer,windows,arr):
    """Check exact discrepancy, sufficient untouched set, and emitted arrows."""
    n=83;deck=answer['reset_deck'];pt=answer['plaintext'];U=answer['moves']
    P=[];Es=[];touched=[]
    for row in pt:
        p=list(range(n));ps=[p];es=[p];ts=[set()];touch=set()
        for t,a in enumerate(row):
            if answer['law']!='C0nd':
                support={r for r,v in enumerate(U[a]) if (v-1)%n!=r}
                touch=touch|{(r+t+1)%n for r in support}
            p=[p[u] for u in U[a]];ps.append(p)
            es.append([p[(v-t-1)%n] for v in range(n)]);ts.append(touch.copy())
        P.append(ps);Es.append(es);touched.append(ts)
    all_guaranteed=0;all_exact=0;observed_clean=0;observed_true=0;rows=[]
    for wi,w in enumerate(windows):
        i,j,s,t=w['i'],w['j'],w['s'],w['t'];d=t-s
        ei,ej=Es[i][s],Es[j][t];ipi=inverse(P[i][s]);invdeck=inverse(deck)
        clean=set(range(n))-(touched[i][s]|{(v-d)%n for v in touched[j][t]})
        exact=set()
        for x in range(n):
            # R coordinate = P_j P_i^-1, baseline = C^delta.
            r=P[j][t][int(ipi[x])]
            assert r==ej[(int(inverse(ei)[x])+d)%n]
            if r==(x+d)%n:exact.add(x)
        if answer['law']!='C0nd':assert clean<=exact
        else:clean=set()
        subset=arr[arr[:,3]==wi];ng=sum(int(invdeck[x]) in clean for x,y,dd,ww in subset)
        nt=score(invdeck,subset)
        # Same hidden text gives one entrance scramble throughout a copy.
        checked=0
        for k in range(w['n']):
            if pt[i][s+k]!=pt[j][t+k]:continue
            x=P[i][s+k][3*pt[i][s+k]];y=P[j][t+k][3*pt[j][t+k]]
            # Detector windows may contain accidental same-text cells after
            # different earlier text. Only an equal prefix has this guarantee.
            if pt[i][s:s+k+1]==pt[j][t:t+k+1]:
                assert y==P[j][t][int(ipi[x])];checked+=1
        all_guaranteed+=len(clean);all_exact+=len(exact);observed_clean+=ng;observed_true+=nt
        rows.append(dict(window=wi,depths=[s,t],untouched_cards=len(clean),exact_cards=len(exact),observed_untouched=ng,observed_fit=nt,equal_prefix_checks=checked))
    return dict(card_window_denominator=83*len(windows),untouched_cards=all_guaranteed,exact_cards=all_exact,observed_untouched=observed_clean,observed_true=observed_true,windows=rows)

def freeze():
    clock('stage0_before_freeze')
    gen=frozen_generator();g=gen.geometry()
    theory=dict(prior_coverage='Facts13/34 exclude complete common powers, not partial support. Facts41/42 measure products/fixed arrows, not offset-indexed common-cycle consensus; TCSYNC1273 is supplied-text single-observation naming, not copies-only.',
      composition='Ordinary function composition; D_t=N P_t, P_t=U_0 ... U_(t-1); U_a=C T_a (pull arrays); pre-move emission.',
      factorization='E_t=P_t C^(-t)=product_(k=0..t-1) C^(k+1) T_a(k) C^(-(k+1)); D_t=N E_t C^t.',
      exact='R=N E_j C^delta E_i^-1 N^-1. For v=N^-1(x), R(x)=Z^delta(x) iff H(v)=v, H=C^-delta E_j C^delta E_i^-1; Z=N C N^-1.',
      sufficient='A_i=union shifted supports C^(k+1)supp(T_a(k)); likewise A_j. Every v outside A_i union C^-delta A_j is guaranteed. Cancellations may enlarge the exact fixed set. An equal-text window has the same R at every cell. No clean-set guarantee on spurious detections.',
      universal_bound='At least max(0,83-4(s+t)) guaranteed coordinates for L1249/W4; at every nominal Eye entrance this bound is0. A repeated T, no-double conditioning and shared text preclude an exact independent-support expectation.',
      heuristic='Independent uniform support4 gives (79/83)^(s+t), only a heuristic; exact supports/expected sampled fractions will be measured on all fresh plants.',
      geometry_entrances=[dict(id=w['id'],s=w['s'],t=w['t'],sum_depth=w['s']+w['t'],independent_support4_heuristic=(79/83)**(w['s']+w['t'])) for w in g['S3']['windows']])
    dump('THEORY',theory)
    cases=[dict(tag=f'{lang}_{law}_{k:02}',law=law,language=lang,seed=1280000000000+li*1000000+k,book_index=k%2,model='T') for li,lang in enumerate(('en','fi')) for law in ('L1249','W4','C0nd') for k in range(10)]
    protocol=dict(version='cf1280-v1',frozen_before_plants=True,code_pins=[pin(ROOT/'scripts'/s) for s in ('cf1280_common.py','cf1280_oracle.py')],generator_pins=read(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json')['code_pins'],sources=pin(R/'SOURCES.json'),geometry=pin(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'),cases=cases,
      statistic='F(Z)=sum over distinct arrows per detector window of [coord(y)-coord(x)=delta mod83]; F*=max over83-cycles. Stage1 computes F at oracle Z, NOT F*. Repeated observations within a window collapse; votes across windows remain dependent.',
      null='199 independent uniform83-cycles per packet, rng seed1280199000000+source_seed; strict comparison to type7 empirical95th percentile. Delta0 identity votes included and separately counted.',
      gate='Pass iff L1249 wins>=8/10 in EACH language, and C0nd wins<=2/10 in EACH language. W4 diagnostic only. No reseeding/regrading. Failure stops Stages2/3.',
      eye_access='No raw Eye array read before Stage1 passes; Stage3 at most one frozen measurement, selected S3 branch only, omit incident puncture cells, no plaintext decoding.',
      stage2_if_eligible='Fresh4 balanced2EN2FI L1249 plus4 matched C0nd. At most300s/fit, matched shuffled-window-offset controls with same budget; freeze implementation/control count before sampling. Success>=3/4 plant fits beat every shuffle and recover>41/83 successors, with no such C0nd gap.',
      answer_exposure='Stage1 is explicitly oracle, not blind recovery. No old/dev answers read. No owner recovery-gate credit.')
    dump('PROTOCOL',protocol)
    clock('stage0_checkpoint',prior_does_not_settle_partial_fit=True,plants_reserved=len(cases),heuristic_range=[min(x['independent_support4_heuristic'] for x in theory['geometry_entrances']),max(x['independent_support4_heuristic'] for x in theory['geometry_entrances'])])

def run():
    clock('stage1_before')
    protocol=read(R/'PROTOCOL.json')
    for p in protocol['code_pins']:assert pin(ROOT/p['path'])==p
    gen=frozen_generator();corpus=gen.corpora(R/'SOURCES.json');results=[];bulk=[]
    for c in protocol['cases']:
        clock('stage1_case_before',tag=c['tag'])
        solver,answer=gen.packet(c['law'],c['language'],c['model'],c['seed'],corpus,c['book_index'])
        answer['verification']=gen.roundtrip(solver,answer)
        sp=G/'plants'/(c['tag']+'.json');ap=G/'answers'/(c['tag']+'.json');write(sp,solver);write(ap,answer)
        arr,meta=arrows(solver['ciphertext'],solver['detected_windows'])
        true=score(inverse(answer['reset_deck']),arr)
        ns=nulls(arr,83,1280199000000+c['seed']);q95=float(np.quantile(ns,.95,method='linear'))
        anatomy=theory_trace(answer,solver['detected_windows'],arr)
        row=dict(**c,windows=len(meta),arrows=len(arr),oracle_fit=true,oracle_fraction=true/len(arr) if len(arr) else 0,null_scores=ns,null_median=float(np.median(ns)),null_q95=q95,win=true>q95,identity_offset_arrows=int(np.count_nonzero(arr[:,2]%83==0)),anatomy=anatomy,packet=pin(sp),answer=pin(ap))
        results.append(row);bulk.extend([pin(sp),pin(ap)]);write(G/'partial.json',results)
        print(c['tag'],'oracle',true,'arrows',len(arr),'null',np.median(ns),q95,'win',true>q95,flush=True)
    dump('ORACLE',results)
    summary={}
    for lang in ('en','fi'):
        for law in ('L1249','W4','C0nd'):
            rows=[r for r in results if r['law']==law and r['language']==lang]
            summary[lang+'_'+law]=dict(wins=sum(r['win'] for r in rows),cases=len(rows),oracle_fits=[r['oracle_fit'] for r in rows],arrows=[r['arrows'] for r in rows],median_oracle_fraction=float(np.median([r['oracle_fraction'] for r in rows])),median_oracle_fit=float(np.median([r['oracle_fit'] for r in rows])),median_null_median=float(np.median([r['null_median'] for r in rows])),median_null_q95=float(np.median([r['null_q95'] for r in rows])),untouched_card_fraction=sum(r['anatomy']['untouched_cards'] for r in rows)/sum(r['anatomy']['card_window_denominator'] for r in rows),exact_card_fraction=sum(r['anatomy']['exact_cards'] for r in rows)/sum(r['anatomy']['card_window_denominator'] for r in rows))
    passed=all(summary[lang+'_L1249']['wins']>=8 and summary[lang+'_C0nd']['wins']<=2 for lang in ('en','fi'))
    dump('STAGE1',dict(passed=passed,summary=summary,characters_checked=len(results)*1027,roundtrips=len(results),stage2='ELIGIBLE' if passed else 'NOT_RUN_BINDING_GATE',stage3='ELIGIBLE' if passed else 'NOT_RUN_BINDING_GATE'))
    dump('BULK_MANIFEST',dict(files=bulk,regenerate='python -B scripts/cf1280_sources.py; python -B scripts/cf1280_oracle.py freeze; python -B scripts/cf1280_oracle.py run; use recorded source captures/hashes for exact replay',source_files=[pin(p) for p in sorted((G/'books').iterdir())],audit=pin(G/'source_audit.json')))
    clock('stage1_checkpoint',passed=passed,summary=summary)

if __name__=='__main__':
    {'freeze':freeze,'run':run}[sys.argv[1]]()
