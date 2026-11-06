"""Pushed freeze, one Eye import, complete affine census and physical cores."""
from rj1130_sources import *
from rj1130_rejoin import ACTIVE

def core(m,k,ct,cap=60):
    # Single-body chronological prefixes give genuine cell cores, not a key-failure list.
    row=ct[0][:20];text=f'83 27 {cap} {len(row)}\n'+' '.join(map(str,row))+'\n'+acts_text(m,k)
    ip=G/f'inputs/core_{m}_{k}.txt';op=G/f'outputs/core_{m}_{k}.json';ip.write_text(text)
    with op.open('w')as f:subprocess.run([str(G/'core')],input=text,text=True,stdout=f,timeout=cap+5,check=True)
    o=read(op);o.update(model=m,mechanical=k,body=0,input=pin(ip),output=pin(op))
    if o['status']=='DELETION_MINIMAL':
        H=o['horizon'];keep=[int(t in o['core'])for t in range(H)]
        it=f'83 27 {cap} {H}\n'+' '.join(map(str,row[:H]))+'\n'+' '.join(map(str,keep))+'\n'+acts_text(m,k)
        lp=G/f'inputs/literal_core_{m}_{k}.txt';lp.write_text(it);z=json.loads(subprocess.check_output([str(G/'literal_core')],input=it,text=True,timeout=cap+5));assert z['status']=='UNSAT'and z['tested']==6806
        for w in o['deletion_witnesses']:
            cy=literal_encode(m,[k,w['u'],w['v']],[w['plaintext']])[0]
            assert all(cy[t]==row[t]for t in o['core']if t!=w['removed'])
            assert cy[w['removed']]!=row[w['removed']]
        assert {w['removed']for w in o['deletion_witnesses']}==set(o['core'])
        o['independent_literal']=z;o['literal_input']=pin(lp);o['minimality_checked']=True
    return o

def freeze():
    clock('stage3_freeze_before')
    assert read(R/'AFFINE_CONTROLS1130.json')['status']=='PASS'
    for src,name in [('rj1130_core.cpp','core'),('rj1130_literal_core.cpp','literal_core')]:subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
    write(R/'FREEZE1130.json',dict(before_Eye_import=True,operators=ACTIVE,mechanical_settings=list(range(4)),affine_domain=dict(u=list(range(1,83)),v=list(range(83)),per_setting=6806,whole=27224),packet_metadata_sha256=PACKET_SHA,framing='933/959 remove c0, common reset for every body; exact original labels0..82',null_seeds=list(range(1130300000,1130300004)),null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),census_cap_seconds=30,core_cap_seconds=60,files=[pin(ROOT/'scripts'/s)for s in ['rj1130_models.py','rj1130_engine.py','rj1130_sources.py','rj1130_affine.cpp','rj1130_core.cpp','rj1130_literal_core.cpp','rj1130_stage3.py']],verdicts=dict(DEAD='COMPLETE all27224tuples tested, zero legal tuples. No copy or language premises.',OPEN='COMPLETE and >=1legal tuple; A27v3 verdict only, no text printing.',CAPPED='Any incomplete census; no exclusion.',FAILED_CONTROL='Any true tuple lost; no Eye result credit.'),cores='Deletion-minimal individual observed glyph cells from first-body prefix, original clocks retained. Omitted observations are existential plaintext letters, checked independently by PUSH enumeration of6806affine maps. If cap or prefix cannot kill: record incomplete core without undoing complete census.',known_all_nine='933metadata, no doubles,83glyphs,36shared-opening forks, first49 E1/W1mask, historical copied-span detector. No unexamined holdout or statistical discovery claim.',Eye_import_allowance=1,A27_v3=V3_SHA,owner_gate='98%+certifiedequivalence3of4fresh plants and no readable nulls; no free-naming fitted Eye decode before pass.'))
    checkpoint('FREEZE1130 complete affine domain and Eye null protocol before input')
    # Verify exact freeze bytes exist in the remote-tracking revision after push.
    rel=str((R/'FREEZE1130.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==(R/'FREEZE1130.json').read_bytes()

def import_eye():
    assert not (R/'EYE_IMPORT1130.json').exists(),'one import allowance'
    write(R/'EYE_IMPORT1130.json',dict(status='READ_STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),raw_reads=1,freeze=pin(R/'FREEZE1130.json')))
    raw=(ROOT/'data/derived/messages.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names]
    assert list(map(len,ct))==L and len(set(sum(ct,[])))==83 and all(a!=b for row in ct for a,b in zip(row,row[1:]))
    assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)and[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    path=G/'inputs/EYE_INPUT.json';write(path,dict(ciphertext=ct));assert sha(path)==PACKET_SHA
    write(R/'EYE_IMPORT1130.json',dict(status='INPUT_PASSES',utc=dt.datetime.now(dt.timezone.utc).isoformat(),raw_reads=1,raw_sha256=hashlib.sha256(raw).hexdigest(),packet=pin(path),framing='933/959 remove c0',freeze=pin(R/'FREEZE1130.json')))
    return ct

def main():
    freeze();clock('stage3_before_input');ct=import_eye();parents=[]
    for c in range(4):
        seed=1130300000+c
        try:
            nc,prov=strict_null(ct,seed);p=G/f'inputs/EYE_NULL_{c}.json';write(p,dict(ciphertext=nc,provenance=prov));parents.append(dict(case=c,seed=seed,status='GENERATED',packet=pin(p)))
        except (ValueError,RuntimeError)as e:parents.append(dict(case=c,seed=seed,status='NULL_LAW_INFEASIBLE',failure=True,reason=str(e),no_redraw=True))
    write(R/'EYE_NULLS1130.json',dict(rows=parents))
    rows=[];cores=[]
    for m in ACTIVE:
        clock('affine_Eye_before',model=m)
        o,rec=census(m,ct,f'Eye_{m}');assert o['status']=='COMPLETE'and o['tested']==27224
        verdicts=[]
        for w in o['witnesses']:
            assert literal_encode(m,w['key'],w['text'])==ct
            v=features(w['text']);iv=independent_features(w['text']);assert all(abs(v[k]-iv[k])<1e-7 for k in v)
            verdicts.append(dict(key=w['key'],A27_v3=v,plaintext_sha256=hashlib.sha256(json.dumps(w['text'],separators=(',',':')).encode()).hexdigest()))
        nr=[]
        for p in parents:
            if p['status']!='GENERATED':nr.append(dict(case=p['case'],seed=p['seed'],status=p['status']));continue
            nc=read(ROOT/p['packet']['path'])['ciphertext'];no,nrec=census(m,nc,f'Eye_null_{m}_{p["case"]}');assert no['status']=='COMPLETE'and no['tested']==27224
            nr.append(dict(case=p['case'],seed=p['seed'],status='OPEN'if no['keys']else'DEAD',legal_tuples=no['keys'],call=nrec))
        row=dict(model=m,status='OPEN'if o['keys']else'DEAD',legal_tuples=o['keys'],tested=o['tested'],call=rec,language_verdicts=verdicts,nulls=nr);rows.append(row)
        if not o['keys']:
            for k in range(4):
                clock('affine_core_before',model=m,mechanical=k);cores.append(core(m,k,ct));write(R/'KILLING_CORES1130.json',dict(rows=cores))
        write(R/'AFFINE_EYE1130.json',dict(status='RUNNING',rows=rows))
    write(R/'AFFINE_EYE1130.json',dict(status='COMPLETE',rows=rows,Eye_packet_imports=1,readable_count=sum(v['A27_v3']['accepted_v3']for r in rows for v in r['language_verdicts'])))
    clock('stage3_complete');checkpoint('stage3 complete affine Eye and strict-null census with literal killing cores')
if __name__=='__main__':main()
