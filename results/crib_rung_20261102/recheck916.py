"""Saved-artifact recount, independent physical replay and full manifest."""
from independent916 import *
import datetime,csv,io,math

def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')

def key_from_flat(base,flat):
    n,a=base['N'],base['A'];bank=base['read'];x=sorted(bank)[:min(14,a)]
    y=[p for p in range(n) if p not in bank][:min(13,n-a)]
    rows=[]
    for j in range(a):
        t=flat[j*n:(j+1)*n]
        assert len(t)==n and all(t[t[p]]==p for p in range(n))
        pairs=[[p,t[p]] for p in range(n) if t[p]>p]
        rows.append([v for v in pairs if v[0] in x]+[v for v in pairs if v[0] in y])
    return dict(N=n,A=a,D=base['D'],read=bank,X=x,Y=y,swaps=rows)

def main():
    passages=read(D/'FORM.json')['passages'];sources=[];witnesses=[];cases=[]
    # Recount every generated full-size source, including exposed controls.
    for ap in sorted((G/'answers').glob('*.json')):
        truth=read(ap);p=read(G/'inputs'/ap.name);k=truth['key'];pt=truth['source']['pt']
        assert [encode(k,b) for b in pt]==p['cipher']
        assert [decode(k,c) for c in p['cipher']]==pt
        counts=recount_masks(truth['source'],p['cipher'],passages)
        iso=verify_geometry(p['cipher'],passages)
        assert iso==truth['ciphertext_isomorphs']
        sources.append(dict(id=p['id'],counts=counts,isomorphs=sum(iso),exact_physical_replay=True))
    for name in ['R0.json','R0_CONTEXT.json']:
        if not (D/name).exists():continue
        for r in read(D/name)['rows']:
            ident=r['id'];truth=read(G/'answers'/(ident+'.json'));p=read(G/'inputs'/(ident+'.json'))
            z=read(G/r.get('output',ident+'.output.json'));k=key_from_flat(truth['key'],z['T'])
            assert z['plaintext']==truth['source']['pt']
            assert [encode(k,b) for b in z['plaintext']]==p['cipher']
            witnesses.append(dict(id=ident,characters=1027,exact_plaintext=True,exact_reencryption=True))
    # Reconstruct every complete KP_LABELS witness directly from native output,
    # without production result_key(), grade(), or recovered-file lookup.
    for name,prefix in [('EXPOSED_KP_ALL.json','kp_all_'),('KP_ALL.json','kp_context_')]:
        if not (D/name).exists():continue
        for i,r in enumerate(read(D/name)['rows']):
            if r['status']!='SAT':continue
            ident=prefix+str(i);truth=read(G/'answers'/(ident+'.json'));p=read(G/'inputs'/(ident+'.json'));z=read(G/'outputs'/(ident+'.json'));k=key_from_flat(truth['key'],z['T'])
            assert all(encode(k,b)==c for b,c in zip(z['plaintext'],p['cipher']))
            assert all(decode(k,c)==b for b,c in zip(z['plaintext'],p['cipher']))
            exact=z['plaintext']==truth['source']['pt'];assert exact==r['exact_plaintext']
            witnesses.append(dict(id=ident,characters=sum(map(len,z['plaintext'])),exact_plaintext=exact,exact_reencryption=True))
    if (D/'LABELS_DIAG.json').exists():
        truth=read(G/'answers/kp_context_0.json');p=read(G/'inputs/kp_context_0.json')
        for r in read(D/'LABELS_DIAG.json')['rows']:
            if r['status']!='SAT':continue
            z=read(G/'outputs'/('diag_'+r['level']+'.json'));k=key_from_flat(truth['key'],z['T'])
            assert all(encode(k,b)==c for b,c in zip(z['plaintext'],p['cipher']))
            correct=sum(x==y for b,c in zip(z['plaintext'],truth['source']['pt']) for x,y in zip(b,c));assert correct==r['correct_characters']
            witnesses.append(dict(id='diag_'+r['level'],characters=1027,correct=correct,exact_reencryption=True))
    for tp in sorted((G/'tiny').glob('*.json')):
        t=read(tp);p=t['packet'];found=t['result']['all_T'];expected=t['expected'];assert {tuple(v) for v in found}=={tuple(v) for v in expected}
        for j,flat in enumerate(found):
            k=key_from_flat(t['key'],flat);assert [encode(k,b) for b in t['crib']]==p['cipher'];witnesses.append(dict(id=p['id']+'_'+str(j),characters=sum(map(len,t['crib'])),exact_reencryption=True))
    ambiguity=[]
    for r in read(D/'KEY_AMBIGUITY.json')['rows']:
        ident=r['id'];t=read(G/'answers'/(ident+'.json'));p=read(G/'inputs'/(ident+'.json'));pt=t['source']['pt'];used=set()
        for body in pt:
            for transition in range(len(body)-1):
                if transition>=3:used.add(body[transition-3])
        unused=set(range(27))-used;assert unused==set(r['unused_actions'])
        assert set(r['different_actions'])==unused
        m=math.comb(14,6)*15*math.comb(13,6)*15
        assert m==r['legal_choices_per_unused_action']
        assert abs(len(unused)*math.log2(m)-r['certified_same_plaintext_key_lower_bound_log2'])<1e-9
        # Construct another explicit legal key, independent of native completion.
        k=json.loads(json.dumps(t['key']));x=k['X'];y=k['Y']
        for a in unused:
            candidate=[[x[0],x[1]],[x[2],x[3]],[x[4],x[5]],[y[0],y[1]],[y[2],y[3]],[y[4],y[5]]]
            if {tuple(sorted(v)) for v in candidate}=={tuple(sorted(v)) for v in k['swaps'][a]}:
                candidate[:2]=[[x[0],x[2]],[x[1],x[3]]]
            k['swaps'][a]=candidate
        assert [encode(k,b) for b in pt]==p['cipher']
        write(G/('ambiguity_'+ident+'.json'),dict(key=k,exact_reencryption=True))
        ambiguity.append(dict(id=ident,used_actions=len(used),unused_actions=len(unused),lower_bound_log2=len(unused)*math.log2(m),independent_witness=True))
    # Independently replay every full-solver output containing a selected key.
    for op in sorted((G/'outputs').glob('*.json')):
        z=read(op)
        if not z.get('key'):continue
        k=z['key'];pt=z['plaintext'];legal(k)
        target=read(G/'full_controls'/op.name)
        assert [encode(k,b) for b in pt]==target['packet']['cipher']
        if op.stem=='full_unknown_tiny':
            assert pt==[[0,1,2,3,4,5,0,1],[5,4,3,2,1,0,5,4]]
        witnesses.append(dict(id=op.stem,characters=sum(map(len,pt)),legal_key=True,independent_cipher_sha256=hashlib.sha256(json.dumps([encode(k,b) for b in pt]).encode()).hexdigest()))
    if (D/'PILOT.json').exists():
        pilot=read(D/'PILOT.json')
        assert (D/'PILOT_SEAL.json').exists()
        for r in pilot['rows']:
            v=read(G/'pilot_inputs'/(r['id']+'.json'));z=read(G/'pilot_outputs'/(r['id']+'.json'))
            assert r['status']==z['status']
            if z['status']=='SAT':
                k=key_from_flat(dict(N=v['N'],A=v['A'],**v['supplied']),z['T']) if r['regime']=='KP_LABELS' else z['key']
                assert all(encode(k,b)==c for b,c in zip(z['plaintext'],v['cipher']))
                assert all(q<0 or z['plaintext'][b][t]==q for b,row in enumerate(v['crib']) for t,q in enumerate(row))
                witnesses.append(dict(id=r['id'],characters=sum(map(len,z['plaintext'])),exact_reencryption=True))
            cases.append(r)
        # Derive eligibility independently from serialized rows, not the label.
        lstar=None
        for level in ['CR_HEADER','CR_HEADER_MAP','CR_HALF','CR_ALL']:
            eligible=True
            for regime in ['KP_LABELS','KP_FULL']:
                for kind in ['TRUE','WRONG','NULL']:
                    rs=[r for r in cases if r['level']==level and r['regime']==regime and r['kind']==kind]
                    eligible &= len(rs)==4 and all((r['status']=='SAT' and r['exact_plaintext'] and r['exact_reencryption']) if kind=='TRUE' else r['status']=='UNSAT' for r in rs)
            if eligible:lstar=level;break
        assert lstar==pilot['Lstar']
    # Frozen active science code must remain byte-exact after plant generation.
    preservation=[]
    for name,key in [('PINS.json','files'),('PILOT_CODE_FREEZE.json','files')]:
        if not (D/name).exists():continue
        for row in read(D/name)[key]:
            p=D.parents[1]/(row['copy'] if 'copy' in row else row['path']) if name=='PINS.json' else D.parents[1]/row['path']
            assert sha(p)==row['sha256'],str(p)
            if name=='PINS.json':assert sha(D.parents[1]/row['source'])==row['sha256'],row['source']
            preservation.append(str(p.relative_to(D.parents[1])))
    write(D/'RECHECK.json',dict(passed=True,sources=sources,witnesses=witnesses,key_ambiguity=ambiguity,pilot_cases=len(cases),preserved_code_files=len(preservation),all_recovered_keys_replayed=True,algorithm='Independent physical deck arrays and equality-matrix passage checks; no production grader imports.'))
    # Per-case CSV includes genuine results only; missing cells stay explicitly
    # unrun in the separate full-matrix CSV assembled by close916.py.
    if cases:
        fields=list(dict.fromkeys(k for r in cases for k in r));f=io.StringIO();w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(cases);(D/'CASES.csv').write_text(f.getvalue())
    print(json.dumps(dict(recheck=True,sources=len(sources),witnesses=len(witnesses),pilot_cases=len(cases))))

if __name__=='__main__':main()
