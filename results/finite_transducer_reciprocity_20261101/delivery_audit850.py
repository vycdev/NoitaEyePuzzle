print('ENTRY850_DELIVERY_AUDIT', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import collections
import hashlib
import json
from schema850 import entry, ROOT, GLOBAL, COMPONENT, dump
entry()

# Administrative count/hash audit only. No source transformation, new graph
# traversal, solver, oracle or research attempt is performed here.
tables = json.loads((ROOT/'TABLES.json').read_bytes())
certs = json.loads((ROOT/'CERTIFICATES.json').read_bytes())
summary = json.loads((ROOT/'SUMMARY.json').read_bytes())
account = json.loads((ROOT/'ACCOUNTING.json').read_bytes())
manifest = json.loads((ROOT/'GENERATED_MANIFEST.json').read_bytes())
families = collections.defaultdict(lambda: collections.Counter())
trace_count = edge_count = pair_count = unreachable = possible_edges = possible_pairs = 0
native = []
for m, c in zip(tables, certs):
    assert m['id'] == c['model']
    words = {tuple(w) for w in m['words']}
    if c['witness'] is not None:
        words.add(tuple(c['witness']))
    count = families[m['family']]
    count['models'] += 1; count[c['verdict']] += 1; count['traces'] += len(words)
    count['edges'] += len(c['edges'])
    trace_count += len(words); edge_count += len(c['edges'])
    pair_count += len(c['pairs']); unreachable += len(c['unreachable'])
    possible_pairs += m['Q']**2; possible_edges += m['Q']**2*m['A']
    assert len(c['pairs'])+len(c['unreachable']) == m['Q']**2
    assert len(c['edges']) == len(c['pairs'])*m['A']
    if m['native']:
        native.append(dict(model=m['id'], verdict=c['verdict'], witness=c['witness'],
                           traces=len(words), pairs=len(c['pairs']), edges=len(c['edges'])))
assert (len(tables), trace_count, edge_count, pair_count, unreachable, possible_pairs, possible_edges) == (148,1208,1298,349,234,583,2306)
verified_bytes = 0
for item in manifest:
    raw = (ROOT/item['path']).read_bytes(); verified_bytes += len(raw)
    assert len(raw) == item['bytes'] and hashlib.sha256(raw).hexdigest() == item['sha256']
delivery = dict(constructions=400, transitions=100000, visits=100000,
                labels=100000, rows=10000, bytes=100000000)
inclusive = {k: account['meter'][k]+delivery[k] for k in GLOBAL}
with_reserves = {k: inclusive[k]+8*COMPONENT[k] for k in GLOBAL}
assert all(with_reserves[k] <= GLOBAL[k] for k in GLOBAL)
assert account['collected'] == account['launched'] == 15 and not account['stopped']
result = dict(status='PASS', type='delivery_counts_and_manifest_only',
              families={k: dict(v) for k, v in sorted(families.items())}, native=native,
              base_traces=sum(len(m['words']) for m in tables), actual_traces=trace_count,
              empty=148, yes_certificates=115, no_certificates=33,
              reachable_pairs=pair_count, unreachable_pairs=unreachable,
              all_possible_pairs=possible_pairs, reachable_edges=edge_count,
              all_possible_edges=possible_edges, unreachable_edges=possible_edges-edge_count,
              generated_files_verified=len(manifest), generated_bytes_verified=verified_bytes,
              actual_plus_entire_delivery_reserve=inclusive,
              actual_plus_delivery_plus_eight_untouched_reserve_equivalents=with_reserves,
              conservative_inclusive_cpu=account['conservative_inclusive_cpu'],
              no_new_scientific_constructions=True)
(ROOT/'DELIVERY_AUDIT.json').write_text(dump(result)+'\n')
print(dump(result), flush=True)
