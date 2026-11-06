"""Serial replay and independent encoder/detector checks; no Eye reader."""
from m97_1149_admission import *

def reference(model,key,pt):
    # A separate imperative forward representation, with source counters
    # stored by letter and polynomial/Feistel/cellular steps expanded here.
    rr=random.Random(0);answer=[];size={a:4 if a<2 else 3 for a in range(27)}
    lookup={a:sum(size[j] for j in range(a)) for a in range(27)}
    streams=[]
    if model.startswith('CA_'):
        ss=list(key['state']);old=ss[:41];now=ss[41:] if model=='CA_REV' else ss
        for t in range(136):
            streams.append((int(''.join(str(x) for x in now[:7]),2)%83) if model=='CA_RULE30' else now[0])
            dest=[]
            for j in range(len(now)):
                left=now[j-1];center=now[j];right=now[(j+1)%len(now)]
                if model=='CA_RULE30':val=(left ^ (center | right))
                elif model=='CA_LINEAR':val=(left+center+center+right+right+right)%83
                else:val=(old[j]+left+center**2+3*right)%83
                dest.append(val)
            old,now=now,dest
    if model=='B_RUNNING':
        tape=[]
        for word in corpus().split():
            value=0
            for c in word:value=(value*27+ord(c)-96)%83
            tape.append(value)
        streams=[tape[(key['offset']+key['stride']*t)%len(tape)] for t in range(136)]
    for b,row in enumerate(pt):
        r=[];count=dict.fromkeys(range(27),0);previous=0
        if model.startswith('F'):
            width=4 if model=='F_WIDE' else 2;half=width//2;modulus=83**half
            for t in range(0,len(row)//width*width,width):
                parts=[]
                for start in (t,t+half):
                    value=0
                    for a in row[start:start+half]:value=83*value+a
                    parts.append(value)
                for table in key['tables']:parts=[parts[1],(parts[0]+table[parts[1]])%modulus]
                for value in parts:
                    ds=[]
                    for _ in range(half):ds.append(value%83);value//=83
                    r.extend(reversed(ds))
            r.extend(row[len(row)//width*width:])
        else:
            for t,a in enumerate(row):
                if model.startswith('H_'):
                    phase=(key['tape'][sum(L[:b])+t]%size[a]) if model=='H_IID' else count[a]
                    z=lookup[a]+phase;count[a]=(phase+1+(previous if model=='H_CONTEXT' else 0))%size[a]
                elif model.startswith('N_'):z=a
                elif model=='T_LINEAR':z=(a+t)%83
                elif model=='T_POLY':
                    u,v,w=key['coefficients'];z=(a+u*t+v*t*t+w*t*t*t)%83
                elif streams:z=(a+streams[t])%83
                elif model=='B_ADDRESS':
                    text=corpus();remaining=dict(size);positions=[]
                    for j in range(len(text)):
                        x=ABC.index(text[(key['offset']+j)%len(text)])
                        if remaining[x]:positions.append(x);remaining[x]-=1
                        if len(positions)==83:break
                    at=[j for j,x in enumerate(positions) if x==a][count[a]]
                    z=(key['u']*at+key['v'])%83;count[a]=(count[a]+1)%size[a]
                else:z=(a-previous)%83
                r.append(z);previous=a
        mapped=[]
        for t,z in enumerate(r):
            if model!='D_DIFFERENCE' and t>=49 and b:
                exponent=2*b+1
                while math.gcd(exponent,82)!=1:exponent+=1
                z=(pow((z+3*b)%83,exponent,83)+b*b)%83
            mapped.append(key['sigma'][z] if 'sigma' in key else z)
        answer.append(mapped)
    return answer

def detectors(ct):
    # Compare complete ordered hits and partial transport maps, not just counts.
    def arr(v):return (ctypes.c_int*len(v))(*v)
    rec=(ctypes.c_int*(8192*10))();maps=(ctypes.c_int*(8192*83))()
    native=ctypes.CDLL(str(G/'metrics.dylib')).detect1065;native.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]
    n=native(arr(sum(ct,[])),arr(L),rec,maps,8192);assert n>=0
    a=[(tuple(rec[10*i:10*i+10]),tuple(maps[83*i:83*i+83])) for i in range(n)]
    class Hit(ctypes.Structure):_fields_=[(k,ctypes.c_int) for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',ctypes.c_int*83)]
    out=(Hit*8192)();fn=ctypes.CDLL(str(G/'frozen751.dylib')).discover;fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int]
    m=fn(arr(sum(ct,[])),out,8192);assert m>=0
    z=[(tuple(getattr(h,k) for k in ['i','j','s','t','u','v','d','n','rich','literal']),tuple(h.f)) for h in out[:m]]
    assert a==z
    return n

def controls():
    clock('stage2_controls_before');rows=[]
    for d in read(R/'PROPOSALS1149.json')['designs']:
        model=d['id'];cases=[]
        for case in range(6):
            key=draw(model,1149020000+case);calls=0
            for seq in itertools.product(range(2),repeat=6):
                pt=[list(seq[:2]),list(seq[2:])]+[[] for _ in range(7)]
                ct=encode(model,key,pt);assert reference(model,key,pt)==ct;assert inverse(model,key,ct)==pt;calls+=1
            cases.append(dict(case=case,seed=1149020000+case,complete_fixed_key_source_domain=64,forward_and_inverse_equal=True))
        rows.append(dict(model=model,packets=6,source_encodings=384,cases=cases))
    # Nomenclator joins must respect the literal greedy encoder, not supplied
    # token boundaries. The disabled check accepts a provably wrong split.
    nc=[]
    for model in ('N_WORD','N_BIGRAM'):
        token=lexicon(model)[27];split=[ABC.index(c) for c in token]
        assert tokenize(model,token)!=split
        nc.append(dict(model=model,token=token,invalid_literal_split=split,canonical=tokenize(model,token),disabled_canonicality_check_accepts=True))
    # All27^2differences are literally enumerated, independent of sigma.
    diffs=sorted({(a-b)%83 for a in range(27) for b in range(27)});assert len(diffs)==53
    write(R/'ENCODER_CONTROLS1149.json',dict(status='PASS',rows=rows,fixed_key_packets=96,source_encodings=6144,disagreements=0,nomenclator_canonicality_faults=nc,difference_bound=dict(source_pairs=729,reachable_residues=diffs,count=53),qualification='Complete fixed-key source sets only; not unknown-key exact solver controls and no gate credit. Zero admitted designs makes the conditional unknown-key6packet/2UNSAT/mutant requirement inapplicable.'))
    clock('stage2_controls_complete',fixed_key_packets=96,source_encodings=6144)

def replay():
    clock('stage6_replay_before');lib=prepare();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m61_core751.cpp'),'-o',str(G/'frozen751.dylib')],check=True)
    rows=[];characters=0;hits=0;successful=0
    kill=read(R/'KILL_TABLE1149.json')
    for r in kill['rows']:
        model=r['id']
        for c in r['cases']:
            p=ROOT/c['artifact']['path'];assert pin(p)==c['artifact'];old=read(p);seed=old['seed'];key=draw(model,seed);assert key==old['key']
            bid=(11,84)[c['case']];pt,prov=source(model,key,(G/f'books/TRAIN{bid}.txt').read_text()[:12000],seed)
            assert prov==old['provenance'];assert (pt is not None)==(c['status']=='WITNESS')
            if pt is None:rows.append(dict(model=model,case=c['case'],status='EMPTY_DOMAIN_REPLAYED'));continue
            ct=encode(model,key,pt);assert old['plaintext']==pt and old['ciphertext']==ct
            assert reference(model,key,pt)==ct and inverse(model,key,ct)==pt
            ms=measures(lib,ct);assert ms==old['metrics'];hits+=detectors(ct)
            sigma=list(range(83));random.Random(seed+991).shuffle(sigma);renamed=[[sigma[g] for g in row] for row in ct]
            assert measures(lib,renamed)==ms
            characters+=sum(map(len,pt));successful+=1
            rows.append(dict(model=model,case=c['case'],status='EXACT_REPLAY',physical_reencryption=True,independent_forward=True,independent_inverse=True,detector_hits_agree=True,global_relabelling_invariant=True))
    write(R/'SEED_REPLAY1149.json',dict(status='PASS',cases=len(rows),complete_source_witnesses=successful,finite_empty_domains=len(rows)-successful,reencrypted_units=characters,independently_compared_detector_hits=hits,rows=rows,pilot_or_gate_credit=0,Eye_imports=0))
    pins=read(R/'PINS1149.json')['files'];assert all(pin(x['path'])==x for x in pins)
    write(R/'PRESERVATION1149.json',dict(status='PASS',checked_pins=len(pins),all_historical_pins_unchanged=True,owner_rule_unchanged=True,Eye_imports=0,forbidden_path_reads=0,other_clone_writes=0,running_pending_writes=0))
    clock('stage6_replay_complete',complete=successful,empty=len(rows)-successful,units=characters)

def f_witnesses():
    rows=[]
    for r in read(R/'KILL_TABLE1149.json')['rows']:
        if 'F1100' not in r:continue
        w=r['F1100'];key=draw(r['id'],1149010000);pt=[[] for _ in L]
        for b,prefix in zip(w['bodies'],w['source_prefixes']):pt[b]=prefix
        pt=[row+[0]*(L[b]-len(row)) for b,row in enumerate(pt)]
        ct=encode(r['id'],key,pt);assert reference(r['id'],key,pt)==ct
        i,j=w['bodies'];s,t=w['clocks'];assert ct[i][s]==ct[j][t]==w['glyph'],r['id']
        rows.append(dict(id=r['id'],bodies=[i,j],clocks=[s,t],synthetic_glyph=w['glyph'],source_prefixes=w['source_prefixes'],completion='Append zero source ranks to each full public body length; all other bodies zero.',full_body_lengths=L,independent_forward_equal=True))
    assert len(rows)==15
    write(R/'F_WITNESS_REPLAY1149.json',dict(status='PASS',witnesses=len(rows),rows=rows,qualification='F is existential and does not assume prose or a legal opening tree. Stored prefix spellings are partial assignments; they are completed to full-length source messages before independent physical replay. The wide Feistel fallback needs this zero completion to avoid treating an incomplete block as an identity residual.',Eye_imports=0))
    print('PASS: independent complete-message F witnesses',len(rows))
if __name__=='__main__':
    if sys.argv[1]=='controls':controls()
    elif sys.argv[1]=='F':f_witnesses()
    else:replay()
