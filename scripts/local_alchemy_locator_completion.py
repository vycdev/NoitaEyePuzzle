"""Source-only completion of five previously capped October alchemy assets.

Read no Eye inputs; execute no downloaded/game code or linked asset. Regenerate
into a new directory with: python scripts/local_alchemy_locator_completion.py
--repo . --out <new-output-directory>
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

WAK = 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
PRIOR = 'results/tier1_game_codebooks_20261010/INPUTS.json'
HELPER = 'scripts/tier1_final_tablet_keys.py'
HELPER_LF_SHA = 'bd37ba31ea79d9f14f2068940c14d9e55c703c1398895f1e773ab111913b1886'
PRIOR_SHA = '61b4707d41d93099284fcdc6333a8b4d81ade51f64c8204de2f661dc6f8676a0'
FULL_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
INDEX_SHA = 'a68b903dfc76bc20401f0e10251b3eea4ac51a0ca737777f720a205e15f5aa83'
SELECTED = ['data/entities/buildings/failed_alchemist_orb.xml'] + [
    'data/particles/enlightened_alchemist_halo_'+s+'.xml'
    for s in ('dark', 'elec', 'fire', 'light')]
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
        'data/research-map.json', 'notes/GAME_MECHANISMS_LOCAL.md',
        'notes/UNCLEAR_TRIAGE.md']


def info_bytes(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def pin(root, rel):
    return {'path': rel, **info_bytes((root / rel).read_bytes())}


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def guarded_helpers(repo):
    b = (repo / HELPER).read_bytes()
    if info_bytes(b.replace(b'\r\n', b'\n'))['sha256'] != HELPER_LF_SHA:
        raise ValueError('own archive helper canonical source pin mismatch')
    tree = ast.parse(b.decode('utf-8-sig'))
    defs = [n for n in tree.body if isinstance(n, ast.FunctionDef)
            and n.name in ('sha', 'index', 'payload')]
    if sorted(n.name for n in defs) != ['index', 'payload', 'sha']:
        raise ValueError('helper definition set differs')
    ns = dict(hashlib=hashlib, struct=struct, INDEX_SHA=INDEX_SHA,
              FULL_SHA=FULL_SHA, PRIOR=PRIOR)
    exec(compile(ast.Module(body=defs, type_ignores=[]),
                 HELPER+'::own-pure-index-payload', 'exec'), ns)
    return ns['index'], ns['payload']


def inspect_xml(b):
    # Retain strict errors. Literal searches still use the unchanged UTF-8 text.
    text = b.decode('utf-8-sig')
    hits = [{'term': term, 'count': len(re.findall(re.escape(term), text, re.I))}
            for term in ('precursor', 'concoction', 'lively')]
    try:
        root = ET.fromstring(b)
    except ET.ParseError as exc:
        return {'strict_xml': 'ERROR', 'error': str(exc), 'literal_hits': hits,
                'links_not_followed': [], 'component_counts': {}}
    counts = {}
    links = []
    for node in root.iter():
        counts[node.tag] = counts.get(node.tag, 0)+1
        for field, value in node.attrib.items():
            if value.startswith('data/') and re.search(r'\.(xml|lua|png|txt)$', value):
                links.append({'tag': node.tag, 'field': field, 'value': value})
    return {'strict_xml': 'PASS', 'root_tag': root.tag, 'literal_hits': hits,
            'links_not_followed': links, 'component_counts': counts}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    repo, out = args.repo.resolve(), args.out.resolve()
    if out.exists():
        raise ValueError('use a new output directory; preserve historical receipts')
    prior = pin(repo, PRIOR)
    if prior['sha256'] != PRIOR_SHA:
        raise ValueError('prior attestation source pin mismatch')
    old = json.loads((repo / PRIOR).read_text(encoding='utf-8-sig'))
    if old['archive']['sha256'] != FULL_SHA or old['archive']['entry_count'] != 12144:
        raise ValueError('prior archive identity differs')
    index, payload = guarded_helpers(repo)
    rows, archive = index(repo / WAK)
    lookup = {r['member']: r for r in rows}
    chosen = [lookup[n] for n in SELECTED]
    if sum(r['bytes'] for r in chosen) > 1024*1024:
        raise ValueError('declared source cap exceeded')
    fixture = inspect_xml(b'<Entity><Base file="data/no_follow.xml"/></Entity>')
    assert fixture['strict_xml'] == 'PASS' and len(fixture['links_not_followed']) == 1
    assert inspect_xml(b'<Entity a="1" a="2"/>')['strict_xml'] == 'ERROR'
    source = Path(__file__).read_bytes()
    inputs = {
        'status': 'COMPLETED SOURCE LOCATOR; LC/AP generator remains unlocated',
        'date': '2026-10-11', 'scope': 'exact five previously uninspected alchemy-name XMLs; no linked assets',
        'allowlisted_inputs': [pin(repo, p) for p in DOCS]+[prior, pin(repo, HELPER)],
        'archive': {'path': WAK, **archive},
        'payload_allowlist_recorded_before_access': chosen,
        'owned_paths': ['scripts/local_alchemy_locator_completion.py', str(out)],
        'source_pin': info_bytes(source),
        'fixture_checks': {'strict_xml_and_link_detection': 'PASS', 'malformed_xml_preserved': 'PASS'},
        'safeguards': {'Eye_inputs': 0, 'cipher_trials': 0, 'downloaded_source_execution': False,
                       'linked_paths_followed': False, 'network': False},
        'regenerate': 'python scripts/local_alchemy_locator_completion.py --repo . --out <new-output-directory>',
        'dependencies': 'Python standard library, exact cached October archive and pinned own archive helper',
        'seeds': None,
    }
    dump(out / 'INPUTS.json', inputs)  # Write explicit whitelist before payload access.
    gen = out / 'generated'
    gen.mkdir()
    (gen / 'EXECUTED_SOURCE.py').write_bytes(source)
    inspected = []
    manifest = [{'path': 'generated/EXECUTED_SOURCE.py', **info_bytes(source)}]
    for i, row in enumerate(chosen, 1):
        b = payload(repo / WAK, row)
        rel = 'generated/%02d-%s' % (i, Path(row['member']).name)
        (out / rel).write_bytes(b)
        inspected.append({**row, **info_bytes(b), **inspect_xml(b)})
        manifest.append({'path': rel, **info_bytes(b)})
    result = {
        'status': 'COMPLETED SOURCE LOCATOR; manual source inspection pending',
        'date': '2026-10-11', 'Eye_inputs': 0, 'cipher_trials': 0,
        'selected_members': inspected, 'selected_count': len(inspected),
        'selected_bytes': sum(r['bytes'] for r in inspected),
        'strict_parse_failures': sum(r['strict_xml'] == 'ERROR' for r in inspected),
        'literal_hits': sum(x['count'] for r in inspected for x in r['literal_hits']),
        'generated_manifest': manifest,
        'limits': 'Only five named XML assets; linked bases and native code untouched. Literal absence does not imply archive-wide absence or native implementation.',
        'regenerate': inputs['regenerate'], 'dependencies': inputs['dependencies'], 'seeds': None,
    }
    dump(out / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('selected_count', 'selected_bytes', 'strict_parse_failures', 'literal_hits')}))


if __name__ == '__main__':
    main()
