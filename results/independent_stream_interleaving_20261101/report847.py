"""Complete Markdown renderer and whole-document, strict state-machine parser."""
import json
from domain847 import canonical

def render(meta, rows, decision):
    parts = ['# Independent stream catalogue', '', '## Metadata', '', '```json',
             canonical(meta), '```', '', '## Complete semantic records', '', '```jsonl']
    parts.extend(canonical(row) for row in rows)
    parts.extend(['```', '', '## Decision', '', '```json', canonical(decision),
                  '```', '', 'All records above are retained, including empty and failed records.',
                  '', 'END OF COMPLETE REPORT', ''])
    return '\n'.join(parts)

def parse_entire(text, meter):
    meter.add(parser_bytes=len(text.encode('utf8')))
    if len(text.encode('utf8')) > 16 * 1024 * 1024:
        return None, ['report_byte_cap']
    lines = text.split('\n')
    pos = 0
    def need(expected):
        nonlocal pos
        if pos >= len(lines) or lines[pos] != expected:
            raise ValueError('whole_report_grammar')
        pos += 1
    try:
        for line in ['# Independent stream catalogue', '', '## Metadata', '', '```json']:
            need(line)
        meta = json.loads(lines[pos]); pos += 1
        for line in ['```', '', '## Complete semantic records', '', '```jsonl']:
            need(line)
        rows = []
        while pos < len(lines) and lines[pos] != '```':
            rows.append(json.loads(lines[pos])); pos += 1
            meter.add(parser_rows=1)
        for line in ['```', '', '## Decision', '', '```json']:
            need(line)
        decision = json.loads(lines[pos]); pos += 1
        for line in ['```', '', 'All records above are retained, including empty and failed records.',
                     '', 'END OF COMPLETE REPORT', '']:
            need(line)
        if pos != len(lines):
            raise ValueError('unparsed_report_suffix')
        #Parsing is now complete. Semantic/oracle comparison starts only later.
        return (meta, rows, decision), []
    except (ValueError, IndexError, TypeError, KeyError):
        return None, ['whole_report_parse']
