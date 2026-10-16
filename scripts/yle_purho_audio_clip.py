#!/usr/bin/env python3
"""56: fixed primary-audio verification excerpts, no transcription or cipher."""
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/yle_audio_verification_20261016'
SOURCE = ROOT / 'results/yle_purho_audio_20261016_public/generated/episode.mp3'
SOURCE_PIN = '9c09f8897247508bda36d1f9053d0b841e85b36bcf9b9b641a6212e6c72bab8f'
WINDOWS = [('candidate', 1620.0, 1632.5), ('context', 1602.94, 1668.06)]
END = datetime(2026, 10, 16, 10, 20, tzinfo=timezone.utc)


def pin(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'SHA256': hashlib.sha256(raw).hexdigest()}


def main():
    assert datetime.now(timezone.utc) < END
    assert not OUT.exists(), 'Fresh clip output required.'
    assert pin(SOURCE)['SHA256'] == SOURCE_PIN
    import av
    import numpy as np
    from faster_whisper.audio import decode_audio
    assert importlib.metadata.version('av') == '16.1.0'
    samples = decode_audio(str(SOURCE), sampling_rate=16000)
    generated = OUT / 'generated'
    generated.mkdir(parents=True)
    clips = []
    for name, start, end in WINDOWS:
        first, last = round(start * 16000), round(end * 16000)
        pcm = np.clip(samples[first:last] * 32767, -32768, 32767).astype(np.int16)
        target = generated / (name + '.mp3')
        with av.open(str(target), mode='w', format='mp3') as container:
            stream = container.add_stream('mp3', rate=16000)
            stream.bit_rate = 24000
            stream.layout = 'mono'
            frame = av.AudioFrame.from_ndarray(pcm.reshape(1, -1), format='s16', layout='mono')
            frame.sample_rate = 16000
            for packet in stream.encode(frame):
                container.mux(packet)
            for packet in stream.encode(None):
                container.mux(packet)
        clips.append({'name': name, 'source_start_seconds': start, 'source_end_seconds': end,
                      'source_samples': [first, last], 'sample_rate': 16000, 'bit_rate': 24000,
                      'layout': 'mono', 'source_PCM16_SHA256': hashlib.sha256(pcm.tobytes()).hexdigest(),
                      'file': pin(target)})
    result = {'status': 'CLIPS_CREATED_NOT_AUDIO_VERIFIED', 'time': datetime.now(timezone.utc).isoformat(),
              'source_audio': pin(SOURCE), 'executed_source': pin(Path(__file__)), 'clips': clips,
              'packages': {'av': importlib.metadata.version('av'), 'numpy': importlib.metadata.version('numpy'),
                           'faster-whisper': importlib.metadata.version('faster-whisper')},
              'verified_spoken_quotes': 0, 'new_ASR_passes': 0, 'canonical_payload_accesses': 0,
              'regeneration': 'Original fixed source/windows, Python3.12 + retained48 environment; preserve existing output and executed source. No hearing claim follows from clipping.'}
    (OUT / 'CLIPS.json').write_text(json.dumps(result, indent=2) + '\n', encoding='ascii', newline='\n')
    print(json.dumps({'status': result['status'], 'clips': clips}), flush=True)


if __name__ == '__main__':
    main()
