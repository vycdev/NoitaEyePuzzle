"""Independent seed, source-window, physical and metric replay of pilot only."""
from m99_1163_models import *
from m99_1163_measure import measures,commutation
from m99_1163_source import construct
def main():
    pilot=read(R/'COPYSTRUCT_PILOT1163.json');rows=[];comparison_rows=[];characters=0
    for case in pilot['rows']:
        j=case['case'];path=G/f'copy_pilot/COSET17_{j}.json';obj=read(path);seed=case['seed'];key=key_draw('COSET17',seed);assert key==obj['key']
        for u,v,w in key:
            assert 0<u<83 and 0<v<83 and u!=v and 0<=w<83 and pow(u,41,83)==pow(v,41,83)
            assert len({value('COSET17',(u,v,w),x) for x in range(83)})==83
        pt=[[None]*n for n in L]
        for w in obj['windows']:
            text=(G/f"books/PG{w['book']}.txt").read_text()[:16000];piece=text[w['offset']:w['offset']+w['length']]
            assert len(piece)==w['length'];vals=[ABC.index(c) for c in piece]
            pt[w['body']][w['start']:w['start']+w['length']]=vals
        assert all(all(v is not None for v in row) for row in pt);assert pt==obj['plaintext']
        ct=independent_encode('COSET17',key,pt);assert ct==obj['ciphertext']==encode('COSET17',key,pt)
        null=read(G/f'copy_pilot/COSET17_{j}_commuting.json');nc=encode('COSET17',key,pt,commuting=True);assert nc==null['ciphertext']
        # Complete deterministic source replay; identical held key and seed.
        dest=G/f'replay/COSET17_{j}.json';rr=construct('COSET17',obj['book'],key,seed,10,dest);assert rr['verdict']=='WITNESS';rebuilt=read(dest)
        assert rebuilt['plaintext']==pt and rebuilt['ciphertext']==ct and rebuilt['windows']==obj['windows']
        pm,ph=measures(ct);nm,nh=measures(nc);assert pm==case['positive'] and nm==case['null']
        # Independent literal matrices validate every named core-copy map.
        maps=[]
        for i,s,b,t,n in COPIES:
            f={}
            for x,y in zip(nc[i][s:s+n],nc[b][t:t+n]):
                assert y==(x+7*(b-i))%83
                assert x not in f or f[x]==y;f[x]=y
            maps.append(dict(arrows=sorted(f.items())))
        core_nc=commutation(maps);assert core_nc['noncommuting']==0
        delta=pm['noncommuting']-nm['noncommuting']
        comparison_rows.append(dict(case=j,positive_detected=pm['detected'],null_detected=nm['detected'],positive_noncommuting=pm['noncommuting'],null_noncommuting=nm['noncommuting'],raw_noncommuting_difference=delta,frozen_score_margin=case['margin'],certified_core_null_noncommuting=0,certified_core_null_defined=core_nc['defined'],core_maps=18))
        # Check detector features under a fresh common bijective glyph naming.
        sigma=list(range(83));random.Random(1163900000+j).shuffle(sigma)
        for original,expected in ((ct,pm),(nc,nm)):
            changed=[[sigma[g] for g in row] for row in original];actual,_=measures(changed)
            assert actual==expected
        rows.append(dict(case=j,seed=seed,held_key_replayed=True,full83point_phase_permutations_verified=17,source_windows=len(obj['windows']),source_characters=1027,source_reconstructed=True,physical_reencryptions=2,detectors_agree=True,common_relabelling_features_identical=True,seed_replay=pin(dest)))
        characters+=2*1027
    write(R/'REPLAY1163.json',dict(status='PASS',rows=rows,seed_replays=8,natural_source_characters=8*1027,physical_packets=16,physical_characters=characters,decoder_keys_returned=0,returned_key_reencryptions='No solver returned a key; vacuous, not16returned-key checks.',metric_original_packets=16,metric_common_relabellings=16,original_eye_reads=0))
    write(R/'COPYSTRUCT_DIAGNOSIS1163.json',dict(status='POSTHOC_DIAGNOSIS_ONLY_NO_REGRADE',rows=comparison_rows,frozen_wins=pilot['successes'],required_wins=6,raw_noncommuting_wins=sum(r['raw_noncommuting_difference']>0 for r in comparison_rows),score_failure='The minimum score includes a0/1confinement term. Every confined positive scores1; five nulls also score1because their noncommutation count exceeds119. These five pairs tie despite larger positive raw counts. This saturating score was frozen before the pilot and is retained unchanged.',null_scope='On all144certified34-cell core-copy maps, the null relabellings are commuting translations and yield0noncommuting comparisons. The frozen detector reports maximal extended windows, whose extra arrows can lie outside a certified copied core and need not be translations. Its full null maps therefore have28..870noncommuting comparisons. No assertion that every accidental/extended null hit is commuting is made.',next='Freeze a nonsaturating paired statistic and audit the relabelling guarantee on complete detected windows, then test it on a new8-case synthetic cohort. Do not reuse this pilot as fresh qualification.'))
    print('REPLAY_PASS',len(rows),characters,flush=True)
if __name__=='__main__':main()
