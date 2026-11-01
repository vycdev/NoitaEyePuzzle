"""Shared serialization only: entire Markdown is parsed before consumer use."""
import json, hashlib

def dumps(x):
    return json.dumps(x, separators=(',', ':'), sort_keys=True)

def coordinates(row):
    t = row[0]
    if t == 'center': return len(row[4])
    if t == 'edit': return (row[5] >= 0) + len(row[6]) + len(row[10]) + len(row[11])
    if t == 'received': return len(row[3])
    if t == 'pair': return sum(map(len, row[6])) + sum(map(len, row[7]))
    if t == 'native': return 2 + (row[4] >= 0) + len(row[5]) + len(row[7])
    return 0

def render(contract, rows, decision):
    return '\n'.join(['# Step842 complete synthetic channel report', '', '## Contract',
        '```json', dumps(contract), '```', '', '## Complete records', '```jsonl',
        *(dumps(x) for x in rows), '```', '', '## Decision', '```json',
        dumps(decision), '```', '', '## End of complete report', ''])

def parse(text):
    lines = text.splitlines()
    prefix = ['# Step842 complete synthetic channel report', '', '## Contract', '```json']
    if lines[:4] != prefix: raise ValueError('report prefix')
    contract = json.loads(lines[4])
    if lines[5:9] != ['```', '', '## Complete records', '```jsonl']:
        raise ValueError('record opening')
    i = 9
    rows = []
    while i < len(lines) and lines[i] != '```':
        rows.append(json.loads(lines[i])); i += 1
    if lines[i:i+4] != ['```', '', '## Decision', '```json']: raise ValueError('decision opening')
    decision = json.loads(lines[i+4])
    if lines[i+5:] != ['```', '', '## End of complete report']:
        raise ValueError('unparsed suffix')
    return contract, rows, decision

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
