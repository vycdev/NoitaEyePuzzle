"""Owned, frozen TC/K0 repeated-passage decoder; independent physical replay."""
from tk1231_closure import *
from concurrent.futures import ThreadPoolExecutor
from collections import deque
defs('scripts/rj1224_law.py',{'extract','graph','path_map','partial_cycles','constraints','closure_audit'},globals())
defs('scripts/rj1224_pilot.py',{'make_null'},globals())
PROVENANCE=ROOT/'generated/ck1225/outputs/tie_provenance.json'
EXTRA=[(tuple(e['source']),tuple(e['target'])) for e in read(PROVENANCE) if e['kind']!='copy']
assert len(EXTRA)==126
DEFAULT_WS=[w for i,w in enumerate(W) if i not in (10,11)]
DEFAULT_V=[(7,97),(8,95)]
def source_windows(ws,V):
    return [dict(i=ws[j]['i'],start=ws[j]['start']+lo,j=ws[j]['j'],other_start=ws[j]['other_start']+lo,length=hi-lo) for j,lo,hi in runs(ws,V)]
def extra_windows():return [dict(i=a[0],start=a[1],j=b[0],other_start=b[1],length=1) for a,b in EXTRA]
def decoder_plant(lang,seed,ws,V):
    rng=random.Random(seed);es=edges(ws);ret=[dict(i=a[0],start=a[1],j=b[0],other_start=b[1],length=1) for a,b in es if b not in set(V)]
    groups=union_source(ret,extra=EXTRA);root={p:g[0] for g in groups for p in g};assert all(root[a]!=root[b] for a,b in es if b in set(V))
    pt=[];prov=[]
    for n in L:
        bid,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);pt.append([ABC.index(c) for c in s[off:off+n]]);prov.append(dict(book=bid,offset=off,length=n))
    vals={g[0]:pt[g[0][0]][g[0][1]] for g in groups}
    for _ in range(100):
        bad=[(root[a],root[b]) for a,b in es if b in set(V) and vals[root[a]]==vals[root[b]]]
        if not bad:break
        for a,b in bad:vals[b]=rng.randrange(27)
    assert all(vals[root[a]]!=vals[root[b]] for a,b in es if b in set(V))
    pt=[[vals[root[b,t]] for t in range(n)] for b,n in enumerate(L)];key=uniform_key(seed+10000);ct,states=trace(pt,key['T'],key['q']);assert ct==physical(pt,key['T'],key['q'])
    cs=source_windows(ws,V)+extra_windows();assert all(pt[w['i']][w['start']:w['start']+w['length']]==pt[w['j']][w['other_start']:w['other_start']+w['length']] for w in cs)
    return ct,dict(seed=seed,language=lang,plaintext=pt,T=key['T'],q=key['q'],V=V,source=prov),states
def verify(packet,key):
    T=key['T'];q=key['q'];assert legal(T,83,27,2,False)
    pt=decode(packet['ciphertext'],pulls(T),q);assert pt is not None and pt==key['plaintext'];assert physical(pt,T,q)==packet['ciphertext'] and encode(pt,pulls(T),q)==packet['ciphertext']
    assert all(pt[i][s:s+k]==pt[j][t:t+k] for i,s,j,t,k in packet.get('copies',[]))
    if 'fixed_key' in packet:assert T==packet['fixed_key']['T'] and q==packet['fixed_key']['q']
    return pt
def prepare(packet,cs,engine):
    p=dict(packet);p['copies']=[[w['i'],w['start'],w['j'],w['other_start'],w['length']] for w in cs]
    if engine=='baseline':return p,None
    try:mm=extract(p['ciphertext'],cs)
    except ValueError:return p,dict(status='UNSAT',reason='PROVED_NONBIJECTION',keys=[],seconds=0)
    a=closure_audit(cs,mm)
    if a['status']=='UNSAT':return p,dict(status='UNSAT',reason='PROVED_CHART_CLOSURE',certificate=a['certificate'],keys=[],seconds=0)
    links=[]
    for w,m in zip(cs,mm):
        for t in range(w['length']):links.append(dict(source=[w['i'],w['start']+t],target=[w['j'],w['other_start']+t],map=m))
    for x in constraints(cs,mm)['segments']:
        if x['partial_map']:links.append(dict(source=x['source'],target=x['target'],map=x['partial_map']))
    p['transport_links']=links;return p,None
def call(tag,packet,cs,engine,cap):
    clock('decoder_launch:'+tag,True);p,early=prepare(packet,cs,engine);p['cap']=max(.1,cap-.8);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists();write(ip,p);tick=time.monotonic();code=0;pid=None
    if early:write(op,early)
    else:
      with (G/f'outputs/{tag}.log').open('w') as log:
        proc=subprocess.Popen([str(G/engine),str(ip),str(op)],cwd=ROOT,env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);pid=proc.pid;event('CHILDREN1231',dict(action='launch',tag=tag,pid=pid));last=tick
        try:
            while proc.poll() is None:
                time.sleep(1);now=time.monotonic()
                if now-last>=30:clock('decoder_running:'+tag);last=now
                if now-tick>=cap or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20):proc.terminate();break
            try:code=proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();code=proc.wait()
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        event('CHILDREN1231',dict(action='reaped',tag=tag,pid=pid,code=code,seconds=time.monotonic()-tick))
      if not op.exists():
        progress=read(str(op)+'.progress.json') if Path(str(op)+'.progress.json').exists() else {}
        write(op,dict(status='CAPPED',reason='OWN_WATCHDOG',keys=[],seconds=time.monotonic()-tick,progress=progress))
    out=read(op);write(G/f'outputs/{tag}.seal.json',dict(utc=utc(),input=pin(ip),output=pin(op),answers_not_opened=True))
    for key in out['keys']:verify(p,key)
    row=dict(tag=tag,engine=engine,status=out['status'],reason=out.get('reason'),seconds=out['seconds'],keys=len(out['keys']),input=pin(ip),output=pin(op),progress=out.get('progress',{}),pid=pid,code=code)
    dump('CALL_'+tag,row);print(tag,out['status'],out['seconds'],len(out['keys']),flush=True);return out,row
def build():
    clock('stage3_build',True);inc=G/'include';inc.mkdir(exist_ok=True);header=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/rj1224/include/json.hpp');assert sha(header.read_bytes())=='9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6';shutil.copyfile(header,inc/'json.hpp');rows=[]
    for name in ['baseline','joint']:
        cmd=['clang++','-std=c++17','-O3','-DNDEBUG','-I',str(inc),str(ROOT/f'scripts/rj1224_{name}.cpp'),'-o',str(G/name)];tick=time.monotonic();subprocess.run(cmd,check=True,timeout=180);rows.append(dict(command=cmd,binary=pin(G/name),source=pin(ROOT/f'scripts/rj1224_{name}.cpp'),seconds=time.monotonic()-tick))
    dump('BUILD1231',dict(rows=rows,header=pin(inc/'json.hpp')))
def controls(ws,V):
    cs=source_windows(ws,V)+extra_windows();rows=[]
    for i,lang in enumerate(['EN','FI']):
        ct,a,_=decoder_plant(lang,4231308000+i,ws,V);key=dict(T=a['T'],q=a['q'])
        for engine in ['joint','baseline']:
            out,row=call('control_'+lang+'_'+engine,dict(ciphertext=ct,fixed_key=key),cs,engine,30);assert out['status']=='SAT' and out['keys'][0]['plaintext']==a['plaintext'];rows.append(row)
            bad=[r[:] for r in ct];bad[0][40]=bad[0][39];out,row=call('fault_'+lang+'_'+engine,dict(ciphertext=bad,fixed_key=key),cs,engine,30);assert out['status']=='UNSAT';rows.append(row)
    dump('CONTROLS1231',dict(status='PASS',rows=rows,characters=4108,independent_physical_and_pull=True))
def choose():
    if (R/'ACTUAL1231.json').exists():
        for r in read(R/'ACTUAL1231.json')['rows']:
            if r['who']=='Eye' and r['skeleton']=='all18' and r['label']=='FIT_FEW':return W,list(map(tuple,r['V'])),'all18_FIT_FEW'
    return DEFAULT_WS,DEFAULT_V,'skel16_two_releases'
def freeze():
    clock('stage3_freeze',True);ws,V,name=choose()
    dump('DECODE_PILOT_FREEZE1231',dict(utc=utc(),skeleton=name,windows=ws,releases=V,free_release_semantics='Remove all incoming copy equalities at release cells; preserve outgoing uses, openings and masks. Re-extract maps per maximal retained run. No guessed plaintext at released cells.',noncopy_provenance=pin(PROVENANCE),opening_ties=109,mask_ties=17,code=[pin(ROOT/p) for p in ['scripts/tk1231_decoder.py','scripts/tk1231_common.py','scripts/tk1231_model.py','scripts/tk1231_closure.py','scripts/rj1224_joint.cpp','scripts/rj1224_baseline.cpp','scripts/rj1224_law.py']],binaries=[pin(G/'joint'),pin(G/'baseline')],source=pin(R/'SOURCES1231.json'),plants=[dict(language=lang,seed=4231300000+i) for i,lang in enumerate(['EN','EN','FI','FI'])],null_seed=4231300200,cap_seconds=560,engines=['joint','baseline'],workers=2,schedule='For each of four plants then one matched null, run both arms concurrently. Five waves x560s + preparation/sealing<50min.',selection='First complete key only; all ten outputs sealed/pushed before grading. No plaintext/language objective.',POWERED='At least3/4 plants >=98% with certified residual exact re-encryption in either one arm, that arm null UNSAT or capped without output. Plaintext unique models require exact.',gate='Only if POWERED: separately push GATE_FREEZE1231 before4fresh plants2EN2FI+4matched nulls. Equal caps560s; >=3/4 >=98% with exact legal all-body re-encryption and residual equivalence; no readable null output. On pass separately push FREEZE1231 for one3600sEyeR then4parents+4legal contrasts, call-by-call full-cap admission with20min reserve. No job submission.'))
    checkpoint('stage3 released-skeleton A B decoder freeze')
def pilot():
    pushed('DECODE_PILOT_FREEZE1231');clock('stage3_AB_pilot',True);f=read(R/'DECODE_PILOT_FREEZE1231.json');ws=f['windows'];V=list(map(tuple,f['releases']));cs=source_windows(ws,V)+extra_windows();packets=[]
    for i,r in enumerate(f['plants']):
        ct,a,_=decoder_plant(r['language'],r['seed'],ws,V);write(G/f'answers/decode_pilot{i}.json',a);packets.append(dict(ciphertext=ct))
    nc,cert=make_null(packets[0]['ciphertext'],cs,f['null_seed']);packets.append(dict(ciphertext=nc));dump('DECODE_PILOT_INPUT1231',dict(null_certificate=cert,inputs=[pin(G/f'answers/decode_pilot{i}.json') for i in range(4)],note='Answer commitments only; no answer values passed to solver. Single-executor procedural sealing, no OS evaluator isolation.'))
    outputs=[]
    for i,p in enumerate(packets):
      with ThreadPoolExecutor(max_workers=2) as ex:
        fs=[ex.submit(call,f'decode_pilot{i}_{engine}',p,cs,engine,f['cap_seconds']) for engine in f['engines']];outputs.extend([x.result() for x in fs])
    dump('DECODE_PILOT_SEAL1231',dict(utc=utc(),rows=[r for out,r in outputs],all_outputs_sealed_before_grading=True));checkpoint('stage3 all ten A B outputs sealed')
    rows=[]
    for out,row in outputs:
        i=int(row['tag'].split('_')[1].replace('pilot',''))
        if i<4:
            a=read(G/f'answers/decode_pilot{i}.json');correct=sum(x==y for r,s in zip(out['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(r,s)) if out['keys'] else None
            rows.append(row|dict(language=f['plants'][i]['language'],correct=correct,total=1027,success=correct is not None and correct>=1007))
        else:rows.append(row|dict(null=True,no_output=not out['keys']))
    powers=[]
    for engine in f['engines']:
        rr=[r for r in rows if r['engine']==engine];good=sum(r.get('success',False) for r in rr);null=next(r for r in rr if r.get('null'));powers.append(dict(engine=engine,solved=good,POWERED=good>=3 and null['no_output'] and null['status'] in ['UNSAT','CAPPED']))
    dump('DECODE_PILOT1231',dict(rows=rows,powers=powers,POWERED=any(p['POWERED'] for p in powers),owner_gate_credit=0));checkpoint('stage3 A B pilot graded')
    if not any(p['POWERED'] for p in powers):
        dump('REQUEST_DRAFT_1231',dict(utc=utc(),submitted=False,job_line_owner='lane3',reason='Exact TC/K0 released-skeleton joint/baseline unknown-key search wall; finite caps earn no cipher exclusion.',evidence=pin(R/'DECODE_PILOT1231.json'),request='Pilot evidence for a future owner-directed algorithm improvement or separately scheduled synthetic-only experiment. No submission, reservation or longjob change.'))
        checkpoint('stage3 unsubmitted decoder-wall request draft')

def freeze_gate(engine):
    clock('stage3_gate_freeze',True);pushed('DECODE_PILOT_FREEZE1231');p=read(R/'DECODE_PILOT1231.json');assert any(x['POWERED'] and x['engine']==engine for x in p['powers'])
    dump('GATE_FREEZE1231',dict(utc=utc(),pilot=pin(R/'DECODE_PILOT1231.json'),pilot_freeze=pin(R/'DECODE_PILOT_FREEZE1231.json'),engine=engine,cap_seconds=3600,plants=[dict(language=lang,seed=4231400000+i) for i,lang in enumerate(['EN','EN','FI','FI'])],null_seeds=list(range(4231400200,4231400204)),success='>=3/4plants with>=1007/1027correct and legal exact all-body re-encryption certifying every residual difference as ciphertext-equivalent; plaintext unique models require exact. Nulls have no readable complete text; conservatively require UNSAT or capped without any output. All outputs sealed/pushed before answer reveal.',scheduling='Call-by-call full-cap admission: next gate call3600s plus Eye3600s plus20min closeout and90s bookkeeping must fit; two single-thread workers maximum. Missing gate call prevents PASS. No artificial worst-case full-wave precondition.'))
    checkpoint('stage3 owner recovery gate freeze')
def gate():
    pushed('GATE_FREEZE1231');clock('stage3_gate',True);f=read(R/'GATE_FREEZE1231.json');d=read(R/'DECODE_PILOT_FREEZE1231.json');ws=d['windows'];V=list(map(tuple,d['releases']));cs=source_windows(ws,V)+extra_windows();packets=[]
    for i,r in enumerate(f['plants']):
        ct,a,_=decoder_plant(r['language'],r['seed'],ws,V);write(G/f'answers/gate{i}.json',a);packets.append(dict(ciphertext=ct))
    for i,seed in enumerate(f['null_seeds']):
        nc,cert=make_null(packets[i]['ciphertext'],cs,seed);packets.append(dict(ciphertext=nc));write(G/f'inputs/gate_null{i}_certificate.json',cert)
    outputs=[]
    for i,p in enumerate(packets):
        left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if left<3600+3600+1200+90:
            outputs.append((dict(status='NOT_RUN_TIME_LIMIT',keys=[]),dict(tag='gate'+str(i),status='NOT_RUN_TIME_LIMIT',seconds=0,needed_seconds=8490,remaining_seconds=left)));continue
        outputs.append(call('gate'+str(i),p,cs,f['engine'],3600))
    dump('GATE_SEAL1231',dict(utc=utc(),rows=[r for o,r in outputs],before_answer_reveal=True));checkpoint('stage3 gate outputs sealed')
    rows=[]
    for i,(o,r) in enumerate(outputs):
        if i<4:
            a=read(G/f'answers/gate{i}.json');correct=sum(x==y for rr,ss in zip(o['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(rr,ss)) if o['keys'] else None;rows.append(r|dict(correct=correct,total=1027,success=correct is not None and correct>=1007,residual_equivalence_certified=bool(o['keys'])))
        else:rows.append(r|dict(null=True,success=not o['keys'] and o['status'] in ['UNSAT','CAPPED']))
    passed=sum(r['success'] for r in rows[:4])>=3 and all(r['success'] for r in rows[4:]);dump('GATE1231',dict(utc=utc(),rows=rows,PASS=passed));checkpoint('stage3 owner recovery gate graded');return passed

def a27(pt):
    # Copy only pure scoring definitions into the owned namespace. No old runtime.
    import numpy as np
    ns=dict(globals(),np=np,_MODEL=None)
    defs('scripts/m74g_1014_v3.py',{'model','features','independent_features'},ns)
    books=G/'books';books.mkdir(exist_ok=True)
    for bid in [11,84]:
        dest=books/f'text{bid}.txt'
        if not dest.exists():
            src=ROOT/f'generated/m74g_1014/books/text{bid}.txt'
            if src.exists():shutil.copyfile(src,dest)
            else:
                import urllib.request
                raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=25).read().decode('utf-8-sig')
                st=re.search(r'\*\*\* START OF .*?\*\*\*',raw);en=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert st and en
                import unicodedata
                text=unicodedata.normalize('NFKD',raw[st.end():en.start()].lower()).encode('ascii','ignore').decode();dest.write_text(re.sub('[^a-z]+',' ',text).strip())
    f=ns['features'](pt);ind=ns['independent_features'](pt)
    assert f['accepted_v3']==ind['accepted_v3']
    return dict(primary=f,independent=ind)
def freeze_eye():
    pushed('GATE_FREEZE1231');assert read(R/'GATE1231.json')['PASS'];clock('stage3_Eye_freeze',True)
    dump('FREEZE1231',dict(utc=utc(),gate=pin(R/'GATE1231.json'),gate_freeze=pin(R/'GATE_FREEZE1231.json'),decode_freeze=pin(R/'DECODE_PILOT_FREEZE1231.json'),pins=read(R/'PINS1231.json'),cap_seconds=3600,calls='Exactly one EyeR, then4direct parents, then4new legal TC contrasts under same source law; each call gets full3600s if remaining time permits with20min reserve. No repeat. Every SAT independently physically re-encrypted; all plaintext including released cells emitted and A27v3scored. Readable Eye stops other work.',prior_allnine_facts='S3 coordinates, known two-release skeleton, whole18contradiction and historical family weight all calibrated on full Eye; no heldout-message claim.'))
    checkpoint('stage3 one Eye recovery call freeze')
def eye():
    pushed('FREEZE1231');clock('stage3_Eye_actual',True);f=read(R/'FREEZE1231.json');d=read(R/'DECODE_PILOT_FREEZE1231.json');g=read(R/'GATE_FREEZE1231.json');ws=d['windows'];V=list(map(tuple,d['releases']));cs=source_windows(ws,V)+extra_windows();rows=[]
    metas=[('Eye',f['pins']['Eye_metadata_only'])]+[(f'parent{i}',m) for i,m in enumerate(f['pins']['parents_metadata_only'][:4])]
    for tag,meta in metas+[(f'contrast{i}',None) for i in range(4)]:
        if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<3600+1200+90:
            rows.append(dict(tag=tag,status='NOT_RUN_TIME_LIMIT'));continue
        if meta:
            p=Path(meta['path']);p=p if p.is_absolute() else ROOT/p;assert pin(p)==meta;packet=read(p);ct=packet.get('ciphertext',packet.get('ct'))
        else:ct,a,_=decoder_plant(['EN','FI'][int(tag[-1])%2],4231401000+int(tag[-1]),ws,V)
        o,r=call('recovery_'+tag,dict(ciphertext=ct),cs,g['engine'],3600)
        if o['keys']:
            pt=o['keys'][0]['plaintext'];r['A27_v3']=a27(pt);r['plaintext']=[''.join(ABC[x] for x in rr) for rr in pt];r['released_plaintext']=[dict(body=b,cell=t,character=ABC[pt[b][t]]) for b,t in V]
        rows.append(r);dump('RECOVERY1231',dict(rows=rows,readable=any(x.get('A27_v3',{}).get('primary',{}).get('accepted_v3') for x in rows)))
        checkpoint('stage3 recovery call '+tag)
        if tag=='Eye' and r.get('A27_v3',{}).get('primary',{}).get('accepted_v3'):return True
    dump('RECOVERY1231',dict(rows=rows,readable=False));return False

if __name__=='__main__':
    if sys.argv[1]=='controls':controls(*choose()[:2])
    elif sys.argv[1]=='freeze_gate':freeze_gate(sys.argv[2])
    else:globals()[sys.argv[1]]()
