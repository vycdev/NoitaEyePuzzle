"""Independently grade supplied-key DECK83 controls."""
from pathlib import Path
from mv1401_launch import WORK, checkpoint, run
from nm1399_run import load, packet_for, physical, read_jsonl


def round_trips(binary, deadline, prefix):
    outcomes = {}
    for lang in ('en', 'fi'):
        packet, truth = packet_for(lang, 0)
        names = dict(enumerate(truth['key']['q']))
        moves = dict(enumerate(truth['key']['T']))
        inp = Path(f'generated/nm1399/inputs/{lang}_round.txt')
        out = WORK / 'outputs' / f'{prefix}_{lang}.json'
        timing = run(f'{prefix}_{lang}', [binary, inp, out], 300, deadline)
        native = load(out)
        witnesses = read_jsonl(Path(str(out) + '.texts.jsonl'))
        assert len(witnesses) == native['certified_completions'] == 1
        witness = witnesses[0]['witness']
        text = witness['plaintext']
        physical(packet, witness, text, names, moves)
        correct = sum(x == y for row, ref in zip(text, truth['plaintext'], strict=True)
                      for x, y in zip(row, ref, strict=True))
        assert correct == 1027
        outcomes[lang] = dict(correct=correct, total=1027, exact_messages=9, witnesses=1,
                              elapsed=native['elapsed_seconds'], timing=timing)
    return outcomes


if __name__ == '__main__':
    from mv1401_launch import OUT
    checkpoint('STAGE0', status='PASS', profile=load(OUT / 'PROFILE.json'),
               round_trips=round_trips(Path('generated/nm1399/decode'), 1200, 'baseline_round'))
