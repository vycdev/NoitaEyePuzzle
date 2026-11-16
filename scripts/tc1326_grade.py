"""Grade only three sealed synthetic plants, with independent deck replay."""
from tc1326_common import *
import numpy as np

def independent_replay(packet, key, text):
    n, a = packet['n'], packet['a']
    rs = [n * j // a for j in range(a)]
    assert (n, a) == (29, 27) and packet['readers'] == rs
    assert list(map(len, text)) == L == list(map(len, packet['ciphertext']))
    assert list(map(len, packet['crib'])) == L
    assert all(type(x) is int and 0 <= x < a for row in text for x in row)
    assert sorted(key['q']) == list(range(n)) and len(key['T']) == a
    assert key['T'][0] == list(range(n))
    for j, move in enumerate(key['T']):
        assert sorted(move) == list(range(n))
        seen, cycles = set(), 0
        for i in range(n):
            if i in seen:
                continue
            cycles += 1
            while i not in seen:
                seen.add(i)
                i = move[i]
        assert n-cycles in (0, 2), 'L1249_EVEN_DEFECT_AT_MOST_TWO'
        assert all((move[r]+1) % n != rs[j] for r in rs)
    cipher, decoded = [], []
    # Explicitly move each card to its destination, independently of the
    # frozen vector pull implementation used by the search program.
    for row, observed in zip(text, packet['ciphertext']):
        deck, emitted, recovered = key['q'][:], [], []
        for x, y in zip(row, observed):
            location = deck.index(y)
            assert location in rs
            recovered.append(rs.index(location))
            emitted.append(deck[rs[x]])
            next_deck = [None] * n
            destinations = {(v+1) % n: dest for dest, v in enumerate(key['T'][x])}
            for old_location, card in enumerate(deck):
                next_deck[destinations[old_location]] = card
            deck = next_deck
        cipher.append(emitted)
        decoded.append(recovered)
    known = sum(x is not None for row in packet['crib'] for x in row)
    hits = sum(x is not None and x == y for row, out in zip(packet['crib'], text)
               for x, y in zip(row, out))
    assert known == hits == 511
    assert cipher == packet['ciphertext'] and decoded == text
    return dict(legal_L1249=True, independent_reencryption=True,
                independent_decode=True, messages=9, reencryption_characters=1027,
                supplied_characters=known, supplied_matches=hits)

def historical_namespace():
    # Restore the exact 1298 grade function and its frozen dependencies without
    # importing modules whose top-level setup writes historical storage.
    namespace = dict(np=np, Path=Path, G=ROOT / 'generated/tt1298')
    defs(ROOT / 'scripts/tq1283_common.py',
         {'readers', 'inverse', 'defect', 'legal', 'encrypt', 'decrypt', 'certificate'}, namespace)
    defs(ROOT / 'scripts/tq1283_replay.py', {'physical', 'projection'}, namespace)
    defs(ROOT / 'scripts/tq1283_model.py', {'lm_score'}, namespace)
    defs(ROOT / 'scripts/tt1298_run.py', {'grade'}, namespace)
    return namespace

def run():
    clock('stage1_grade_before')
    seal = read(R / 'INTERIM_SEAL.json')
    # Refuse to open an answer until the exact seal and grader are committed.
    committed = subprocess.check_output(['git', 'show', 'HEAD:' + str(
        (R / 'INTERIM_SEAL.json').relative_to(ROOT))])
    assert hashlib.sha256(committed).hexdigest() == pin(R / 'INTERIM_SEAL.json')['sha256']
    for frozen in seal['graders']:
        assert pin(ROOT / frozen['path']) == frozen
    for model in read(OLD / 'LM.json')['models']:
        for field in ('tables', 'native_table'):
            assert pin(ROOT / model[field]['path']) == model[field]
    ns = historical_namespace()
    replay_rows = []
    for row in seal['rows']:
        assert row['tag'] in SELECTED
        for field in ('output', 'input'):
            assert pin(ROOT / row[field]['path']) == row[field]
        packet, out = read(ROOT / row['input']['path']), read(ROOT / row['output']['path'])
        replay_rows.append(dict(tag=row['tag'], **independent_replay(packet, out['key'], out['plaintext'])))
    write(R / 'PREANSWER_REPLAY.json', dict(status='PASS', utc=utc(), rows=replay_rows,
          all_three_replayed_before_any_answer=True, seal=pin(R / 'INTERIM_SEAL.json')))
    checkpoint('stage1_three_keys_independently_replayed_before_answers')
    grades = []
    for row in seal['rows']:
        tag = row['tag']
        answer_path = ROOT / 'generated/tt1298/long_answers' / (tag + '.json')
        assert pin(answer_path)['sha256'] == row['answer_sha256']
        assert answer_path.stat().st_size == row['answer_bytes']
        answer = read(answer_path)
        packet, out = read(ROOT / row['input']['path']), read(ROOT / row['output']['path'])
        assert answer['law'] == 'L1249'
        independent_replay(packet, answer['key'], answer['plaintext'])
        original_grade = ns['grade'](packet, answer, out)
        differences = [[b, t] for b, (truth, result) in enumerate(zip(answer['plaintext'], out['plaintext']))
                       for t, (x, y) in enumerate(zip(truth, result)) if x != y]
        assert original_grade['correct'] == 1027-len(differences)
        grades.append(dict(tag=tag, correct=original_grade['correct'], total=1027,
            accuracy=original_grade['correct']/1027, residual_differences=len(differences),
            difference_positions=differences, certificate=True, legal_L1249=True,
            reencryption_messages=9, supplied_matches=511,
            every_residual_difference_ciphertext_equivalent=True,
            equivalence_proof='Both complete texts independently re-encrypt to the identical nine ciphertexts under legal L1249 keys; no residual differences makes the check trivial.' if not differences else
                'Both complete texts independently re-encrypt to the identical nine ciphertexts under legal L1249 keys.',
            at_least_98_percent=original_grade['correct'] >= 1007,
            charged_worker_seconds=row['charged_seconds'], original_1298_grade=original_grade))
    write(R / 'GRADES.json', dict(status='PASS', graded_utc=utc(), rows=grades,
        seal_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        answers_opened=list(SELECTED), unopened_answers=['fresh_1_en_plant', 'fresh_4_en_shuffled', 'fresh_5_fi_free'],
        readable_synthetic_recovery=any(x['at_least_98_percent'] for x in grades),
        nulls_terminal=False, owner_gate_credit=0, p83_credit=0, Eye_access=False,
        scope='p29 proxy, 511 supplied prefix characters, names unknown; terminal plants only.'))
    checkpoint('stage1_terminal_cases_graded')
    print(json.dumps(grades))

if __name__ == '__main__':
    run()
