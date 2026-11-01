"""Shared serialization only. Parse the entire Markdown before any oracle call."""
import json

STREAMS = ('state', 'wire', 'inverse', 'capacity', 'copy', 'cost')
SECTIONS = ('metadata',) + STREAMS + ('decision',)


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def render(obj):
    lines = ['# Announced fixed-mask capacity: complete machine report', '']
    for name in SECTIONS:
        lines += ['## ' + name, '```jsonl']
        data = obj[name] if name in STREAMS else [obj[name]]
        lines += [dump(row) for row in data]
        lines += ['```', '']
    return '\n'.join(lines) + '\n'


def parse(text):
    lines = text.splitlines()
    assert lines[:2] == ['# Announced fixed-mask capacity: complete machine report', '']
    pos, result = 2, {}
    for name in SECTIONS:
        assert lines[pos:pos+2] == ['## ' + name, '```jsonl']
        pos += 2
        rows = []
        while lines[pos] != '```':
            rows.append(json.loads(lines[pos]))
            pos += 1
        assert lines[pos+1] == ''
        pos += 2
        if name in STREAMS:
            result[name] = rows
        else:
            assert len(rows) == 1
            result[name] = rows[0]
    assert pos == len(lines), 'Unparsed report tail'
    return result
