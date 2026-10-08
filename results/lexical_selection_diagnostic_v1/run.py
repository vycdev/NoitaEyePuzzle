"""Frozen lexical-segmentation diagnostic on previously published control keys."""
from collections import Counter
from datetime import datetime, timezone
from itertools import product
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
TRIAL = ROOT / 'results/context_search_trial_v1'
REFERENCES = [
    ('en', 'data/reference_texts/kalevala_english_pg5186.txt',
     'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
    ('fi', 'data/reference_texts/kalevala_finnish_pg7000.txt',
     '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')]
INPUT = 'results/context_search_trial_v1/SOLVER_INPUT.json'
PRIOR = 'results/recency_channel_diagnostic_v1/RESULT.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')


def logadd(a, b):
    if a == -math.inf:
        return b
    if b == -math.inf:
        return a
    m = max(a, b)
    return m + math.log1p(math.exp(min(a, b) - m))


def token_probabilities(words, letters, alphabet):
    # A normalized token distribution: half empirical whole words, half
    # smoothed single letters. Duplicate one-letter tokens combine.
    total_words = sum(words.values())
    total_letters = sum(letters.values())
    probs = {w: 0.5 * c / total_words for w, c in words.items()}
    for c in alphabet:
        probs[c] = probs.get(c, 0.0) + 0.5 * (letters[c] + 0.5) / (total_letters + 0.5 * len(alphabet))
    assert abs(sum(probs.values()) - 1) < 1e-10
    return probs


def compile_model(probs):
    trie = {}
    length_mass = Counter()
    for word, p in probs.items():
        node = trie
        for c in word:
            node = node.setdefault(c, {})
        node[None] = math.log(p)
        length_mass[len(word)] += p
    return trie, length_mass


def score(text, model):
    trie, length_mass = model
    n = len(text)
    dp = [-math.inf] * (n + 1)
    dp[0] = 0.0
    for i in range(n):
        node = trie
        for j in range(i, n):
            node = node.get(text[j])
            if node is None:
                break
            if None in node:
                dp[j + 1] = logadd(dp[j + 1], dp[i] + node[None])
    # Condition the renewal process on having a token boundary at length n.
    # This normalizer depends only on the model and length, not candidate text.
    z = [0.0] + [-math.inf] * n
    for j in range(1, n + 1):
        for length, p in length_mass.items():
            if length <= j:
                z[j] = logadd(z[j], z[j - length] + math.log(p))
    return dp[n] - z[n]


def brute_weight(text, probs):
    if not text:
        return 1.0
    return sum(p * brute_weight(text[len(w):], probs)
               for w, p in probs.items() if text.startswith(w))


def tiny_controls():
    probs = token_probabilities(Counter({'A': 2, 'AB': 3, 'BA': 1}), Counter({'A': 6, 'B': 4}), 'AB')
    model = compile_model(probs)
    checked = 0
    for n in range(7):
        strings = [''.join(x) for x in product('AB', repeat=n)]
        weights = [brute_weight(s, probs) for s in strings]
        normalizer = sum(weights)
        for s, weight in zip(strings, weights):
            assert abs(math.exp(score(s, model)) - weight / normalizer) < 1e-12
            checked += 1
        assert abs(sum(math.exp(score(s, model)) for s in strings) - 1.0) < 1e-12
    return {'status': 'PASS', 'exhaustive_strings': checked,
            'lengths': [0, 6], 'checks': 'Explicit segmentation recursion and exhaustive length normalization'}


def train(raw, alphabet):
    text = raw.decode('utf-8')
    starts = list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    ends = list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    assert len(starts) == len(ends) == 1 and starts[0].end() < ends[0].start()
    text = unicodedata.normalize('NFC', unicodedata.normalize('NFC', text[starts[0].end():ends[0].start()]).upper())
    normalized = ''.join(c for c in text if c in alphabet)
    cut = 3 * len(normalized) // 5
    words = Counter()
    seen = 0
    # Only complete source words wholly inside the training prefix are kept.
    # Letters outside this alphabet delimit words, as punctuation does.
    for match in re.finditer('[' + alphabet + ']+', text):
        word = match.group(0)
        seen += len(word)
        if seen <= cut:
            words[word] += 1
        else:
            break
    letters = Counter(normalized[:cut])
    probs = token_probabilities(words, letters, alphabet)
    return probs, {'training_end': cut, 'training_sha256': sha(normalized[:cut].encode('utf-8')),
                   'word_tokens': sum(words.values()), 'word_types': len(words), 'max_word_length': max(map(len, words))}


def main():
    pins = {p: sha((ROOT / p).read_bytes()) for p in [INPUT, PRIOR, 'results/context_search_trial_v1/PREPARE_RESULT.json']}
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': sha(Path(__file__).read_bytes()),
        'saved_control_pins': pins, 'references': REFERENCES,
        'training': 'Same first floor(3N/5) normalized characters as previous character model; use only complete source words within this prefix.',
        'score': 'Exact marginal over every segmentation into tokens. Token law: 0.5 empirical training words plus 0.5 smoothed training unigrams, pseudocount0.5. Condition on a boundary at each body length; reset segmentation per body. No tuning or lexical truth lookup.',
        'menu': 'All 40 previously published candidate records, including known truth and known-answer repairs. Replace character likelihood with lexical likelihood; also report adding each unchanged channel likelihood with coefficient1. No new candidate search.',
        'scope': 'Post-answer diagnostic, not fresh recovery. No Eye/private/raw/ninth input. Book files contain targets but only training prefixes feed word probabilities.'})
    save('CONTROLS.json', tiny_controls())
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    for p, h in pins.items():
        assert sha((ROOT / p).read_bytes()) == h
    prep = json.loads((TRIAL / 'PREPARE_RESULT.json').read_bytes())
    known_models = {x['language']: x for x in prep['models']}
    models, training = {}, []
    for lang, rel, expected, alphabet in REFERENCES:
        raw = (ROOT / rel).read_bytes()
        assert sha(raw) == expected
        probs, meta = train(raw, alphabet)
        assert meta['training_sha256'] == known_models[lang]['training_sha256']
        assert meta['training_end'] == known_models[lang]['training_end']
        save(lang + '_token_probabilities.json', probs)
        models[alphabet] = compile_model(probs)
        training.append({'language': lang, **meta})
    cases = {x['case_id']: x for x in json.loads((ROOT / INPUT).read_bytes())['cases']}
    prior = json.loads((ROOT / PRIOR).read_bytes())
    rows = []
    for row in prior['rows']:
        result = {k: row[k] for k in ['case_id', 'candidate', 'status']}
        if row['map'] is not None:
            case = cases[row['case_id']]
            alphabet = case['alphabet']
            lexical = sum(score(''.join(alphabet[row['map'][c]] for c in body), models[alphabet]) for body in case['ciphertext_bodies'])
            result.update(exact_key=row['exact_key'], character_errors=row['character_errors'], violations=row['violations'], lexical_score=lexical)
            for name in ['uniform', 'coverage_first']:
                channel = row[name + '_channel']['log_probability']
                result[name + '_joint'] = None if channel is None else lexical + channel
        rows.append(result)
    summaries = []
    for case_id in cases:
        group = [r for r in rows if r['case_id'] == case_id and 'lexical_score' in r]
        true = next(r for r in group if r['candidate'] == 'known_true_key')
        summary = {'case_id': case_id}
        for metric in ['lexical_score', 'uniform_joint', 'coverage_first_joint']:
            wrong = [r for r in group if not r['exact_key'] and not r['violations'] and r[metric] is not None]
            best = max(wrong, key=lambda r: r[metric]) if wrong else None
            summary[metric] = {'known_true_score': true[metric],
                'best_legal_wrong': None if best is None else best['candidate'],
                'wrong_minus_truth': None if best is None else best[metric] - true[metric],
                'strict_wrong_above_truth': [r['candidate'] for r in wrong if r[metric] > true[metric] + 1e-8]}
        summaries.append(summary)
    save('RESULT.json', {'status': 'POST_ANSWER_DIAGNOSTIC_COMPLETE', 'training': training, 'rows': rows, 'summaries': summaries,
        'limits': 'Known answers are deliberately in a reused candidate pool. This tests selection errors only, not recovery, generalization, or an Eye key. Boundary tokens are assumed complete at each body edge; out-of-vocabulary words fall back to characters. One book per language.',
        'eye_input_access': False, 'recovery_gate': 'UNCHANGED'})
    print(json.dumps({'status': 'COMPLETE', 'rows': len(rows), 'summaries': summaries}))


if __name__ == '__main__':
    main()
