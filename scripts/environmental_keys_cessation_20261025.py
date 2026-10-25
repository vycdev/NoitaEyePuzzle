"""Artwork keys in the sourced minimum-forward-skip/reset codec."""
import argparse, ast, collections, heapq, itertools, json, random, sys, time
import environmental_keys_20261025 as t
import numpy as np
from numba import njit
import developer_prior_literals_20261025 as source
source.DEADLINE=t.DEADLINE
NAMES=source.NAMES

@njit(cache=True)
def walkfast(seq,key):
    p=-1;bits=0
    for i in range(len(seq)):
        d=seq[i]
        if d==0:p=-1;continue
        if d<1 or d>5:return i,bits,1
        q=p+d
        if q>=len(key):return i,bits,2
        value=key[q]
        for j in range(p+1,q):
            if key[j]==value:return i,bits,3
        p=q;bits+=1
    return len(seq),bits,0
@njit(cache=True)
def screen(flat,offs,wires,lens):
    hist=np.zeros(wires.shape[1]+1,np.int64);reasons=np.zeros(4,np.int64);best=[(-1,-1,-1,-1,-1)];best.pop();complete=[(-1,-1)];complete.pop()
    for ki in range(len(offs)-1):
        key=flat[offs[ki]:offs[ki+1]]
        for ci in range(len(lens)):
            matched,bits,reason=walkfast(wires[ci,:lens[ci]],key);hist[matched]+=1;reasons[reason]+=1
            row=(matched,-ki,-ci,bits,reason)
            if len(best)<200:heapq.heappush(best,row)
            elif row>best[0]:heapq.heapreplace(best,row)
            if reason==0:complete.append((ki,ci))
    return hist,reasons,best,complete

def makekeys():
    found={}
    def add(bits,origin):
        if not bits:return
        key=bytes(map(int,bits));found.setdefault(key,[]).append(origin)
    for k in t.load('generated/KEYS.json')['keys']:
        s=k['key']
        if set(s)<=set('01'):add(s,dict(key_id=k['id'],conversion='literal binary digits'))
        for lsb in [False,True]:add([(v>>j)&1 for v in s.encode('utf8') for j in (range(8) if lsb else range(7,-1,-1))],dict(key_id=k['id'],conversion='UTF8 bytes, '+('LSB' if lsb else 'MSB')+' first'))
    # Numeric counts can also be the actual byte values, rather than decimal text.
    for r in t.load('generated/CANDIDATES.json'):
        if all(0<=v<256 for v in r['values']):
            for reverse,lsb in itertools.product([False,True],[False,True]):
                vals=r['values'][::-1] if reverse else r['values'];add([(int(v)>>j)&1 for v in vals for j in (range(8) if lsb else range(7,-1,-1))],dict(candidate=r['id'],conversion='numeric byte values',reverse=reverse,lsb=lsb))
    rows=[dict(id=i,bits=list(k),origins=origins) for i,(k,origins) in enumerate(found.items())]
    t.save('generated/CESSATION_KEYS.json',rows);print('CESSATION BIT KEYS',len(rows),flush=True)
    return rows

def controls():
    t.clock('published Cessation and new compiled skip controls before target access')
    original=t.ROOT/'results/developer_prior_puzzles_20261025/generated'
    for name in ['cessation_original.txt','cessation_original.html']:(t.GEN/name).write_bytes((original/name).read_bytes())
    source.OUT=t.OUT;source.GEN=t.GEN;source.save=lambda n,x:t.save('CESSATION_'+n,x)
    key=source.controls();text=(t.GEN/'cessation_original.txt').read_text(encoding='utf8');raw=text.split('Full (Merged messages + pillar message)')[-1].split('Split Runs')[0].strip();seq=list(map(int,raw));seq[0]=3
    assert walkfast(np.array(seq,np.int64),np.array(key,np.uint8))==(482,456,0)
    rng=random.Random(2026102512);checks=0
    for _ in range(2000):
        k=[rng.randrange(2) for j in range(rng.randrange(3,100))];runs=[]
        for j in range(rng.randrange(1,5)):
            idx=sorted(rng.sample(range(len(k)),rng.randrange(1,len(k)+1)));runs.append([k[i] for i in idx])
        seq=source.encode_runs(runs,k)
        for values in [seq,seq[:len(seq)//2]+[6]+seq[len(seq)//2:]]:
            bits,stop,replay,pos=source.walk(values,k);got=walkfast(np.array(values,np.int64),np.array(k,np.uint8));want=(stop['at'] if stop else len(values),len(bits),{'NOT_A_SOURCE_GLYPH':1,'KEY_END':2,'NOT_MINIMUM_SKIP':3}[stop['reason']] if stop else 0);assert got==want,(values,k,want,got);checks+=1
    rows=makekeys()
    t.save('CESSATION_PORT_CONTROLS.json',dict(status='PASS',published_events=482,published_bits=456,compiled_source_comparisons=checks,bit_keys=len(rows),key_material=t.pin(t.GEN/'CESSATION_KEYS.json'),source=t.pin(t.ROOT/'scripts/developer_prior_literals_20261025.py'),target_reads=0,gate_credit=0))

def routes():
    path=t.ROOT/'scripts/cipher_models.py';tree=ast.parse(path.read_text(encoding='utf8'));nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='eye_streams'];ns={};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    p=t.ROOT/'data/derived/messages.json';raw=p.read_bytes();assert t.sha(raw)==source.EYE_SHA;messages=json.loads(raw)['messages'];prepared={}
    for n in NAMES:
        ss=ns['eye_streams'](messages[n])
        for route,seq in ss.items():prepared[n,route+'/full']=seq
        for start,label in [(1,'c1'),(16,'body16')]:prepared[n,'triangle_digits/'+label]=ss['triangle_digits'][3*start:]
        for start,label in [(0,'full'),(1,'c1'),(16,'body16')]:prepared[n,'integers/'+label]=messages[n]['values'][start:]
    names=list(dict.fromkeys(route for n,route in prepared if not route.startswith('integers/')));configs=[]
    for kind,numbers in [('jumps1to5',range(1,6)),('reset0to4',range(5))]:
        for mapping in itertools.permutations(numbers):
            for route,reverse in itertools.product(names,[False,True]):configs.append(dict(kind=kind,mapping=mapping,route=route,reverse=reverse))
    for label,reverse in itertools.product(['full','c1','body16'],[False,True]):configs.append(dict(kind='direct_integers',mapping=None,route='integers/'+label,reverse=reverse))
    def seq(n,c):
        s=prepared[n,c['route']];s=[c['mapping'][v] for v in s] if c['mapping'] else list(s);return s[::-1] if c['reverse'] else s
    return configs,seq
def run():
    t.clock('Cessation artwork-key opening screen')
    assert t.load('CESSATION_PORT_CONTROLS.json')['status']=='PASS';ks=t.load('generated/CESSATION_KEYS.json');configs,getseq=routes();seqs=[getseq(NAMES[0],c) for c in configs];lens=np.array(list(map(len,seqs)),np.int64);wires=np.zeros((len(seqs),max(lens)),np.int64)
    for i,s in enumerate(seqs):wires[i,:len(s)]=s
    lengths=[len(k['bits']) for k in ks];offs=np.zeros(len(ks)+1,np.int64);offs[1:]=np.cumsum(lengths);flat=np.fromiter((v for k in ks for v in k['bits']),np.uint8,count=int(offs[-1]))
    t.save('CESSATION_PROTOCOL.json',dict(created_utc=t.utc(),bit_keys=len(ks),settings_per_key=len(configs),nominal_configurations=len(ks)*len(configs),routes=list(dict.fromkeys(c['route'] for c in configs)),mapping='all120 permutations to1..5 and to0..4; forward/reverse; six direct integer views',grammar='0 resets to-1, positive1..5 skips to reached bit, nearest matching bit required; finite key, no wrap, no padding/deletion. Every numeric candidate has a literal UTF8 and eligible numeric-byte reading; direct binary digit keys also use the bits themselves.',filter='Exact E1 complete-route necessity, then all nine only for complete E1. Deterministic; no ambiguity cap. Stopped/trailing bits never promoted to text.',sources=[t.pin(t.ROOT/'scripts/developer_prior_literals_20261025.py'),t.pin(t.ROOT/'scripts/cipher_models.py')],controls=t.pin(t.OUT/'CESSATION_PORT_CONTROLS.json'),gate_credit=0))
    start=time.monotonic();hist,why,best,survivors=screen(flat,offs,wires,lens);displays=[];complete9=0
    selected=[(-nk,-nc,m) for m,nk,nc,b,r in sorted(best,reverse=True)]+[(ki,ci,len(getseq(NAMES[0],configs[ci]))) for ki,ci in survivors]
    for ki,ci,matched in dict.fromkeys(selected):
        key=ks[ki]['bits'];cfg=configs[ci];out=[];allok=True
        for n in NAMES:
            seq=getseq(n,cfg);bits,stop,replay,pos=source.walk(seq,key);fast=walkfast(np.array(seq,np.int64),np.array(key,np.uint8));assert fast[0]==(stop['at'] if stop else len(seq)) and fast[1]==len(bits)
            assert replay==seq[:fast[0]],(ki,ci,n)
            b=bytes(int(''.join(map(str,bits[j:j+8])),2) for j in range(0,len(bits)-7,8));printable=all(v in (9,10,13) or 32<=v<127 for v in b)
            out.append(dict(message=n,matched=fast[0],events=len(seq),emitted_bits=len(bits),stop=stop,trailing_bits=len(bits)%8,bytes_hex=b.hex(),display=b.decode('ascii','replace'),complete=stop is None,printable=printable,exact_prefix_replay=True));allok&=stop is None
        complete9+=allok;displays.append(dict(key=ki,origins=ks[ki]['origins'],config=cfg,messages=out))
    t.save('generated/CESSATION_DISPLAYS.json',displays)
    t.save('CESSATION_RESULT.json',dict(status='COMPLETE',utc=t.utc(),seconds=time.monotonic()-start,bit_keys=len(ks),configurations=len(ks)*len(configs),actual_E1_trials=len(ks)*len(configs),complete_E1=len(survivors),complete_all_nine=complete9,first_stop_reasons=dict(zip(['COMPLETE','NOT_A_SOURCE_GLYPH','KEY_END','NOT_MINIMUM_SKIP'],map(int,why))),prefix_histogram={str(i):int(n) for i,n in enumerate(hist) if n},selected_settings=len(displays),independent_prefix_checks=len(displays)*9,max_E1_events=max((i for i,n in enumerate(hist) if n),default=0),reading_pending=True,gate_credit=0))
    print('CESSATION',len(ks)*len(configs),'E1 complete',len(survivors),'nine complete',complete9,'seconds',time.monotonic()-start,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['controls','run']);a=p.parse_args();globals()[a.stage]()
