"""Frozen serial synthetic gates followed by one Eye sweep per paid menu."""
from m70_990_common import *
from m70_990_native import codec,physical,tables
from m70_990_nulls import null904
import ctypes as C

def check_freeze():
    f=read(R/'RUN_FREEZE990.json');push=read(R/'PROPOSALS_PUSHED990.json')
    assert push['pushed']
    assert subprocess.run(['git','merge-base','--is-ancestor',push['commit'],'HEAD'],capture_output=True).returncode==0
    for p,h in f['scripts'].items():assert sha(ROOT/p)==h,p
    for p,h in f['files'].items():assert sha(ROOT/p)==h,p
    return read(R/'PROPOSALS990.json')

def fill(book,A,seed):
    ns=dict(globals());ns['alphabet']=abc
    source=(ROOT/'scripts/m68c982_source.py').read_text().replace('from m68c982_common import *','from m70_990_common import *\nalphabet=abc\nLENGTHS=L',1)
    exec(compile(source,'<982 fixed six-history copy quotient>','exec'),ns)
    stream=[abc(A).index(c)for c in(ROOT/book['path']).read_text()]
    text,windows=ns['fill']([stream]*9,A,seed)
    return text,windows

def menu(p):
    assert sha(ROOT/p['menu_path'])==p['menu_sha256'];assert sha(ROOT/p['binary_path'])==p['binary_sha256']
    return read(ROOT/p['menu_path'])

def consumer(name,p,key,text,ct):
    w,q,_=tables(key,p['mechanism'],p['A']);A=p['A']
    if p['mechanism']=='CL':
        args=[83,A,9,27,60,100000,0,0,-1]
        for v in w:args +=[1,v]
        binary=G/'engine_cl'
    else:
        args=[83,A,RULES.index('B3'),9,60,10000000,0,0]
        for v in w:args +=[1,v]
        binary=G/'engine_short'
    args+=q
    for b,row in zip(ct,text):args +=[len(b),len(row)]+b+row
    ip=G/'inputs'/(name+'_consumer.in');op=G/'outputs'/(name+'_consumer.jsonl')
    assert not ip.exists()and not op.exists()
    ip.write_text(' '.join(map(str,args))+'\n')
    before=time.monotonic()
    with ip.open()as fi,op.open('w')as fo:r=subprocess.run([str(binary)],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=90)
    assert r.returncode==0,r.stderr
    rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1]
    assert summary['exhaustive']and summary['hits']==1 and rows[0]['text']==text
    append(R/'CONSUMER_CALLS990.jsonl',dict(name=name,proposal=p['id'],input_sha256=sha(ip),output_sha256=sha(op),exhaustive=True,hits=1,wall_seconds=time.monotonic()-before,word=w,naming_sha256=digest(q)))
    return dict(consumer_exact=True,consumer_output_sha256=sha(op))

def sweep(name,p,ct):
    assert elapsed()+p['cap_seconds']+120<14400,'Awake cap reserve'
    assert elapsed()+p['cap_seconds']+120<12000,'Conservative serial machine budget reserve'
    ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl')
    assert not ip.exists()and not op.exists(),('No repeated call',name)
    ip.write_text(' '.join(map(str,[9]+sum(([len(b)]+b for b in ct),[])))+'\n')
    before=time.monotonic();cpu=resource.getrusage(resource.RUSAGE_CHILDREN)
    with ip.open()as fi,op.open('w')as fo:r=subprocess.run([str(G/'sweep'),str(ROOT/p['binary_path']),str(p['cap_seconds'])],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=p['cap_seconds']+30)
    after=resource.getrusage(resource.RUSAGE_CHILDREN);assert r.returncode==0,r.stderr
    rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1];assert summary['summary']and summary['hits']==len(rows)-1
    record=dict(summary,name=name,proposal=p['id'],input_sha256=sha(ip),output_sha256=sha(op),wall_seconds=time.monotonic()-before,cpu_seconds=after.ru_utime+after.ru_stime-cpu.ru_utime-cpu.ru_stime)
    append(R/'CALLS990.jsonl',record)
    return record

def certify(name,p,ct):
    keys=menu(p);hits=[json.loads(s)for s in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-1];cert=[]
    for i,h in enumerate(hits):
        key=keys[h['key_index']];assert codec(key,p['mechanism'],p['A'],ct,True)==h['text']
        n=physical(key,p['mechanism'],p['A'],h['text'],ct);assert n==1027
        cc=consumer(name+f'_h{i}',p,key,h['text'],ct)
        cert.append(dict(key_index=h['key_index'],kind=key['kind'],positions=n,exact_reencryption=True,**cc))
    append(R/'CERTIFICATES990.jsonl',dict(name=name,proposal=p['id'],witnesses=cert))
    return hits

def seal(name,records):
    row=dict(name=name,outputs=[dict(name=r['name'],input_sha256=r['input_sha256'],output_sha256=r['output_sha256'])for r in records],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_answer_reveal=True)
    write(R/(name+'_SEAL990.json'),row);return sha(R/(name+'_SEAL990.json'))

def prepare(p,j,phase):
    keys=menu(p);books=[b for b in read(R/'SOURCES990.json')['books']if b['A']==p['A']]
    books=books[:2]if phase=='pilot'else books[2:6];packets=[]
    for i,book in enumerate(books):
        seed=(990100000 if phase=='pilot'else 990200000)+1000*j+i
        hidden=random.Random(seed).randrange(p['real_keys']);text,windows=fill(book,p['A'],seed+100)
        ct=codec(keys[hidden],p['mechanism'],p['A'],text);framing(ct)
        assert physical(keys[hidden],p['mechanism'],p['A'],text,ct)==1027
        assert all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in PAIRS)
        name=f'{phase}_{p["id"]}_{i}'
        write(G/'answers'/(name+'.json'),dict(hidden=hidden,text=text,book=book['book'],seed=seed,windows=windows))
        write(G/'inputs'/(name+'.json'),dict(ciphertext=ct,seed=seed,passages=18,forks=36))
        packets.append(name)
    write(R/(phase.upper()+'_'+p['id']+'_INPUT_SEAL990.json'),dict(before_search=True,packets=[dict(name=n,input_sha256=sha(G/'inputs'/(n+'.json')),answer_sha256=sha(G/'answers'/(n+'.json')))for n in packets]))
    return packets

def gate(p,j,phase):
    clock('3 '+phase+' before',proposal=p['id']);names=prepare(p,j,phase);records=[];nullcerts=[]
    for i,name in enumerate(names):
        ct=read(G/'inputs'/(name+'.json'))['ciphertext'];records.append(sweep(name,p,ct))
        if phase=='gate':
            for k in range(2):
                seed=990300000+8*j+2*i+k;nul,cert=null904(ct,seed,PAIRS);assert nul is not None,cert
                nn=name+f'_n{k}';write(G/'inputs'/(nn+'.json'),dict(ciphertext=nul));nullcerts.append(dict(name=nn,parent=name,**cert));records.append(sweep(nn,p,nul))
    outputseal=seal(phase.upper()+'_'+p['id'],records)
    # Revealing only after the complete cohort has been sealed.
    grades=[]
    for name in names:
        ans=read(G/'answers'/(name+'.json'));ct=read(G/'inputs'/(name+'.json'))['ciphertext'];hits=certify(name,p,ct);r=next(r for r in records if r['name']==name)
        scores=[sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y))for h in hits]
        selected=hits[0]if hits else None
        # Every full decode is emitted in frozen numeric key-index order.
        exact=bool(hits)and selected['text']==ans['text']
        residual=bool(hits)and all(physical(menu(p)[h['key_index']],p['mechanism'],p['A'],h['text'],ct)==1027 for h in hits)
        success=r['exhaustive']and exact and len(hits)==1 and selected['key_index']==ans['hidden']
        grades.append(dict(name=name,book=ans['book'],correct=scores,exact=exact,exhaustive=r['exhaustive'],keys=len(hits),recovered=success,residual_equivalence_certified=residual))
    for r in records:
        if '_n' in r['name']:
            certify(r['name'],p,read(G/'inputs'/(r['name']+'.json'))['ciphertext'])
    controls=[r for r in records if '_n' in r['name']]
    recovered=sum(g['recovered']for g in grades)
    passed=recovered>=(2 if phase=='pilot'else 3)and all(r['exhaustive']and r['hits']==0 for r in controls)and all(r['exhaustive']for r in records)
    write(R/(phase.upper()+'_'+p['id']+'990.json'),dict(proposal=p['id'],phase=phase,passed=passed,recovered=recovered,plants=len(names),rows=grades,control_keys=sum(r['hits']for r in controls),caps=sum(not r['exhaustive']for r in records),calls=len(records),output_seal_sha256=outputseal,null_certificates=nullcerts))
    clock('3 '+phase+' checkpoint',proposal=p['id'],passed=passed,recovered=recovered,calls=len(records))
    return passed

def gates():
    config=check_freeze();summary=[]
    for j,p in enumerate(v for v in config['proposals']if v['kind']=='B'):
        pilot=gate(p,j,'pilot');passed=gate(p,j,'gate')if pilot else False
        summary.append(dict(id=p['id'],pilot=pilot,gate=passed))
        write(R/'GATES990.json',summary)
    clock('3 all gates checkpoint',passed=sum(r['gate']for r in summary))

def eye():
    config=check_freeze();push=read(R/'EYE_FREEZE_PUSHED990.json');assert push['pushed']
    assert subprocess.run(['git','merge-base','--is-ancestor',push['commit'],'HEAD'],capture_output=True).returncode==0
    clock('4 before Eye access')
    src=ROOT/'data/derived/messages.json';raw=src.read_bytes()
    # Authenticate the supplied derived public puzzle packet before parsing.
    assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    original=json.loads(raw)['messages'];ct=[original[k]['values'][1:]for k in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
    packet=json.dumps(dict(ciphertext=ct),indent=2)+'\n';assert hashlib.sha256(packet.encode()).hexdigest()==read(ROOT/'results/marathon68c_982_20261103/PINS982.json')['eye_packet_sha256_record_only']
    framing(ct);write(G/'inputs/EYE_PARENT.json',dict(ciphertext=ct));write(R/'EYE_ACCESS990.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_sha256=hashlib.sha256(raw).hexdigest(),packet_sha256=hashlib.sha256(packet.encode()).hexdigest(),after_pushed_gate_and_eye_protocol=True))
    summary=[]
    for j,p in enumerate(v for v in config['proposals']if v['kind']=='B'):
        if not read(R/('GATE_'+p['id']+'990.json'))['passed']:continue
        clock('4 Eye proposal before',proposal=p['id']);records=[];certs=[]
        for i in range(4):
            null,cert=null904(ct,990900000+4*j+i);assert null is not None,cert
            name='eye_'+p['id']+f'_n{i}';write(G/'inputs'/(name+'.json'),dict(ciphertext=null));certs.append(cert);records.append(sweep(name,p,null))
        seal('EYE_NULL_'+p['id'],records)
        # Exactly one actual-input call per gated proposal; no extension or rerun.
        name='eye_'+p['id'];records.append(sweep(name,p,ct));seal('EYE_'+p['id'],records)
        hits=certify(name,p,ct);keys=menu(p);real=[h for h in hits if keys[h['key_index']]['kind']=='real'];decoy=[h for h in hits if keys[h['key_index']]['kind']=='decoy']
        for r in records[:-1]:certify(r['name'],p,read(G/'inputs'/(r['name']+'.json'))['ciphertext'])
        row=dict(proposal=p['id'],real_entries=p['real_keys'],decoy_entries=p['decoy_keys'],keys_checked=sum(r['keys_checked']for r in records),real_keys=len(real),decoy_keys=len(decoy),null_keys=sum(r['hits']for r in records[:-1]),caps=sum(not r['exhaustive']for r in records),calls=len(records),null_certificates=certs,label='EYE_EMPTY'if not hits and all(r['hits']==0 and r['exhaustive']for r in records)else 'EYE_REVIEW_REQUIRED')
        summary.append(row);write(R/'EYE_RESULTS990.json',summary);clock('4 Eye checkpoint',proposal=p['id'],label=row['label'])
        if real:
            write(G/'EYE_DECODED_TEXT.json',[dict(key_index=h['key_index'],text=[''.join(abc(p['A'])[a]for a in b)for b in h['text']])for h in real])
            write(R/'EYE_REVIEW_REQUIRED990.json',dict(proposal=p['id'],reason='Full legal real-key output: stop other science and review ignored exact text immediately.'))
            return
    clock('4 all Eye runs checkpoint',proposals=len(summary))
if __name__=='__main__':eye()if '--eye'in sys.argv else gates()
