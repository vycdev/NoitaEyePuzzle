"""Compact, reproducible summaries from the completed return study."""
from rs1248_common import *
import csv
def run():
    clock('stage4_handoff_before')
    main=read(R/'MAIN.json');comparison=read(R/'EYE_COMPARISON.json');obs=read(R/'EYE_MEASUREMENTS.json')
    factor=main['correction_placements']
    rows=[]
    for cell in comparison['results']:
        m={r['metric']:r for r in cell['per_metric']}
        a=np.load(G/f"{cell['lang']}_{cell['kind']}.npz");names=a['metrics'].tolist();test=a['test']
        z=dict(kind=cell['kind'],lang=cell['lang'],omnibus_p_adjusted=cell['p_adjusted'],reject=cell['reject'])
        for k in ['G1','G2','G3','G4','G9','B2_3','B4_8','B9_20','B21_40','chi2','F_le3','F_le8','F_le20','F_le40']:
            z[k]=m[k]
        z['no_double_packets']=int(np.count_nonzero(test[:,names.index('G1')]==0))
        rows.append(z)
    dump('SUMMARY',dict(eye_metrics=obs['metrics'],eye_bands=obs['bands'],eye_histogram_emissions=obs['histogram_emissions'],
                        eye_raw_adjacent_exposure=sum(n-1 for n in L),eye_dedup_adjacent_exposure=obs['pooled_exposure'][0],
                        central95_reference='Empirical calibration packet central95, descriptive unless its simultaneous maxT+Bonferroni p<=.05.',rows=rows))
    with (R/'GAPS.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['body','gap','count','exposure','first_return_count','first_return_risk','raw_count'])
        for row in obs['per_body']:
            for j in range(40):w.writerow([row['body'],j+1,row['gap'][j],row['exposure'][j],row['first'][j],row['risk'][j],row['raw_gap'][j]])
        for j in range(40):w.writerow(['pooled',j+1,obs['pooled_gap'][j],obs['pooled_exposure'][j],obs['first'][j],obs['risk'][j],sum(r['raw_gap'][j] for r in obs['per_body'])])
    # A separate single-packet power description: each original 10-packet pilot
    # is placed against independent C0nd training/calibration, at corrected alpha.
    # Never feed this result back into selection or regenerate pilot packets.
    pilot=read(G/'pilot.json');power=[]
    for lang in SOURCES:
        a=np.load(G/f'{lang}_C0nd.npz');names=a['metrics'].tolist();ix=[i for i,k in enumerate(names) if k!='G1']
        mu=a['train'].mean(axis=0);sd=np.maximum(a['train'].std(axis=0,ddof=1),1e-9)
        maximum=np.max(abs((a['test'][:,ix]-mu[ix])/sd[ix]),axis=1)
        for kind in KINDS:
            pp=[]
            for row in pilot:
                if row['kind']!=kind or row['lang']!=lang:continue
                z=abs((np.array([row['metrics'][k] for k in names])-mu)/sd)
                p=(1+int(np.count_nonzero(maximum>=max(z[ix]))))/(len(maximum)+1)
                pp.append(min(1.0,factor*p))
            power.append(dict(lang=lang,kind=kind,pilot_packets=10,corrected_single_packet_rejections=sum(p<=.05 for p in pp),p_adjusted=pp))
    dump('SINGLE_PACKET_POWER',dict(scope='Descriptive observed 10-packet instrument power, not a precise population bound, not reused for metric selection. The pilot separates samples, whereas this table asks whether one complete packet exceeds the corrected C0nd envelope.',rows=power))
    # Public frequent-bigram menus are optional sufficient no-double assumptions,
    # never hard plaintext claims. All positions/counts are source-only.
    menus=[]
    alphabet='abcdefghijklmnopqrstuvwxyz '
    for lang in SOURCES:
        text=corpus(lang);c=collections.Counter(zip(text,text[1:]));top=c.most_common(20)
        ds=collections.Counter(a for (a,b),n in top)
        survival=math.prod(1-d/N for d in ds.values())
        menus.append(dict(lang=lang,source=SOURCES[lang],top20=[dict(bigram=alphabet[a]+alphabet[b],count=n) for (a,b),n in top],
          bigram_mass=sum(n for ab,n in top)/sum(c.values()),no_double_key_survival=survival,removed_fraction=1-survival,
          source_condition='Enforce these20 only as a prior. Every OTHER actually occurring pair must also pass exact no-double re-encryption; a forbidden occurring pair emits a double deterministically.'))
    costs=read(R/'CONSTRAINT_COST.json');costs['frequent_bigram_menus']=menus
    costs['read_card_fixed_destination']={
        'surviving_fraction':N**(-A),'bits':A*math.log2(N),
        'meaning':'For each a, U_a^-1(r_a)=q_a fixes one image in a general S83 row. Fraction83^-27 for any fixed allowed destinations q_a; this alone does not imply avoidance for later moves.',
        'deterministic_insertion_fraction_log2':-A*math.lgamma(N+1)/math.log(2)}
    costs['reference_scope']='Support5/10 are the same uniform support/derangement law as1247 (random conjugation leaves this distribution unchanged). cycle83/cycle83nd use powers of the fixed coordinate83-cycle with readers3a: a narrower coordinate prior than1247 random common conjugation. Rotation+swap readers use TC geometry3a, U=R o T with one/two disjoint swaps and exact all-pair no-double rejection.'
    dump('CONSTRAINT_COST',costs)
    # Quantify how many of the small pilot pairs really separated, including
    # non-detection of similar near-rotation laws, rather than calling all weak
    # contrasts powered because another large-effect reference separated.
    pilot_sep=read(R/'PILOT.json')
    bykind=[]
    for lang in SOURCES:
        for kind in KINDS[2:]:
            detected=[p['metric'] for p in pilot_sep['powers'] if any(c['lang']==lang and c['kind']==kind and c['pilot_detected'] for c in p['comparisons'])]
            bykind.append(dict(lang=lang,kind=kind,detected=detected,unpowered=[k for k in names if k not in detected]))
    dump('POWER_BY_KIND',dict(rows=bykind,note='All53 metrics retained because at least one large-effect C1 separates. This does not make every C1-vs-C0nd contrast powered. Per-glyph83-way effects were not selected for inference; the full event/censor records are descriptive.'))
    clock('stage4_handoff_complete')
if __name__=='__main__':run()
