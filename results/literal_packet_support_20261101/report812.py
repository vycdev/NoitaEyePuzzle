"""Lossless JSON -> decision lines -> parser; independently validated afterward."""
import json,hashlib
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def render(report):
    # All fields, including UNKNOWN and fault/no-change labels, survive rendering.
    return '\n'.join('LPS812 '+canonical({'section':k,'value':report[k]}) for k in sorted(report))+'\n'
def parse(text):
    out={}
    for line in text.splitlines():
        assert line.startswith('LPS812 ')
        rec=json.loads(line[7:]);assert set(rec)=={'section','value'} and rec['section'] not in out
        out[rec['section']]=rec['value']
    return out
