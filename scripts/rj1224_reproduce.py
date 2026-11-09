"""Regenerate sealed synthetic inputs from public books; no Eye/answer reads.

Run in a new owned destination, for example:
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python \
  scripts/rj1224_reproduce.py --destination generated/rj1224/reproduction_NEW
Public cached book bytes are optional; missing caches are fetched and must
match their frozen hashes. This does not rerun a solver or regrade a case.
"""
from rj1224_common import *
from rj1224_writes import install
install(globals())
import argparse
import html
import urllib.request
import rj1224_models as model
import rj1224_law as law
import rj1224_pilot as pilot
import rj1224_tail as tail
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--destination',required=True);args=parser.parse_args()
    clock('closeout_reproduction_start');disk('closeout_reproduction_start')
    dest=(ROOT/args.destination).resolve();assert dest.is_relative_to(G.resolve()) and not dest.exists()
    dest.mkdir(parents=True);(dest/'books').mkdir();(dest/'metadata').mkdir()
    books=[]
    for book in read(R/'SOURCES1224.json')['books']:
        old=ROOT/book['raw']['path'];raw=dest/'books'/old.name
        if old.exists():data=old.read_bytes()
        else:
            bid=book['book'];url=book['url'] if book['language']=='EN' else 'https://runeberg.org/download.pl?mode=ocrtext&work='+bid[3:]
            data=urllib.request.urlopen(url,timeout=25).read()
        assert sha(data)==book['raw']['sha256'];raw.write_bytes(data);s=data.decode('utf-8-sig')
        if book['language']=='EN':
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);body=s[lo.end():hi.start()]
        else:body=html.unescape(re.sub('<[^>]+>',' ',s))
        p=dest/'books'/Path(book['body']['path']).name;p.write_text(body);assert sha(p.read_bytes())==book['body']['sha256']
        b=dict(book);b['body']=dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes()));books.append(b)
    write(dest/'metadata/SOURCES1224.json',dict(books=books));model.R=dest/'metadata'
    cs=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET1222.json')['candidates'];rows=[]
    for i in range(200):
        if i%20==0:clock('closeout_law_replay_'+str(i));disk('closeout_law_replay_'+str(i))
        lang=('EN','FI')[i%2];seed=1224100000+i;pt,recipe=model.source(lang,'panel',seed,cs);radius=2 if i%4<2 else 4;k=model.uniform_key(seed+10000,radius=radius);rng=random.Random(seed+20000);initials=[]
        for b in range(9):D=list(range(83));rng.shuffle(D);initials.append(D)
        ct,states=model.trace(pt,k['T'],k['q'],initials=initials);mm=law.extract(ct,cs);con=law.constraints(cs,mm);audit=law.closure_audit(cs,mm)
        assert audit['status']=='SAT_RELAXATION' and con['violating_cycles']==0
        rows.append(dict(seed=seed,language=lang,radius=radius,recipe=recipe,copy_state_checks=sum(c['length']+1 for c in cs),segment_conjugacy_checks=len(con['segments']),informative_segments=con['informative_segments'],informative_cycles=con['informative_cycles'],closure=audit['status'],ciphertext_sha256=sha(json.dumps(ct).encode()),plaintext_sha256=sha(json.dumps(pt).encode())))
    p=dest/'law_plants.json';write(p,rows);assert sha(p.read_bytes())==read(R/'LAW_PROOF1224.json')['bulk']['sha256']
    f=read(R/'PILOT_FREEZE1224.json');expected=read(R/'PILOT_INPUT1224.json');inputs=[]
    for j,(lang,seed) in enumerate(zip(f['languages'],f['plant_seeds'])):
        pt,recipe=model.source(lang,'pilot',seed,cs);k=model.uniform_key(seed+10000);ct=model.physical(pt,k['T'],k['q']);ip=dest/f'pilot{j}.json';ap=dest/f'pilot{j}_answer_regenerated.json'
        write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,T=k['T'],q=k['q'],recipe=recipe))
        assert sha(ip.read_bytes())==expected['plants'][j]['input']['sha256'];assert sha(ap.read_bytes())==expected['plants'][j]['answer_sealed']['sha256'];inputs.append(ct)
    null,cert=pilot.make_null(inputs[0],cs,f['null_seed']);p=dest/'pilotnull.json';write(p,dict(ciphertext=null));assert sha(p.read_bytes())==expected['null']['sha256'] and cert==expected['null_certificate']
    # Only the explicitly allowed immutable SKELETON Git object is read.
    sk=json.loads(subprocess.check_output(['git','show','d5a68d1cc:results/copyspan_1221_20261109/SKELETON1221.json']));extra=[(g[0],p) for g in sk['levels']['S2c'] for p in g[1:]];finite=[];letters=[]
    for i in range(200):
        if i%20==0:clock('closeout_tail_replay_'+str(i));disk('closeout_tail_replay_'+str(i))
        m=[8,12,16,20,24][i//40];seed=1224400000+i;lang=('EN','FI')[i%2];pt,_=model.source(lang,'panel',seed,cs,extra=extra if i%5==0 else ());T,q,attempts=tail.finite_key(seed+10000,m);ct,_=model.trace(pt,T,q);assert law.closure_audit(cs,law.extract(ct,cs))['status']=='SAT_RELAXATION'
        finite.append(dict(seed=seed,m=m,language=lang,S2c_added=i%5==0,copy_state_checks=sum(c['length']+1 for c in cs),violations=0,max_letter_rejections=max(attempts)))
    for i in range(200):
        seed=1224500000+i;rng=random.Random(seed);k=model.uniform_key(seed);U=model.pulls(k['T']);pt=[rng.randrange(27) for _ in range(30)];other=pt[:];a=pt[12];b=(a+1+rng.randrange(26))%27;other[12]=b;D=list(range(83));E=list(range(83));rng.shuffle(D);rng.shuffle(E);_,ss=model.trace([pt,other],k['T'],k['q'],initials=[D,E]);M0=model.compose(ss[1][0],model.inverse(ss[0][0]));M20=model.compose(ss[1][20],model.inverse(ss[0][20]));relative=model.compose(model.inverse(M0),M20)
        assert model.cycle_type(relative)==model.cycle_type(model.compose(U[b],model.inverse(U[a])))
        letters.append(dict(seed=seed,letter_pair=[a,b],map_changed=M0!=M20,cycle_type=model.cycle_type(relative)))
    p=dest/'tail_plants.json';write(p,dict(finite_m=finite,one_letter=letters));assert sha(p.read_bytes())==read(R/'TAIL1224.json')['bulk']['sha256']
    dump('REPRODUCTION1224',dict(utc=utc(),status='PASS',destination=str(dest.relative_to(ROOT)),public_books=len(books),law_plants_exact=200,pilot_plants_exact=4,pilot_null_exact=1,tail_plants_exact=400,answer_hashes_regenerated_without_answer_reads=True,no_Eye_read=True,no_solver_calls=True,law=pin(dest/'law_plants.json'),tail=pin(dest/'tail_plants.json'),command='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/rj1224_reproduce.py --destination generated/rj1224/reproduction_NEW'))
    print('PASS: 200 law plants, 4 pilot plants, matched null and 400 tail cases regenerated exactly; no Eye or answer-file reads.',flush=True)
if __name__=='__main__':main()
