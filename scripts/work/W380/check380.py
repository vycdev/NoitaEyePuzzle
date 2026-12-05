"""Independent catalogue, donor membership, and physical-key replay."""

from itertools import product

from method import (
    ALPHABET, FRAME, GENRE, LENGTHS, SIZE, WIDTH, catalogue, check, controls, disclose,
    ordered_vectors, physical, rng, second_crop, selection, sha,
)
from rank import CONDITIONS, MENUS, ORDERS, audit_decision, grading
from replay import naming_menu


def named_replay(packet, answer, report, vectors, deadline):
    pairs = {tuple(pair) for tag, order, menu in product(CONDITIONS, ORDERS, MENUS)
             for pair in report['picks'][tag][order][menu]['winners']}
    charts = naming_menu(packet)[1]
    key, ring = answer['key'], answer['ring']
    glyphs = [[FRAME, *body] for body in answer['cipher']]
    for i, j in sorted(pairs):
        if i % 16 == 0:
            check(deadline)
        mapping = charts[j]
        permutation = sorted(packet['sites'], key=mapping.__getitem__)
        assert [mapping[site] for site in permutation] == list(range(len(ALPHABET)))
        old_names = [ring['lambda_'][site] for site in permutation]
        renamed = dict(key, read=[key['read'][n] for n in old_names],
                       transpositions=[key['transpositions'][n] for n in old_names])
        renamed_ring = dict(ring, lambda_=[mapping.get(s, -1) for s in range(83)])
        witness = answer['retained_witnesses'][i]
        assert physical(renamed, renamed_ring, vectors[i], witness) == glyphs
    return len(pairs)


def independently_framed(bodies):
    glyphs = [x for body in bodies for x in [FRAME, *body]]
    return dict(missing=[p for p in range(83) if p not in glyphs],
                doubles=[i for i in range(len(glyphs) - 1) if glyphs[i] == glyphs[i + 1]])


def verify(row, item, answer, report, names, donor_sampler, read_bodies, encoder, executable, model, projector,
           deadline):
    packet = row['packet']
    positions, text = read_bodies.draw(LENGTHS, rng('windows', GENRE, packet))
    assert row['positions'] == positions
    if text is None:
        assert row['status'] == 'source-cap'
        return dict(source_cells=sum(width for _, _, width in positions))
    if answer is None:
        # The independent draw still consumes every interval in a rejected packet.
        from design import plant
        key, ring, truth, cipher, _ = plant(encoder, text, names, GENRE, packet)
        assert independently_framed(cipher) == row['framing']
        assert physical(key, ring, truth, None) == [[FRAME, *body] for body in cipher]
        assert row['status'] == 'frame-reject' and any(row['framing'].values())
        return dict(source_cells=sum(LENGTHS), frame_replay=True)
    key, ring, cipher = answer['key'], answer['ring'], answer['cipher']
    truth = bytes.fromhex(answer['truth'])
    assert ''.join(ALPHABET[ring['lambda_'][s]] for s in truth) == ''.join(text)
    hidden = sorted(site for site, name in enumerate(ring['lambda_']) if name in names)
    assert item['mapping'] == disclose(ring, names)
    assert independently_framed(cipher) == row['framing'] == dict(missing=[], doubles=[])
    counts, witnesses = catalogue(executable, key, ring, cipher, truth, hidden, names, encoder, deadline,
                                  independent=True)
    for field in ('tried', 'covered', 'distinct', 'matched', 'crops', 'truth_collision'):
        assert counts[field] == row['catalogue'][field], field
    assert sha(b''.join(sorted(witnesses))) == row['catalogue_digest']
    first = selection(witnesses, hidden, packet, deadline, independent=True)
    first_rank = first['rank']
    assert (first['anchor'].hex() == answer['anchor'] and first['center_count'] == row['first']['anchor_multiplicity'])
    assert list(first_rank)[:3] == [-row['first']['available_groups'], row['first']['body'], row['first']['offset']]
    assert list(first_rank[3]) == row['first']['profile']
    vectors = ordered_vectors(first)
    assert item['vectors'] == [v.hex() for v in vectors]
    assert item['representatives'] == [vectors.index(v) for v in first['representatives']]
    assert row['first']['group_sizes'] == list(map(len, first['groups']))
    assert item['starts'][0] == first['start']
    second = None
    if len(first['groups']) == SIZE:
        second = second_crop(first, frozenset(hidden), deadline, independent=True)
        if second:
            second['profiles'] = list(map(list, second['profiles']))
        assert second == row['second']
    if second:
        assert item['starts'] == [first['start'], second['start']]
        positions, expected = controls(vectors, item['starts'], item['mapping'], hidden, names, donor_sampler, packet)
        assert positions == row['control_positions']
        if expected is not None:
            assert expected == {k: item[k] for k in ('unrelated', 'shuffles')}
        else:
            assert report is None
    glyphs = [[FRAME, *body] for body in cipher]
    differences = 0
    for i, (vector, witness) in enumerate(zip(vectors, answer['retained_witnesses'])):
        if i % 32 == 0:
            check(deadline)
        assert physical(key, ring, vector, witness) == glyphs
        independent = witnesses[vector]
        if independent != witness and (independent is None or list(independent) != witness):
            assert physical(key, ring, vector, independent) == glyphs
            differences += 1
    group_size = next((len(group) for group in first['groups'] if truth in group), 0)
    retained = len(first['groups']) == SIZE and group_size > 0
    primary = dict(source_cells=sum(LENGTHS), verified_catalogue=len(witnesses), verified_vectors=len(vectors),
                   different_witnesses=differences, named_replays=0, anchor_exact=first['anchor'] == truth,
                   profile_contains_truth=(tuple(sorted(truth[first['start']:first['start'] + WIDTH].count(s)
                                                        for s in hidden)) == first_rank[3]),
                   true_group_size=group_size, retained_truth_group=retained,
                   representative_has_truth=retained and truth in first['representatives'],
                   group_digest=sha(b'|'.join(b''.join(group) for group in first['groups'])))
    if report is not None:
        primary.update(audit_decision(item, report, model, projector))
        primary['named_replays'] = named_replay(item, answer, report, vectors, deadline)
        primary['grade'] = grading(item, answer, report)
    return primary
