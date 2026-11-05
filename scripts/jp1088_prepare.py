"""Freeze the bounded menu and exact historical-cube comparisons."""
from jp1088_common import *
def main():
    clock('stage2_before')
    assert (R/'RESERVATIONS1088.json').exists()
    inp=read(OLD/'INPUTS.json');old=read(OLD/'generated/COLLECTED_SLOT1045.json')
    assert old['passed'] and old['cubes']==302
    outcomes={r['id']:r for r in old['rows']};calls=[]
    schedule=[('K_plant0',36),('KL_plant0',36),('K_plant0',0),('KL_plant0',0),
              ('K_plant1',0),('KL_plant1',0),('K_plant1',1),('KL_plant1',1),
              ('K_plant1',70),('KL_plant1',70),('NULL_L',0),('NULL_L',1)]
    for i,(arm,origin) in enumerate(schedule):
        row=next(x for x in inp['arms'] if x['id']==arm)
        source=ROOT/row['input'];assert sha(source)==row['input_sha256']
        cube=dict(origin=origin,path=[],depth=0)
        oldid=digest(dict(arm=arm,packet=row['input_sha256'],cube=cube));oldrow=outcomes.get(oldid)
        p=read(source);p['cube']=cube
        target=G/'benchmark_inputs'/f'K_{i:02d}_{arm}_{origin}.json';write(target,p)
        calls.append(dict(index=i,id=target.stem,arm=arm,rung='K' if arm!='NULL_L' else 'NULL_L',
                          input=pin(target),historical_id=oldid,historical_status=oldrow['status'] if oldrow else 'UNRUN',
                          historical_seconds=oldrow['seconds'] if oldrow else None,
                          cube=cube,cap_seconds=240,answer=row['answer'],null=row['null']))
    for row in inp['jobs']:
        for k in ('input','answer'):
            p=ROOT/'results/joint_long_964_20261103/generated'/('inputs' if k=='input' else 'answers')/(row['id']+'.json')
            assert sha(p)==row[k]['sha256']
    proto=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_benchmark=True,
          menu=[dict(id='TRANSPORT_MATCH',lever='Read each passage isomorph as a partial output relabelling; equate entering-state card paths only when source and three-letter entering context agree. Fold the graph forward and backward under bijective action words; enforce exact three-pair matching supports after side coordinates fix. Sum over cyclic reader ranks inside each unchanged physical-origin cube.',
                     against='964 uses integer/array paths and rediscovers long equalities; 965 uses marginal reciprocal/count checks and censored rank subcalls; 970 hard short-action priors do not retain arbitrary964 plants. This formulation keeps the unrestricted964 action family.',
                     K_backend='Task-owned965 native fork, congruence-folded paths, global rank DP, exact matching and affine table for KL only.',
                     latent_backend='Task-owned964 SMT fork with first-class guarded entering-state transport constraints; no plaintext/context supplied beyond the rung.')],
          cube_semantics='Exactly964 origin=read[0] in0..82, empty root path, no changed partition; full original K/KL or NULL_L input retained.',
          discrepancy='plant1 true read[0]=70 was UNRUN in964, not UNKNOWN. Its two true cubes are supplemental and excluded from formerly-UNKNOWN closure denominator. Four formerlyUNKNOWN K/KL cubes per plant are still included; plant0 true36 is among them.',
          prior_choice='No hard970 short-action restriction: it would discard the two arbitrary-action964 witnesses.',
          per_call_cap_seconds=240,maximum_allowed_seconds=1200,workers=1,
          budget_reason='A240-second enclosing cap leaves room for every required historical cube, a fresh soft-fault plant and conditional latent rungs inside the75-minute Stage3. Faster closure still beats the old1200-second cap; UNKNOWN remains censored.',
          calls=calls,controls='Reduced-deck brute-force plaintext-class sets; exact matching supports; both supplied full witnesses; >=4 sensitive injected faults; two own964 UNSAT NULL_K origin cubes.',
          rungs=dict(K='Original full plaintext; KL also original affine prior.',
                     P2='Both historical packets with passages and2x openings [48,48,48,10,18,10,40,40,40], clipped; no true deck or action.',
                     P0='Both historical packets with declared passages only; no plaintext/deck/action supplied.'),
          advance='At least one K cube closes SAT/UNSAT, all controls pass. Then P2 and P0, in order, within Stage3.',
          success='BEATS_CAP only if true cube yields exact plaintext or>=98%correct with every residual certified by a lawful key reencrypting all bodies, and at least half formerlyUNKNOWN cubes close. PARTIAL for some closure without this rule; WALL otherwise. UNSAT true witness is FAILED_CONTROL. Owner gate credit requires separate fresh4-plant frozen campaign.',
          fresh=dict(seed=1088101000,book_reservation=pin(R/'RESERVATIONS1088.json'),
                     recipe='Same964 context3 repaired public word-window source, fresh arbitrary legal action key and affine deck. Add one deliberately false passage only in soft_passages for ranking; it never enters equality classes or hard constraints.'),
          draft_rule='Only P2/P0 BEATS_CAP authorizes unsubmitted resumable draft, fresh4-plant owner gate first, sealed conditional singleEye phase second. No slot submission in1088.',
          scope='Synthetic only. Historical answers are exposed controls; new output sealed before fresh answer reveal. No technical-blinding claim. NoEye packet reads/hashes/fits or live M69 tree access.')
    write(R/'FORMULATIONS1088.json',proto)
    write(R/'HISTORICAL_CUBES1088.json',dict(collector=pin(OLD/'generated/COLLECTED_SLOT1045.json'),
          aggregate=pin(ROOT/'results/longjob_handover_1045_20261105/COLLECTED964.json'),
          snapshot_manifest=pin(ROOT/'results/longjob_handover_1045_20261105/generated/collected964/CALL_HASH_MANIFEST.json'),
          snapshot_state=pin(ROOT/'results/longjob_handover_1045_20261105/generated/collected964/STATE.json'),
          partition=pin(ROOT/'scripts/jl964_cube.py'),calls=calls))
    clock('stage2_menu_frozen',formulations=1,calls=len(calls),historically_unknown=sum(c['historical_status']=='UNKNOWN' for c in calls))
if __name__=='__main__':main()
