"""Tiny exhaustive calibration for shared-index-map greedy LZW consistency."""
from itertools import permutations


def encode(text, m):
    d = {chr(65+i): i for i in range(m)}
    if not text: return []
    w, out = text[0], []
    for ch in text[1:]:
        if w+ch in d: w += ch
        else:
            out.append(d[w]); d[w+ch] = len(d); w = ch
    out.append(d[w])
    return out


def decode_segment(codes, m):
    d = {i: chr(65+i) for i in range(m)}
    if not codes: return '', []
    if codes[0] not in d: return None
    prev = d[codes[0]]; out = prev; equations=[]; kw=[]
    for t,k in enumerate(codes[1:],1):
        if k in d: cur=d[k]
        elif k == len(d):
            cur=prev+prev[0]; kw.append(t)
        else: return None
        equations.append({'new_index':len(d),'rhs':prev+cur[0]})
        d[len(d)] = prev+cur[0]
        out += cur; prev=cur
    return out, {'equations':equations,'kwkwk_positions':kw,'dictionary_size':len(d)}


def survivors(segments, m):
    flat=[x for s in segments for x in s]; labels=sorted(set(flat)); L=len(flat)
    domain=range(m+L)
    result=[]
    for assigned in permutations(domain,len(labels)):
        f=dict(zip(labels,assigned)); decoded=[]; traces=[]; ok=True
        for seg in segments:
            z=decode_segment([f[x] for x in seg],m)
            if z is None: ok=False; break
            decoded.append(z[0]); traces.append(z[1])
        if ok: result.append({'map':f,'decoded':decoded,'trace':traces})
    return labels,result


def relabel(index_segments, label_order):
    mp={i:label_order[i] for i in range(len(label_order))}
    return [[mp[i] for i in s] for s in index_segments]


def run():
    plants=[]
    cases=[(2,['ABAB','BABA']), (2,['ABBA']), (3,['ABCABC'])]
    for m,texts in cases:
        idx=[encode(t,m) for t in texts]
        n=max(max(s,default=-1) for s in idx)+1
        names=[91,17,63,5,44,28,72,36,11,58,3,80,22,49,66,14,31,77,8,54,1,69,42,25,60,10,34,74,19,47,6,82,39,12,51,2,68,30,56,16,71,24,45,7,62,33,79,20,53,4,65,27,41,13,75,9,59,23,48,0,70,35,55,18,81,29,46,15,64,38,21,76,32,50,26,67,40,57,43,52,61,73,78]
        segs=relabel(idx,names[:n]); labels,sol=survivors(segs,m)
        truth=[t for t in texts]
        assert sol and any(x['decoded']==truth for x in sol)
        plants.append({'m':m,'plaintexts':texts,'index_segments':idx,'label_segments':segs,
                       'observed_labels':labels,'survivor_count':len(sol),
                       'oracle_survivor_count':sum(x['decoded']==truth for x in sol),
                       'secret_label_to_index':{str(names[i]):i for i in range(n)},
                       'sample_trace':sol[0]['trace']})
    # Exhaustively find a short generated negative stream under the same declared model.
    from itertools import product
    negative=None
    for m in (2,3):
        alphabet=[9,4,12,1,7]
        for L in range(3,4):
            for seq in product(alphabet[:4],repeat=L):
                if len(set(seq))<2: continue
                labs,sol=survivors([list(seq)],m)
                if not sol:
                    negative={'m':m,'labels':list(seq),'length':L,'survivors':0}; break
            if negative: break
        if negative: break
    assert negative is not None
    return {'status':'PASS_TINY_ORACLE_CALIBRATION','plants':plants,'negative':negative,
            'scope':'Generated controls only; exact for each stated tiny finite model. Does not test archived messages.'}

if __name__=='__main__':
    import json
    from pathlib import Path
    Path(__file__).with_name('CONTROLS_RESULT.json').write_text(json.dumps(run(),indent=2)+'\n')
