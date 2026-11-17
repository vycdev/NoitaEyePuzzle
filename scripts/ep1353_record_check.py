"""Read-only check of named committed puzzle receipts, plus recipe equality."""
from ep1353_common import *
import subprocess


def run():
    old = ROOT / 'results/eyebudget_1352_20261117'
    checks = []
    for name in ('ROW_COUNTS.csv', 'GAUGE_COUNTS.csv', 'COUNT_CHECKS.json', 'GAUGE_CHECKS.json'):
        a, b = (old / name).read_bytes(), (R / name).read_bytes()
        assert a == b, name
        checks.append(dict(file=name, exact=True, sha256=hashlib.sha256(b).hexdigest()))
    for a, b in zip(json.loads((R/'LANGUAGE.json').read_text())['models'],
                    json.loads((old/'LANGUAGE.json').read_text())['models']):
        for k in ('full_context_bpl', 'independent_unigram_bpl', 'unconditional_message_bpl',
                  'measurements', 'same_suffix_conditioning'):
            assert a[k] == b[k], k
        assert a['native']['sha256'] == b['native']['sha256']
        checks.append(dict(language=a['language'], exact_native_and_costs=True,
                           native_sha256=a['native']['sha256']))
    dump('REBUILD', dict(status='PASS', checks=checks, row_permutations=409080))
    notes = ['notes/ASSIGNROUND_20261116.md', 'notes/EXACTMOVES_20261116.md',
             'notes/TRAJPROP_20261116.md']
    dirs = ['results/assignround_1325_20261116', 'results/exactmoves_1330_20261116',
            'results/trajprop_1335_20261116']
    files = subprocess.check_output(['git', 'ls-files', '--', *dirs], text=True).splitlines()
    terms = ('null', 'wrong', 'certif', 'witness', 'CAPPED', 'SKIPPED_RULE')
    matched = []
    for p in files:
        if not p.endswith(('.json', '.md')):
            continue
        lines = (ROOT/p).read_text().splitlines()
        hits = [dict(line=i+1, text=line.strip()[:240]) for i, line in enumerate(lines)
                if any(t.lower() in line.lower() for t in terms)]
        if hits:
            matched.append(dict(path=p, hits=hits))
    search = G/'record_search.json'
    search.write_text(json.dumps(matched, indent=2)+'\n')
    source = ROOT/dirs[2]/'UNUSED_EQUIVALENCE.json'
    equiv = json.loads(source.read_text())
    dump('RECORD_CHECK', dict(status='COMPLETE', notes=[pin(p) for p in notes],
        committed_receipt_files_searched=len(files), full_search=pin(search),
        certified_shuffled_null_found=False, certified_wrong_plaintext_found=False,
        certified_same_plaintext_alternative_keys_found=True, equivalent_key_source=pin(source),
        equivalent_key_bounds=[dict(tag=x['tag'], bound=x['independent_legal_same_ciphertext_key_lower_bound'])
                               for x in equiv['records']],
        finding='1325 failed physical replay; 1330/1335 whole-text arms capped, null arms skipped. Supplied true-key controls certify, and unused-row variations certify different keys giving identical text/ciphertext. Neither certifies a wrong plaintext or a null.'))
    clock('stage0_verified_checkpoint', status='PASS')


if __name__ == '__main__':
    run()
