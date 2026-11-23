"""Generate 31-card floor puzzle packets using the 1649 and 1687 recipe."""

from collections import Counter
from pathlib import Path

from cf1583_worker import prefix_packet
from cg1689_packets import validate_packet, verified
from fm1577_common import LENGTHS, awake, read, replay, write
import gp1581_pack as pack
from gp1581_runtime import pin
from sm1645_prefix import restrict_worker
from sm1645_run import solver_packet

EN_PRIOR = 'results/lengthstaged31_1649_20261123/FREEZE.json'
FI_PRIOR = 'results/cubefinish31_1654_20261123/FI_FREEZE.json'


def sources(root):
    en = read(root / EN_PRIOR)['language_source']['body']
    fi = read(root / FI_PRIOR)
    inputs = [*fi['inputs'], *fi['files'], pin(root / 'scripts/lf1458_family.py')]
    for item in [en, fi['source'], fi['detector'], *inputs]:
        verified(item)
    return dict(books=dict(en=en, fi=fi['source']), detector=fi['detector'],
                geometry_and_recipe=inputs, source_protocols=[pin(root / EN_PRIOR),
                                                              pin(root / FI_PRIOR)])


def finnish_body(source):
    raw = source.read_text(encoding='utf-8-sig')
    header, start, book = raw.partition('*** START OF THE PROJECT GUTENBERG EBOOK SEITSEMÄN VELJESTÄ ***')
    body, end, _ = book.partition('*** END OF THE PROJECT GUTENBERG EBOOK SEITSEMÄN VELJESTÄ ***')
    assert start and end and 'Aleksis Kivi' in header and '[eBook #11940]' in header
    return body.strip() + '\n'


def generate(output, stop, plan_path, label):
    assert awake() < stop
    plan = read(plan_path)
    case = plan['generation_cases'][label]
    lang = case['language']
    recipe = plan['generator']
    source = verified(recipe['books'][lang])
    detector = verified(recipe['detector'])
    inputs = [verified(spec) for spec in recipe['geometry_and_recipe']]
    seed_path = verified(case['seed_commitment']) if 'seed_commitment' in case else None
    work = output.parent / label
    public = work / 'inputs'
    sealed = work / 'answers'
    public.mkdir(parents=True, exist_ok=True)
    sealed.mkdir(exist_ok=True)
    destinations = {
        kind: {key: public / f'{label}{suffix}{extra}.json'
               for key, extra in (('full', ''), ('crop', '-prefix'), ('public', '-public'))}
        for kind, suffix in (('plant', ''), ('shuffle', '-shuffle'))
    }
    answer = sealed / f'{label}.answer.json'
    derived = public / 'pg11940-body.txt'
    data_paths = [output, answer, *(path for group in destinations.values() for path in group.values())]
    allow = [source, detector, *inputs, *data_paths,
             *(path.with_suffix('.json.tmp') for path in data_paths)]
    if lang == 'fi':
        allow.append(derived)
    if seed_path is not None:
        allow.append(seed_path)
    restrict_worker(allow)

    if seed_path is None:
        master = bytes.fromhex(case['master_seed_hex'])
    else:
        master = seed_path.read_bytes()
    assert len(master) == 32
    body = recipe['books'][lang]
    if lang == 'fi':
        text = finnish_body(source)
        if derived.exists():
            assert derived.read_text(encoding='utf-8') == text
        else:
            derived.write_text(text, encoding='utf-8')
        body = pin(derived)
    pack.DETECTOR = detector
    geo, branches = pack.read_geometry()
    ladder = pack.masks()
    cuts = ladder['899']
    text, holes, trace = pack.root_text(label, {'body': body}, geo, branches, master, stop)
    ciphertext, reset, rows, readers, draws = pack.root_key(label, 'floor', 31, text, geo, master, stop)
    plant = pack.packet_payload(label, 'plant', ciphertext, geo, 31, 'floor', ladder)
    key = dict(q=reset, T=rows, plaintext=text, sites=readers)
    assert replay(pack.materialize(plant, text, readers), key, 'W4') == 9
    assert plant['openings'] == geo['opening_pairs'] and len(plant['openings']) == 36
    copies = pack.copy_checks(geo, holes, text, ciphertext, reset, rows)
    mask = [[0] * cut + [-1] * (length - cut) for cut, length in zip(cuts, LENGTHS, strict=True)]
    protected = {tuple(cell) for edge in geo['S3']['fixed_background'] for cell in edge}
    tail, changes = pack.SOURCE['matched_null'](ciphertext, mask, protected,
                                                pack.seed(master, label, 'suffix-shuffle'))
    shuffle = pack.packet_payload(label + '-shuffle', 'shuffle', tail, geo, 31, 'floor', ladder)
    assert shuffle['openings'] == plant['openings']
    assert pack.distinct_adjacent(ciphertext) and pack.distinct_adjacent(tail)
    for cut, left, right in zip(cuts, ciphertext, tail, strict=True):
        assert left[:cut] == right[:cut] and left != right
        assert Counter(left[cut:]) == Counter(right[cut:])
    crib = [line[:cut] + [None] * (len(line) - cut) for cut, line in zip(cuts, text, strict=True)]

    def store(path, data):
        if path.exists():
            assert read(path) == data, path
        else:
            write(path, data)
        return pin(path)

    packets = {}
    for kind, packet in (('plant', plant), ('shuffle', shuffle)):
        full = solver_packet(packet, crib)
        crop = prefix_packet(full)
        validate_packet(full, crop)
        paths = destinations[kind]
        packets[kind] = dict(full=store(paths['full'], full), crop=store(paths['crop'], crop),
                             public=store(paths['public'], packet))
    assert packets['plant']['crop']['sha256'] == packets['shuffle']['crop']['sha256']
    assert awake() < stop
    write(output, dict(status='PASS', case=label, language=lang, packets=packets,
                       answer_commitment=store(answer, key | dict(source_draw=trace, key_draw=draws)),
                       source_body=body, known_letters=sum(cuts), full_letters=sum(LENGTHS),
                       nine_planted_replays=True, suffix_histograms_matched=9,
                       shuffle_changes=changes, **copies))
