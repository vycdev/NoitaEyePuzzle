"""Retrieve the user-supplied video's public captions without account access."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
VIDEO = 'RI9DDwTVcBI'
URL = 'https://www.youtube.com/watch?v=' + VIDEO


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write('\n')


def extract_transcript(caption_path, transcript_path):
    captions = json.loads(caption_path.read_text(encoding='utf-8'))
    rows = []
    for event in captions.get('events', []):
        text = ''.join(segment.get('utf8', '') for segment in event.get('segs', []))
        text = text.strip().replace('\n', ' ')
        if text:
            rows.append((event['tStartMs'] / 1000, text))
    if not rows:
        raise ValueError('Caption response contains no text')
    with transcript_path.open('x', encoding='utf-8', newline='\n') as stream:
        for seconds, text in rows:
            stream.write(f'{int(seconds // 60):02d}:{seconds % 60:05.2f} {text}\n')
    return {'raw_events': len(captions['events']), 'text_events': len(rows),
            'words': sum(len(text.split()) for _, text in rows),
            'first_start_seconds': rows[0][0], 'last_start_seconds': rows[-1][0]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='New ignored generated/ subdirectory')
    parser.add_argument('--deps', type=Path,
                        default=ROOT / 'results/video_audio_source_v1/generated/_deps')
    args = parser.parse_args()
    out = args.out.resolve()
    allowed = ROOT / 'results/video_audio_source_v1/generated'
    if not out.is_relative_to(allowed.resolve()):
        raise ValueError('Use a new subdirectory of this result\'s generated/ storage')
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.deps.resolve()))
    from yt_dlp import YoutubeDL
    from yt_dlp.version import __version__
    if __version__ != '2026.8.19':
        raise ValueError('Install the pinned requirements first')
    # The API does not load CLI configuration. No cookies or account supplied.
    settings = {'quiet': True, 'noprogress': True, 'cachedir': False, 'noplaylist': True,
                'socket_timeout': 20, 'retries': 0, 'extractor_retries': 0,
                'js_runtimes': {'node': {}}, 'skip_download': True,
                'writeautomaticsub': True, 'subtitleslangs': ['en-orig'],
                'subtitlesformat': 'json3', 'outtmpl': str(out / (VIDEO + '.%(ext)s')),
                'overwrites': False}
    with YoutubeDL(settings) as reader:
        info = reader.extract_info(URL, download=True)
    if info['id'] != VIDEO:
        raise ValueError('Unexpected video identity')
    caption_path = out / (VIDEO + '.en-orig.json3')
    transcript_path = out / 'TRANSCRIPT.txt'
    coverage = extract_transcript(caption_path, transcript_path)
    files = {}
    for path in (caption_path, transcript_path):
        blob = path.read_bytes()
        files[path.name] = {'bytes': len(blob), 'sha256': hashlib.sha256(blob).hexdigest()}
    receipt = {'utc': datetime.now(timezone.utc).isoformat(), 'url': URL,
               'title': info.get('title'), 'uploader': info.get('uploader'),
               'duration_seconds': info.get('duration'), 'yt_dlp': __version__,
               'coverage': coverage, 'files': files,
               'scope': 'English automatic captions; no audio/video, visual inspection or account access. Not independently checked against audio.'}
    save(out / 'CAPTURE.json', receipt)
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
