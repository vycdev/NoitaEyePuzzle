"""Validate the human-maintained hypothesis ledger and build one offline HTML page."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / 'data/research-map.json'
OUTPUT = ROOT / 'research-map.html'


def validate(data):
    for status, definition in data['statuses'].items():
        if not isinstance(definition.get('action'), str) or not definition['action'].strip():
            raise ValueError('Missing decision guidance: ' + status)
    nodes = data['nodes']
    ids = [node['id'] for node in nodes]
    if len(ids) != len(set(ids)) or any(not re.fullmatch(r'[a-z][a-z0-9-]*', value) for value in ids):
        raise ValueError('Node IDs must be unique lower-case slugs')
    by_id = {node['id']: node for node in nodes}
    roots = [node for node in nodes if node['parent'] is None]
    if len(roots) != 1:
        raise ValueError('Exactly one root required')
    for node in nodes:
        for field in ('title', 'rule', 'observed', 'limits', 'next', 'description'):
            if not isinstance(node.get(field), str) or not node[field].strip():
                raise ValueError(f"Missing {field}: {node['id']}")
        if node['parent'] is not None and (not isinstance(node.get('entryCondition'), str) or not node['entryCondition'].strip()):
            raise ValueError('Missing branch entry condition: ' + node['id'])
        if node['status'] in ('excluded', 'inconclusive', 'deferred') and (not isinstance(node.get('revisitWhen'), str) or not node['revisitWhen'].strip()):
            raise ValueError('Missing condition for revisiting: ' + node['id'])
        revisit = node.get('revisitVia', [])
        if not isinstance(revisit, list) or any(not isinstance(value, str) for value in revisit):
            raise ValueError('Invalid revisit links: ' + node['id'])
        if len(revisit) != len(set(revisit)) or any(value not in by_id or value == node['id'] for value in revisit):
            raise ValueError('Invalid revisit target: ' + node['id'])
        if revisit and not node.get('revisitWhen'):
            raise ValueError('Revisit links need a condition: ' + node['id'])
        if node['status'] not in data['statuses']:
            raise ValueError('Unknown status: ' + node['id'])
        if node['kind'] not in ('root', 'route', 'property', 'method', 'test', 'gate'):
            raise ValueError('Unknown node kind')
        if node['status'] == 'excluded' and node['kind'] in ('root', 'route'):
            raise ValueError('Broad research routes cannot be closed by scoped exclusions')
        if node['status'] == 'excluded' and not node.get('evidence'):
            raise ValueError('Exclusions require linked evidence')
        for related in node.get('related', []):
            if related.get('id') not in by_id or related['id'] == node['id'] or not related.get('label', '').strip():
                raise ValueError('Invalid related branch: ' + node['id'])
        current = node
        seen = set()
        while current['parent'] is not None:
            if current['id'] in seen:
                raise ValueError('Parent cycle: ' + node['id'])
            seen.add(current['id'])
            if current['parent'] not in by_id:
                raise ValueError('Unknown parent: ' + current['parent'])
            current = by_id[current['parent']]
        for evidence in node.get('evidence', []):
            relative = evidence['path'].split('#', 1)[0]
            if '://' in relative or relative.startswith(('/', '\\')):
                raise ValueError('Evidence must link to a local repository record: ' + relative)
            target = (ROOT / relative).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                raise ValueError('Missing or out-of-workspace evidence: ' + relative)
            if relative.startswith('scratch/'):
                raise ValueError('Publish the evidence before linking it: ' + relative)
    return {'nodes': len(nodes), 'routes': sum(node['kind'] == 'route' for node in nodes),
            'scoped_exclusions': sum(node['status'] == 'excluded' for node in nodes)}


def build():
    data = json.loads(LEDGER.read_text(encoding='utf-8-sig'))
    summary = validate(data)
    template = (ROOT / 'web/research-map.template.html').read_text(encoding='utf-8')
    style = (ROOT / 'web/research-map.css').read_text(encoding='utf-8')
    script = (ROOT / 'web/research-map.js').read_text(encoding='utf-8')
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    if '</script' in script.lower() or '</style' in style.lower():
        raise ValueError('Unsafe embedded resource terminator')
    result = template.replace('__STYLE__', style).replace('__DATA__', payload).replace('__SCRIPT__', script)
    if re.search(r'__(?:STYLE|DATA|SCRIPT)__', result):
        raise ValueError('Unexpanded placeholder')
    return result, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='check that the committed HTML matches its ledger and sources')
    args = parser.parse_args()
    html, summary = build()
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding='utf-8') != html:
            raise SystemExit('research-map.html is stale; run python scripts/build_research_map.py')
    else:
        with OUTPUT.open('w', encoding='utf-8', newline='\n') as fh:
            fh.write(html)
    print(json.dumps({'status': 'PASS', 'output': OUTPUT.name, **summary}))


if __name__ == '__main__':
    main()
