"""Freeze every scientific setting and code file before any synthetic draw."""
from common import *
import subprocess

def main():
    clock('1 before generator/protocol freeze')
    assert not (OUT/'FREEZE.json').exists()
    source=ROOT/'results/reader_window_bursts_20261029/eye.py'
    text=source.read_text();exact=text[text.index('NAMES='):text.index('\ndef rehearse(')]
    assert (OUT/'score327.py').read_text().endswith(exact)
    copied=(OUT/'block_null.cjs').read_text()
    original=(ROOT/'results/lf_family_joint_card_20261029/block_null.cjs').read_text()
    assert copied==original.replace("const E=require('./encoders.cjs'),ids=", "const {tagged}=require('./factory.cjs'),ids=").replace("r=E.rng('block-null',packet.trial,packet.id)","r=tagged(packet.namespace,'block-null',packet.trial,packet.id)")
    decoder=(ROOT/'scripts/marathon8b_detector_20261029.cjs').read_text()
    assert (OUT/'detector.cjs').read_text().endswith(decoder[decoder.index('function trimStarts'):])
    inputs=[
      'results/lf_family_joint_card_20261029/encoders.cjs',
      'results/lf_family_joint_card_20261029/block_null.cjs',
      'results/marathon18_late_resync_20261029/encoders.cjs',
      'results/sparse_delay_chart_20261029/encoders.cjs',
      'results/marathon18_late_resync_20261029/tc109.cjs',
      'scripts/mixing_dial_flatness_20261029.cjs','scripts/family_discrimination_20261027.cjs',
      'scripts/marathon8b_detector_20261029.cjs',
      'results/near_class_replication_20261025/generated/sources/pg1400.txt',
      'results/near_class_replication_20261025/generated/sources/pg11940.txt',
      'results/reader_window_bursts_20261029/eye.py',
      'results/reader_window_bursts_20261029/worker.cjs',
      'results/reader_window_bursts_20261029/MAIN.json',
      'results/reader_window_bursts_20261029/EYE.json']
    protocol={
      'step':338,'start':read('START.json'),'cap_seconds':12600,'research_reserve_seconds':600,'workers':1,
      'owned_paths':['results/burst_reader_calibration_20261029/','notes/BURST_READER_CALIBRATION_20261029.md','notes/pending/step338_IDEAS_ROWS.md'],
      'input_allowlist':[pin(ROOT/p) for p in inputs],
      'no_raw_eye_access':'Only the two committed step327 summaries MAIN.json and EYE.json supply spectra and published bursts; no raw Eye, fit, recovery, new cipher SIGNAL, Tier2 or recovery-gate credit.',
      'arms':{'truth':['LF4','LF3','K0','TB3'],'candidates':['LF4','LF3','K0'],'nulls':'One matched 304 block null per truth group. TB3 is the fourth truth row/challenger, not a candidate in the expressly requested4x3 matrices.'},
      'reader_key':'Step327 unchanged public TC109 m16 level3 c=.015673386 base factory, checked against full factory8 times per run. LF3/LF4/K0 share the published persistent TC8 actions; TB3 uses published TC16 base actions. LF3=(prev2sum-current)modA, LF4=(prev3sum-current)modA; zero history reset per body, temporary previous-face guard; K0/TB3 current letter.',
      'source':{
        'books':'Balanced alternating EN pg1400/A27 and FI pg11940/A30; unchanged327 normalization. One independent natural160-character root and one key per replicate, matched across all4 arms.',
        'lengths':[98,102,117,101,136,123,118,119,113],
        'order':['E1','W1','E2','W2','E3','W3','E4','W4','E5'],
        'opening_tree':'All2; E1/W1/E2 share24; W2/E3/W3/E4/W4/E5 share5; E3/E4/W4/E5 share9; E4/W4/E5 share20. Nodes processed at2,5,9,20,24. All36 exact LCPs checked in plaintext, physical ciphertext and null.',
        'mixture_weights':{'independent_same_book':.5,'near_duplicate_0_to_4_substitutions':.25,'near_duplicate_1_to_2_indels':.25},
        'mixture_unit':'Independently tagged child branch at each tree fork, before any draw. Latent branches inherit the parent160-character prototype; later descendant forks supersede its suffix. The scoring functions receive no branch/edit metadata or mixture weights.',
        'mandatory_forks':'At each fork children propose their next letter. A duplicate sibling letter is replaced uniformly from unused alphabet letters. This exact-opening constraint is separate from additional0-4 substitutions or1-2 indels strictly AFTER the fork; the zero-additional-edit case still has the mandatory fork. No ciphertext conditioning or source rejection.',
        'edits':'Substitution k uniform0..4, distinct sites after fork through159, uniformly different full-alphabet replacement including space. Indel count uniform1..2; insertion/deletion equiprobable; current suffix site uniformly selected strictly after fork; insertion symbol uniform full alphabet. Pad deletion-shortened prototype with fresh same-book natural characters; truncate to160, then crop bodies to their declared lengths. Cropping can hide edits.',
        'limits':'A declared hierarchical conditional two-book prior, not an estimate of the Eye source or edit law. Forced forks and later overwrites mean branch edit counts do not equal all pairwise text distances.'},
      'measurement':'Exactly327 counts(), burst_lengths(), likelihood() copied without changes or raw-input driver. 18 declared pairs with openings5/9/20/24; full aligned overlap; final opening equality is left anchor; truncate after last aligned equality; terminal unequal runs excluded. Independently recount every burst.',
      'S1':'Exactly327 probabilities in MAIN.json: pooled k1-k4 substitutions over25 postopening ticks, Jeffreys.5, bins1..24 and>=25; unchanged score327 code. Rehearsal must exactly equal EYE.json aggregate object, including floating-point numbers.',
      'S2':{'bins':'1..120 with Jeffreys.5 each; all selected pair bursts<=120 asserted; likelihood is sum log categorical probabilities, no burst independence claim.',
             'training':'8 held-out matched-replicate folds, fold=floor(index/2)%8, balanced EN/FI within folds. Fit each candidate only from that truth reader originals outside scored replicate fold. Exclude all4 matched originals and all4 nulls in heldout fold; no null or TB3 training. Pilot trains only on pilot, main only on main. Throwaway2-group rehearsal uses2 folds.',
             'Eye':'Use only327 published burst lists. Eye has no training membership: score with each of8 training fits, then average the8 log scores. Report fold scores. Synthetic distributions use their heldout-fold score. Finite training-fit differences remain a limitation.'},
      'argmax':'Highest log score; exact ties broken lexicographically, matching327.',
      'stages':{'rehearsal':{'namespace':338000000,'groups_per_reader':2,'complete_serialized_finalizer':True},
                'pilot':{'namespace':338100000,'groups_per_reader':32,'binding':'AUC(LF4/LF3 logratio, LF4 truth positive, LF3 truth negative)>=.75 for S1 OR S2, ties.5; else stop TOO_WEAK, no main.'},
                'main':{'namespace':338200000,'groups_per_reader':256,'binding':'Close/hash all1024 originals+1024 nulls and worker receipt before any finalization/analysis. Fixed n; no sequential acceptance.'}},
      'summary':'For each score report4x3 truth and null argmax matrices; all3 unique pairwise logratio distributions under4 truths+4 nulls, mean/sd and linear empirical quantiles0,.005,.025,.25,.5,.75,.975,.99,.995,1; Eye midrank percentile and empiricalCDF. Chance>=literal2.3e7 and exact327 LF4/LF3 ratio reported separately with empirical rate and95% binomial reference interval.',
      'verdict':{'CALIBRATED_X':'X among3 scored candidates: for EVERY other scoredY and for BOTH S1/S2, Eye log(X/Y) in X-truth central95 AND strictly above99th percentile of each other truth reader, including TB3. Does not require null rejection, which is separately reported.',
                 'ALL_MISFIT':'No candidate qualifies and, for EACH of4 truth readers, at least1 of3 Eye pairwise S2 logratios is outside that truth marginal central99. Coordinatewise rectangular diagnostic, not a simultaneous99% confidence region.',
                 'AMBIGUOUS':'Otherwise; candidate identification remains prior-conditional.',
                 'TOO_WEAK':'Binding pilot gate fails; main/calibrated verdict not run.'},
      'sealing':'Scientific code/protocol/input hashes before first throwaway; raw serialized group stream and receipt closed+hashed before each finalizer. Scores sealed as generated outputs; no blind-recovery claim (truth generated and training labels known).',
      'forbidden':'No running-step316/326/330/332/333/337 paths, raw Eye, scratch/private fixture, historical answers, game/saves/login/contact/external post, other-process intervention, system/power settings, global software or power/event logs; shared ledgers/maps/AGENTS left untouched.'}
    save('PROTOCOL.json',protocol)
    scientific=['common.py','prepare.py','factory.cjs','block_null.cjs','detector.cjs','worker.cjs','score327.py','finalize.py','run.py','report.py','PROTOCOL.json']
    save('FREEZE.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'files':[pin(OUT/n) for n in scientific]+protocol['input_allowlist']})
    clock('1 frozen before first draw checkpoint')

if __name__=='__main__':main()
