"""Index ASR topic locators without redistributing the interview transcript."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/developer_audio_20261016'
PATTERNS = {
    'eyes': r'\beyes?\b',
    'secrets': r'\bsecret\w*|\bmyster\w*|\bhidden\b',
    'puzzles': r'\bpuzzl\w*|\bsolv\w*',
    'cipher': r'\bcipher\w*|\bcrypt\w*|\bencod\w*|\bdecod\w*',
    'implementation': r'\bcode\b|\bcoding\b|\balgorithm\w*',
    'random': r'\brandom\w*|\bseeds?\b',
    'lore': r'\btablets?\b|\bcauldron\w*|\balchem\w*',
}


def pin(path):
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def main():
    receipt = json.loads((OUT / 'ASR_RECEIPT.json').read_text(encoding='utf-8'))
    path = ROOT / receipt['transcript']['path']
    assert pin(path) == receipt['transcript']
    rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    hits = []
    counts = {}
    for name, pattern in PATTERNS.items():
        regex = re.compile(pattern, re.I)
        selected = [(i, sorted(set(x.lower() for x in regex.findall(row['text']))))
                    for i, row in enumerate(rows) if regex.search(row['text'])]
        counts[name] = len(selected)
        for i, words in selected:
            hits.append({'segment': i, 'start': rows[i]['start'], 'end': rows[i]['end'],
                         'topic': name, 'matched_terms': words})
    result = {'status': 'UNVERIFIED_ASR_LOCATORS', 'transcript': pin(path),
              'segments': len(rows), 'audio_duration_seconds': receipt['audio_duration_seconds'],
              'last_segment_end_seconds': receipt['last_segment_end_seconds'],
              'patterns': PATTERNS, 'matching_segment_counts': counts,
              'hits': sorted(hits, key=lambda x: (x['segment'], x['topic'])),
              'limits': 'No diarization, audio verification, quotation or absence inference; '
                        'topic counts are not statistical tests or evidence of an Eye method.'}
    target = OUT / 'TOPIC_LOCATORS.json'
    if target.exists():
        raise FileExistsError('Preserve executed result')
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'matching_segment_counts': counts, 'hits': len(hits),
                      'source': pin(path)}))


if __name__ == '__main__':
    main()
