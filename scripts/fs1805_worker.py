"""Run one puzzle child under the frozen pre-exec footprint guard."""
from pathlib import Path
import sys

from fs1805_run import WORK
from ft1578_runtime import read, write


def main(limit, phase, *args):
    import js1789_worker as frozen
    import sh1723_guarded_worker as guard

    frozen.WORK, frozen.ASSETS = WORK, WORK / 'assets'
    if phase == 'roundtrip':
        from fs1795_checks import single
        guard.worker.ASSETS = frozen.ASSETS
        guard.check_limit(int(limit))
        source, output = args
        write(output, single(read(source)))
    elif phase == 'free-sites':
        from fs1795_reader import search, worker
        from fs1805_reader import RULE, proposal_site_probe

        guard.worker.ASSETS = frozen.ASSETS
        guard.check_limit(int(limit))
        source, output, end, budget, bridge = args
        if Path(source).name.endswith('-early-free.reader-input.json'):
            data = read(source)
            packet, menus, proposal = (data[name] for name in ('packet', 'menus', 'proposal'))
            probe = proposal_site_probe(packet, menus, proposal, read(RULE)['rank_one_move_emissions'])
            if probe is not None:
                refined, narrow = probe
                search(refined, narrow, proposal, output, float(end), float(budget), bridge)
                result = read(output)
                if result['status'] == 'PROVED_KEYLESS':
                    result['status'] = 'BRANCH_KEYLESS'
                result['proposal_site_probe'] = True
                result['probe_r_size'] = sum(len(menu) > 1 for menu in narrow)
                write(output, result)
                return
        worker(phase, *args)
    else:
        frozen.main(limit, phase, *args)


if __name__ == '__main__':
    main(*sys.argv[1:])
