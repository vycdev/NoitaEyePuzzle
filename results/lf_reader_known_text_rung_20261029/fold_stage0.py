"""Lane-1 fold of four already-delivered, explicitly allowlisted handoffs."""
import datetime
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PAIRS = {
    256: 'LATE_RETURN_BOUND_20261029.md',
    289: 'CIPHERTEXT_ONLY_RUNG_N9_20261029.md',
    297: 'CIPHERTEXT_ONLY_N7_REDTEAM_COMPLETION_20261029.md',
    307: 'MARATHON19_SAVED_SHAPE_CENSUS_20261029.md',
}


def main():
    rows = []
    ledger = ROOT / 'notes/IDEAS.md'
    content = ledger.read_text()
    addition = '\n## Step318 lane-1 delivered handoff fold — October29,2026\n\n'
    for step, report in PAIRS.items():
        handoff = ROOT / f'notes/pending/step{step}_IDEAS_ROWS.md'
        report_path = 'notes/' + report
        # A committed final note and handoff are required; running-step paths are
        # neither inspected nor included in this allowlist.
        for path in (report_path, str(handoff.relative_to(ROOT))):
            subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + path], cwd=ROOT, check=True)
        raw = handoff.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        text = raw.decode()
        text = text.replace('../../results/', '../results/').replace('../' + report, report)
        addition += f'<!-- step318-fold sha256:{sha} path:{handoff.relative_to(ROOT)} -->\n\n{text}\n<!-- /step318-fold -->\n\n'
        rows.append({'step': step, 'handoff': str(handoff.relative_to(ROOT)),
                     'sha256': sha, 'bytes': len(raw), 'final_note': report_path})
    summary = (
        'On October 29, 2026, we added four finished research handoffs to the shared record.\n'
        'The small ciphertext-only pilot recovered its planted message, but a report replay error stopped its main test.\n'
        'The larger toy solver missed half its development messages, so its fresh recovery test was not run.\n'
        'A saved-message census found no thirteen-character return, and the late-return study left its full-model bound unresolved.\n'
        'No readable Eye text appeared, and the next study compares the LF and direct readers on paired synthetic known-text toys.\n'
    )
    # Replace only the five dated sentences at the very top.
    old_intro, remaining = content.split('\n\n', 1)
    assert len(old_intro.splitlines()) == 5
    ledger.write_text(summary + '\n' + addition + remaining)
    data_path = ROOT / 'data/research-map.json'
    data = json.loads(data_path.read_text())
    node = next(n for n in data['nodes'] if n['id'] == 'fingerprint-catalogue')
    existing = {x['path'] for x in node['evidence']}
    for row in rows:
        if row['final_note'] not in existing:
            node['evidence'].append({'path': row['final_note'], 'label':
                f"Step318 administrative fold of final step{row['step']}; original limits and unrun stages retained."})
    node['observed'] += ' Step318 lane1 folds four delivered handoffs (256/289/297/307), preserving failed controls, unrun mains and descriptive-only limits.'
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    for row in rows:
        (ROOT / row['handoff']).unlink()
    (HERE / 'STAGE0.json').write_text(json.dumps({
        'start_utc': '2026-10-29T21:18:00+00:00',
        'checkpoint_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'folded': rows, 'running_steps_excluded': [288, 291, 312, 313, 314, 315, 316, 317],
        'path_rule': 'Only the four committed final notes and their exact handoff paths; no running-step paths opened.'
    }, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
