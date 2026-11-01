"""Whole Markdown serialization/parser. All text must parse before consumer runs."""
import json

TITLE = '# Fixed public mask capacity — complete semantic report'
SECTIONS = ('contract', 'tags', 'traces', 'copies', 'summary', 'decision')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def render(obj):
    lines = [TITLE, '']
    for section in SECTIONS:
        lines += ['## '+section, '', '```jsonl']
        values = obj[section] if section in ('tags', 'traces', 'copies') else [obj[section]]
        lines.extend(canonical(row) for row in values)
        lines += ['```', '']
    lines += ['END COMPLETE REPORT', '']
    return '\n'.join(lines)


def parse_entire(text):
    lines = text.splitlines()
    if not lines or lines[0] != TITLE:
        raise ValueError('title')
    position, result = 1, {}
    for section in SECTIONS:
        if lines[position:position+4] != ['', '## '+section, '', '```jsonl']:
            raise ValueError('section '+section)
        position += 4
        values = []
        while position < len(lines) and lines[position] != '```':
            values.append(json.loads(lines[position]))
            position += 1
        if position >= len(lines):
            raise ValueError('unterminated')
        position += 1
        if section in ('tags', 'traces', 'copies'):
            result[section] = values
        elif len(values) == 1:
            result[section] = values[0]
        else:
            raise ValueError('singleton '+section)
    if lines[position:] != ['', 'END COMPLETE REPORT']:
        raise ValueError('unparsed tail')
    return result
