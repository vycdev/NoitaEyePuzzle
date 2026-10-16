#!/usr/bin/env python3
"""Resume55's interrupted ASR on unprocessed audio; retain both transcript parts."""
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/yle_purho_audio_20261016_public'
GEN = OUT / 'generated'
END = datetime(2026, 10, 16, 10, 30, tzinfo=timezone.utc)
ORIGINAL = ROOT / 'scripts/yle_purho_audio_locator.py'
ORIGINAL_PIN = 'aa012c097d56e092852555adc6e9d75e2f549e6b122dcefc2a32c089fcb84d20'
PARTIAL_PIN = '2966f935ec54198c198b1059570269d663596f0891c74b20f85faeae68cb774c'


def pin(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'SHA256': hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='ascii', newline='\n')


def main():
    assert datetime.now(timezone.utc) < END
    assert pin(ORIGINAL)['SHA256'] == ORIGINAL_PIN
    partial = GEN / 'TRANSCRIPT.jsonl'
    assert pin(partial)['SHA256'] == PARTIAL_PIN, 'Initial partial transcript changed.'
    first = [json.loads(line) for line in partial.read_text(encoding='utf-8').splitlines()]
    assert len(first) == 131 and abs(first[-1]['end'] - 602.56) < 0.001
    assert not (OUT / 'ASR_RECEIPT.json').exists(), 'Original pass already complete; do not resume.'
    target = GEN / 'TRANSCRIPT_REMAINDER.jsonl'
    assert not target.exists() and not (OUT / 'RESUME_STARTED.json').exists()
    os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'
    os.environ['HF_HUB_OFFLINE'] = '1'
    import av
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio
    assert importlib.metadata.version('faster-whisper') == '1.2.1'
    assert importlib.metadata.version('av') == '16.1.0'
    acquisition = json.loads((OUT / 'ACQUISITION.json').read_text(encoding='ascii'))
    assert acquisition['source'] == pin(ORIGINAL)
    for entry in acquisition['requests']:
        if entry['path'].endswith('/episode.mp3') or '/generated/model/' in entry['path']:
            assert pin(ROOT / entry['path']) == {k: entry[k] for k in ('path', 'bytes', 'SHA256')}
    offset = round((first[-1]['end'] - 8) * 16000) / 16000
    assert offset == 594.56
    options = {'language': 'fi', 'task': 'transcribe', 'beam_size': 5,
               'vad_filter': False, 'condition_on_previous_text': False}
    save(OUT / 'RESUME_STARTED.json', {'time': datetime.now(timezone.utc).isoformat(),
        'PID': os.getpid(), 'source': pin(Path(__file__)), 'original_source': pin(ORIGINAL),
        'retained_initial_partial': pin(partial), 'initial_segments': len(first),
        'initial_last_end_seconds': first[-1]['end'], 'resume_offset_seconds': offset,
        'boundary_overlap_seconds': 8, 'options': options, 'model': acquisition['model'],
        'reason': 'No matching original process, missing handle54881 and no completion receipt; cause unknown.'})
    audio = GEN / 'episode.mp3'
    with av.open(str(audio)) as container:
        duration = container.duration / av.time_base
    samples = decode_audio(str(audio), sampling_rate=16000)
    model = WhisperModel(str(GEN / 'model'), device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
    segments, info = model.transcribe(samples[round(offset * 16000):], **options)
    began = time.monotonic()
    count, last_end, progress, capped = 0, offset, 0, False
    with target.open('w', encoding='utf-8', newline='\n') as handle:
        for segment in segments:
            if datetime.now(timezone.utc) >= END:
                capped = True
                break
            row = {'start': segment.start + offset, 'end': segment.end + offset, 'text': segment.text,
                   'avg_logprob': segment.avg_logprob, 'no_speech_prob': segment.no_speech_prob}
            handle.write(json.dumps(row, ensure_ascii=False) + '\n')
            handle.flush()
            count += 1
            last_end = row['end']
            if time.monotonic() - progress >= 30:
                print(json.dumps({'segments': count, 'absolute_audio_end_seconds': last_end,
                                  'elapsed_seconds': round(time.monotonic() - began, 1)}), flush=True)
                progress = time.monotonic()
    save(OUT / 'ASR_RESUME_RECEIPT.json', {'status': 'CAPPED' if capped else 'COMPLETE_REMAINDER_LOCATOR',
        'time': datetime.now(timezone.utc).isoformat(), 'source': pin(Path(__file__)), 'model': acquisition['model'],
        'retained_initial_partial': pin(partial), 'resume_offset_seconds': offset, 'boundary_overlap_seconds': 8,
        'options': options, 'device': 'cpu', 'compute_type': 'int8', 'cpu_threads': 4,
        'packages': sorted(d.metadata['Name'] + '==' + d.version for d in importlib.metadata.distributions()),
        'audio_duration_seconds': duration, 'initial_segments': len(first), 'remainder_segments': count,
        'last_segment_end_seconds': last_end, 'processing_seconds': round(time.monotonic() - began, 3),
        'transcript_remainder': pin(target), 'canonical_payload_accesses': 0, 'audio_verified_quotes': 0,
        'limits': 'Two retained ASR parts with8s overlap, not one uninterrupted pass. No verified wording/voices or absence inference.'})
    print(json.dumps({'status': 'CAPPED' if capped else 'COMPLETE_REMAINDER_LOCATOR',
                      'segments': count, 'last_absolute_end': last_end}), flush=True)


if __name__ == '__main__':
    main()
