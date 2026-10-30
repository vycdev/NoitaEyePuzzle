"""Delivery-only complete seed replay after the deterministic stage1 stop."""
from run669 import *
from validate669 import validate


def main():
    clock('empty_owned_seed_replay_before')
    original = G/'factory'
    replay = G/'replay'
    replay.mkdir(exist_ok=False)
    auth = json.loads((D/'AUTHENTICATION.json').read_text())
    for r in auth['implementation'] + auth['books']:
        relative = pathlib.Path(r['owned']).relative_to('generated/factory')
        dest = replay/relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original/relative, dest)
    for name in ('probe669.cjs', 'PLAN.json'):
        shutil.copyfile(original/name, replay/name)
    e = os.environ.copy()
    e.update(PYTHONDONTWRITEBYTECODE='1', EDIT_NAMESPACE='669100000',
             NOITA_DATA_ROOT=str(replay/'public'), TMPDIR=str(G/'tmp'),
             XDG_CACHE_HOME=str(G/'cache'))
    subprocess.run(['node', '--single-threaded', '--v8-pool-size=1',
                    str(replay/'probe669.cjs')], cwd=ROOT, env=e, check=True, timeout=600)
    names = ('sources.json', 'keys.json', 'admission.json', 'legal_packets.json')
    for name in names:
        assert (original/name).read_bytes() == (replay/name).read_bytes(), name
    assert validate(original) == validate(replay)
    save(D/'SEED_REPLAY.json', dict(status='PASS', initially_empty=True,
         sources=9, key_cores=4, arm_keys=8, admission_cells=72, legal_packets=36,
         complete_byte_identical_files=[dict(original=pin(original/name), replay=pin(replay/name))
                                       for name in names],
         main_replay='NOT_APPLICABLE_MAIN_FORBIDDEN'))
    clock('empty_owned_seed_replay_checkpoint')


if __name__ == '__main__':
    main()
