#!/usr/bin/env python3
"""55: declared public Yle episode + one local Finnish ASR locator pass."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/yle_purho_audio_20261016'
GEN = OUT / 'generated'
PAGE = 'https://areena.yle.fi/1-50991482'
FEED = 'https://feeds.yle.fi/areena/v1/series/1-50780980.rss'
GUID = '1-50991482'
REPO = 'Systran/faster-whisper-tiny'
END = datetime(2026, 10, 16, 10, 30, tzinfo=timezone.utc)
GLOBAL_END = datetime(2026, 10, 17, 5, 46, 59, tzinfo=timezone.utc)


def now():
    return datetime.now(timezone.utc)


def guard():
    assert now() < min(END, GLOBAL_END), 'Original source-access window expired.'


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='ascii', newline='\n')


def pin(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'SHA256': hashlib.sha256(raw).hexdigest()}


def retrieve(url, target, cap):
    guard()
    assert not target.exists(), 'Preserve existing acquisition: ' + str(target)
    assert urllib.parse.urlsplit(url).scheme == 'https'
    target.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'NoitaEyePuzzle-public-source-research/1.0'})
    with urllib.request.urlopen(req, timeout=30) as response, target.open('wb') as handle:
        receipt = {'requested_url': url, 'status': response.status,
                   'content_type': response.headers.get('Content-Type'),
                   'advertised_content_length': response.headers.get('Content-Length'),
                   'final_host': urllib.parse.urlsplit(response.url).hostname}
        size = 0
        while chunk := response.read(1024 * 1024):
            guard()
            size += len(chunk)
            assert size <= cap, 'Public download size cap exceeded.'
            handle.write(chunk)
    return {**receipt, **pin(target)}


def acquire():
    guard()
    assert not OUT.exists(), 'Fresh source output required; preserve prior acquisitions.'
    GEN.mkdir(parents=True)
    (GEN / 'SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
    save(OUT / 'ACQUISITION_STARTED.json', {'time': now().isoformat(), 'source': pin(Path(__file__))})
    requests = []
    requests.append(retrieve(PAGE, GEN / 'publisher.html', 3_000_000))
    requests.append(retrieve(FEED, GEN / 'feed.xml', 3_000_000))
    root = ET.fromstring((GEN / 'feed.xml').read_bytes())
    items = [item for item in root.findall('./channel/item')
             if item.findtext('guid', '').strip() in (GUID, PAGE)]
    assert len(items) == 1, 'Require unique advertised target episode.'
    item = items[0]
    enclosure = item.find('enclosure')
    assert enclosure is not None and enclosure.attrib.get('type', '').startswith('audio/')
    url = enclosure.attrib['url']
    hostname = urllib.parse.urlsplit(url).hostname
    assert hostname and (hostname.endswith('.yle.fi') or hostname.endswith('.akamaized.net'))
    save(OUT / 'DECLARED_EPISODE.json', {'time': now().isoformat(), 'page': PAGE, 'feed_url': FEED,
        'guid': item.findtext('guid'), 'title': item.findtext('title'), 'pub_date': item.findtext('pubDate'),
        'duration': item.findtext('{http://www.itunes.com/dtds/podcast-1.0.dtd}duration'),
        'declared_enclosure': enclosure.attrib, 'feed_receipt': requests[-1], 'api_or_login_accesses': 0})
    requests.append(retrieve(url, GEN / 'episode.mp3', 160_000_000))
    requests.append(retrieve('https://huggingface.co/api/models/' + REPO, GEN / 'model_metadata.json', 1_000_000))
    metadata = json.loads((GEN / 'model_metadata.json').read_bytes())
    revision = metadata['sha']
    assert len(revision) == 40 and all(ch in '0123456789abcdef' for ch in revision)
    wanted = sorted(r['rfilename'] for r in metadata['siblings'] if r['rfilename'] in
                    {'config.json', 'model.bin', 'tokenizer.json', 'vocabulary.txt', 'vocabulary.json', 'preprocessor_config.json'})
    assert {'config.json', 'model.bin', 'tokenizer.json'} <= set(wanted)
    for name in wanted:
        requests.append(retrieve('https://huggingface.co/' + REPO + '/resolve/' + revision + '/' + name,
                                 GEN / 'model' / name, 160_000_000))
    receipt = {'status': 'ACQUIRED_PUBLIC_SOURCE_AND_MODEL', 'completed_utc': now().isoformat(),
               'python': platform.python_version(), 'source': pin(Path(__file__)),
               'episode': json.loads((OUT / 'DECLARED_EPISODE.json').read_text()),
               'model': {'repository': REPO, 'revision': revision, 'files': wanted}, 'requests': requests,
               'Steam_login_API_key_cookie_accesses': 0, 'canonical_payload_accesses': 0,
               'limits': 'Ordinary public page/RSS enclosure and anonymous model files; no speech verified or cipher claim.'}
    save(OUT / 'ACQUISITION.json', receipt)
    print(json.dumps({'status': receipt['status'], 'audio': requests[2], 'model_revision': revision}), flush=True)


def transcribe():
    guard()
    os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'
    os.environ['HF_HUB_OFFLINE'] = '1'
    from faster_whisper import WhisperModel
    import av
    assert importlib.metadata.version('faster-whisper') == '1.2.1'
    assert importlib.metadata.version('av') == '16.1.0'
    receipt = json.loads((OUT / 'ACQUISITION.json').read_text(encoding='ascii'))
    assert pin(Path(__file__)) == receipt['source'], 'Executed source changed after acquisition.'
    for entry in receipt['requests']:
        if entry['path'].endswith('/episode.mp3') or '/generated/model/' in entry['path']:
            assert pin(ROOT / entry['path']) == {k: entry[k] for k in ('path', 'bytes', 'SHA256')}
    audio = GEN / 'episode.mp3'
    with av.open(str(audio)) as container:
        duration = container.duration / av.time_base
    assert 2000 < duration < 2300, 'Unexpected episode duration.'
    output = GEN / 'TRANSCRIPT.jsonl'
    assert not output.exists(), 'Preserve existing transcript.'
    model = WhisperModel(str(GEN / 'model'), device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
    options = {'language': 'fi', 'task': 'transcribe', 'beam_size': 5, 'vad_filter': False, 'condition_on_previous_text': False}
    segments, info = model.transcribe(str(audio), **options)
    began = time.monotonic()
    last_end, count, progress, capped = 0, 0, 0, False
    with output.open('w', encoding='utf-8', newline='\n') as handle:
        for segment in segments:
            if now() >= min(END, GLOBAL_END):
                capped = True
                break
            handle.write(json.dumps({'start': segment.start, 'end': segment.end, 'text': segment.text,
                                     'avg_logprob': segment.avg_logprob, 'no_speech_prob': segment.no_speech_prob},
                                    ensure_ascii=False) + '\n')
            handle.flush()
            count += 1
            last_end = segment.end
            if time.monotonic() - progress >= 30:
                print(json.dumps({'segments': count, 'audio_seconds_reached': last_end,
                                  'elapsed_seconds': round(time.monotonic() - began, 1)}), flush=True)
                progress = time.monotonic()
    result = {'status': 'CAPPED' if capped else 'COMPLETE_ASR_LOCATOR', 'completed_utc': now().isoformat(),
              'python': platform.python_version(), 'packages': sorted(d.metadata['Name'] + '==' + d.version for d in importlib.metadata.distributions()),
              'model': receipt['model'], 'device': 'cpu', 'compute_type': 'int8', 'cpu_threads': 4, 'options': options,
              'audio_duration_seconds': duration, 'segments': count, 'last_segment_end_seconds': last_end,
              'processing_seconds': round(time.monotonic() - began, 3), 'transcript': pin(output),
              'audio_verified_quotes': 0, 'canonical_payload_accesses': 0,
              'limits': 'Automatic Finnish text locator only: no verified words/voice/translation or Eye-remark absence inference.'}
    save(OUT / 'ASR_RECEIPT.json', result)
    print(json.dumps(result), flush=True)


def finalize():
    """Metadata preservation only; no media/cipher inference or clock extension."""
    assert OUT.is_dir()
    save(OUT / 'MANIFEST.json', {'source': pin(Path(__file__)),
        'artifacts': [pin(path) for path in sorted(OUT.rglob('*')) if path.is_file() and path.name != 'MANIFEST.json'],
        'regeneration': ['python scripts/yle_purho_audio_locator.py acquire --out FRESH_OWNED_RESULTS_PATH',
            'results/developer_audio_20261016/generated/venv/Scripts/python.exe scripts/yle_purho_audio_locator.py transcribe --out FRESH_OWNED_RESULTS_PATH',
            'python scripts/yle_purho_audio_locator.py finalize --out FRESH_OWNED_RESULTS_PATH'],
        'dependencies': 'Existing48 local environment; exact package list in ASR_RECEIPT when completed; pinned multilingual tiny model.',
        'limits': 'Public feeds/CDN files can change: compare hashes. Fresh outputs only; original scientific clock guards retained. No verified speech/absence claim.'})
    print(json.dumps({'manifest': pin(OUT / 'MANIFEST.json')}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('acquire', 'transcribe', 'finalize'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    OUT = args.out.resolve()
    assert OUT.is_relative_to(ROOT / 'results'), 'Owned output must stay within repository results.'
    GEN = OUT / 'generated'
    {'acquire': acquire, 'transcribe': transcribe, 'finalize': finalize}[args.mode]()
