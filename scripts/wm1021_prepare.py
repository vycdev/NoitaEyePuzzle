"""Build reproducible natural-window-conditioned full-size puzzle packets."""
from wm1021_common import *
from wm1021_designs import *
import shutil

def sources():
    for src,dst in [('rf1017_models.py','wm1021_models.py'),('rf1017_physical.py','wm1021_physical.py')]:
        text=(ROOT/'scripts'/src).read_text().replace('from rf1017_common import *','from wm1021_common import *')
        (ROOT/'scripts'/dst).write_text(text)
    text=(ROOT/'scripts/m75_1018_plants.py').read_text()
    text=text.replace('from m75_1018_common import *','from wm1021_common import *\nfrom wm1021_designs import transform,invert')
    text=text.replace('from m75_1018_models import pull,readers,encode','from wm1021_models import pull,readers,encode')
    text=text.replace('from m75_1018_physical import encrypt,decode','from wm1021_physical import encrypt,decode')
    text=text.replace("pairs=read(R/'STRUCTURE1018.json')['pairs'];parent=list(range(1027))",'pairs=PAIRS;parent=list(range(1027))')
    text=text.replace("def make(source,A,seed,proposal='BASE',forced_prefixes=None):", "def make(source,A,seed,proposal='BASE',forced_prefixes=None,spec=None):")
    line='windows=[rng.randrange(len(source)-n)for n in L];base=[[ABC[A].index(c)for c in source[s:s+n]]for s,n in zip(windows,L)]'
    assert line in text
    text=text.replace(line,line+'\n    original_base=[r[:]for r in base]\n    if spec:base=[transform(r,spec)for r in base]')
    text=text.replace('return ans,ct','ans.update(original=[invert(row,spec)for row in text]if spec else text,original_base=original_base,spec=spec,original_chars_preserved=sum(a==b for x,y in zip(original_base,[invert(row,spec)for row in text]if spec else text)for a,b in zip(x,y)))\n    return ans,ct')
    (ROOT/'scripts/wm1021_plants.py').write_text(text)
    # Exact959 certificate/generator with owned library and common imports.
    txt=(ROOT/'scripts/efrt959_nulls.py').read_text().split('def run():')[0]
    txt=txt.replace('from efrt959_common import *','from wm1021_common import *')
    txt=txt.replace('from efrt959_frame import NAMES,LENGTHS,lcp',
        'LENGTHS=L\ndef lcp(a,b):\n    return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))')
    (ROOT/'scripts/wm1021_nulls.py').write_text(txt)
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m62_null_kernel.cpp'),
                    str(ROOT/'scripts/m62_null_detect.cpp'),'-o',str(G/'null_938_943.dylib')],check=True)

def main():
    clock('stage2_prepare_before');sources()
    from wm1021_plants import make
    from wm1021_nulls import generate
    designs=read(R/'DESIGNS1021.json');plans=[];nullcerts=[]
    for j,sid in enumerate(designs['selected_pilots']):
        s=next(s for s in menu()if s['id']==sid)
        for i,A in enumerate([27,27,30,30]):
            book=[b for b in read(R/'SOURCES1021.json')['books']if b['A']==A][i%2]
            source=(ROOT/book['path']).read_text();seed=1021100000+1000*j+i
            ans,ct=make(source,A,seed,spec=s)
            assert len(set(sum(ct,[])))==83
            original=ans.pop('original');ans.update(original=original,book=book)
            crib=[row[:n]for row,n in zip(original,SHAPE)]
            rng=random.Random(seed+20000)
            for row in crib:
                old=row[-1];choices=[a for a in range(A)if a!=old and not({ABC[A][a],ABC[A][old]}<=set('vw')or{ABC[A][a],ABC[A][old]}<=set('ck')or A==30 and({ABC[A][a],ABC[A][old]}<=set('aäå')or{ABC[A][a],ABC[A][old]}<=set('oö')))]
                row[-1]=rng.choice(choices)
            padded=[r+[-1]*(n-len(r))for r,n in zip(crib,L)]
            aware=known(padded,SHAPE,s)
            wrongs={'REV':'BLK4_reverse','COL3_forward':'COL5_forward','RAIL2':'RAIL3','BLK4_reverse':'BLK8_reverse'}
            bad=next(x for x in menu()if x['id']==wrongs[sid]);wrong=known(padded,SHAPE,bad)
            tag=f'{sid}_p{i}'
            packet=dict(A=A,ciphertext=ct,front_crib=crib,mapped_crib=aware,wrong_parameter_crib=wrong,
                exact_front151=[r[:n]for r,n in zip(original,OPEN)],exact_original188=[r[:n]for r,n in zip(original,SHAPE)],
                exact_mapped151=known(original,OPEN,s),spec=s,seed=seed,book=book['book'],kind='plant')
            ap=G/'answers'/(tag+'.json');ip=G/'inputs'/(tag+'.json');write(ap,ans);write(ip,packet)
            plans.append(dict(tag=tag,A=A,design=sid,packet_sha256=sha(ip),answer_sha256=sha(ap)))
            null,cert=generate(ct,1021200000+1000*j+i)
            np=dict(packet,ciphertext=null,kind='null');write(G/'inputs'/(tag+'_null.json'),np)
            cert.update(tag=tag+'_null',design=sid,definition='Same ciphertext histogram/opening/fork/isomorph law; original-position transport and design parameter unchanged. No claim of a uniformly random cipher null.')
            nullcerts.append(cert)
    write(R/'PILOT_NULL_CERTIFICATES1021.json',nullcerts)
    write(R/'PILOT_INPUT_SEAL1021.json',dict(plants=plans,nulls=16,before_any_solver=True,
        source_qualification='Original public book windows are projected through transformed equality/copy components and a supplied-key49mask constraint. These are synthetic geometry-conditioned sources, not continuous prose. Original character preservation is reported after sealing.',
        null_certificates_sha256=sha(R/'PILOT_NULL_CERTIFICATES1021.json')))
    clock('stage2_prepare_checkpoint',plants=len(plans),nulls=len(nullcerts))
if __name__=='__main__':main()
