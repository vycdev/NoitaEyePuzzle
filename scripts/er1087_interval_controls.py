"""Reduced full-class comparisons and the two formerly capped controls."""
from er1087_interval import *
def identity(m):
    old=next(c for c in read(ROOT/'results/copytransport_1085_20261105/INTERVAL_STALL1085.json')['prices'] if c['model']==m)
    p=locate(old['input']['path']);assert sha(p)==old['input']['sha256']
    v=list(map(int,p.read_text().split()));off=83*27
    assert v[:off]==[(s+a+1)%83 for s in range(83) for a in range(27)]
    B=v[off];off+=1;ct=[]
    for _ in range(B):size=v[off];off+=1;ct.append(v[off:off+size]);off+=size
    assert v[off]==49;off+=1
    assert v[off:]==[x for b in range(B) for x in chart(m,b)]
    fullpath=locate(f'generated/ct1085/outputs/full_{m}.json');full=read(fullpath)
    assert ct==full['ciphertext'] and encode(m,full['q'],full['text'],full['naming'])==ct
    write(R/f'{m}_ENGINEERING_IDENTITY1087.json',dict(status='PASS',model=m,original_stalled_input=old['input'],literal_same_ciphertext=True,literal_same_interval_transition_table=True,literal_same_switch_and_charts=True,truth_control=pin(fullpath),original_status=old['status'],original_stall_classes=old['witnesses']))
    return full
def prefix_witnesses(path,limit=5000):
    """Stream a bounded prefix of the already sealed synthetic class set."""
    decoder=json.JSONDecoder()
    with Path(path).open() as f:
        buffer=''
        while '"witnesses"' not in buffer:
            chunk=f.read(65536)
            if not chunk:raise ValueError('Missing witness array')
            buffer+=chunk
        buffer=buffer[buffer.index('[',buffer.index('"witnesses"'))+1:]
        for _ in range(limit):
            buffer=buffer.lstrip(' \r\n\t,')
            while not buffer:
                buffer=f.read(65536).lstrip()
                if not buffer:return
            if buffer.startswith(']'):return
            while True:
                try:w,end=decoder.raw_decode(buffer);break
                except json.JSONDecodeError:
                    more=f.read(65536)
                    if not more:raise
                    buffer+=more
            yield w
            buffer=buffer[end:]
def reduced():
    rows=[]
    # Symmetric finite negative log weights give exhaustive top sets without
    # relying on the large English table; production still uses frozen English.
    import numpy as np
    lp=G/'control_order3.bin';np.array([-math.log(3.)]*sum(3**k for k in range(1,4)),dtype='<f8').tofile(lp)
    for m in ['BRAID','TRIAD']:
        for n in [7,8]:
            p=locate(f'generated/ct1085/outputs/oracle_{m}_{n}.json');old=read(p)
            ct=old['ciphertext'];expected={tuple(sum(pt,[])) for pt in old['classes']}
            obj,call=solve(m,ct,f'reduced_{m}_{n}',n,3,7,60,max(5,len(expected)+1),lp,3,collect_full=True)
            actual={tuple(sum(plaintext(c,list(map(len,ct))),[])) for c in obj['full_classes']}
            assert obj['status']=='CERTIFIED_TOPK' and obj['frontier_nodes']==0 and actual==expected,(m,n,obj['status'],len(actual),len(expected))
            chars=verify(m,ct,dict(obj,classes=obj['full_classes']),n,3,7,lp,3)
            rows.append(dict(model=m,n=n,classes=len(actual),complete_class_sets_equal=True,reference=pin(p),call=call,forward_characters=chars))
    write(R/'INTERVAL_REDUCED1087.json',dict(status='PASS',rows=rows))
    checkpoint('qualify register best-first adapter against all four1085 reduced class sets')
def engineering(m,cap=600):
    full=identity(m)
    ct=full['ciphertext'];truth=full['text'];q=full['q'];sig=full['naming']
    assert encode(m,q,truth,sig)==ct
    # Prove whether the requested true-class-in-top5 condition is even possible.
    # These diagnostics do not guide the production search or change its bound.
    truthcore=core(truth);truthscore=score(truth);higher=[];legal=0;seen={truthcore}
    # A core omits nine first letters. Bound its BEST possible score even if
    # every first letter could vary independently; this includes any other
    # legal naming realizing the same core. Never compare just planted q.
    body_max=[]
    for row in truth:
        body_max.append(max(score([[a]+row[1:]]) for a in range(27)))
    import numpy as np
    lp=np.memmap(LP_PATH,dtype='<f8',mode='r')
    slack=2.*sum(map(len,truth))**2*float(np.max(np.abs(lp)))*np.finfo(np.float64).eps
    truth_core_upper=math.nextafter(sum(body_max)+slack,math.inf)
    for x,y in itertools.combinations(range(83),2):
        candidate=sig[:];candidate[x],candidate[y]=candidate[y],candidate[x]
        pt=decode_key(m,q,ct,candidate)
        if pt is None:continue
        legal+=1;c=core(pt)
        if c in seen:continue
        seen.add(c);s=score(pt)
        if s>truth_core_upper:
            assert encode(m,q,pt,candidate)==ct
            higher.append(dict(key=q,naming=candidate,text=pt,score=s,swap=[x,y]))
    prefix_checked=0;prefix_pin=None
    if len(higher)<5:
        price=next(c for c in read(ROOT/'results/copytransport_1085_20261105/INTERVAL_STALL1085.json')['prices'] if c['model']==m)
        prefix_path=locate(price['output']['path']);assert sha(prefix_path)==price['output']['sha256'];prefix_pin=pin(prefix_path)
        for w in prefix_witnesses(prefix_path):
            prefix_checked+=1;c=core(w['text'])
            if c in seen:continue
            seen.add(c);s=score(w['text'])
            if s>truth_core_upper:
                assert encode(m,w['key'],w['text'],w['naming'])==ct
                higher.append(dict(key=w['key'],naming=w['naming'],text=w['text'],score=s,saved_prefix_ordinal=prefix_checked))
                if len(higher)>=5:break
    higher.sort(key=lambda w:(-w['score'],w['text']))
    p=G/f'outputs/{m}_engineering_higher.json';write(p,dict(model=m,truth=full,truth_score=truthscore,truth_core_upper=truth_core_upper,roundoff_slack=slack,body_first_character_maxima=body_max,higher=higher,legal_single_swaps=legal,saved_prefix_checked=prefix_checked,saved_prefix=prefix_pin))
    write(R/f'{m}_ENGINEERING_TRUE_RANK1087.json',dict(model=m,truth_score=truthscore,truth_core_upper=truth_core_upper,distinct_higher_legal_classes=len(higher),legal_single_swaps=legal,required_true_in_top5_impossible=len(higher)>=5,witnesses=pin(p),scope='Synthetic random-letter supplied-key engineering control only. The truth-core upper bound independently maximizes each body first letter with all suffixes fixed, relaxing all naming/reset consistency, plus the1080 2*n*n*maxabs*epsilon allowance. Five distinct lawful classes above this upper bound disprove true-core membership in any certified selector top5, irrespective of search speed.'))
    obj,call=solve(m,ct,f'engineering_{m}',cap=cap)
    chars=verify(m,ct,obj)
    certified=obj['status']=='CERTIFIED_TOPK';present=truthcore in {c['core'] for c in obj['classes']}
    passed=certified and present
    write(R/f'{m}_INTERVAL_ENGINEERING1087.json',dict(model=m,status='PASS' if passed else 'CONTROL_FAIL' if len(higher)>=5 or certified else 'UNRESOLVED',certified_topK=certified,true_class_in_returned_topK=present,required_true_top5_impossible=len(higher)>=5,distinct_higher_legal_classes=len(higher),call=call,forward_characters=chars,diagnostic=pin(p),no_pilot_authorized=not passed))
    checkpoint(f'{m} interval engineering certification and true class membership result')
if __name__=='__main__':
    if sys.argv[1]=='reduced':reduced()
    else:engineering(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 600)
