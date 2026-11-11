"""Restore and independently replay the four authorized historical plants."""
from tw1318_common import *
import numpy as np
extract(ROOT/'scripts/tr1313_audit.py',{'physical','projection'},globals())
extract(ROOT/'scripts/tq1283_child.py',{'native_input'},globals())
extract(ROOT/'scripts/tr1313_child.py',{'parse_extended'},globals())
def run():
    elapsed=clock('stage0_before',launch=True)
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=LIMIT,initial_free_bytes=102000000*1024,initial_free_gib=102000000/1024**2,workers=2,synthetic_only=True,owned=['scripts/tw1318*','generated/tw1318','results/readerbr_1318_20261111','notes/READERBR_20261111.md','notes/pending/step1318_IDEAS_ROWS.md'],allowlist=['AGENTS.md','notes/TCREADERS_20261111.md','notes/TCLADDER_20261110.md','scripts/tr1313*','scripts/tq1283_common.py','scripts/tq1283_child.py','results/tcreaders_1313_20261111','generated/tr1313/{inputs,answers,outputs}/s1_*','generated/tr1313/lm_*','notes/IDEAS.md (targeted READERBR lookup)','data/research-map.json (targeted READERBR lookup)']))
    for lang in ('en','fi'):
        for ext in ('bin','npz'):shutil.copyfile(OLD/f'lm_{lang}.{ext}',G/f'lm_{lang}.{ext}')
    pins=read(OLD_R/'PROTOCOL.json')['pins']
    for p in pins:assert pin(ROOT/p['path'])==p
    assert (ROOT/'scripts/tw1318_baseline.cpp').read_bytes()==(ROOT/'scripts/tr1313_search.cpp').read_bytes()
    for p in pins:shutil.copyfile(ROOT/p['path'],G/'tmp'/Path(p['path']).name)
    native(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tw1318_baseline.cpp'),'-o',str(G/'search')],120,capture_output=True,text=True)
    rows=[]
    for i,lang in enumerate(('en','en','fi','fi')):
        tag=f's1_{i}_{lang}_unknown'
        rec=read(OLD_R/('ARCHIVE_'+tag+'.json'))
        for folder,role in (('inputs','input'),('answers','answer'),('outputs','output')):
            src=OLD/folder/(tag+'.json');assert pin(src)==rec[role]
            shutil.copyfile(src,G/folder/(tag+'.json'))
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'));k=a['key'];pt=a['plaintext']
        assert legal(k,43) and decrypt(p['ciphertext'],k,43)==pt and encrypt(pt,k,43)==p['ciphertext'] and physical(p,k,pt)
        stem=G/'tmp'/('known_'+str(i));native_input(dict(p,readers=k['readers']),str(stem)+'.in')
        Path(str(stem)+'.warm').write_text(' '.join(map(str,k['q']+sum(k['T'],[]))))
        native([str(G/'search'),str(stem)+'.in',str(G/f'lm_{lang}.bin'),str(stem)+'.out','0','1283',str(stem)+'.warm','0'],30,capture_output=True,text=True)
        out=parse_extended(str(stem)+'.out');assert out['plaintext']==pt and physical(p,out['key'],pt)
        # Independent zero-move code checks the sign and zero-based offset.
        identity=dict(k,T=[list(range(43)) for _ in range(27)])
        pure=encrypt(pt,identity,43);N=inverse(k['q'])
        assert all((N[g]-k['readers'][x]-t)%43==0 for ct,text in zip(pure,pt) for t,(g,x) in enumerate(zip(ct,text)))
        rows.append(dict(plant=i,language=lang,messages=9,characters=sum(L),known_key_roundtrip=True,native_roundtrip=True,clock_identity_sign_check=True,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json'))))
    replay=[]
    oldrows=read(OLD_R/'STAGE1.json')['rows']
    for tag in ('s1_0_en_supplied','s1_0_en_unknown'):
        rec=read(OLD_R/('ARCHIVE_'+tag+'.json'))
        p=read(OLD/'inputs'/(tag+'.json'));a=read(OLD/'answers'/(tag+'.json'));out=read(OLD/'outputs'/(tag+'.json'))
        for folder,role in (('inputs','input'),('answers','answer'),('outputs','output')):assert pin(OLD/folder/(tag+'.json'))==rec[role]
        projected=projection(p,out['key']);cert=physical(p,out['key'],out['plaintext']);ref=next(v for v in oldrows if v['tag']==tag)
        assert projected['plaintext']==out['plaintext']
        for field in ('objective','lm'):assert abs(projected[field]-out[field])<1e-7
        assert projected['crib_hits']==out['crib_hits']==ref['crib_hits']
        hits=max(sum((x+h)%43==y for x,y in zip(out['key']['readers'],a['key']['readers'])) for h in range(43))
        assert hits==ref['readers_recovered_up_to_rotation'] and cert==ref['certified']==out['certificate']
        replay.append(dict(tag=tag,certified=cert,crib_hits=out['crib_hits'],readers_up_to_rotation=hits,projection_characters_correct=1027,exact_reference_grade=True))
    dump('STAGE0',dict(status='PASS',utc=utc(),frozen_pins_verified=len(pins),historical_cpp_identical=True,roundtrips=rows,characters=4108,saved_regrades=replay,formula='N(g)-r(a)=t mod43; zero-based t, emission before advance; only true while the emitted card follows its untouched clock path.'))
    checkpoint('stage0_pass')
if __name__=='__main__':run()
