"""Metadata-only closeout of the step-1349 speech experiment; no Eye inputs."""
import as1349_cpu as a
import csv
import json
import re
import subprocess
import sys


def merged_seconds(spans):
    merged=[]
    for start,end in sorted(spans):
        start=max(1404,start); end=min(6963,end)
        if end<=start:
            continue
        if merged and start<=merged[-1][1]:
            merged[-1][1]=max(end,merged[-1][1])
        else:
            merged.append([start,end])
    return sum(e-s for s,e in merged),merged


def main():
    a.checkpoint('verification_start')
    manifest=json.loads((a.R/'chunk_manifest.json').read_text())
    texts=json.loads((a.R/'text_translation_manifest.json').read_text())
    expected=list(range(1404,6963,300))
    assert [c['start'] for c in manifest['chunks']]==expected
    assert manifest['coverage_seconds']['transcribe']==5559
    assert [c['start'] for c in texts['chunks']]==expected
    assert texts['covered_seconds']==5559
    uncertain=[]
    segments=0
    asr_seconds=0
    for chunk in manifest['chunks']:
        source=a.Path(chunk['transcribe']['path'])
        fi=json.loads(source.read_text())
        tr_path=a.B/'text_en'/('main_%04d_text_en.json'%chunk['start'])
        en=json.loads(tr_path.read_text())
        assert en['source_sha256']==a.digest(source)['sha256']
        assert len(fi['segments'])==len(en['segments'])
        assert fi['settings']==a.SETTINGS
        asr_seconds+=fi['seconds']
        for i,(s,t) in enumerate(zip(fi['segments'],en['segments'])):
            assert s['start']==t['start'] and s['end']==t['end']
            assert s['start']>=fi['start']-0.1 and s['end']<=fi['end']+2
            segments+=1
            flags=[]
            if s['avg_logprob'] < -1:
                flags.append('low_model_logprob')
            if s['compression_ratio']>2.4:
                flags.append('model_repetition_ratio')
            brackets=re.findall(r'\[[^\]]*\]',t['text'])
            if any(re.search(r'unclear|garbled|uncertain|not verified|\?',b,re.I) for b in brackets):
                flags.append('executor_uncertainty_annotation')
            if flags:
                uncertain.append(dict(chunk_start=chunk['start'],segment=i,start=s['start'],end=s['end'],flags=';'.join(flags)))
    control=json.loads((a.R/'control_comparison.json').read_text())
    assert len(control['rows'])==40
    assert len({r['anchor_seconds'] for r in control['rows']})==40
    score=[sum(r[k] for r in control['rows']) for k in ('agreement_0','agreement_plus300','agreement_plus600')]
    assert score==[25,0,0] and score[0]>=20 and min(score[0]-score[1],score[0]-score[2])>=10
    windows=json.loads((a.R/'candidate_windows.json').read_text())
    assert len({w['id'] for w in windows['windows']})==len(windows['windows'])
    done=sum('finnish' in w and 'english' in w for w in windows['windows'])
    seconds,intervals=merged_seconds([(r['start'],r['end']) for r in uncertain])
    a.write(a.R/'unclear_summary.json',dict(source_segments=segments,flagged_segments=len(uncertain),
            flagged_union_seconds=seconds,merged_intervals=intervals,
            definition='Descriptive flags: average model log probability below -1; compression ratio above 2.4; or explicit uncertainty in the executor text translation. These are posthoc quality diagnostics, not measured word-error rates or proof that unflagged speech is correct.'))
    with (a.R/'unclear_spans.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=['chunk_start','segment','start','end','flags'])
        writer.writeheader();writer.writerows(uncertain)
    backend=json.loads((a.R/'backend.json').read_text())
    backend['settings']=a.SETTINGS
    backend['initial_correctness_settings']='60-second correctness check used beam size 3; later runs use beam size 1'
    backend['text_translation']='Executor assistant translation of Finnish ASR, retained separately from direct audio translation'
    backend['initial_prompt']=None;backend['hotwords']=None
    a.write(a.R/'backend.json',backend)
    (a.R/'dependencies.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
    (a.R/'setup_log.txt').write_text((a.B/'setup.log').read_text())
    paths=[a.B/'audio.npy']
    for directory,pattern in [('transcripts','*.json'),('text_lists','*.json'),('text_en','*.json')]:
        paths.extend(sorted((a.B/directory).glob(pattern)))
    for name in ['setup.log','prepare.log','stage0.log','stage0_beam1.log','stage1.log','stage2.log','quotes.log',
                 'control_packet.json','control_packet.md','all_keyword_hits.json','review_hits.json','review_hits.md']:
        p=a.B/name
        if p.exists(): paths.append(p)
    a.write(a.R/'bulk_manifest.json',dict(artifacts=[a.digest(p) for p in paths],
            model_receipts=['model_small.json','model_large-v3-turbo.json','model_large-v3.json'],
            environment='Regenerate the local environment from dependencies.txt; disposable package caches and environment binaries are not research inputs.',
            text_translation='Retained text_lists are editorial inputs to as1349_review.py text_en; their exact SHA-256 hashes are pinned. They are not a deterministic second speech-model output.'))
    counts=json.loads((a.R/'hit_summary.json').read_text())['counts']
    with (a.R/'hit_tables.md').open('w') as f:
        f.write('# Literal keyword hits\n\nA hit segment contains at least one listed stem. Counts are descriptive, not evidence from a statistical comparison. Finnish, direct English audio translation and executor English text translation are separate methods. Broad Finnish roots include inflections and compounds and can have other meanings.\n\n')
        f.write('| Text stream | Audio minutes | Hit segments | Hit segments/hour |\n|---|---:|---:|---:|\n')
        for name,row in counts.items():
            f.write('| %s | %.2f | %d | %.2f |\n'%(name,row['audio_seconds']/60,row['hit_segments'],row['hit_segments_per_hour']))
        f.write('\n| Term group | '+' | '.join(counts)+' |\n|---|'+'---:|'*len(counts)+'\n')
        for term in next(iter(counts.values()))['terms']:
            f.write('| '+term+' | '+' | '.join(str(row['terms'][term]) for row in counts.values())+' |\n')
        f.write('\nAll times and matched groups are in keyword_hits.csv. These are ASR/text hits, not verified spoken-word counts. Noita can also be a Finnish pronoun; card/deck/language/message terms often describe spells, programming or death messages.\n')
    result=dict(core_coverage='PASS',finnish_seconds=5559,english_text_seconds=5559,
                finnish_chunks=len(expected),source_segments=segments,text_segment_alignment='PASS',
                main_asr_wall_seconds=asr_seconds,main_asr_real_time_factor=asr_seconds/5559,
                control_scores=score,accurate_windows_complete=done,accurate_windows_total=len(windows['windows']),
                eye_input_files=[],fitted_eye_searches=0,literal_eye_trials=0,crib_proposals=0,
                shared_ledgers_or_map_builds=0,
                corrections=['One extra editorial English line was rejected by the alignment assertion and corrected before that chunk was accepted.',
                             'An optional English audio pass was interrupted before its first chunk completed; it earns no coverage.',
                             'Atomic receipt writes in early workers used transient same-directory files within this step results folder. Regeneration code uses generated/as1349/tmp. No such temporary is staged.'])
    a.write(a.R/'artifact_verification.json',result)
    a.checkpoint('verification_done',finnish_seconds=5559,english_text_seconds=5559,accurate_windows_complete=done)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
