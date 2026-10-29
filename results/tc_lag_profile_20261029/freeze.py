from common import *
import shape

clock('Stage1 before protocol freeze')
old=ROOT/'results/tc_late_onset_20261029'
prior=json.loads((old/'protocol.json').read_text())
arms={
 'B1':'BE(1): one same-book length1 replacement immediately after each fork.',
 'B2':'BE(2): one same-book length2 replacement immediately after each fork.',
 'SP3':'One child per fork; three independent same-book singleton replacements at offsets1,9,17 after fork.',
 'D4':'BE(3) delayed4 positions: replace positions fork+5 through fork+7.',
 'MX':'Per fork independently choose length1 or12 with equal probability; immediate same-book block.',
 'P12':'Immediate same-book block length12, skipping any site covered by a baseline copied-motif event in any selected descendant; do not fill skipped sites elsewhere.'}
z=dict(task='step140 TC plus block edits lag shape, synthetic supplied-key only',
 start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=12600,
 owned=['results/tc_lag_profile_20261029/','notes/TC_LAG_PROFILE_20261029.md','notes/pending/step140_IDEAS_ROWS.md'],
 only_eye_inputs=dict(counts=shape.EYE_COUNTS,opportunities=shape.EYE_OPPORTUNITIES),
 primary=dict(name='D66',direction='lower is closer to Eye shape',
 formula='132 sum_i p_i log(p_i/q_i); p_i=count_i/sum first4 counts; q_i proportional opportunity_i*(14/31,1,1,1). Empty primary-return packet D66=1000000 and outside.',
 justification=['The early/plateau rate ratio from the quoted counts is14/31.',
 'A constant rate after lag4 defines the desired plateau without assuming equal bin widths.',
 'Conditioning on the return count profiles out the overall rate.',
 'Rescale every profile to66 returns to avoid rewarding low S2.',
 'This one deviance penalizes both early excess and plateau slope.',
 'Use chi-square3 .95=7.814727903251179 as a fixed geometric Eye region only; dependent pairs preclude a calibrated chi-square p-value.',
 'The Eye is slightly nonflat, so its positive D66 has a meaningful synthetic lower-tail rank.'],
 region='D66<=7.814727903251179 and at least1 primary return',eye=shape.EYE,
 rank='inclusive add-one lower rank (1+#synthetic D66<=Eye D66)/(n+1); also report both ratios descriptively'),
 saved_checks='Authenticate complete step121 confirm and pilot packet/score files against committed manifest; recount every TB3/TB6 confirmation (256 each) and T0 pilot(32); compare all64 lag counts/opportunities/S2/E8 and complete card fields; pin Stage1 receipt+scores before Stage2. Any mismatch aborts fresh draws.',
 encoder=prior['encoder_setting'],key_law='Unmodified step109 TC.makeKey/codec; historical key RNG109 salt unchanged; all trial IDs new140 namespace.',
 source=prior['source'],framing=prior['framing'],arms=arms,
 source_invariants='Unmodified Q.source(trial,A), same9 books/opening tree/keys; increasing forks2,5,9,20,24; one uniform child per fork; descendant inheritance/later overwrite; no motif reinsertion; whole plan rejected only if opening tree fails; output doubles impossible by fixed TC law, assert0. No score-based rejection. P12 alone protects baseline motif sites. No TF common-tail operation.',
 rationale=dict(B1='Smaller block might reduce persistent damage and slow the later hazard fall; early excess may defeat the joint shape test.',B2='Two-token disturbance tests short-block duration between B1 and TB3.',SP3='Separated disturbance endpoints may spread pair returns across later bins, with an explicit risk of further late suppression.',D4='Separating fork and block onset tests whether disturbance timing rather than length moves the plateau.',MX='A short/long duration mixture may smear the recovery-time distribution.',P12='Long disturbance suppresses short lags while motif protection addresses TF structure loss; no common-tail rewrite.'),
 allocation=dict(namespace=140000000,pilot_base=140020000,screen_base=140100000,confirm_base=140200000,n_pilot=32,n_screen=128,n_confirm=256,balancing='HalfEN/FI, cycle9 books; identical keys/baseline across arms; stages disjoint.',rng='SHA256 compact JSON [140000000,source,arm,trial],first32LE to historical Mulberry32',plan_cap=100000),
 pilot='Each32 arm vs fixed authenticated TB3 confirmation256: one-sided asymptotic tie/continuity-corrected MannWhitney D66 less, p<.01; all6 structure card items>=4/32,zero doubles. At most6 comparisons, report raw p without familywise claim; no arm advances =>binding STOP, no knob moves the shape.',
 screen='Each pilot passing arm128; report full card/S2/C6/E8/shape and conditioning. Confirm at most2 ordered by decreasing onset+shape count, onsetcorner,triple,corner,then fixed arm order. No additional minimum screening count.',
 confirmation='Fresh256 per selected arm. JOINT = unchanged cardv2 all6 scalars inside central95 empirical ranks7/250, each structure item>=26/256,zero doubles AND S2=66 inside same central95. Report C6 containment separately.',
 counts=dict(corner='b>=110.904 AND S2<=66',triple='corner AND C6>=32.5091324',onset_corner='triple AND E8<=.227',onset_shape='onset_corner AND D66 in frozen Eye region'),
 readings=dict(LEAD='SHAPE LEAD if any confirmed arm onset_shape>=5/256 AND JOINT AND structure',PARTIAL='SHAPE PARTIAL if some pilot arm moves shape toward Eye but joint count<5/256 or b/S2/C6 containment lost, or confirmed arm otherwise fails LEAD',OBSTRUCTION='SHAPE OBSTRUCTION if no pilot arm has p<.01 in Eye direction. Structure loss still prevents advancing and is PARTIAL if shape moves.'),
 validation='Independent shape calculation and lag recount for every saved packet; fresh all lengths/ranges/openings/no doubles/roundtrip; independent scatter decode+scalars+shape at4/arm/stage and16/confirmed arm;16 full seed replay packets. No Eye arrays/no fitting/no readability search.',
 concurrency='One active worker/thread only; waiting Python controller, one single-thread nice10 Node; no other processes touched.',
 forbidden='No raw Eye input, step122 output, scratch,private fixtures,answers,game,saves,login,contact,external posting,settings,power/event logs; all new temp/cache/bulk repository-local.',
 pins=[pin(old/'protocol.json'),pin(old/'GENERATED_MANIFEST.json'),pin(ROOT/'results/two_class_deck_20261029/worker.cjs'),pin(ROOT/'scripts/marathon8b_card_20261029.py')])
save('protocol.json',z);(OUT/'protocol.sha256').write_text(pin(OUT/'protocol.json')['sha256']+'\n')
save('HAND_FIXTURE.json',shape.fixtures());clock('Stage1 protocol frozen checkpoint')
