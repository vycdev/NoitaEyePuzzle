"""Thirteenth proposal: separate screen, exact controls and sealed pilot."""
from m73_1007_common import *
from m73_1007_prepare import packet
from m73_1007_extended import R4Native,r4encode,r4decode,r4params,R4DOMAIN
from m73_1007_models import facts
from m73_1007_nulls import null904
from m73_1007_nullcert import certificate
import m73_1007_reference as V
def build():
    commit=subprocess.check_output(['git','log','-1','--format=%H','--','results/marathon73_1007_20261104/PROPOSALS1007_ADDENDUM_R4.json'],text=True).strip()
    assert subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main']).returncode==0
    write(R/'R4_PROPOSALS_PUSHED1007.json',dict(commit=commit,before_R4_plants=True))
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m73_1007_r4.cpp','-o',str(G/'r4.dylib')],check=True,env=os.environ)
    write(R/'R4_BINARY1007.json',dict(path=str((G/'r4.dylib').relative_to(ROOT)),sha256=sha(G/'r4.dylib'),source_sha256=sha(ROOT/'scripts/m73_1007_r4.cpp')))
def screen():
    assert not(R/'R4_SCREEN1007.json').exists();rows=[]
    for i,bid in enumerate([4980,2917]):
        src=packet(bid,1007140000+i);key=random.Random(1007141000+i).randrange(R4DOMAIN);ct=r4encode(key,src['plaintext']);f=facts(ct,src)
        assert r4decode(key,ct)==src['plaintext']
        write(G/'inputs'/f'screen_12_{i}.json',dict(proposal=12,ciphertext=ct));write(G/'answers'/f'screen_12_{i}.json',dict(key=key,source=src))
        rows.append(dict(index=i,facts=f,input_sha256=digest(ct),source_seed=src['seed']))
    # Separate explicit reachability witness for the full mask, never a filter
    # or a natural source claim. It uses two controlled source substitutions.
    a=[[0]*n for n in L];a[1][24]=1;a[1][32]=2;ct=r4encode(0,a)
    mask=[x==y for x,y in zip(ct[0][:49],ct[1][:49])];expected=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13;assert mask==expected
    fail=sorted({k for r in rows for k,v in r['facts']['checks'].items()if not v})
    write(R/'R4_SCREEN1007.json',dict(index=12,id='M73-R4',label='MECH_INCOMPATIBLE'if fail else'MECH_COMPATIBLE',failed_properties=fail,plants=rows,full_mask_constructive_witness=dict(key=0,changes=[[1,24,1],[1,32,2]],matches49=True,source='Controlled synthetic symbolic text only; not natural public prose or a selected screen plant.')))
def controls():
    assert read(R/'R4_SCREEN1007.json')['label']=='MECH_COMPATIBLE';eng=R4Native();rng=random.Random(1007149000);rows=[]
    for i in range(4):
        pt=[[rng.randrange(27)for _ in range(n)]for n in L];key=rng.randrange(R4DOMAIN);ct=r4encode(key,pt)
        assert eng.codec(12,key,pt)==ct and r4decode(key,ct)==pt==eng.codec(12,key,ct,True)
        lo=max(0,key-24);hi=min(R4DOMAIN,lo+49);want=[k for k in range(lo,hi)if r4decode(k,ct)is not None];assert eng.brute(12,ct,lo,hi)==want
        name=f'r4control_{i}';write(G/'inputs'/f'{name}.json',dict(proposal=12,key=key,plaintext=pt,ciphertext=ct,range=[lo,hi]));rows.append(dict(name=name,key=key,range=[lo,hi],keys=want))
    h=key//(82*83**2);m=1+key//83**2%82;b=key%83;hlo=max(0,h-1);hhi=min(30,hlo+3);mlo=max(1,m-1);mhi=min(83,mlo+3);blo=max(0,b-1);bhi=min(83,blo+3)
    want=[];scores=[]
    for hh,mm,bb,q in itertools.product(range(hlo,hhi),range(mlo,mhi),range(blo,bhi),range(83)):
        k=(((hh*82+mm-1)*83+q)*83+bb);p=r4decode(k,ct)
        if p is not None:want.append(k);scores.append((V.score(p),k))
    z=eng.run('set_r4',12,ct,60,(hlo,hhi,mlo,mhi,blo,bhi),keep=max(8,len(want)))
    assert z['complete']and z['legal_keys']==len(want)and sorted(h['key']for h in z['top'])==sorted(want)
    assert [(h['score'],h['key'])for h in z['top']]==sorted(scores,key=lambda x:(-x[0],x[1]))
    mutant=[x[:]for x in ct]
    for value in range(83):
        mutant[-1][-1]=value
        if r4decode(key,mutant)is None:break
    assert eng.codec(12,key,mutant,True)is None and not eng.brute(12,mutant,key,key+1)
    bad=[x[:]for x in pt];bad[-1][-1]=(bad[-1][-1]+1)%27;assert r4encode(key,bad)!=ct
    alt=key+83 if key//83%83<82 else key-83;assert r4encode(alt,pt)[1]!=ct[1]
    write(R/'R4_CONTROLS1007.json',dict(label='PASS',full_roundtrips=4,characters=4108,finite_sets=rows,cartesian_sets=1,injected_faults=3,detected_faults=3,closed_form_reference=True))
def freeze():
    assert read(R/'R4_CONTROLS1007.json')['label']=='PASS'
    write(R/'R4_PILOT_FREEZE1007.json',dict(before_R4_pilot_plants=True,proposal=12,domain=R4DOMAIN,seeds=dict(source='1007240000+i',key='1007241000+i',null='1007242000+i'),books=[4980,2917],cap_seconds=1200,success='2/2>=98%correct, exact legal-key residual equivalence; both full-domain nulls zero keys; all4outputs sealed before answers. Highest frozen trigram score, tie smallest key, keep8.',files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m73_1007_*'))if p.is_file()},binary=read(R/'R4_BINARY1007.json')))
def generate():
    assert not(R/'R4_PILOT_GENERATED1007.json').exists();plan=[];certs=[]
    for i,bid in enumerate([4980,2917]):
        src=packet(bid,1007240000+i);key=random.Random(1007241000+i).randrange(R4DOMAIN);ct=r4encode(key,src['plaintext']);name=f'pilot_r4_12_{i}'
        write(G/'inputs'/f'{name}.json',dict(proposal=12,ciphertext=ct));write(G/'answers'/f'{name}.json',dict(key=key,source=src));plan.append(dict(name=name,kind='plant',proposal=12,input_sha256=sha(G/'inputs'/f'{name}.json'),answer_sha256=sha(G/'answers'/f'{name}.json')))
        nul,c=null904(ct,1007242000+i,src['pairs']);assert nul is not None,c
        cert=certificate(ct,nul,c['permutation'],extra_pairs=src['pairs']);assert cert['label']=='NULL_CERTIFIED'
        nn=name+'_null';write(G/'inputs'/f'{nn}.json',dict(proposal=12,ciphertext=nul));plan.append(dict(name=nn,kind='null',proposal=12,input_sha256=sha(G/'inputs'/f'{nn}.json')));certs.append(dict(name=nn,parent=name,independent=cert))
    write(R/'R4_PILOT_GENERATED1007.json',dict(plan=plan,proposals=[12]));write(R/'R4_PILOT_NULL_CERTIFICATES1007.json',dict(rows=certs))
def solve():
    eng=R4Native();rows=[]
    for p in read(R/'R4_PILOT_GENERATED1007.json')['plan']:
        assert sha(G/'inputs'/f'{p["name"]}.json')==p['input_sha256'];z=eng.run(p['name'],12,read(G/'inputs'/f'{p["name"]}.json')['ciphertext'],1200);rows.append(dict(name=p['name'],path=str((G/'outputs'/f'{p["name"]}.json').relative_to(ROOT)),sha256=sha(G/'outputs'/f'{p["name"]}.json')))
    write(R/'R4_PILOT_OUTPUT_SEAL1007.json',dict(rows=rows,sealed_before_answers=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def grade():
    # Keep even the original cohort's stronger no-answer condition intact.
    assert(R/'PILOT_OUTPUT_SEAL1007.json').exists()
    assert all(sha(ROOT/p['path'])==p['sha256']for p in read(R/'R4_PILOT_OUTPUT_SEAL1007.json')['rows'])
    grades=[];nulls=[]
    for i in range(2):
        name=f'pilot_r4_12_{i}';a=read(G/'answers'/f'{name}.json');ct=read(G/'inputs'/f'{name}.json')['ciphertext'];z=read(G/'outputs'/f'{name}.json');n=read(G/'outputs'/f'{name}_null.json');V.source_replay(a['source'])
        for h in z['top']:assert r4encode(h['key'],h['plaintext'])==ct and r4decode(h['key'],ct)==h['plaintext']and V.score(h['plaintext'])==h['score']
        correct=sum(x==y for x,y in zip(flatten(a['source']['plaintext']),flatten(z['top'][0]['plaintext'])))if z['top']else 0
        grades.append(dict(name=name,proposal=12,correct=correct,total=1027,exact=correct==1027,qualifies=bool(z['complete']and correct>=1007),complete=z['complete'],legal_keys=z['legal_keys'],returned_witnesses_reencrypted=len(z['top']),equivalence=bool(z['top']),residuals=1027-correct));nulls.append(dict(name=name+'_null',complete=n['complete'],legal_keys=n['legal_keys']))
    passed=sum(g['qualifies']for g in grades)==2 and all(n['complete']and n['legal_keys']==0 for n in nulls)
    write(R/'R4_PILOT1007.json',dict(rows=[dict(proposal=12,id='M73-R4',label='PILOT_PASS'if passed else'PILOT_UNRESOLVED'if any(not g['complete']for g in grades)else'PILOT_FAIL',passed=passed,qualifying=sum(g['qualifies']for g in grades),exact=sum(g['exact']for g in grades),grades=grades,nulls=nulls)]))
if __name__=='__main__':stage('R4_'+sys.argv[1],dict(build=build,screen=screen,controls=controls,freeze=freeze,generate=generate,solve=solve,grade=grade)[sys.argv[1]])
