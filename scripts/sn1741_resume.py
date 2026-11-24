from itertools import combinations

from sn1741_run import OUT, checkpoint, elapsed, previous, read, repaired_maps, write
from sn1741_solver import CAP, components, solve


def proof_core(group, primary, cap):
    for size in (1, 2):
        for windows in combinations(primary, size):
            subset = {w: primary[w] for w in windows}
            if (any(not group.allowed(arrows) for arrows in subset.values()) or
                    len(components(subset)[0]) > len(group.orbits[0])):
                certificate = solve(group, subset, cap=cap())
                assert certificate['status'] == 'UNSAT'
                break
        else:
            continue
        break
    else:
        raise AssertionError('No short cycle-type or orbit certificate')
    drop_core = {w: solve(group, {k: a for k, a in subset.items() if k != w}, cap=cap())
                 for w in subset}
    drop_full = {w: solve(group, {k: a for k, a in primary.items() if k != w}, cap=cap())
                 for w in primary}
    assert all(r['status'] == 'SAT' for r in drop_core.values())
    assert all(r['status'] == 'UNSAT' for r in drop_full.values())
    return dict(windows=list(subset), certificate=certificate, steps=[],
                strategy='Delete directly to the first certified singleton or pair',
                drop_from_core=drop_core, drop_from_full=drop_full)


def resume(groups, initial_stage2_awake):
    def cap():
        remaining = min(initial_stage2_awake + 3600 - elapsed(), 8100 - elapsed())
        if remaining <= 0:
            raise TimeoutError('SHAREDNAME1741 Stage 2 awake cap')
        return min(CAP, remaining)

    eye_receipt = read(OUT / 'EYE.json')
    packet, windows, _, maps, backbone, _ = previous.window_data()
    primary = {w['id']: a for w, a in zip(windows, maps, strict=True)}
    repaired, _ = repaired_maps(packet)
    branches = dict(primary=primary, backbone={w: primary[w] for w in backbone}, repaired=repaired)
    for name in eye_receipt['powered']:
        checkpoint('eye_resume_group_start', group=name)
        group = groups[name]
        report = eye_receipt['groups'].setdefault(name, {})
        for branch, maps in branches.items():
            if branch not in report:
                report[branch] = solve(group, maps, cap=cap())
                write(OUT / 'EYE.json', eye_receipt)
                checkpoint('eye_branch_verdict', group=name, branch=branch, status=report[branch]['status'])
            assert report[branch]['status'] == 'UNSAT'
        if 'core' not in report:
            report['core'] = proof_core(group, primary, cap)
            write(OUT / 'EYE.json', eye_receipt)
        checkpoint('eye_resume_group_complete', group=name)


if __name__ == '__main__':
    from sn1741_run import ROOT, check_freeze, digest, group_tables, guard, pin

    guard()
    scope = read(OUT / 'CORE_RESUME.json')
    assert pin(ROOT / 'scripts/sn1741_resume.py') == scope['resume_code']
    assert pin(OUT / 'EYE.json') == scope['initial_eye']
    check_freeze()
    groups, _, _ = group_tables()
    hashes = read(OUT / 'STAGE0.json')['group_sha256']
    assert all(digest(g.actions) == hashes[g.name] for g in groups.values())
    checkpoint('stage2_resume_start')
    resume(groups, scope['initial_stage2_awake'])
    checkpoint('stage2_complete', status='COMPLETE')
