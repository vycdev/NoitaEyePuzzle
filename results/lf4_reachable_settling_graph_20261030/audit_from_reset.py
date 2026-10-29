"""Additional independent graph construction from reset using engine B only.

Never imports engine A, graph_build, controls, or a historical implementation.
The independent verifier recomputes SCCs/ranks/maps and replays the certificates.
"""
import argparse
import datetime
import hashlib
import json
from itertools import product
from pathlib import Path
import sys
import time
sys.dont_write_bytecode = True
import engine_b as machine
import graph_verify
import render_report


def packed(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def run(source, destination, base):
    began = time.monotonic()
    source, destination, base = Path(source), Path(destination), Path(base)
    if destination.exists() or not destination.resolve().is_relative_to((base / 'generated').resolve()):
        raise ValueError('requires a new empty owned generated directory')
    destination.mkdir()
    spec = json.loads((base / 'SPEC.json').read_text())
    nodes, seeds, edges, parents, identifiers = [], [], [], [], {}

    def emit_node(values, proof):
        identity = packed(values)
        if identity not in identifiers:
            i = len(nodes)
            identifiers[identity] = i
            left = machine.import_state(values[0])
            right = machine.import_state(values[1])
            face_at_right_site = {site: face for face, site in right[0].items()}
            sigma = [face_at_right_site[left[0][face]] for face in range(spec['N'])]
            compatible = (left[2] is None and right[2] is None) or (
                left[2] is not None and right[2] is not None and left[0][left[2]] == right[0][right[2]])
            nodes.append({'id': i, 'state': values, 'C': left[1] == right[1] and compatible, 'raw_map': sigma})
            parents.append(proof)
        return identifiers[identity]

    prefixes = list(product(range(spec['A']), repeat=2))
    for first in prefixes:
        for second in prefixes:
            values = []
            for prefix in [first, second]:
                state = machine.reset(spec)
                for letter in prefix:
                    state, _ = machine.step(state, letter, spec)
                values.append(machine.export_state(state))
            i = emit_node(values, {'seed': len(seeds)})
            seeds.append({'left': list(first), 'right': list(second), 'node': i})
    u = 0
    while u < len(nodes):
        for letter in range(spec['A']):
            values, traces = [], []
            for value in nodes[u]['state']:
                old = machine.import_state(value)
                new, trace = machine.step(old, letter, spec)
                decoded, recovered = machine.inverse(old, trace['face'], spec)
                if recovered != letter or machine.export_state(decoded) != machine.export_state(new):
                    raise ValueError('inverse replay failed')
                values.append(machine.export_state(new))
                traces.append(trace)
            v = emit_node(values, {'parent': u, 'input': letter})
            edges.append({'source': u, 'input': letter, 'target': v,
                          'outputs': [t['face'] for t in traces],
                          'guards': [t['guard_bank_activation'] for t in traces],
                          'changes': [t['selected_emission_change'] for t in traces]})
        u += 1
        if len(nodes) > 200000 or time.monotonic() - began > 4500:
            raise RuntimeError('independent audit cap; no completeness assertion')
    graph = {'schema': 1, 'spec': spec, 'nodes': nodes, 'edges': edges, 'seeds': seeds,
             'parents': parents, 'complete': True}
    graph_text = packed(graph) + '\n'
    (destination / 'graph.json').write_text(graph_text)
    if graph_text != (source / 'baseline' / 'graph.json').read_text():
        raise ValueError('independent engine-B reset graph differs')
    certificate = json.loads((source / 'baseline' / 'certificate.json').read_text())
    replay = graph_verify.validate(graph, certificate, spec)
    (destination / 'summary.json').write_text(json.dumps(replay['summary'], sort_keys=True, indent=2) + '\n')
    inputs = json.loads((source / 'report_inputs.json').read_text())
    report = render_report.render(inputs, certificate, json.loads((base / 'PILOT_AND_CAPS.json').read_text()))
    (destination / 'SCIENTIFIC_REPORT.md').write_text(report)
    for name in ['summary.json', 'SCIENTIFIC_REPORT.md']:
        if (destination / name).read_bytes() != (source / name).read_bytes():
            raise ValueError('independent report reconstruction differs: ' + name)
    receipt = {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'graph_constructed_from_reset_with_engine_B_only': True,
               'byte_identical_graph_summary_report': True,
               'independent_SCC_rank_map_certificate_replay': replay,
               'states': len(nodes), 'edges': len(edges), 'seconds': time.monotonic() - began,
               'auditor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (destination / 'AUDIT.json').write_text(json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--dest', type=Path, required=True)
    args = parser.parse_args()
    run(args.source, args.dest, Path(__file__).resolve().parent)
