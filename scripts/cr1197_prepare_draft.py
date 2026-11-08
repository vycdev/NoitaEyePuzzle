"""Build the concrete, unsubmitted long-job freeze before actual gate plants."""
import json,math
from cr1197_common import *

def main():
    clock('stage4_prepare_unsubmitted_draft')
    r=json.loads((OUT/'R_CALLS1197.json').read_text());assert r['complete']
    q=[x for x in r['rows'] if x.get('language')=='FI' and x.get('grade',{}).get('gate_success')]
    assert q,'No qualifying Finnish power return: draft prohibited'
    measured=max(x['result']['seconds'] for x in q);cap=max(3600,math.ceil(4*measured))
    max_hours=math.ceil((13*cap+1800)/3600);assert max_hours<=48
    cfg=json.loads((ROOT/'results/m1gate_1189_20261108/DECODER_FREEZE1189.json').read_text())['config']
    code=['cr1197_longjob.py','cr1197_common.py','cr1197_fresh.py','cr1197_cipher.py','cr1197_solver.py',
          'cr1197_sources.py','cr1197_stat.py','cr1197_limit.py','cr1197_parent.py','cr1197_readability.py',
          'cd1186_sources.py','cd1186_model.py','efrt959_nulls.py','m62_null_kernel.cpp','m62_null_detect.cpp',
          'm74g_1014_v3.py']
    pins=[pin(ROOT/'scripts'/n) for n in code]
    pins += [pin(ROOT/'generated/cd1186/cd1186_solver'),pin(OUT/'SOURCES1197.json'),pin(OUT/'R_CALLS1197.json'),
             pin(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json')]
    books=json.loads((OUT/'SOURCES1197.json').read_text())['books']
    pins += [x['source'] for x in books]
    for s in ['null_938_943.dylib','lm27.npy','TRAIN11.txt','TRAIN84.txt','parent_control.json']:pins.append(pin(BULK/'assets'/s))
    protocol=dict(status='UNSUBMITTED',utc=utc(),workers=1,library_threads=1,memory_per_solver_bytes=6*1024**3,
       max_hours=max_hours,cap_seconds=cap,measured_Finnish_solve_seconds=measured,qualifying_power=[x['tag'] for x in q],
       config=cfg,engine=pin(ROOT/'generated/cd1186/cd1186_solver'),pins=pins,
       plant_seed_start=1197800000,null_seed_start=1197850000,Eye_parent_seeds=list(range(1197900000,1197900004)),
       plant_languages=['EN','FI','EN','FI'],
       framing=dict(body_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],lengths=[98,102,117,101,136,123,118,119,113],
                    original_c0='excluded',alphabet='abcdefghijklmnopqrstuvwxyz ',body_reset=True,previous_letter_BOS_tau=0,no_reset_at49=True),
       freeze='All model/framing/source/solver/budget/inputs/null seeds/success rules fixed here before any actual gate draw. Smoke seeds1197503000+ and1197503100+ are separate, no gate credit.',
       source='Exact1186generator functions routed to all4EN/all4FI RESERVATIONS1197 public books; A27.',
       null_law='Matched plant nulls retain all first49 cells and per-body histograms; independently shuffle tails under fixed seeds. No redraw.',
       owner_gate='At least3/4>=98%correct with all residuals certified by legal recovered/planted full-ciphertext witnesses. All4nulls must have full legalityUNSAT proofs; anySATorCAPPEDfails (conservative stronger null rule). All8output hash commitments persisted before answer reveal.',
       Eye_policy='Only after actual fresh gatePASS: one frozen R Eye call and4matched parents, all at the same cap; all5outputs sealed before scoring. No second Eye call or language-guided key selection. A27v3 is report-only; parentUNSAT proofs are language-independent.',
       Eye_parent_law='959certificate kernel, with ALL9first49 cells fixed in addition to opening/fork/borders, per-body histograms, no doubles,83labels and every detected rich isomorph.>=30changes and>=10%unprotected sites;4distinct seeds. Feasibility conditioned, no mixing guarantee.',
       Eye_cache_path='generated/cd1186/inputs/eye_cached.json',
       Eye_packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',
       checkpoint='Atomic state and per-case output seals. SIGTERM stops after current bounded child and checkpoint; resume skips immutable completed cases. Abrupt controller death waits for the old independent watchdog receipt/deadline before any new worker; no cap reset or redraw.',
       timing='Equal native awake-time caps for all8gate/all5Eye-parent cases, with a fixed5s watchdog/output grace. A positive planted-key return must report native time<=the nominal cap. A full legalityUNSAT proof remains valid if optional boundary localization uses the rest of the cap.',
       ceiling=dict(maximum_solver_seconds=13*cap,overhead_reserve_seconds=1800,maximum_planned_hours=(13*cap+1800)/3600),
       longjob_slot='Not submitted. Future production invocation checks status only and refuses while english_kalevala is running.',
       command=f'{PYTHON} scripts/cr1197_longjob.py --protocol results/colred_1197_20261108/REQUEST_DRAFT_1197.json --state-dir generated/cr1197/longjob_gate --mode production --execute-reviewed-request')
    dump('REQUEST_DRAFT_1197',protocol)
    md=['# REQUEST_DRAFT_1197 — unsubmitted','',
        f'The exposed Finnish M1-3 R plant recovered1,026/1,027characters in{measured:.3f}native seconds, with its residual certified by exact legal-key re-encryption. This authorizes preparing this fresh owner gate; it gives no actual-input recovery permission by itself.','',
        f'The request uses one numerical worker, one library thread,6GiB per solver child, equal{cap:,}s native caps plus the fixed5s watchdog/output grace, and a{max_hours}h total job ceiling. Thirteen full-cap cases plus1,800s overhead fit within that ceiling and the48h/two-worker limits.','',
        '1. Verify all frozen code, engine, public source and asset hashes. Refuse while the Kalevala job is reported running by `~/eyeloop/longjob_runner.sh status`.','2. Generate4fresh planted cases (EN/FI/EN/FI) and4matched first49/histogram tail-shuffle nulls under the predeclared seeds. Export ciphertext-only inputs; seal all8outputs before opening evaluator answers.','3. PASS requires at least3/4plaintexts at98%correct, every residual certified by two legal keys producing the identical complete ciphertext, and4/4full legalityUNSAT null proofs. SATorCAPPEDnulls fail, regardless of language score.','4. Only PASS permits one frozen Eye R decode and4certified Eye-parent nulls with identical settings/caps. All9first49cells, per-bodyhistograms, no doubles, opening forks and rich isomorphs are preserved. Seal all5outputs before scoring or review.','',
        'Actual gate seeds1197800000–3; matched null seeds1197850000–3; Eye-parent seeds1197900000–3. None of these cases is generated in step1197. The separate smoke test uses1197503000+ seeds and an invented glyph stand-in, never Eye bytes and never owner-gate credit.','',
        'SIGTERM requests a stop at the next case checkpoint; run the same command to resume immutable completed cases. Native DFS state is not serialized. After an abrupt controller death, resume waits for the prior independent watchdog receipt/deadline before launching another worker, and never resets a case cap. SIGUSR1 is an emergency abort of the job’s own supervised child, recorded as a failed/capped case. All progress, temporary files and outputs stay under the task’s ignored generated area.','',
        'Future reviewed execution command (not run or submitted here):','',
        '```text',protocol['command'],'```','',
        'The output is local evidence for the orchestrator. No external post or message is sent. A returned Eye SAT key triggers a local review artifact; it is not automatically published as a solution.','']
    (OUT/'REQUEST_DRAFT_1197.md').write_text('\n'.join(md))
    print('DRAFT',cap,'seconds/case;',max_hours,'hours;1worker;UNSUBMITTED',flush=True)
if __name__=='__main__':main()
