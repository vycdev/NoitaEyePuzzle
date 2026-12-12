"""Shared input checks and bindings. Run from repository root with python3 -B."""
import ctypes as c
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
from random import Random
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W563'
BULK = ROOT / 'generated/work_W563'
sys.path.insert(0,str(ROOT / 'scripts/work/W117'))
from screen import BOOKS, PANELS, read_eyes

WIDTHS = (97,101,116,100,135,122,117,118,112)
LIB = c.CDLL(str(BULK/'scan.dylib'))
LIB.scan.restype = LIB.permute.restype = None


def seed(arm, case):
    return int.from_bytes(sha256(f'W563|{arm}|{case}'.encode()).digest(),'big')


def dump(name, data):
    raw = json.dumps(data, ensure_ascii=False, separators=(',',':'))+'\n'
    assert len(raw.encode()) < 2**20
    (OUT/name).write_text(raw)


def eyes():
    physical,csv,hashes = read_eyes()
    assert physical == csv
    chart = sorted({x for y in physical.values() for x in y})
    assert len(chart)==83
    assert all(y[0]==66 for y in physical.values())
    packet = [bytes(chart.index(v) for v in physical[p][1:]) for p in PANELS]
    assert tuple(map(len,packet))==WIDTHS
    head = chart.index(66)
    assert all(legal(y,head) for y in packet)
    return head,packet,hashes


def legal(y,head):
    return y[0]!=head and all(a!=b for a,b in zip(y,y[1:]))


def verse(lang, join=False, epilogue=False):
    lines = BOOKS[lang].read_text(encoding='utf-8-sig').splitlines()
    if lang=='EN':
        end = lines.index('THE END' if epilogue else 'EPILOGUE')
        heading = r'RUNE [IVXL]+\.'
    else:
        end = next(i for i,s in enumerate(lines) if s.startswith('*** END OF THE PROJECT GUTENBERG'))
        heading = r' {2,4}[A-ZÄÖÅ][a-zäöå]+ runo'
    heads = [i for i,line in enumerate(lines[:end]) if re.fullmatch(heading,line.rstrip())]
    assert len(heads)==50
    result=[]
    for a,b in zip(heads,heads[1:]+[end]):
        if lang=='EN':
            assert lines[a+1].strip()
        section=' '.join(s for s in lines[a+1+(lang=='EN'):b] if s!='EPILOGUE')
        section=unicodedata.normalize('NFC',section).upper()
        if join:
            section=''.join(v for i,v in enumerate(section) if not (
                v in "-‐‑'’" and 0<i<len(section)-1 and section[i-1].isalpha() and section[i+1].isalpha()))
        result.append(' '.join(''.join(v if v.isalpha() else ' ' for v in section).split()))
    return result


def ints(seq):
    return (c.c_int*len(seq))(*seq)


class Source:
    def __init__(self,runos):
        self.runos=runos
        self.ends=ints(list(accumulate(map(len,runos))))
        self.n=self.ends[-1]
        self.mask=bytes(ch==' ' for r in runos for ch in r)
        lengths=[list(map(len,r.split())) for r in runos]
        self.lens=ints([n for run in lengths for n in run])
        self.wordends=ints(list(accumulate(map(len,lengths))))

    def shuffle(self,key):
        state=(c.c_uint32*8)(*[(key>>i)&0xffffffff for i in range(224,-1,-32)])
        out=c.create_string_buffer(self.n)
        LIB.permute(self.lens,self.wordends,len(self.ends),state,out)
        return out.raw

    def scan(self,packet,mask=None,detail=False):
        stride=max(map(len,packet))+1
        wire=b''.join((bytes([len(y)])+y).ljust(stride,b'\0') for y in packet)
        counts=ints([0]*(2*len(packet)))
        flags=c.create_string_buffer(self.n*len(packet)) if detail else None
        LIB.scan(self.mask if mask is None else mask,self.n,self.ends,len(self.ends),
                 wire,stride,len(packet),counts,flags)
        return list(zip(counts[::2],counts[1::2])),flags.raw if detail else None


def n1(head,packet,key):
    rng=Random(key)
    out=[]
    for y in packet:
        z=list(y)
        while True:
            rng.shuffle(z)
            if legal(z,head):
                out.append(bytes(z))
                break
    return out


def explicit(y,mask):
    spaces=[i for i,s in enumerate(mask) if s]
    pure=all(mask[i]==mask[j] for i,x in enumerate(y) for j in range(i) if x==y[j])
    return pure,pure and all((y[i]==y[j])==((a-b)%2==0)
                for a,i in enumerate(spaces) for b,j in enumerate(spaces[:a]))
