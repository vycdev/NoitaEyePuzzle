"""Literal final witness recount, without importing a model or search helper."""
from er1087_common import *
import mmap,struct
_TABLES={}
def scalar_score(pt,path,A=27,order=5):
    path=str(path)
    if path not in _TABLES:
        f=open(path,'rb');_TABLES[path]=(f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ))
    lp=_TABLES[path][1];offset={k:sum(A**j for j in range(1,k)) for k in range(1,order+1)}
    result=0.
    for row in pt:
        for t in range(len(row)):
            k=min(t+1,order);ix=0
            for a in row[t-k+1:t+1]:ix=ix*A+a
            result+=struct.unpack_from('<d',lp,8*(offset[k]+ix))[0]
    return result
def unpack(path):
    v=list(map(int,Path(path).read_text().split()));n,A=v[:2];off=2
    T=[v[off+i*A:off+(i+1)*A] for i in range(n)];off+=n*A
    B=v[off];off+=1;ct=[]
    for _ in range(B):
        size=v[off];off+=1;ct.append(v[off:off+size]);off+=size
    assert off==len(v)
    return T,ct
def literal(T,ct,w):
    inv=w['inverse'];assert sorted(inv)==list(range(len(T)))
    assert 0<=w['q']<len(T) and all(0<=a<len(T[0]) for a in w['flat'])
    names=[0]*len(T)
    for glyph,site in enumerate(inv):names[site]=glyph
    flat=iter(w['flat']);characters=0
    for body in ct:
        site=w['q']
        for expected in body:
            rank=next(flat);site=T[site][rank];assert names[site]==expected;characters+=1
    assert next(flat,None) is None
    return characters
def independent_chart(m,b,n):
    p=list(range(n))
    if b==0:return p
    if m=='BRAID':
        starts=[0] if b==1 else [2*k for k in range(n//2) if (k*k+3*b*k+b*b)%11<6]
        for x in starts:p[x],p[x+1]=p[x+1],p[x]
    elif m=='TRIAD':
        starts=[0] if b==1 else [3*k for k in range(n//3) if (k*k+5*b*k+b)%13<8]
        for x in starts:p[x:x+3]=[p[x+1],p[x+2],p[x]]
    else:raise ValueError(m)
    shift=28 if n==83 else n//2
    return [(x+shift)%n for x in p]
def literal_register(m,ct,q,names,flat,n,switch,A=27):
    assert sorted(names)==list(range(n)) and 0<=q<n and all(0<=a<A for a in flat)
    values=iter(flat);characters=0
    for b,row in enumerate(ct):
        state=q;chart=independent_chart(m,b,n)
        for t,glyph in enumerate(row):
            state=(state+next(values)+1)%n
            expected=names[state if t<switch else chart[state]]
            assert glyph==expected
            characters+=1
    assert next(values,None) is None
    return characters
def main():
    clock('stage4_recount_before');counts=collections.Counter();statuses=collections.Counter();records=[]
    with slot():
        for line in (G/'calls.jsonl').read_text().splitlines():
            c=json.loads(line);o=read(ROOT/c['output']['path'])
            assert sha(ROOT/c['output']['path'])==c['output']['sha256']
            counts['census_calls']+=1;statuses[o['status']]+=1
            if not o['witnesses']:
                # Reuse the already verified frozen seal: an empty Eye replay
                # has no witness to reenact and its ciphertext is not reopened.
                counts['empty_or_witnessless_calls']+=1
                continue
            T,ct=unpack(ROOT/c['input']['path'])
            assert sha(ROOT/c['input']['path'])==c['input']['sha256']
            for w in o['witnesses']:counts['characters']+=literal(T,ct,w);counts['witnesses']+=1
        bp=G/'bestfirst_calls.jsonl'
        if bp.exists():
            for line in bp.read_text().splitlines():
                c=json.loads(line);o=read(ROOT/c['output']['path']);data=list(map(int,(ROOT/c['input']['path']).read_text().split()));B=data[0];pos=1;ct=[]
                for _ in range(B):size=data[pos];pos+=1;ct.append(data[pos:pos+size]);pos+=size
                for w in o['classes']+o.get('full_classes',[]):
                    names=[0]*c['n']
                    for g,s in enumerate(w['solution']['inverse']):names[s]=g
                    flat=[ord(x)-97 for x in w['text']]
                    counts['characters']+=literal_register(c['model'],ct,w['solution']['key'][2],names,flat,c['n'],c['switch'],c['A']);counts['witnesses']+=1
                    pt=[];offset=0
                    for row in ct:pt.append(flat[offset:offset+len(row)]);offset+=len(row)
                    assert abs(scalar_score(pt,locate(c['table']['path']),c['A'],3 if c['A']==3 else 5)-w['log_likelihood'])<1e-9
                    counts['selector_scores']+=1
                counts['bestfirst_calls']+=1;statuses[o['status']]+=1
        for m in ['BRAID','TRIAD']:
            path=G/f'outputs/{m}_engineering_higher.json'
            if not path.exists():continue
            z=read(path);ct=z['truth']['ciphertext']
            selector=locate(read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')['table']['path'])
            assert abs(scalar_score(z['truth']['text'],selector)-z['truth_score'])<1e-9
            maxima=[max(scalar_score([[a]+row[1:]],selector) for a in range(27)) for row in z['truth']['text']]
            assert all(abs(a-b)<1e-9 for a,b in zip(maxima,z['body_first_character_maxima']))
            assert z['truth_core_upper']>=sum(maxima)+z['roundoff_slack']
            counts['truth_core_score_bounds']+=1
            for w in [dict(key=z['truth']['q'],naming=z['truth']['naming'],text=z['truth']['text']),*z['higher']]:
                counts['characters']+=literal_register(m,ct,w['key'],w['naming'],sum(w['text'],[]),83,49);counts['witnesses']+=1
                if 'score' in w:
                    assert abs(scalar_score(w['text'],selector)-w['score'])<1e-9 and w['score']>z['truth_core_upper']
                    counts['higher_score_certificates']+=1
            assert len({tuple(a for row in w['text'] for a in row[1:]) for w in z['higher']})==len(z['higher'])
        # Recount each saved historical certificate from its frozen literal
        # synthetic truth and own explicit transition packet, with fresh maps.
        freeze=read(R/'REPLAY_INPUT_FREEZE1087.json')
        for item in freeze['items']:
            name=item['model'];rp=R/f'REPLAY_{name}1087.json'
            if not rp.exists():continue
            result=read(rp)
            # The class comparison does not by itself validate the historical
            # key representative. Reenact every nonempty reference witness too.
            for saved in result['calls']:
                reference=read(locate(saved['reference_output']['path']))
                for w in reference['witnesses']:
                    component=saved['components'][0]
                    if name=='P':component=next(c for c in saved['components'] if c['label'].endswith('_K'+str(w['parameter_k'])))
                    T,ct=unpack(ROOT/component['input']['path']);inverse=[0]*len(T)
                    for s,g in enumerate(w['naming']):inverse[g]=s
                    counts['historical_reference_characters']+=literal(T,ct,dict(q=w['key'],inverse=inverse,flat=sum(w['text'],[])))
                    counts['historical_reference_witnesses']+=1
            for case in item['cohort']['cases']:
                answer=read(locate(case['answer']['path']));truth=answer['plaintext'];i=case['i']
                saved=next(c for c in result['calls'] if 'plant' in c['label'] and re.search(r'plant_?'+str(i)+r'$',c['label']))
                component=saved['components'][0]
                if name=='P':
                    k=answer['witness']['parameter_k'];component=next(c for c in saved['components'] if c['label'].endswith('_K'+str(k)))
                T,_=unpack(ROOT/component['input']['path'])
                nulls=case.get('nulls',[dict(input=case.get('null'),certificate=case.get('certificate',case.get('null_certificate')))])
                for null in nulls:
                    child=read(locate(null['input']['path']))['ciphertext'];cert=read(locate(null['certificate']['path']))
                    for entry in cert['parent_plaintext_exclusion']:
                        q=entry['q'];f={};iv={};bad=None
                        for b,row in enumerate(truth):
                            s=q
                            for t,a in enumerate(row):
                                s=T[s][a];g=child[b][t];base=dict(q=q,body=b,offset=t,physical=s,glyph=g)
                                if s in f and f[s]!=g:bad=dict(**base,kind='function',conflicting_glyph=f[s]);break
                                if g in iv and iv[g]!=s:bad=dict(**base,kind='injectivity',conflicting_state=iv[g]);break
                                f[s]=g;iv[g]=s
                            if bad:break
                        assert bad==entry;counts['reset_conflicts']+=1
                    edge=cert.get('whole_unknown_family_exclusion')
                    if edge:
                        values=[]
                        for key in ['first','second']:
                            w=edge[key];b,t=w['body'],w['offset'];assert child[b][t-1:t+1]==edge['edge'];assert truth[b][t]==w['source_rank'];values.append(truth[b][t])
                        assert values[0]!=values[1];counts['two_edge_certificates']+=1
                    counts['synthetic_certificates']+=1
            records.extend(dict(item=name,**r) for r in result['certificates'])
    write(R/'RECOUNT1087.json',dict(status='PASS',counts=dict(counts),statuses=dict(statuses),certificate_law_checks=len(records),scope='Own saved census witnesses, best-first witnesses and higher-score engineering witnesses literally reenacted. All saved historical gate parent-exclusion conflicts independently recomputed. No inverse solver, production encoder or model helper imported; no extra Eye search. Block/RNG/strict-lock certificates independently checked by er1087_certificates during the authorized replay.',script=pin(Path(__file__))))
    clock('stage4_recount_complete',**dict(counts))
    for f,mm in _TABLES.values():mm.close();f.close()
if __name__=='__main__':main()
