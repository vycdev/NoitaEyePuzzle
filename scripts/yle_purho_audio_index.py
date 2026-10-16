#!/usr/bin/env python3
"""55: index retained Finnish ASR parts, preserving their uncertainty/overlap."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/yle_purho_audio_20261016_public'
INITIAL_OUT = ROOT / 'results/yle_purho_audio_20261016'
PATTERNS = {name: re.compile(pattern, re.IGNORECASE) for name, pattern in {
    'game_or_guest': r'noita|purh', 'eye': r'silm|\beye',
    'secret': r'salai|mysteer|spoil', 'cipher_or_puzzle': r'krypt|arvoit|\bpulm|ratkai',
    'story_or_moral': r'tarin|moraal|etiikk'}.items()}


def pin(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'SHA256': hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='ascii', newline='\n')


def main():
    assert not (OUT / 'TOPIC_INDEX.json').exists(), 'Preserve existing source index.'
    receipt = json.loads((OUT / 'ASR_RESUME_RECEIPT.json').read_text(encoding='ascii'))
    assert receipt['status'] == 'COMPLETE_REMAINDER_LOCATOR'
    entries = [receipt['retained_initial_partial'], receipt['transcript_remainder']]
    packets, matches = [], []
    for part, entry in enumerate(entries, 1):
        path = ROOT / entry['path']
        assert pin(path) == entry
        rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
        packets.append({'part': part, 'transcript': entry, 'segments': len(rows),
                        'first_start': rows[0]['start'], 'last_end': rows[-1]['end']})
        for ordinal, row in enumerate(rows, 1):
            topics = [name for name, pattern in PATTERNS.items() if pattern.search(row['text'])]
            if topics:
                matches.append({'part': part, 'segment_ordinal': ordinal, 'start': row['start'], 'end': row['end'],
                                'topic_stems': topics, 'avg_logprob': row['avg_logprob'],
                                'no_speech_prob': row['no_speech_prob']})
    save(OUT / 'TOPIC_INDEX.json', {'status': 'AUTOMATIC_TOPIC_LOCATORS_ONLY',
        'patterns': {k: p.pattern for k, p in PATTERNS.items()}, 'parts': packets,
        'retained_segments_including_overlap': sum(p['segments'] for p in packets),
        'boundary_overlap_seconds': 8, 'indexed_segments': len(matches), 'matches': matches,
        'limits': 'No text quotations, speaker claims, verified words or absence inference. ASR garbling can hide terms; overlap is not independent evidence.'})
    save(OUT / 'SOURCE_INSPECTION.json', {'status': 'ACCESS_COMPLETE_SPEECH_UNVERIFIED',
        'time': datetime.now(timezone.utc).isoformat(), 'root_recorded_text_inspection': {
            'part1_reader': 'complete_rule_candidate read-only helper', 'part1_rows': 131,
            'part1_span_seconds': [0, 602.56], 'part2_reader': 'root', 'part2_rows': 328,
            'part2_span_seconds': [594.56, 2124.78], 'audio_listening_claimed': False},
        'provisional_context_locators': [
            {'start': 1176.4, 'end': 1276.62, 'topic': 'Interview transition and pixel-simulation/game-design origin; automatic text only.'},
            {'start': 1602.94, 'end': 1668.06, 'topic': 'Possible story/ethics/moral question, secret/spoiler and two-year discussion. Exact wording and whether it means undiscovered/unrevealed need audio verification; no Eye identification.'}],
        'verified_spoken_quotes': 0, 'new_cipher_key_or_rule': 0, 'canonical_payload_accesses': 0,
        'individual_Eye_authorship_established': False, 'is_SIGNAL': False,
        'execution_preservation': 'Original131-row partial unchanged; original process absent/missing handle and no completion receipt. Remainder uses same model/options with8s overlap. First PowerShell hidden launches failed before execution due duplicate Path/PATH; Python CREATE_NO_WINDOW launch succeeded. No complete first-pass rerun.',
        'limits': 'Metadata identifies the advertised guest, not voices. Text inspection is not complete listening or verified translation; no inference that Eye remarks are absent. No cipher run can be based on an uncertain ASR phrase.'})
    source_paths = [ROOT / 'scripts/yle_purho_audio_locator.py', ROOT / 'scripts/yle_purho_audio_resume.py', Path(__file__)]
    for directory in (INITIAL_OUT, OUT):
        save(directory / 'MANIFEST.json', {'sources': [pin(p) for p in source_paths],
            'artifacts': [pin(p) for p in sorted(directory.rglob('*')) if p.is_file() and p.name != 'MANIFEST.json'],
            'dependencies_exact': 'ASR_RESUME_RECEIPT.json in public output retains Python environment package versions; model/audio hashes in ACQUISITION.json.',
            'regeneration': 'Use a fresh owned output and original locator acquire/transcribe commands within its retained clock cap. Resume script preserves the original interruption pins, and must not be rerun against a complete fresh pass; initial-failure/process/inspection receipts are historical, not automatically reproduced.',
            'limits': 'Bulk stays ignored. Public sources may change. Original source bytes/clock guards retained. Manifest hashing/inspection does not verify speech.'})
    print(json.dumps({'parts': len(packets), 'retained_segments_with_overlap': sum(p['segments'] for p in packets),
                      'indexed_segments': len(matches), 'verified_quotes': 0, 'is_SIGNAL': False}))


if __name__ == '__main__':
    main()
