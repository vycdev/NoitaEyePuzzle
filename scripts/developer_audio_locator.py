"""Public publisher audio + local ASR locator; bulk stays in ignored generated/."""
import argparse
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import time
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/developer_audio_20261016'
GEN = OUT / 'generated'
PAGE = 'https://eggplant.show/into-the-depths-noita-part-5'
FEED = 'https://thespelunkyshowlike.libsyn.com/rss'
GUID = '4c2b354e-200f-4eda-9956-d80ec2723f62'
REPO = 'Systran/faster-whisper-tiny.en'
DEADLINE = dt.datetime(2026, 10, 16, 9, 4, tzinfo=dt.timezone.utc)
GLOBAL_DEADLINE = dt.datetime(2026, 10, 17, 5, 46, 59, tzinfo=dt.timezone.utc)


def now():
    return dt.datetime.now(dt.timezone.utc)


def check_clock():
    if now() >= min(DEADLINE, GLOBAL_DEADLINE):
        raise RuntimeError('Source-access time cap reached; do not extend automatically')


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def pin(path):
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def retrieve(url, target, max_bytes):
    check_clock()
    if target.exists():
        raise FileExistsError('Preserve existing acquisition: ' + str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'NoitaEyePuzzle-public-source-research/1.0'})
    with urllib.request.urlopen(req, timeout=30) as response, target.open('wb') as output:
        headers = {'content_type': response.headers.get('Content-Type'),
                   'content_length': response.headers.get('Content-Length'),
                   'final_url': response.url, 'status': response.status}
        size = 0
        while chunk := response.read(1024 * 1024):
            check_clock()
            size += len(chunk)
            if size > max_bytes:
                raise RuntimeError('Declared acquisition size cap exceeded')
            output.write(chunk)
    return {'requested_url': url, **headers, **pin(target)}


def acquire():
    receipt = {'started_utc': now().isoformat(), 'purpose': 'ASR locator, not verified quotation',
               'python': platform.python_version(), 'requests': []}
    page_path, feed_path = GEN / 'publisher.html', GEN / 'publisher.xml'
    for url, path in [(PAGE, page_path), (FEED, feed_path)]:
        receipt['requests'].append(retrieve(url, path, 3_000_000))
    items = [x for x in ET.fromstring(feed_path.read_bytes()).findall('./channel/item')
             if x.findtext('guid') == GUID]
    assert len(items) == 1
    item = items[0]
    enclosure = item.find('enclosure')
    audio_url = enclosure.attrib['url']
    assert audio_url.startswith('https://traffic.libsyn.com/secure/thespelunkyshowlike/SSepITD5.mp3')
    assert 'SSepITD5.mp3' in page_path.read_text(encoding='utf-8')
    receipt['episode'] = {'guid': GUID, 'title': item.findtext('title'),
                          'pub_date': item.findtext('pubDate'),
                          'duration': item.findtext('{http://www.itunes.com/dtds/podcast-1.0.dtd}duration'),
                          'declared_enclosure': enclosure.attrib}
    receipt['requests'].append(retrieve(audio_url, GEN / 'episode.mp3', 160_000_000))
    model_api = GEN / 'model_metadata.json'
    receipt['requests'].append(retrieve('https://huggingface.co/api/models/' + REPO, model_api, 1_000_000))
    metadata = json.loads(model_api.read_text(encoding='utf-8'))
    revision = metadata['sha']
    wanted = [x['rfilename'] for x in metadata['siblings'] if x['rfilename'] in
              {'config.json', 'model.bin', 'tokenizer.json', 'vocabulary.txt',
               'vocabulary.json', 'preprocessor_config.json'}]
    assert {'config.json', 'model.bin', 'tokenizer.json'}.issubset(wanted)
    receipt['model'] = {'repository': REPO, 'revision': revision, 'files': wanted}
    for name in wanted:
        receipt['requests'].append(retrieve(
            'https://huggingface.co/' + REPO + '/resolve/' + revision + '/' + name,
            GEN / 'model' / name, 160_000_000))
    receipt['completed_utc'] = now().isoformat()
    # Public CDN redirects can include temporary query strings; retain stable requests.
    for request in receipt['requests']:
        request['final_host'] = urllib.parse.urlsplit(request.pop('final_url')).hostname
    save(OUT / 'ACQUISITION.json', receipt)
    print(json.dumps({'acquisition': 'complete', 'audio': receipt['requests'][2],
                      'model_revision': revision}), flush=True)


def transcribe():
    check_clock()
    os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'
    os.environ['HF_HUB_OFFLINE'] = '1'
    from faster_whisper import WhisperModel
    import av
    audio = GEN / 'episode.mp3'
    acquisition = json.loads((OUT / 'ACQUISITION.json').read_text(encoding='utf-8'))
    assert pin(audio)['sha256'] == acquisition['requests'][2]['sha256']
    for entry in acquisition['requests']:
        if '/generated/model/' in entry['path']:
            assert pin(ROOT / entry['path'])['sha256'] == entry['sha256']
    with av.open(str(audio)) as container:
        audio_seconds = container.duration / av.time_base
    model = WhisperModel(str(GEN / 'model'), device='cpu', compute_type='int8',
                         cpu_threads=4, local_files_only=True)
    options = {'language': 'en', 'beam_size': 5, 'vad_filter': False,
               'condition_on_previous_text': False}
    segments, info = model.transcribe(str(audio), **options)
    output = GEN / 'TRANSCRIPT.jsonl'
    if output.exists():
        raise FileExistsError('Preserve existing transcript')
    started = time.monotonic()
    count, last_end, last_progress = 0, 0, 0
    capped = False
    with output.open('w', encoding='utf-8', newline='\n') as handle:
        for s in segments:
            if now() >= min(DEADLINE, GLOBAL_DEADLINE):
                capped = True
                break
            handle.write(json.dumps({'start': s.start, 'end': s.end, 'text': s.text,
                                     'avg_logprob': s.avg_logprob,
                                     'no_speech_prob': s.no_speech_prob}, ensure_ascii=False) + '\n')
            handle.flush()
            count += 1
            last_end = s.end
            if time.monotonic() - last_progress >= 30:
                print(json.dumps({'segments': count, 'audio_seconds_reached': last_end,
                                  'elapsed_seconds': round(time.monotonic() - started, 1)}), flush=True)
                last_progress = time.monotonic()
    packages = sorted((d.metadata['Name'] + '==' + d.version) for d in importlib.metadata.distributions())
    receipt = {'completed_utc': now().isoformat(), 'status': 'CAPPED' if capped else 'COMPLETE',
               'python': platform.python_version(), 'packages': packages,
               'model': acquisition['model'], 'device': 'cpu', 'compute_type': 'int8',
               'cpu_threads': 4, 'options': options, 'audio_duration_seconds': audio_seconds,
               'segments': count, 'last_segment_end_seconds': last_end,
               'processing_seconds': round(time.monotonic() - started, 3), 'transcript': pin(output),
               'caution': 'ASR locator; no verified wording/speaker attribution or absence inference'}
    save(OUT / 'ASR_RECEIPT.json', receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['acquire', 'transcribe'])
    args = parser.parse_args()
    acquire() if args.mode == 'acquire' else transcribe()
