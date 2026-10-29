"""Single production controller, export and report used in rehearsal and real runs."""
from common import *
import stats,csv,io

def bound(c,t):
    criteria={**{'floor '+k:x['pass'] is True for k,x in c['card']['structure'].items()},
              'zero adjacent doubles':c['card']['doubles']==0,
              'S2 interval contains66':c['S2']['inside'],
              'median b>=110.904':c['card']['scalars']['b']['median']>=110.904,
              'mean E8 decrease>0':t.get('mean_difference') is not None and t['mean_difference']>0,
              'sign p<.01':t['p']<.01}
    return dict(pass_binding=all(criteria.values()),criteria=criteria,reasons=[k for k,v in criteria.items() if not v])

def stage(ss):
    cells={a:stats.strata([s for s in ss if s['id']==a]) for a in ['SG4','TB3']}
    t=stats.paired(ss,['SG4'])['SG4'];t.pop('Holm_p');t.pop('attainable_Holm3_floor')
    by={(s['id'],s['trial']):s for s in ss};tt=sorted(t for a,t in by if a=='SG4')
    diffs={k:[by['SG4',t][k]-by['TB3',t][k] for t in tt] for k in ['E8','S2']}
    variance={k:statistics.variance(d) for k,d in diffs.items()}
    b=bound(cells['SG4'],t)
    return dict(status='COMPLETE',n=cells['SG4']['n'],cells=cells,paired_test=t,binding=b,pass_binding=b['pass_binding'],paired_variance=dict(orientation='SG4 minus TB3',sample_variance=variance),paired_differences=diffs)

def route(cap,pil=None,main=None):
    if not cap['pass_capability']:return dict(label='CAPABILITY FAIL',pilot='NOT_RUN capability stop',main='NOT_RUN capability stop')
    if pil is None:return dict(label='PENDING',pilot='AUTHORIZED',main='NOT_RUN')
    if not pil['pass_binding']:return dict(label='NONE',pilot='COMPLETE',main='NOT_RUN binding pilot stop')
    if main is None:return dict(label='PENDING',pilot='COMPLETE',main='AUTHORIZED')
    return dict(label='CANDIDATE' if main['pass_binding'] else 'SHIFT ONLY',pilot='COMPLETE',main='COMPLETE')

def export_csv(ss):
    f=io.StringIO();cols=['id','trial','stage','language','book','b','S2','E8','C6',*MARGINAL_NAMES,'Lmax','run13','onset_corner',*THRESHOLDS]
    w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
    for s in ss:w.writerow({k:s.get(k) for k in cols})
    return f.getvalue()

def finalize(dest,notes,cap,pil,main,validation,ss=()):
    dest=Path(dest);notes=Path(notes);dest.mkdir(parents=True,exist_ok=True);notes.parent.mkdir(parents=True,exist_ok=True)
    d=route(cap,pil,main)
    for name,z in dict(CAPABILITY=cap,PILOT=pil or {'status':d['pilot']},MAIN=main or {'status':d['main']},DECISION=d,VALIDATION=validation).items():
        (dest/(name+'.json')).write_text(json.dumps(clean(z),indent=2,allow_nan=False)+'\n')
    (dest/'CASES.csv').write_text(export_csv(ss));notes.write_text(report(cap,pil,main,d,validation))
    return d

def report(cap,pil,main,d,v):
    lines=['# SG4 six-site context gate — October 29, 2026','',f'**Label: {d["label"]}. No readable Eye text appeared or was sought.** Synthetic supplied-key research only. No Eye read/hash/fit, recovery-gate credit, cipher SIGNAL or family exclusion.','',
    f'Owner/orchestrator step248, lane2. UTC start {START.isoformat()}, cap12,600 seconds; UTC elapsed conservatively charged as awake on the never-sleep Mac. One serial worker, numerical pools1, inherited nice10. Owned report, results and pending files only; shared ledger/README/AGENTS/maps untouched. No other-clone writes, game, login, installation, contact, external research post, other-process intervention, settings/power or event-log access.','',
    'SG4 is exactly the step238 law: the paired121 base deck/shuffle/41–42 reservoirs and reader bank; eight conditioned sparse swaps per letter with cross probability .015673386; one quenched nonreader F triple and one N triple; lexicographic S3 gates selected by four-letter weighted syndrome mod6 with independent keyed offsets. Emit, apply core, then context gate; reset each body with four sentinel letters. No BC4/LR4 built or fitted. Source is unchanged armA+BE(3), nine pinned public books. New trial IDs and SG4/edit RNG use namespace248000000; historical109 base-key and underlying source salts remain. Both arms share each source and base key.','',
    'The context gates fix all readers. The legal core condition makes U[p] differ from the just-used reader for every reader p, proving zero adjacent doubles for every next letter and every context. After four shared decoded letters, both decks right-compose the same action, preserving one fixed output relabelling. These statements establish the mechanism, not structure-floor frequencies. TINY.json replays238 covariance fixtures and the nontrivial S3 product check.','',
    '## Stage1 capability','',
    'Fixed GX-S0 minus TB3-S0 saved contrasts are planning proxies, not measurements of SG4. Same stochastic integer S2/early-count planting as238, expected E8 decrease.10 and S2 increase15,4,096 resamples at each n, exact EN/FI balance and shared E8/S2 noise. Binding: positive mean E8 decrease and inclusive one-sided exact paired sign p<.01, ties within1e-12 dropped, no multiplicity correction. One-sided95% Clopper–Pearson power lower bound must reach.80. S2 sign and joint powers are diagnostic.','',
    '| n | Sign power | Lower95 | Joint power | Exact magnitude power | Magnitude lower95 |','|---:|---:|---:|---:|---:|---:|']
    for n,z in cap.get('by_n',{}).items():
        m=z['magnitude'];lines.append(f'|{n}|{z["E8_power"]:.6f}|{z["lower95"]:.6f}|{z["joint_power"]:.6f}|{m["power"]:.6f}|{m["lower95"]:.6f}|')
    f=cap.get('actual_tied_floor',{});lines+=['',f'Capability {cap.get("status")}; chosen pilot n={cap.get("pilot_n")}. Actual saved proxy ties={f.get("ties")}/32, conditional attainable raw p floor={f.get("attainable_raw_floor")}; TB3 self floor1. Planted replicates have no ties. Thus selected n48 has floor2^-48; n64 has2^-64.','',
    'The magnitude diagnostic is the exact paired sign-flip permutation test of the sum of rational E8 differences. Integer dynamic programming bounds its inclusive tail, refining the grid until both exact count bounds certify the same strict.01 decision. Every replication is certified; no Monte Carlo p-values or asymptotic approximation enter. Magnitude-test power is diagnostic only. Exact permutation validity assumes within-pair exchangeability/sign symmetry, stronger than a median-sign null; neither assumption follows merely from pairing distinct encoder priors.','',
    '## Preparation and frozen rule','',
    'PREPARATION.json records independent physical scatter decoding, exact238 saved codec/covariance replays, exhaustive small sign/permutation checks, PASS and every single-criterion failure, CAPABILITY FAIL, NONE, SHIFT ONLY and CANDIDATE controller/receipt/finalizer rehearsals. Mechanical runtime pilot uses4 separate pairs, with no detector, scalar, lag, onset or structure scoring. Its forecast and the main-size choice are in RUNTIME.json. protocol.sha256 seals code, inputs, streams, tests and criteria before fresh pilot draws.','',
    'Pilot and main require: all six per-packet structure floors in at least ceil(.1n) SG4 packets; zero adjacent doubles; empirical central95% S2 contains66; lower-middle b median>=110.904; positive mean TB3-minus-SG4 E8 and exact one-sided sign p<.01. Per-packet thresholds are18 passages,13 extras,4 offsets,69 closures,119 noncommuting witnesses,25 triangle agreements with no triangle failure. UNKNOWN closures earn no hit. Quantile ranks are ceil(.025n),ceil(.975n), inclusive. C6, four155 marginals, card-v3/cohort-v5, literal E8<=.227 onset, any13 and maximum run are descriptive. Onset uses exact early*1000<=227*S2 plus literal b/S2/C6 thresholds.','',
    '## Fresh cohorts','']
    for name,z in [('Pilot',pil),('Main',main)]:
        if not z:lines += [f'{name}: **{d[name.lower()]}**.',''];continue
        lines += [f'{name}: n={z["n"]}, pass={z["pass_binding"]}; reasons={z["binding"]["reasons"]}.','',
                  '| Arm | S2 median [central95] | b median | E8 median | C6 median | Six floor hits | onset | any13 / max run |','|---|---|---:|---:|---:|---|---:|---|']
        for arm,c in z['cells'].items():
            floors='/'.join(str(c['card']['structure'][k]['hits'][0]) for k in THRESHOLDS)
            lines.append(f'|{arm}|{c["S2"]["median"]} {c["S2"]["central95"]}|{c["card"]["scalars"]["b"]["median"]:.6f}|{c["E8"]["median"]:.6f}|{c["C6"]["median"]:.6f}|{floors}|{c["counts"]["onset_corner"]}/{z["n"]}|{c["runs64"]["full"]["run13"]} / {c["maximum_run"]}|')
        t=z['paired_test'];lines+=['',f'Mean paired E8 decrease={t["mean_difference"]:.9g}; signs+/-/ties={t["positive"]}/{t["negative"]}/{t["ties"]}; inclusive exact p={t["p"]:.12g}; actual conditional floor={t["attainable_raw_floor"]:.12g}. SG4-minus-TB3 sample variances: {z["paired_variance"]["sample_variance"]}; GX-S0 proxy: {cap.get("proxy_variance")}.','', '| Arm | Component | central95 | Reference | Contains |','|---|---|---|---:|---|']
        for arm,c in z['cells'].items():
            for key,x in [('C6',c['C6']),*c['marginals155'].items()]:lines.append(f'|{arm}|{key}|{x["central95"]}|{x["eye"]}|{x["inside"]}|')
            lines.append(f'|{arm}|card-v3 / cohort-v5|{c["card_v3"]} / {c["provisional_cohort_v5"]}|descriptive|—|')
        lines+=['',f'All binding criteria: {z["binding"]["criteria"]}. Zero-doubles count SG4/TB3={z["cells"]["SG4"]["card"]["doubles"]}/{z["cells"]["TB3"]["card"]["doubles"]}. Complete pooled/language component verdicts are retained in{name.upper()}.json.','']
    lines+=['## Validation and interpretation','',f'Validation {v.get("status")}: {json.dumps(v,sort_keys=True)}. Independent counters share written definitions but use separate physical scatter, scalar, detector and structure implementations. This is informed verification, not source-blind replication. All supplied public language is known input, not recovered plaintext. The owner98% plus proven-equivalence recovery gate is unchanged and unpassed.','',
    'Saved proxy power is conditional on32 saved contrasts and the planted effect; it does not guarantee physical SG4 power. No candidate, source or threshold was retuned. A finite failure applies to this prior and cohort, not the entire family. Step234 current TB3 reference is descriptive context only and is not pooled. No prohibited running-step paths or private/historical Eye inputs were accessed. Bulk stays in owned ignored generated storage with SHA256/size manifest; REPRODUCE.md gives commands.','',
    'NEXT: Diagnose the SG4 paired return-lag changes on the sealed synthetic pilot, separating synchronized copied continuations from context burn-in without retuning the encoder.']
    return '\n'.join(lines)+'\n'
