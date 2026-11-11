"""Compact and document the required PDSHAPE pilot stop; no Eye scoring."""
from ps1308 import *

def span(values):return f'{min(values)}–{max(values)}/10'

def run():
    clock('closeout_before');p=read(R/'PILOT.json');v=read(R/'VERIFICATION.json');plan=read(R/'PROTOCOL.json');refs=read(R/'REFERENCES.json')
    assert not p['source_passed'] and v['passed'],'This closeout is only the mandatory source-power stop.'
    # Preserve full audit fields in ignored storage, and retain compact sample checks.
    (G/'raw_receipts').mkdir(exist_ok=True)
    for name in ('REFERENCES','PILOT'):
        path=R/f'{name}.json';raw=G/'raw_receipts'/path.name;raw.write_bytes(path.read_bytes());x=read(path)
        for c in x['checks']:
            if 'fields' in c:
                fields=c.pop('fields');c.update(fork_fields=len(fields),field_lengths=[d['f'] for d in fields],insertion_lengths=[d['delta'] for d in fields])
        x['full_sample_audit']=pin(raw);dump(name,x)
    # Keep committed text pins stable across Git's LF normalization.
    for name in ('PILOT_CROSS.csv','INHERITED_MARGINALS.csv'):
        path=R/name;raw=G/'raw_receipts'/name;raw.write_bytes(path.read_bytes())
        path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
    dump('FILE_FORMATS',dict(csv_newlines='LF in committed receipts; original native-analysis CSV bytes retained in ignored raw_receipts. Tabular values unchanged.'))
    narrow=[r for r in p['rows'] if r['law']!='C0nd'];br=[r for r in narrow if r['family']=='B'];pr=[r for r in narrow if r['family']=='P']
    table=[]
    for law in ('L1249','W4','W8','W16'):
        for lang in ('en','fi'):
            bs=[r for r in br if (r['law'],r['language'])==(law,lang)]
            pp=next(r for r in pr if (r['law'],r['language'])==(law,lang))
            table.append(f'|{law} {lang.upper()}|{span([r["composite_rejections_of10"]["P"] for r in bs])}|{span([r["composite_rejections_of10"]["T"] for r in bs])}|{pp["composite_rejections_of10"]["B"]}/10|')
    width='; '.join(f'{r["language"].upper()} {r["field"]}, e={r["e"]}: L→W16 {r["L_under_W16_rejected"]}/10, W16→L {r["W16_under_L_rejected"]}/10' for r in p['width'])
    plants=refs['training_plants']+refs['calibration_plants']+p['pilot_plants']
    doc=f'''# PDSHAPE — step1308, lane3

**NO VERDICT: the required source-separation pilot fails.** The frozen joint shape test cannot reliably distinguish a blank field followed by resumed text from the existing prose/template sources at Eye geometry. No A/B/C Eye verdict, width range, field-length estimate, new tie or template skeleton is justified. No readable Eye text appeared; no Eye key fit or decoder ran.

Stage 0 finds no exact prior test in the requested notes/index. All 864 Eye PROFILE.csv rows replay, all 98 published cells match 1274 TIES, two 1306 arms rebuild bit-exactly (two packets each), and 19 independent source/key/physical round trips pass. The frozen joint table counts **cells**, retaining 1306's full-run lengths before excluding 17 selected-class cells:

|Fork distance|Run1|Run2|Run3–4|Run5+|Eye total|1306 L1249 P mean|1306 C0nd P mean|
|---|---:|---:|---:|---:|---:|---:|---:|
|1–4|2|0|1|0|3|9.560|1.838|
|5–15|13|0|5|0|18|16.496|4.687|
|16–31|23|0|3|0|26|12.489|6.755|
|32+|34|0|0|0|34|31.511|29.584|
|Total|72|0|9|0|81|70.056|42.865|

The marginal means above are inherited English controls, not new joint Eye tests. [INHERITED_MARGINALS.csv](../results/pdshape_1308_20261111/INHERITED_MARGINALS.csv) also gives all five laws' prose run/distance bins. The 17 redundant cells and their Eye-selected S3 diagnostic are excluded from the statistic.

**Frozen models and test.** Keep all 54 PDTIES arms. Add 300 B/S arms: five laws × two languages × fixed fields 2/4/8 or geometric mean parameters 4/8 (capped 32) × substitution rates 0,1/8,1/4 × aligned/shifted resume. Resume lasts 48 letters; subsequent prose is independent. Shifted controls insert 1–3 letters. Nested forks inherit the parent; the unchanged full-copy projection and repaired source edits can overwrite nominal fields/resumes. Thus this is a projected source family, conditional on selected S3, not nine untouched natural prose forms. The same four public 1306 works are reused; no 1298 reserved work or new download is used.

Each of 354 arms has 512 training and8,192 independent calibration plants, then 10 fresh pilot plants: **{plants:,} packets**, including 3,540 pilot stand-ins. A ridge Mahalanobis score uses the 16 joint counts and each arm's training mean/covariance; inclusive upper plus-one tails use its separate calibration plants. Holm across 354 arms at .05 is applied independently to each test packet. The floor 1/8193=.00012206 is below the first threshold .05/354=.00014124. No asymptotic tail approximation is used. [Protocol](../results/pdshape_1308_20261111/PROTOCOL.json).

**Pilot: require ≥8/10 in every required arm and both languages.** A composite source is rejected only when every same-law/language alternative is rejected after Holm; “best B” is the largest surviving B p-value. B columns give the range over 15 field/noise arms, not a pooled success rate.

|Law/language|B rejected under P|B rejected under T|P rejected under best B|
|---|---:|---:|---:|
{chr(10).join(table)}

Only 30/120 narrow-law B arms reach 8/10 against both P and T; P is rejected under best B in **0/80** stand-ins. Width pilot, selected by a frozen training-only rule: **{width}**. Full 354×354 rejection counts, individual source arms, shifted/free controls and own-model rejection counts are in [PILOT.json](../results/pdshape_1308_20261111/PILOT.json) and [PILOT_CROSS.csv](../results/pdshape_1308_20261111/PILOT_CROSS.csv).

**Eye joint p-values: P=N/A, T(q)=N/A, B=N/A, shifted=N/A; C0nd=N/A.** Stage 3 main plants=0; the explicit pilot stop forbids the Eye comparison and Stage 4 hand-off. These values are unavailable, not zero or a rejection. The failure is measured source overlap, not a missing implementation, data or tail-resolution blocker. No new classes are removed; 651 remain under the existing repaired S3 branch. The historical 1274 scalar result and 1306 marginal estimates are unchanged.

Independent source/key/physical replay covers 1,081 packets/1,110,187 characters. Independent covariance/Cholesky tails, all 1,253,160 Holm values, native moments and every joint margin replay; floating-score ties are bracketed conservatively. [Verification](../results/pdshape_1308_20261111/VERIFICATION.json). Start **2026-11-11T07:09:20Z**; every UTC second is charged against 9,000s, with stage/arm checkpoints. One worker; children collected; all bulk/cache/temp writes under generated/ps1308. Historical pins and the 98%+proven-equivalence gate are unchanged, with zero recovery credit. [Reproduction and receipts](../results/pdshape_1308_20261111/REPRODUCE.md).

NEXT: Train and power-test a per-fork field/resume detector against the same projected B/P/T controls before Eye use.
'''
    (ROOT/'notes/PDSHAPE_20261111.md').write_text(doc)
    fact=f'''56. **Controlled power failure — PDSHAPE1308: no joint shape verdict.** All 864 PDTIES1306 profile rows and 98 published post-divergence cells replay; nonredundant distance bins are 3/18/26/34 and run bins 72/0/9/0. A frozen 16-cell distance×run ridge-Mahalanobis statistic excludes 17 selected-class ties. Keep 54 P/T arms; add 300 projected block-field/shifted-resume arms across L1249/W4/W8/W16/C0nd, EN/FI, fixed 2/4/8 or capped geometric 4/8 fields, noise rates 0, 1/8, 1/4 and 48-letter resume. Each arm has 512 training, 8,192 independent calibration and 10 pilot plants ({plants:,} total); Holm across 354 arms at .05 has reachable floor 1/8193 below .05/354. Required ≥8/10 source separation fails: B-under-P range{span([r['composite_rejections_of10']['P'] for r in br])}, B-under-T{span([r['composite_rejections_of10']['T'] for r in br])}; P-under-best-B range{span([r['composite_rejections_of10']['B'] for r in pr])}. Width diagnostic: {width}. Mandatory stop: main 0; Eye joint p for every family N/A; no A/B/C verdict, width/field range, new tie or skeleton. The unchanged 1306 full-copy projection can overwrite nominal fields; source/key/selected-S3 assumptions remain. Control: shifted 1–3-letter resumes and free moves, 1,081 independent source/key/physical round trips, all native moments/joint margins and 1,253,160 Holm values replay. This does not regrade1274's historical scalar result or1306's marginal precision. No readable Eye text, key fit, decoder or gate credit; 651 classes remain. [Report](PDSHAPE_20261111.md), [pilot](../results/pdshape_1308_20261111/PILOT.json), [verification](../results/pdshape_1308_20261111/VERIFICATION.json).

'''
    path=ROOT/'notes/EYE_FACTS.md';s=path.read_text();assert not re.search(r'^56\.',s,re.M)
    s=s.replace('## Constraints for the solver lanes',fact+'## Constraints for the solver lanes',1)
    constraint='- **PDSHAPE1308, lanes1–2: no field/resume or width constraint is validated.** The mandatory joint distance×run source-separation pilot fails; all new Eye joint p-values are N/A and no A/B/C verdict is issued. Keep 1306 preferences conditional, add no hard ties or skeleton, and retain 651 repaired-S3 classes and the 98%+proven-equivalence gate. See fact 56.\n\n'
    s=s.replace('## Constraints for the solver lanes\n\n','## Constraints for the solver lanes\n\n'+constraint,1);path.write_text(s)
    pending=f'''# Step1308 pending Tier1 rows

The joint shape pilot cannot reliably distinguish a blank field followed by resumed text from the existing source models at Eye geometry. Its required stop leaves every new Eye joint p-value unavailable, with no new tie, template skeleton or readable Eye text.

|Tier|Step / test|Result|Scope / receipt|
|---|---|---|---|
|1|1308-PDSHAPE-PINS|864 profile rows/98 cells exact;2 seeded arms bit-exact;19 initial round trips|[Report](../PDSHAPE_20261111.md), results/pdshape_1308_20261111/STAGE0.json|
|1|1308-PDSHAPE-SOURCE|354 arms;{plants:,} training/calibration/pilot packets; B/P/T separation fails8/10 criterion after Holm354|NO_VERDICT; main 0; Eye joint p=N/A all families; results/pdshape_1308_20261111/PILOT.json|
|1|1308-PDSHAPE-WIDTH|{width}|Synthetic diagnostic only; no Eye width/field range, skeleton or new hard tie;651 classes remain|
|1|1308-PDSHAPE-REPLAY|1081 independent source/key/physical packets;1253160 Holm values and all scalar/joint margins replay|No Eye key fit/decoder/recovery credit; results/pdshape_1308_20261111/VERIFICATION.json|
'''
    (ROOT/'notes/pending/step1308_IDEAS_ROWS.md').write_text(pending)
    dump('SUMMARY',dict(verdict='NO_VERDICT',source_power_passed=False,width_power_passed=p['width_passed'],training_plants=refs['training_plants'],calibration_plants=refs['calibration_plants'],pilot_plants=p['pilot_plants'],total_plants=plants,main_plants=0,eye_joint_p_by_family={k:None for k in ('P','T','B','S','C0nd')},eye_distance=[3,18,26,34],eye_runs=[72,0,9,0],new_ties=0,classes_removed=0,classes_remaining=651,readable_eye_text=False,eye_key_fit=False,eye_decoder=False,stage3='NOT_RUN_REQUIRED_PILOT_STOP',stage4='NOT_RUN_ONLY_VERDICT_A_AUTHORIZES_HANDOFF'))
    dump('FINAL_CODE_PINS',dict(pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ps1308*'))]))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    with (R/'BULK_MANIFEST.csv').open('w') as f:
        writer=csv.DictWriter(f,['path','bytes','sha256'],lineterminator='\n');writer.writeheader();writer.writerows(files)
    dump('BULK_MANIFEST',dict(file_count=len(files),manifest=pin(R/'BULK_MANIFEST.csv'),total_bytes=sum(v['bytes'] for v in files)))
    clock('closeout_checkpoint',packets=plants,report_words=len(doc.split()))

if __name__=='__main__':run()
