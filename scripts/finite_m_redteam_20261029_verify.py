"""Independent physical/scalar audits and post-seal old-component crossover."""
import json
from pathlib import Path
import subprocess
import numpy as np
from scipy.stats import ks_2samp, wilcoxon
import finite_m_redteam_20261029 as fresh


def physical():
    fresh.clock('physical_audit_before')
    total = 0
    for path in sorted(fresh.GEN.glob('validation_*.jsonl')):
        for line in path.open():
            p = json.loads(line)
            k = p['key']
            transcript = []
            for row in p['plaintext']:
                d = k['D'][:]
                body = []
                for letter in row:
                    if p['law'] == 'full':
                        d = [d[x] for x in k['U'][letter]]
                        body.append(d[0])
                    else:
                        body.append(d[k['R'][letter]])
                        d = [d[x] for x in k['S']]
                        for a, b in k['swaps'][letter]:
                            d[a], d[b] = d[b], d[a]
                transcript.append(body)
            assert transcript == p['S']
            total += 1
    errors = []
    checked = 0
    for path in sorted(fresh.GEN.glob('main_m*.jsonl')):
        for line in path.open():
            p = json.loads(line)
            trimmed = [np.array(a[o:], dtype=np.int64) for a, o in zip(p['S'], fresh.OPEN)]
            counts = np.bincount(np.concatenate(trimmed), minlength=83)
            value = np.sum((counts-876/83)**2/(876/83))
            errors.append(abs(value-p['scores']['b']))
            pair_counts = np.bincount(np.concatenate([a[:-1]*83+a[1:] for a in trimmed]), minlength=83**2)
            pairs = sum(len(a)-1 for a in trimmed)
            off = pair_counts.reshape(83,83)[~np.eye(83,dtype=bool)]
            value = np.sum((off-pairs/(83*82))**2/(pairs/(83*82)))
            errors.append(abs(value-p['scores']['T_b']))
            counts = np.bincount(np.concatenate([np.array(a) for a in p['S']]), minlength=83)
            value = np.sum((counts-1027/83)**2/(1027/83))
            errors.append(abs(value-p['scores']['flatness']))
            rows, opportunities = [], 0
            q = 0
            for i in range(9):
                for j in range(i+1,9):
                    d = fresh.PREFIX[q]
                    a,b = np.array(p['S'][i]),np.array(p['S'][j])
                    rows.append(int(np.count_nonzero(a[d+1:d+33] == b[d+1:d+33])))
                    opportunities += len(a[d+1:d+33])
                    q += 1
            assert sum(rows) == p['scores']['S2']
            assert sum(rows[1:]) == p['scores']['drop']
            assert opportunities == 1152
            checked += 1
    assert max(errors) < 1e-8
    # Replay two already-generated synthetic packets exactly; no extra draws counted.
    books = fresh.load_books()
    replays = 0
    for law in ['m8','m20']:
        p = json.loads(next((fresh.GEN/('main_'+law+'.jsonl')).open()))
        assert fresh.packet('main',p['trial'],law,books) == p
        replays += 1
    fresh.dump('PHYSICAL_AND_NUMPY_CHECKS.json', {
        'pass':True,'physical_packets':total,'physical_characters':1027*total,
        'main_independent_numpy_packets':checked,'max_scalar_abs_error':max(errors),
        'exact_seed_replays':replays})
    fresh.clock('physical_audit_after')


def diagnostic():
    fresh.clock('diagnostic_before')
    assert json.loads((fresh.OUT/'DIAGNOSTIC_PROTOCOL.json').read_text())['no_main_regrade']
    trials = fresh.balanced(98200000,64)
    (fresh.GEN/'diagnostic_jobs.json').write_text(json.dumps(trials)+'\n')
    subprocess.run(['node','--v8-pool-size=1',str(fresh.ROOT/'scripts/finite_m_redteam_20261029_diagnostic.cjs')],
                   cwd=fresh.ROOT,check=True,env={**fresh.os.environ,'UV_THREADPOOL_SIZE':'1'})
    books = fresh.load_books()
    # Same key/encoder on both sources; same source/encoder on both keys.
    grouped = {law:{arm:[] for arm in ['fresh_source_fresh_key','old_source_fresh_key',
                                      'fresh_source_old_key','old_source_old_key']}
               for law in ['m8','m12','m16','m20']}
    encoder_matches = 0
    with (fresh.GEN/'diagnostic_crossovers.jsonl').open('w') as f:
        for line in (fresh.GEN/'diagnostic_old_components.jsonl').open():
            old = json.loads(line)
            trial,law = old['trial'],old['law']
            pt,meta = fresh.source('diagnostic',trial,books)
            newkey = fresh.key('diagnostic',trial,law,meta['alphabet_size'])
            for source_name,plaintext in [('fresh_source',pt),('old_source',old['plaintext'])]:
                for key_name,key in [('fresh_key',newkey),('old_key',old['key'])]:
                    bodies = fresh.encode(plaintext,key)
                    if source_name == 'old_source' and key_name == 'old_key':
                        assert bodies == old['S']
                    fresh.geometry(bodies)
                    assert fresh.decode(bodies,key) == plaintext
                    assert all(x!=y for a in bodies for x,y in zip(a,a[1:]))
                    # An independent explicit site-by-site pullback validates historical keys.
                    if key_name == 'old_key':
                        other = []
                        for row in plaintext:
                            deck = key['D'][:]
                            encoded = []
                            for letter in row:
                                encoded.append(deck[key['R'][letter]])
                                nxt = [0]*83
                                for site in range(83):
                                    nxt[site] = deck[key['U'][letter][site]]
                                deck = nxt
                            other.append(encoded)
                        assert other == bodies
                        encoder_matches += 1
                    scores = {**fresh.scalar_scores(bodies),**fresh.returns(bodies)}
                    arm = source_name+'_'+key_name
                    grouped[law][arm].append(scores)
                    f.write(json.dumps({'trial':trial,'law':law,'arm':arm,'scores':scores},separators=(',',':'))+'\n')
    cells = {}
    for law,arms in grouped.items():
        cell = {arm:{s:fresh.summary([r[s] for r in rows]) for s in ['b','S2']}
                for arm,rows in arms.items()}
        def delta(left,right,score):
            a=np.array([r[score] for r in arms[left]])
            b=np.array([r[score] for r in arms[right]])
            diff=a-b
            return {'median_paired_delta':float(np.median(diff)),
                    'mean_paired_delta':float(np.mean(diff)),
                    'wilcoxon_two_sided_p':float(wilcoxon(diff).pvalue),
                    'KS_p':float(ks_2samp(a,b,method='exact').pvalue)}
        cell['source_fresh_minus_old_fixed_fresh_key']={s:delta('fresh_source_fresh_key','old_source_fresh_key',s) for s in ['b','S2']}
        cell['source_fresh_minus_old_fixed_old_key']={s:delta('fresh_source_old_key','old_source_old_key',s) for s in ['b','S2']}
        cell['key_fresh_minus_old_fixed_old_source']={s:delta('old_source_fresh_key','old_source_old_key',s) for s in ['b','S2']}
        cells[law]=cell
    fresh.dump('DIAGNOSTIC.json',{'posthoc':True,'no_main_regrade':True,
        'n_trials_per_law':64,'old_source_key_packets':256,'crossover_packets':1024,
        'old_key_explicit_physical_replays':encoder_matches,'cells':cells,
        'source_difference_identified':'Fresh source follows step91 prose: first child retains natural base fork; old step60/76 source assigns uniformly sampled distinct random fork letters to ALL children. Fresh substitutions are drawn before tree overwrite; old only after each longest opening including fork. Other distributional choices: base window136 versus400 (same marginal interior windows apart from end restriction), FI alphabet order is canonically relabeled for crossover.',
        'key_prior_comparison':'Fresh uniform cycle then uniform separated read set; old uniformly labeled reads inserted into random distinct gaps of uniform complement cycle. These are the same uniform joint separated-cycle/read prior by symmetry and constant fiber counts. Transposition/rejection laws identical. No same-seed key equality asserted.',
        'scorer':'All1280saved b,S2,drop,T_b,flatness exactly match; no scorer difference.'})
    fresh.clock('diagnostic_after')


if __name__=='__main__':
    import sys
    {'physical':physical,'diagnostic':diagnostic}[sys.argv[1]]()
