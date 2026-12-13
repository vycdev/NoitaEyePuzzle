"""Common E and K adapters. Run scripts from the repository root with python3 -B."""
import ctypes as c
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
from random import Random
import re
import sys
import unicodedata as ud

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W587'
BULK = ROOT / 'generated/work_W587'
sys.path.insert(0,str(ROOT / 'scripts/work/W117'))
from screen import BOOKS, PANELS, read_eyes

WIDTHS = (97,101,116,100,135,122,117,118,112)
RULES = ('pre','pre5','post','post5')
LANGS = ('EN','FI')
SEARCH = c.CDLL(str(BULK/'search.dylib'))
SEARCH.indexed.restype = SEARCH.direct.restype = None


def rng(arm,case):
    return Random(int.from_bytes(sha256(f'W587|{arm}|{case}'.encode()).digest(),'big'))


def dump(name,obj):
    data=json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(data.encode()) < 2**20
    (OUT/name).write_text(data)


def eyes():
    physical,csv,hashes=read_eyes()
    assert physical==csv
    chart=sorted({x for row in physical.values() for x in row})
    assert len(chart)==83 and all(row[0]==66 for row in physical.values())
    packet=[bytes(chart.index(v) for v in physical[p][1:]) for p in PANELS]
    assert tuple(map(len,packet))==WIDTHS
    assert all(all(a!=b for a,b in zip(row,row[1:])) for row in physical.values())
    return packet,hashes


def book(lang,join=False):
    # W563 split, independently checked against streaming W372-style headings.
    lines=BOOKS[lang].read_text(encoding='utf-8-sig').splitlines()
    en=lang=='EN'
    end=lines.index('EPILOGUE') if en else next(
        i for i,s in enumerate(lines) if s.startswith('*** END OF THE PROJECT GUTENBERG'))
    heading=r'RUNE [IVXL]+\.' if en else r' {2,4}[A-ZÄÖÅ][a-zäöå]+ runo'
    heads=[i for i,line in enumerate(lines[:end]) if re.fullmatch(heading,line.rstrip())]
    assert len(heads)==50
    result=[]
    for a,b in zip(heads,heads[1:]+[end]):
        section=ud.normalize('NFC',' '.join(lines[a+1+en:b])).upper()
        if join:
            section=re.sub(r"(?<=[^\W\d_])[-‐‑'’](?=[^\W\d_])",'',section)
        result.append(''.join(v if v.isalpha() else ' ' for v in section).split())
    if not join:
        audit=[]
        skip=False
        for line in lines[:end]:
            if (line.startswith('RUNE ') and line.rstrip().endswith('.') if en else
                2<=len(line)-len(line.lstrip(' '))<=4 and line.strip().endswith(' runo')
                and len(line.split())==2 and line.split()[0].istitle()):
                audit.append([])
                skip=en
            elif skip:
                assert line.strip()
                skip=False
            elif audit:
                audit[-1].extend(re.findall(r'[^\W\d_]+',ud.normalize('NFC',line).upper()))
        assert audit==result
    return result


def alphabet(runos):
    letters=sorted(set(''.join(''.join(r) for r in runos)))
    assert len(letters)<64 and max(len(w) for r in runos for w in r)<128
    return {v:2*i for i,v in enumerate(letters)}


def wordcode(word,rule,abc):
    raw=bytearray()
    last=None
    for v in word:
        flag=1-flag if v==last else 0
        raw.append(abc[v]+flag)
        last=v
    tag=128+(len(word)%5 if rule.endswith('5') else len(word))
    raw.insert(0 if rule.startswith('pre') else len(raw),tag)
    return bytes(raw)


def independent(word,rule,abc):
    raw=bytes(abc[ch]+i%2 for ch,group in groupby(word) for i,_ in enumerate(group))
    tag=bytes([128+len(word)%(5 if '5' in rule else 128)])
    return raw+tag if 'post' in rule else tag+raw


def match(x,y):
    n=len(x)-len(y)+1
    assert n>0
    a,b=c.create_string_buffer(n),c.create_string_buffer(n)
    SEARCH.indexed(x,len(x),y,len(y),a)
    SEARCH.direct(x,len(x),y,len(y),b)
    assert a.raw==b.raw
    return a.raw
