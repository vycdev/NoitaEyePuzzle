"""Apply the full-law test to the union of W398's two endpoint masks."""

import argparse
from time import monotonic, process_time

from run414 import (MaskedModel, ProofTrace, erase, independent_inventory, load, own_masks, physical_replay,
                    reconstruct, save, solve, sparse_controls, verify_faces)


def union_mask(shape):
    masks = own_masks(load('inventory'), shape)
    return masks['earlier'] | masks['later']


def union_search():
    cpu, wall = process_time(), monotonic()
    assert all(record['status'] == 'UNSAT' for record in load('audit')['arms'].values())
    primary, shape = reconstruct()
    union = union_mask(shape)
    controls = sparse_controls(primary.words, {'union': union}, ('union',), required_unsupplied=0)
    assert process_time() - cpu < 350
    save('union_controls', controls)
    model = MaskedModel(primary.words, erase(primary.rows, union), 83)
    decision = solve(model, cpu + 350)
    save('union_decision', {**decision, 'erased': sorted(union), 'actions': len(model.actions),
                            'observations': len(model.steps), 'retained_names': len(model.cards),
                            'cpu_seconds': process_time() - cpu, 'wall_seconds': monotonic() - wall})
    print(controls['totals'], 'union', len(union), decision['status'], flush=True)


def union_audit():
    cpu, wall = process_time(), monotonic()
    csv, shape, _ = independent_inventory()
    union = union_mask(shape)
    decision = load('union_decision')
    assert {tuple(cell) for cell in decision['erased']} == union
    retained = erase(csv.rows, union)
    proof = verify_faces(ProofTrace(csv.words, retained, 83), decision, cpu + 60)
    replay = (physical_replay(csv.words, retained, 83, decision['witness'])
              if decision['status'] == 'SAT' else None)
    save('union_audit', {'status': decision['status'], 'proof': proof, 'physical': replay,
                         'cpu_seconds': process_time() - cpu, 'wall_seconds': monotonic() - wall})
    print(proof, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('union_search', 'union_audit'))
    globals()[parser.parse_args().stage]()
