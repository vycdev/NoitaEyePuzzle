"""Whole Markdown report, strict ENTIRE parser; malformed input is a value."""
import json
from domain849 import canonical

HEAD=['# Shared predecessor catalogue','','## Paid interface','','```json']
MID=['```','','## Every physical and semantic row','','```jsonl']
TAIL=['```','','## Final decision','','```json']
END=['```','','Empty, unchanged and semantically invalid rows remain above.','','END OF COMPLETE REPORT','']

def render(meta,rows,dec):
    return '\n'.join(HEAD+[canonical(meta)]+MID+[canonical(r) for r in rows]+TAIL+[canonical(dec)]+END)

def parse_entire(text,meter):
    meter.add(parser_bytes=len(text.encode('utf8')),parser_documents=1)
    lines=text.split('\n'); p=0
    def need(seq):
        nonlocal p
        if lines[p:p+len(seq)]!=seq: raise ValueError('grammar')
        p+=len(seq)
    try:
        need(HEAD);meta=json.loads(lines[p]);p+=1;need(MID);rows=[]
        while p<len(lines) and lines[p]!='```':
            rows.append(json.loads(lines[p]));p+=1;meter.add(parser_rows=1)
        need(TAIL);dec=json.loads(lines[p]);p+=1;need(END)
        if p!=len(lines): raise ValueError('suffix')
        return (meta,rows,dec),[]
    except (ValueError,IndexError,TypeError,KeyError):
        return None,['entire_report_parse']
