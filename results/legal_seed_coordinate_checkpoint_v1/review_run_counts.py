"""Independent source-only census using prefix sums, not range additions."""
from collections import Counter
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
import hashlib
import json
import re
import unicodedata

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
REFS = [
    ('EN', 'data/reference_texts/kalevala_english_pg5186.txt',
     'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
    ('FI', 'data/reference_texts/kalevala_finnish_pg7000.txt',
     '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'),
]


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def prefix_counts(text, lengths, letter=None):
    prefix = [0]
    for i in range(len(text)):
        hit = i + 2 < len(text) and text[i] == text[i+1] == text[i+2]
        prefix.append(prefix[-1] + int(hit and (letter is None or text[i] == letter)))
    intervals = []
    start = 0
    for size in lengths:
        if size >= 3:
            intervals.append((start, start + size - 2))
        start += size
    return [sum(prefix[s + end] - prefix[s + begin] for begin, end in intervals)
            for s in range(max(0, len(text) - sum(lengths) + 1))]


def literal_counts(text, lengths, letter=None):
    result = []
    for start in range(max(0, len(text) - sum(lengths) + 1)):
        total = 0
        at = start
        for size in lengths:
            body = text[at:at + size]
            total += sum(body[i] == body[i+1] == body[i+2] and
                         (letter is None or body[i] == letter)
                         for i in range(max(0, size - 2)))
            at += size
        result.append(total)
    return result


def normalize(raw, alphabet):
    text = raw.decode('utf-8')
    starts = list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    ends = list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    assert len(starts) == len(ends) == 1 and starts[0].end() < ends[0].start()
    inner = text[starts[0].end():ends[0].start()]
    upper = unicodedata.normalize('NFC', unicodedata.normalize('NFC', inner).upper())
    return ''.join(c for c in upper if c in alphabet)


def main():
    save('RUN_COUNT_REVIEW_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'references': [{'language': code, 'path': rel, 'expected_sha256': expected,
                        'alphabet': alphabet} for code, rel, expected, alphabet in REFS],
        'body_lengths': LENGTHS, 'training_fraction': 'floor(3*N/5)', 'threshold': 5,
        'method': 'Independent prefix-sum counts; compare complete arrays to literal tiny scans.',
        'scope': 'Only exact named public reference files. No producer scanner import, corpus, actual representation, candidate/truth files, scratch or ninth read. Root has seen reported aggregate results; this is an independent algorithmic replay, not a blind observation.'})
    comparisons = 0
    windows = 0
    for length in range(11):
        for chars in product('AB', repeat=length):
            text = ''.join(chars)
            for sizes in ([3], [2, 3], [3, 4]):
                for letter in (None, 'A', 'B'):
                    fast = prefix_counts(text, sizes, letter)
                    slow = literal_counts(text, sizes, letter)
                    assert fast == slow
                    comparisons += 1
                    windows += len(slow)
    save('RUN_COUNT_REVIEW_CONTROLS.json', {'status': 'PASS', 'complete_array_comparisons': comparisons,
        'literal_windows_compared': windows, 'includes_overlapping_triples_and_boundary_exclusion': True})
    save('RUN_COUNT_REVIEW_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'controls_passed_before_reference_read': True})
    rows = []
    for language, rel, expected, alphabet in REFS:
        raw = (ROOT / rel).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected
        normalized = normalize(raw, alphabet)
        text = normalized[:len(normalized) * 3 // 5]
        counts = prefix_counts(text, LENGTHS)
        histogram = Counter(counts)
        high = [i for i, count in enumerate(counts) if count >= 5]
        active = sorted({text[i] for i in range(len(text)-2) if text[i] == text[i+1] == text[i+2]})
        letters = {}
        for letter in active:
            lc = prefix_counts(text, LENGTHS, letter)
            letters[letter] = {'sum_over_all_windows': sum(lc),
                               'sum_over_threshold_windows': sum(lc[i] for i in high),
                               'threshold_windows_containing_letter': sum(lc[i] > 0 for i in high)}
        assert sum(x['sum_over_all_windows'] for x in letters.values()) == sum(counts)
        assert sum(x['sum_over_threshold_windows'] for x in letters.values()) == sum(counts[i] for i in high)
        rows.append({'language': language, 'normalized_source_length': len(normalized),
            'prefix_length': len(text), 'prefix_sha256': hashlib.sha256(text.encode()).hexdigest(),
            'window_count': len(counts), 'histogram': dict(sorted(histogram.items())),
            'windows_at_least_five': len(high), 'fraction_at_least_five': len(high)/len(counts),
            'maximum': max(counts), 'letter_attribution': letters})
    save('RUN_COUNT_REVIEW_RESULT.json', {'status': 'COMPLETE_INDEPENDENT_PREFIX_SUM_CENSUS',
        'results': rows, 'no_actual_input_read': True, 'no_truth_artifact_read_by_this_review': True,
        'producer_incident': 'Producer disclosed a broad search exposing old synthetic trace metadata. This independent scanner used only the two named public texts and does not erase that incident.',
        'interpretation': 'Post-hoc descriptive census of overlapping windows in two previously selected sources. Not a p-value, language exclusion, independent plaintext evidence, or general recency exclusion. The literal fixed-source windows lacking five XXX positions cannot realize five ABA windows under one-character depth-one pools.'})
    print(json.dumps({'status': 'COMPLETE', 'toy_array_comparisons': comparisons,
        'rows': [{k: v for k, v in r.items() if k in ('language', 'window_count', 'windows_at_least_five', 'maximum')} for r in rows]}))


if __name__ == '__main__':
    main()
