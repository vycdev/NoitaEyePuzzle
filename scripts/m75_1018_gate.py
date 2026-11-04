"""Conditional fresh owner gates; no gate plant exists before pushed freeze."""
from m75_1018_common import *
from m75_1018_search import run,prior
from m75_1018_pilot import known,witnesses,ties_for
from m75_1018_plants import make
from m75_1018_nulls import null904
from m75_1018_physical import encrypt,decode
from m75_1018_sources import metadata
from m75_1018_menus import build
import urllib.request
def reserve(alphabets):
    used,hashes=metadata('GATE');books=[]
    for b in read(R/'POWER_BOOKS1018.json')['books']:
        used.add(b['book']);hashes.update(b[k]for k in ['raw_sha256','normalized_sha256','collapsed_sha256'])
    for A in alphabets:
        url='https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date'if A==27 else'https://www.gutenberg.org/browse/languages/fi'
        raw=urllib.request.urlopen(url,timeout=30).read();ids=list(dict.fromkeys(map(int,re.findall(r'href="/ebooks/(\d+)"',raw.decode()))));random.Random(1018300000+A).shuffle(ids)
        write(G/f'GATE_CATALOG_A{A}.json',dict(url=url,sha256=hashlib.sha256(raw).hexdigest(),ids=ids,seed=1018300000+A))
        for bid in ids:
            if bid in used:continue
            check(30)
            try:
                p=G/'books'/f'pg{bid}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=30).read());s=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',s)
                if not lang or('English'if A==27 else'Finnish')not in lang[1]:continue
                a=re.search(r'\*\*\* START OF .*?\*\*\*',s);b=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and b
                text=unicodedata.normalize('NFC',s[a.end():b.start()].lower());text=''.join(c for c in re.sub(r'\s+',' ',text)if c in ABC[A]).strip();assert len(text)>20000
            except(OSError,UnicodeError,AssertionError):continue
            hs=[sha(p),hashlib.sha256(text.encode()).hexdigest(),hashlib.sha256(text.replace(' ','').encode()).hexdigest()]
            if any(h in hashes for h in hs):continue
            q=G/'books'/f'A{A}_{bid}.txt';q.write_text(text);title=re.search(r'(?m)^Title:\s*(.*)',s)
            books.append(dict(A=A,book=bid,title=title[1]if title else'',url=f'https://www.gutenberg.org/ebooks/{bid}',path=str(q.relative_to(ROOT)),raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],role='fresh_owner_gate',status='reserved'));used.add(bid);hashes.update(hs)
            if sum(x['A']==A for x in books)==4:break
        assert sum(x['A']==A for x in books)==4,('FRESH_GATE_SOURCE_SHORTAGE',A)
    write(R/'RESERVATIONS1018.json',dict(books=books,source_audit_sha256=sha(R/'GATE_SOURCE_AUDIT1018.json'),before_gate_plants=True,committed_reservations_all3clones=True,seeds='1018300000+A catalogue priority'))
    return books
def freeze():
    clock('stage3_freeze_before');p=read(R/'POWER1018.json');passing=set(p['passing']);arms=[]
    for A in [27,30]:
        candidates=[]
        for prop in p['proposals']:
            if prop['proposal']not in passing:continue
            shape=prop['shortest_shape'];gr=[g for g in p['grades']if g['proposal']==prop['proposal']and g['shape']==shape and g['A']==A]
            # Do not spend a fresh alphabet gate without local pilot evidence.
            if not any(g['exact']or(g.get('completed_truth_node_cut')or 0)>10 for g in gr):continue
            candidates.append((133 if shape.endswith('133')else 151,-sum(g['exact']for g in gr),sum(g['wall_seconds']for g in gr),prop['proposal'],shape))
        if candidates:
            _,_,_,proposal,shape=min(candidates);assert shape!='D133','Sparse interior crib has no inherited opening-menu projection; prepare its menu before freezing a gate.'
            m=build(A,shape);write(R/f'MENU_{shape}_A{A}_1018.json',m);arms.append(dict(A=A,proposal=proposal,shape=shape,menu=m))
    if not arms:
        write(R/'GATE_RESULT1018.json',dict(authorized=[],arms=[],status='NOT_RUN_NO_QUALIFYING_PILOT',calls=0));clock('stage3_no_qualifying_pilot');return
    books=reserve([a['A']for a in arms]);f=dict(arms=arms,books=books,model='M61_A4 with each declared source/key predicate',shape_rule='shortest qualified shape, no wider gate used to authorize a shorter Eye call',gate_rule='>=3/4 with>=1007/1027 correct; every residual has a complete legal alternative-key all-nine-ciphertext equality certificate; every negative exhaustive empty',cap_seconds=300,witness_limit=10000,selection='lexicographic(w,q) over complete emitted witnesses; no language score',negatives='20 distinct wrong menu arrays and2 matched nulls per plant, same21 arrays on both nulls;248negative calls/A',calls_per_alphabet=252,pricing='stop after>=3calls and>=60s if cumulative mean projects252calls above2700s, or first63calls*4>2700s; total2700s/A ceiling; no retry/regrade',seeds=dict(hidden='1018400000+100A+i',plant='1018410000+100A+i',null='1018420000+100A+4i+k',eye_null='1018900000+4j+i, j=0 A27,j=1 A30'),construction='same frozen969-style18 observed-coordinate equality projection, full49 mask, public-book text, unknown key drawn from declared partial prior; force only the chosen menu shape, no latent answers supplied',sealing='all outputs per alphabet sealed before answer reads; same-executor procedural separation; native child sees only ciphertext/literals/model tables',eye_rule='four959-law parent null sweeps must exhaust empty before one opening menu; cap300s, <=2400s/A and global research budget; unstarted/capped ranges UNKNOWN in REQUEST_DRAFT_1018',menus='944 full fitting cribs + distinct1002 English KalevalaR0,1004 Finnish A4 and1012 form prefixes; D1 bijections fixing space and at least10% frozen naturalD2',engine_sha256=sha(G/'engine'),tables={str(A):sha(G/'tables'/f'{A}_M61_A4.actions')for A in [27,30]},null_sha256=sha(G/'null1018.dylib'),scripts={str(s.relative_to(ROOT)):sha(s)for s in (ROOT/'scripts').glob('m75_1018_*.py')if not any(x in s.name for x in ['recount','close','regenerate'])},source_sha256=sha(ROOT/'scripts/m75_1018_engine.cpp'),packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f')
    write(R/'GATE_FREEZE1018.json',f);(R/'GATE1018.md').write_text('# Fresh crib-cut owner gates1018\n\nFrozen before gate plants; push this protocol before execution.\n\n'+json.dumps(f,indent=2,ensure_ascii=False)+'\n');(R/'EYE_RUN1018.md').write_text('# Conditional Eye opening runs1018\n\n'+json.dumps({k:f[k]for k in ['arms','gate_rule','cap_seconds','eye_rule','menus','seeds','packet_sha256','engine_sha256','source_sha256']},indent=2,ensure_ascii=False)+'\nReadability is the pinned1017/1014 A27v3 check, Finnish transliteration counterpart, literal complete text inspection and independent physical re-encryption. All-nine relationships are prior calibration, not held-out evidence.\n')
    clock('stage3_gate_protocol_frozen',arms=[a['A']for a in arms])
def certify(h,ans,ct,A,proposal):
    assert prior(h['q'],proposal)and prior(ans['q'],proposal)
    assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
    assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==ct
    residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],h['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]
    return dict(correct=1027-len(residual),residual=residual,all9_reencrypted=True,complete_legal_alternative_key=dict(w=h['w'],q=h['q']),ciphertext_sha256=digest(ct))
def gates():
    clock('stage3_gates_before');f=read(R/'GATE_FREEZE1018.json');pushed=read(R/'GATE_PUSHED1018.json');assert pushed['freeze_sha256']==sha(R/'GATE_FREEZE1018.json')and pushed['pushed_before_plants']
    for path,h in f['scripts'].items():assert sha(ROOT/path)==h,path
    assert sha(G/'engine')==f['engine_sha256'];arms=[]
    for arm in f['arms']:
        A=arm['A'];proposal=arm['proposal'];shape=arm['shape'];es=read(ROOT/arm['menu']['path']);real=[e for e in es if any(z['kind']=='real'for z in e['labels'])];books=[b for b in f['books']if b['A']==A];jobs=[];answerseals=[];certs=[]
        for i,book in enumerate(books):
            rng=random.Random(1018400000+100*A+i);entry=rng.choice(real);source=(ROOT/book['path']).read_text();assert hashlib.sha256(source.encode()).hexdigest()==book['normalized_sha256']
            ans,ct=make(source,A,1018410000+100*A+i,proposal,entry['known']);ans.update(hidden=entry['rank'],book=book['book']);ap=G/'answers'/f'GATE_A{A}_{i}.json';assert not ap.exists();write(ap,ans);answerseals.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
            ranks=sorted(rng.sample([e['rank']for e in es if e['rank']!=entry['rank']],20)+[entry['rank']]);parents=[('p',ct)]
            for k in range(2):nul,cert=null904(ct,1018420000+100*A+4*i+k,ans['pairs']);assert nul is not None,cert;parents.append((f'n{k}',nul));certs.append(dict(plant=i,**cert))
            for tag,cipher in parents:
                for rank in ranks:
                    e=es[rank];jobs.append(dict(name=f'GATE_A{A}_p{i}_{tag}_m{rank:05}',A=A,proposal=proposal,shape=shape,plant=i,tag=tag,index=rank,ct=cipher,known=e['known'],ties=ties_for(cipher)[0]if proposal in ['COPY','SCATTER']else[],truth_call=tag=='p'and rank==entry['rank']))
        write(G/f'GATE_A{A}_jobs.json',jobs);write(R/f'GATE_INPUT_SEAL_A{A}_1018.json',dict(answers=answerseals,jobs_sha256=sha(G/f'GATE_A{A}_jobs.json'),before_calls=True));write(R/f'GATE_NULL_CERTIFICATES_A{A}_1018.json',certs);rows=[];start=time.monotonic();halt=None
        for j in jobs:
            used=time.monotonic()-start
            if used+300>2700 or elapsed()+300+120>=10800 or machine()+300>=12000:halt='GATE_BUDGET';break
            s,hs=run(j['name'],j['ct'],j['known'],A,proposal,cap=300,ties=j['ties']);rows.append(dict(plant=j['plant'],tag=j['tag'],index=j['index'],truth_call=j['truth_call'],**s))
            if not j['truth_call']and(hs or not s['exhaustive']):halt='NEGATIVE_NOT_EXHAUSTIVE_EMPTY';break
            used=time.monotonic()-start
            if len(rows)>=3 and used>=60 and used/len(rows)*252>2700:halt='FIRST_PLANT_PRICE_EXCEEDS_45_MACHINE_MINUTES';break
        write(R/f'GATE_OUTPUT_SEAL_A{A}_1018.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],before_answer_read=True));grades=[]
        for i in range(4):
            ans=read(G/'answers'/f'GATE_A{A}_{i}.json');hs=sorted([dict(call=s['name'],**h)for s in rows if s['plant']==i and s['tag']=='p'for h in witnesses(s['name'])],key=lambda h:(h['w'],h['q']));cert=None
            if hs:cert=certify(hs[0],ans,next(j['ct']for j in jobs if j['name']==hs[0]['call']),A,proposal)
            grades.append(dict(plant=i,passed=bool(cert and cert['correct']>=1007),certificate=cert))
        neg=[s for s in rows if not s['truth_call']];passed=len(rows)==252 and sum(g['passed']for g in grades)>=3 and len(neg)==248 and all(s['exhaustive']and not s['hits']for s in neg)
        write(G/f'GATE_A{A}_rows.json',rows);arms.append(dict(A=A,proposal=proposal,shape=shape,passed=passed,status='PASS'if passed else halt or'FAIL',calls=len(rows),grades=grades,negative_calls=len(neg),negative_keys=sum(s['hits']for s in neg),negative_caps=sum(not s['exhaustive']for s in neg),wall_seconds=time.monotonic()-start));write(R/'GATE_RESULT1018.json',dict(arms=arms,authorized=[a['A']for a in arms if a['passed']]));clock('stage3_arm_done',A=A,passed=passed,calls=len(rows))
    clock('stage3_gates_done',authorized=[a['A']for a in arms if a['passed']])
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['freeze','gates']);a=ap.parse_args();globals()[a.stage]()
