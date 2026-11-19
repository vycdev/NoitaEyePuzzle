"""Record and verify the READVOTE protocol before full-size measurements."""
import subprocess
import sys

from rv1454_common import OUT, ROOT, WORK, checkpoint, load, pin, utc, verify_pin, write

PROTOCOL = OUT / 'PROTOCOL.json'
CORRECTION = OUT / 'FRAMING_CORRECTION.json'
ADAPTERS = {f'scripts/rv1454_{part}.py' for part in ('bite', 'run', 'publish')}
ARCHIVE = ROOT / 'results/readers716_1452_20261119'
SHARED = (
    'scripts/fg1412_common.py', 'scripts/fg1412_sources.py', 'scripts/tq1283_common.py',
    'scripts/rd1452_stage0.py', 'scripts/lb1394_common.py', 'scripts/rd1452_catalogue.h',
    'results/readers716_1452_20261119/STAGE2.json',
)


def freeze():
    from rv1454_bite import BITE_CASES, LAYOUT_SEEDS, KEY_SEEDS, SEARCH_SEEDS, VOTE_SHUFFLE_SEED

    assert load(OUT / 'STAGE0.json')['status'] == load(OUT / 'STAGE1.json')['status'] == 'PASS'
    assert not PROTOCOL.exists()
    historical = load(ARCHIVE / 'PROTOCOL.json')
    generator = ROOT / 'results/freshgate716c_1412_20261118/GENERATION_FREEZE.json'
    for spec in load(generator)['source_model_pins']:
        if spec['path'] in SHARED:
            verify_pin(spec)
    pins = [pin(path) for path in sorted((ROOT/'scripts').glob('rv1454_*')) if path.is_file()]
    pins.extend(pin(ROOT / path) for path in SHARED)
    pins.extend(pin(OUT / f'{name}.json') for name in ('START', 'STAGE0', 'STAGE1'))
    pins.extend(load(OUT / 'STAGE1.json')['build'])
    pins.extend(historical_pin for historical_pin in load(OUT/'STAGE0.json')['pins']
                if historic_allowed(historical_pin['path']))
    write(PROTOCOL, dict(
        utc=utc(), purpose='Opened synthetic Noita puzzle practice, 29 cards, 449/1027 known.',
        base='Step 1452 freeze 9c7ff4552 and report 02d10fcbc. Supplied layouts retain the clamped engine.',
        symmetry='Anchor reader zero at site zero and normalize nonzero advance to +1; retain permutations of unused letters.',
        prop=[
            'The known observation of glyph g by letter x pins its position domain to the domain of reader x, in both directions.',
            'Only structural zero edges have a known fixed shift. Within one such trajectory group, reader site plus shift offset is the same iff the observed glyph is the same.',
            'The glyph just emitted lands at a hole because all legal action rows forbid the emitted reader as a pull from any reader site. Structural row zero fixes site n-1 as a hole.',
            'With exactly two holes, when an after-emission glyph cannot be at n-1 its position mask must contain the other hole.',
            'A reader must occur as the pull target of a nonidentical site that can be a hole. Run exact all-different support over readers and holes, then propagate the reduced observations and repeat.'
        ],
        vote='One occurrence of each distinct trajectory-observation pair. Same-path cross-letter equal glyph at gap 1..n-1 votes n+1-gap for r_b-r_a=-gap. Diverging reset paths vote 8-t_later when positive. Reverse differences are symmetric. At root compute 12 synchronous damped max-sum sweeps over static propagated domains. Order siblings at the existing reader branch by summed votes against bound peers, then the static root score, then ascending coordinate (letter for reverse), which only changes serial tie-breaking. Beam comparator, width, progress and language priorities are fixed.',
        bite=dict(cases=BITE_CASES, gate='At least two cases including a random control, each removes >=10 root bits or >=14 of 27 true readers rank top three and strictly beat the shuffled vote count.',
                  count='Exact number of distinct injective layouts in the PROP root masks including the hole mask; later joint constraints may reduce it further. Baseline is 27!/1!.',
                  ranks='Root candidate order using only singleton assignments made by exact PROP. For the vote control, shuffle glyphs separately within each entire message, retaining the same exact PROP domains to isolate vote ordering.',
                  layout_seeds=LAYOUT_SEEDS, key_seeds=KEY_SEEDS, search_seeds=SEARCH_SEEDS,
                  vote_shuffle_base_seed=VOTE_SHUFFLE_SEED, selection='uniform anchored layouts with r0=0 and hole28; regenerate the whole legal key using the pinned keygen'),
        pilot=dict(cases=('en0', 'fi0'), seconds=600,
                   gate='One certificate, one planted branch live at a node rate >=25% supplied, or one planted depth-one state in the top 10% among its depth-one siblings immediately after the root expansion.',
                   compare='Step 1452 supplied rates on the same packets, 958.35 and 1016.06 nodes/s. Observe truth after child exit.'),
        panel=dict(cases=(*BITE_CASES, 'null_en0', 'shuffled'), cutoffs=(1200, 4800),
                   selection=historical['selection'], beam=historical['search'],
                   pass_rule='At a common cutoff at least 3 of the 4 opened plants with >=1007/1027, exact legal re-encryption of both plaintexts (which certifies every residual), and C1 abstains with no readable certificates for null and SHUFFLED.',
                   drop_order=['4800 random controls', '4800 SHUFFLED', '4800 Finnish opened plants',
                               '4800 null then English only as additionally required to retain all 1200 cells'],
                   ablation='If both fit after the panel, 600 seconds each for PROP alone and VOTE alone on en0.',
                   handoff='Only after a panel pass. Write an unsubmitted plan for a separately sealed, four-fresh-plant practice gate including a null and the original 1412 cap.'),
        watchdog=dict(awake_seconds=12600, workers=2, rss_bytes=4<<30, launch_min_free_bytes=6<<30),
        pins=pins,
    ))
    checkpoint('STAGE1_FREEZE', state='prepared', protocol=pin(PROTOCOL))


def historic_allowed(path):
    return (path.startswith('generated/rv1454/')
            or path.startswith('results/freshgate716c_1412_20261118/')
            or path.startswith('results/guard38_1404_20261118/'))


def head(command):
    return subprocess.run(['git', *command], cwd=ROOT, timeout=25, check=True,
                          capture_output=True).stdout


def published_revision(path):
    relative = str(path.relative_to(ROOT))
    revision = head(['log', '-1', '--format=%H', '--', relative]).decode().strip()
    assert revision and head(['show', f'{revision}:{relative}']) == path.read_bytes()
    head(['merge-base', '--is-ancestor', revision, 'origin/main'])
    return revision


def require_published():
    revision = published_revision(PROTOCOL)
    pins = {spec['path']: spec for spec in load(PROTOCOL)['pins']}
    if CORRECTION.exists():
        correction = load(CORRECTION)
        assert correction['base'] == revision
        revision = published_revision(CORRECTION)
        overrides = {spec['path']: spec for spec in correction['adapter_pins']}
        assert set(overrides) == ADAPTERS
        pins.update(overrides)
    for spec in pins.values():
        verify_pin(spec)
    return revision


def freeze_correction():
    assert not CORRECTION.exists()
    from rv1454_bite import free_runtime
    from lb1394_common import parse_packet

    failed = WORK / 'rv_bite_framing_precheck/en0'
    assert (failed / 'log').read_text().strip() == 'reader observation does not name a letter'
    assert not (failed / 'native.json').exists()
    source = WORK / 'packets/en0.txt'
    target = failed / 'corrected_input.txt'
    free_runtime(source, target, 600, parse_packet(source))
    archived = (WORK / 'pilot/free/en0/input.txt').read_bytes().replace(b'generated/rd1452/', b'generated/rv1454/')
    assert target.read_bytes() == archived
    write(CORRECTION, dict(
        base=published_revision(PROTOCOL), utc=utc(),
        change='Convert each serialized prefix observation from its original fixed site to its letter index, as in 1452. No native solver, vote, gate, cutoff, seed or scoring changes.',
        failed_child=load(failed / 'child.json'), rejected_before_propagation=True,
        prior_launch_clock=load(failed.parent / 'STAGE2_START.json'),
        regression='All bytes match the 1452 en0 free-reader runtime packet after rebasing only the asset paths.',
        regression_packet=pin(target), adapter_pins=[pin(ROOT/path) for path in sorted(ADAPTERS)],
    ))


if __name__ == '__main__':
    from rv1454_common import setup
    setup()
    if sys.argv[1:] == ['verify']:
        print(require_published())
    elif sys.argv[1:] == ['correct-framing']:
        freeze_correction()
    else:
        freeze()
