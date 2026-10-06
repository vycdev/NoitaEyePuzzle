"""Independent 25-cell simulator and parameterized equality-window matcher."""
from __future__ import annotations
import hashlib, json, re, time, unicodedata
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
INPUT_PATH='scratch/luna_first_eight_input_v1.json'
CAP={'seconds':60,'matches_per_body_phase':5000}
SOURCES={'english':('data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
         'finnish':('data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631')}

# Direct zero-based assignments, independently translated from the source operations.
def operation(s, op):
    old=tuple(s); n=list(old)
    if op==0: n[9],n[2],n[11],n[18]=old[2],old[11],old[18],old[9]
    elif op==1:
        for i in range(1,10): n[15+i]=old[i-1]
        for i in range(2,9): n[i-1],n[8+i-1]=old[8+i-1],old[16+i-1]
        n[0],n[8]=old[16],old[24]
    elif op==2:
        n[0]=old[8]
        for i in range(2,10): n[i-1]=old[i-2]
        n[9]=old[15]
        for i in range(11,17): n[i-1]=old[i-2]
        n[16]=old[24]
        for i in range(18,26): n[i-1]=old[i-2]
    elif op==3:
        for i in range(1,10): n[i-1],n[25-i]=old[25-i],old[i-1]
        for i in range(1,4): n[8+i],n[16-i]=old[16-i],old[8+i]
        n[12]=old[12]
    elif op==4:
        for i in range(1,9): n[i-1]=old[i]
        n[8]=old[0]
        for i in range(10,16): n[i-1]=old[i]
        n[15]=old[9]
        for i in range(17,25): n[i-1]=old[i]
        n[24]=old[16]
    else: raise ValueError(op)
    return tuple(n)

def triple(v):
    if type(v) is not int or not 0<=v<125: raise ValueError('trigram outside 0..124')
    return v//25,(v//5)%5,v%5

def index_tape(values, phase):
    state=tuple(range(25)); out=[]
    for i,v in enumerate(values):
        for op in triple(v): state=operation(state,op)
        out.append(state[18 if (i+phase)%3==1 else 2])
    return tuple(out)

def normalize(text, policy):
    starts=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    ends=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    if len(starts)!=1 or len(ends)!=1 or starts[0].end()>=ends[0].start(): raise ValueError('invalid PG envelope')
    inner=text[starts[0].end():ends[0].start()]
    inner=unicodedata.normalize('NFC',unicodedata.normalize('NFC',inner).upper())
    if policy=='letters_only': return ''.join(c for c in inner if c.isalpha())
    if policy=='letters_collapsed_space':
        return unicodedata.normalize('NFC',' '.join(''.join(c if c.isalpha() else ' ' if c.isspace() else '' for c in inner).split()))
    raise ValueError('unknown policy')

class SourceIndex:
    """Packed source equality masks. Bit s means the property holds at source offset s."""
    def __init__(self, text, deadline=None):
        self.text=text; self.deadline=deadline; self.width=(len(text)+7)//8
        packed={}
        for i,c in enumerate(text):
            if deadline is not None and i%8192==0 and time.monotonic()>=deadline: raise TimeoutError('source bitset build time cap')
            bits=packed.get(c)
            if bits is None: bits=bytearray(self.width); packed[c]=bits
            bits[i>>3] |= 1 << (i&7)
        self.masks=[int.from_bytes(bits,'little') for _,bits in sorted(packed.items())]
        self.equal_cache={}
    def equal_gap(self, gap):
        found=self.equal_cache.get(gap)
        if found is not None: return found
        if gap<=0: raise ValueError('gap must be positive')
        if self.deadline is not None and time.monotonic()>=self.deadline: raise TimeoutError('equality-mask time cap')
        equal=0
        for mask in self.masks: equal |= mask & (mask >> gap)
        self.equal_cache[gap]=equal
        return equal

def find_offsets(labels, index, *, cap=5000, deadline=None):
    """Exact equality and injectivity test with packed constraints over every start."""
    text=index.text; n=len(labels); N=len(text)
    if n==0: return {'status':'INVALID_EMPTY_PATTERN','matches':[],'offsets_total':0}
    count=max(0,N-n+1); full=(1<<count)-1
    if count==0: return {'status':'COMPLETE','matches':[],'offsets_total':0,'offsets_checked':0,'match_count':0}
    positions={}
    for i,label in enumerate(labels): positions.setdefault(label,[]).append(i)
    first={lab:pos[0] for lab,pos in positions.items()}
    same=set(); different=set()
    for lab,locs in positions.items():
        a=locs[0]
        for b in locs[1:]: same.add((b-a,a))
    labs=sorted(first)
    for i,lab in enumerate(labs):
        for other in labs[i+1:]:
            a,b=sorted((first[lab],first[other])); different.add((b-a,a))
    starts=full; applied=0
    for gap,anchor in sorted(same):
        if deadline is not None and time.monotonic()>=deadline: return {'status':'UNKNOWN_TIME_CAP','matches':[],'offsets_total':count,'constraints_applied':applied}
        starts &= index.equal_gap(gap)>>anchor; applied+=1
        if not starts: break
    if starts:
        for gap,anchor in sorted(different):
            if deadline is not None and time.monotonic()>=deadline: return {'status':'UNKNOWN_TIME_CAP','matches':[],'offsets_total':count,'constraints_applied':applied}
            bad=(index.equal_gap(gap)>>anchor)&full
            starts &= full ^ bad; applied+=1
            if not starts: break
    found=[]
    while starts:
        if deadline is not None and time.monotonic()>=deadline: return {'status':'UNKNOWN_TIME_CAP','matches':[],'offsets_total':count,'constraints_applied':applied}
        bit=starts&-starts; s=bit.bit_length()-1; starts ^= bit
        mapping={lab:text[s+first[lab]] for lab in first}
        found.append({'offset':s,'mapping':mapping})
        if len(found)>cap: return {'status':'UNKNOWN_MATCH_CAP','matches':found[:cap],'match_count_at_least':cap+1,'offsets_total':count,'constraints_applied':applied}
    return {'status':'COMPLETE','matches':found,'offsets_total':count,'offsets_checked':count,'constraints_applied':applied,'match_count':len(found)}

def direct_match(labels, text):
    out=[]
    for s in range(max(0,len(text)-len(labels)+1)):
        f={}; r={}; good=True
        for lab,ch in zip(labels,text[s:s+len(labels)]):
            if (lab in f and f[lab]!=ch) or (ch in r and r[ch]!=lab): good=False; break
            f[lab]=ch; r[ch]=lab
        if good: out.append(s)
    return out
