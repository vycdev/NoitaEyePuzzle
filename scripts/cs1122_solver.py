"""Serial native runner; only explicit synthetic packet paths are accepted here."""
from cs1122_common import *
def build():
    subprocess.run(['clang++','-O3','-std=c++20',str(ROOT/'scripts/cs1122_native.cpp'),'-o',str(G/'cribshare')],check=True)
def packet_text(packet):return str(len(packet))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in packet)+'\n'
def run(m,ct,label,cap=100000,seconds=30,look=1,probes=0,allkeys=False,naming=None,h=None,learning=1,stopfirst=False,crib=None):
    inp=G/'calls'/f'{label}.txt';out=G/'calls'/f'{label}.json';inp.parent.mkdir(parents=True,exist_ok=True)
    fields=[m['n'],m['A'],m['m'],m['s'],len(m['edges']),len(ct),cap,seconds,look,probes,1122190000+sum(map(ord,label)),int(allkeys),int(naming is not None),int(h is not None),int(crib is not None)]
    text=' '.join(map(str,fields))+'\n'+'\n'.join(' '.join(map(str,e))for e in m['edges'])+'\n'+packet_text(ct)
    if naming is not None:text+=' '.join(map(str,naming))+'\n'
    if h is not None:text+=' '.join(map(str,h))+'\n'
    if crib is not None:
        assert len(crib)==len(ct) and all(len(r)<=len(c) for r,c in zip(crib,ct))
        text+='\n'.join(' '.join(map(str,r+[-1]*(len(c)-len(r)))) for r,c in zip(crib,ct))+'\n'
    inp.write_text(text);wall_start=time.perf_counter();subprocess.run([str(G/'cribshare'),str(inp),str(out),str(learning),str(int(stopfirst))],check=True,timeout=seconds+max(1,probes)*12+60)
    wall_seconds=time.perf_counter()-wall_start;result=read(out);return dict(label=label,**result,wall_seconds=wall_seconds,input=pin(inp),output=pin(out))
def inverse(deck):return [deck.index(g)for g in range(len(deck))]
def expand(m,result,ct):
    """Expand canonical unused completions only for the exhaustive tiny controls."""
    seen=set(sum(ct,[]));found=set()
    for key in result['keys']:
        names=key['inverse_naming'];deck=[names.index(s)for s in range(m['n'])];pt=decode(m,ct,deck,key['h']);assert pt is not None
        used=set(sum(pt,[]));free_g=[g for g in range(m['n'])if g not in seen];free_s=[names[g]for g in free_g];unused=[a for a in range(m['A'])if a not in used]
        for sites in itertools.permutations(free_s):
            nn=names[:]
            for g,s in zip(free_g,sites):nn[g]=s
            for hs in itertools.product(range(m['K']),repeat=len(unused)):
                hh=key['h'][:]
                for a,c in zip(unused,hs):hh[a]=c
                found.add((tuple(nn),tuple(hh)))
    assert len(found)==result['complete_key_count'];return found
