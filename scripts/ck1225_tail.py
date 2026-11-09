"""S3 legality tail on the unchanged, Git-pinned old puzzle hosts."""
from ck1225_skeleton import *
import functools
ALIGN=[54,57,60,50,52,54,56,58,60]
defs(G/'cache/sk1205_model.py',{'rankmap','site','legal','encode','draw','ties_hold','check'},globals())
defs(G/'cache/sk1208_run.py',{'native_text'},globals())
def configs():
    c=read(G/'cache/DECODER_FREEZE1208.json')['model']
    m=read(G/'cache/DECODER_FREEZE1202.json')['model']|dict(host='M1-6',alphabet=27,carry=False,reverse=False,r=6,source_order=ABC)
    a=read(G/'cache/DECODER_FREEZE1199.json')['model']|dict(host='A30',alphabet=30,carry=False,reverse=False,r=3,source_order='abcdefghijklmnopqrstuvwxyzåäö ')
    return [('CARRY1212',c),('M1-6_1208',m),('A30_1208',a)]
def independent(c,k,sigma,pt):
    out=[];previous=None
    for body,row in enumerate(pt):
        if not c['carry']:previous=None
        rr=[]
        for cell,letter in enumerate(row):
            phase0=cell if cell<49 else cell-ALIGN[body]+k['offsets'][body]
            phase=(phase0+(k['tau'][previous]if previous is not None else 0))%k['period']
            rankclock=phase+k['period']*k['rank'];p=(k['multiplier']*pow(letter+1,k['power'],83)+k['shift']+7*rankclock+5)%83
            modulus=1+rankclock%6
            ordered=sorted(range(83),key=lambda z:(sum(int(v)for v in bin(z)[2:])%modulus,z))
            p=ordered.index(p)
            if cell>=49 and body:
                power=2*body+1
                while math.gcd(power,82)!=1:power+=1
                p=(pow((p+3*body)%83,power,83)+body*body)%83
            rr.append(sigma[p]);previous=letter
        out.append(rr)
    return out
def score(pt,c):
    import numpy as np
    ns=globals().copy();ns.update(np=np,_MODEL=None)
    for b in (11,84):
        src=ROOT/f'generated/sk1205/books/TRAIN{b}.txt';dst=G/f'books/TRAIN{b}.txt'
        if not dst.exists():shutil.copyfile(src,dst)
        expected=next(p for p in read(R/'PINS1225.json')['A27_v3']['training']if p['path'].endswith(f'TRAIN{b}.txt'));assert pin(dst)['sha256']==expected['sha256']
    defs(G/'cache/fs1076_readability.py',{'model'},ns);defs(G/'cache/m74g_1014_v3.py',{'features','independent_features'},ns)
    abc=c['source_order'];pt27=[[ABC.index(unicodedata.normalize('NFKD',abc[a]).encode('ascii','ignore').decode())for a in row]for row in pt]
    aa=ns['features'](pt27);bb=ns['independent_features'](pt27)
    for k in aa:
        if type(aa[k])is bool:assert aa[k]==bb[k]
        else:assert abs(aa[k]-bb[k])<1e-7
    assert pin(G/'lm27.npy')['sha256']==read(R/'PINS1225.json')['A27_v3']['table']['sha256']
    return aa
def wave(entries,label,workers=2):
    clock(label);pending=list(entries);active={};outs={};last=time.monotonic()
    try:
        while pending or active:
            while pending and len(active)<workers:
                tag,spec,cap=pending.pop(0)
                if dt.datetime.now(dt.timezone.utc)>=CUTOFF:outs[tag]=dict(status='NOT_RUN_TIME_LIMIT',seconds=0);continue
                disk('launch:'+tag,True);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';np=G/f'tmp/{tag}.native.txt'
                assert not op.exists() and not(R/f'SEAL_{tag}.json').exists(),tag
                write(ip,spec|dict(seconds=cap));np.write_text(native_text(spec|dict(seconds=cap)))
                log=(G/f'logs/{tag}.log').open('w');binary=G/('legacy_m16'if spec['config']['host']=='M1-6'else'legacy_host')
                child=subprocess.Popen([str(binary),str(np),str(op)],cwd=ROOT,env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
                active[child.pid]=dict(p=child,tag=tag,ip=ip,op=op,np=np,log=log,start=time.monotonic(),cap=cap,reason='EXIT');event('CHILDREN1225',dict(action='launch',pid=child.pid,tag=tag,cap_seconds=cap,binary=pin(binary)))
            for pid,a in list(active.items()):
                elapsed=time.monotonic()-a['start'];p=a['p']
                if p.poll()is None and (elapsed>a['cap']+10 or dt.datetime.now(dt.timezone.utc)>=CUTOFF):a['reason']='TIME_LIMIT';p.terminate()
                if p.poll()is not None:
                    code=p.wait();a['log'].close()
                    if code==0 and a['op'].exists():o=read(a['op'])
                    else:o=dict(status='CAPPED'if a['reason']!='EXIT'else'CHILD_ERROR',seconds=elapsed,reason=a['reason'],code=code);write(a['op'],o)
                    outs[a['tag']]=o;event('CHILDREN1225',dict(action='reaped',pid=pid,tag=a['tag'],code=code,seconds=elapsed,reason=a['reason']))
                    dump('SEAL_'+a['tag'],dict(utc=utc(),input=pin(a['ip']),output=pin(a['op']),native_input=pin(a['np']),cap_seconds=a['cap'],sealed_before_answer_or_grade=True));a['np'].unlink();del active[pid]
                    if a['tag'].startswith('tail_Eye_') and o['status']=='SAT':
                        spec=read(a['ip']);c=spec['config'];check(o,c,spec['ct'],spec['ties']);key=o['key']|dict(tau=o['tau'][:c['alphabet']]);assert independent(c,key,o['sigma'],o['plaintext'])==spec['ct']
                        dump('ALERT_EYE1225',dict(utc=utc(),host=c['host'],output=pin(a['op']),plaintext=o['plaintext'],independent_reencryption=True,A27_v3=score(o['plaintext'],c)))
                        return outs
            if time.monotonic()-last>=30:
                clock(label);disk(label);dump('TAIL_PROGRESS1225',dict(utc=utc(),wave=label,active=[dict(tag=a['tag'],seconds=time.monotonic()-a['start'])for a in active.values()],pending=len(pending)));last=time.monotonic();print('PROGRESS',label,[(a['tag'],round(time.monotonic()-a['start']))for a in active.values()],flush=True)
            if active:time.sleep(.5)
    finally:
        for pid,a in active.items():
            if a['p'].poll()is None:a['p'].terminate()
            try:a['p'].wait(timeout=5)
            except subprocess.TimeoutExpired:a['p'].kill();a['p'].wait()
            a['log'].close();a['np'].unlink(missing_ok=True);event('CHILDREN1225',dict(action='reaped_finally',pid=pid,tag=a['tag']))
    return outs
def prepare():
    clock('stage4_prepare');disk('stage4_prepare',True);pins=[];todo=['sk1205_m16.cpp','sk1205_host.cpp'];seen=set()
    while todo:
        name=todo.pop()
        if name in seen:continue
        seen.add(name);p=cache('scripts/'+name);pins.append(p);text=(G/'cache'/name).read_text();todo.extend(re.findall(r'#include "([^"]+)"',text))
    for p in ['results/m16eye_1202_20261108/DECODER_FREEZE1202.json','results/rgate_1199_20261108/DECODER_FREEZE1199.json','results/skelr3_1208_20261108/DECODER_FREEZE1208.json']:pins.append(cache(p))
    # The standalone compile has one worker, and all include bytes are owned.
    for name,binary in [('sk1205_m16.cpp','legacy_m16'),('sk1205_host.cpp','legacy_host')]:
        disk('compile:'+binary,True);log=G/f'logs/compile_{binary}.log'
        with log.open('w')as f:subprocess.run(['clang++','-O3','-std=c++17',str(G/'cache'/name),'-o',str(G/binary)],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=120)
    dump('TAIL_PINS1225',dict(utc=utc(),pins=pins,binaries=[pin(G/n)for n in ('legacy_m16','legacy_host')],serializer=pin(G/'cache/sk1208_run.py'),scalar=pin(Path(__file__))))
    sk=read(R/'SKELETON1225.json')['classes'];rows=[]
    for j,(name,c)in enumerate(configs()):
        for i,lang in enumerate(('EN','FI')):
            pt,prov=source(lang,1262560000+100*j+i,role='contrast',mode='A30'if c['alphabet']==30 else'A27');k,s=draw(c,1262560500+100*j+i);ct=encode(c,k,s,pt);assert ct==independent(c,k,s,pt)and not violations(pt,sk)
            tag=f'tail_control_{name}_{lang}';base=dict(config=c,ct=ct,supplied=k,tau=k['tau'],sigma=s,crib=pt,ties=sk)
            bad=[r.copy()for r in ct];bad[-1][-1]=(bad[-1][-1]+1)%83
            oo=wave([(tag,base,30),(tag+'_fault',base|dict(ct=bad),30)],tag,workers=1)
            assert oo[tag]['status']=='SAT' and oo[tag]['plaintext']==pt and oo[tag+'_fault']['status']=='UNSAT';check(oo[tag],c,ct,sk)
            rows.append(dict(host=name,language=lang,correct=1027,supplied_status='SAT',fault='UNSAT',seconds=oo[tag]['seconds'],independent_reencryption=True))
    dump('TAIL_CONTROLS1225',dict(status='PASS',rows=rows));checkpoint('stage4 pinned old hosts and six supplied controls')
def actual():
    clock('stage4_start');pushed('TRANSPORT1225');pushed('SKELETON1225');assert read(R/'TAIL_CONTROLS1225.json')['status']=='PASS';sk=read(R/'SKELETON1225.json')['classes']
    freeze=dict(utc=utc(),skeleton=pin(R/'SKELETON1225.json'),transport=pin(R/'TRANSPORT1225.json'),hosts=[dict(name=n,config=c)for n,c in configs()],pins=pin(R/'TAIL_PINS1225.json'),controls=pin(R/'TAIL_CONTROLS1225.json'),engine=pin(Path(__file__)),cap_seconds=1800,parents=2,mode='Exact ciphertext-only legality, no literal crib or language objective. Owner-authorized Stage4; no recovery-gate credit.',A27_v3=read(R/'PINS1225.json')['A27_v3'],hard_cutoff=CUTOFF.isoformat(),prior_all_nine_exposure='Core751, S1/mask and all published copy maps are calibration, not held-out predictions.')
    freeze['engineering_amendment']='The canonical packet field is ciphertext, not ct. The first adapter failed before any native Eye call. All nine pending legality jobs now share one bounded two-worker queue, preserving their order, models, inputs and1800s caps. Stop immediately for a checked EyeSAT.'
    dump('TAIL_FREEZE_AMENDMENT1225',freeze);checkpoint('stage4 freeze packet adapter and global two-worker legality queue');pushed('TAIL_FREEZE_AMENDMENT1225')
    ep=read(R/'PINS1225.json')['Eye'];assert pin(ep['path'])==ep;eye=read(ep['path'])['ciphertext'];assert list(map(len,eye))==L and all(0<=g<83 for r in eye for g in r)
    pp=read(ROOT/'results/copyspan_1221_20261109/DIRECT_PARENTS1221.json')['rows'][:2];parents=[read(ROOT/p['packet']['path'])['ct']for p in pp]
    rows=[];all_entries=[]
    for name,c in configs():all_entries.extend([(f'tail_Eye_{name}',dict(config=c,ct=eye,ties=sk),1800)]+[(f'tail_parent_{name}_{j}',dict(config=c,ct=p,ties=sk),1800)for j,p in enumerate(parents)])
    assert all(not (G/f'outputs/{tag}.json').exists() for tag,spec,cap in all_entries)
    oo=wave(all_entries,'S3_legacy_global_queue')
    for name,c in configs():
        entries=[(f'tail_Eye_{name}',dict(config=c,ct=eye,ties=sk),1800)]+[(f'tail_parent_{name}_{j}',dict(config=c,ct=p,ties=sk),1800)for j,p in enumerate(parents)]
        rec=dict(host=name,Eye=None,parents=[],readable=False)
        for tag,ct in [(entries[0][0],eye)]+[(entries[j+1][0],p)for j,p in enumerate(parents)]:
            o=oo.get(tag,dict(status='NOT_RUN_TIER2_STOP',seconds=0));rr={k:o[k]for k in ('status','seconds','branches','nodes','max_depth','global_settings','solved_horizon')if k in o};rr['output']=pin(G/f'outputs/{tag}.json')if (G/f'outputs/{tag}.json').exists()else None
            check(o,c,ct,sk)
            if o['status']=='SAT':
                key=o['key']|dict(tau=o['tau'][:c['alphabet']]);assert independent(c,key,o['sigma'],o['plaintext'])==ct
                rr.update(independent_reencryption=True,A27_v3=score(o['plaintext'],c))
                if tag==entries[0][0]:
                    rec['readable']=rr['A27_v3']['accepted_v3'];dump('ALERT_EYE1225',dict(host=name,result=rr,plaintext=o['plaintext'],ciphertext=ep));rec['Eye']=rr;rows.append(rec);dump('TAIL1225',dict(utc=utc(),rows=rows,stop='Eye SAT requires Tier2 review'));checkpoint('Eye SAT exact replay and stop for review');return
            if tag==entries[0][0]:rec['Eye']=rr
            else:rec['parents'].append(rr)
        rows.append(rec);dump('TAIL1225',dict(utc=utc(),rows=rows));print('TAIL',name,rec,flush=True);checkpoint('stage4 '+name+' legality complete')
    dump('TAIL_EXHAUSTION1225',dict(utc=utc(),legacy_hosts=3,further_public_chart_variants='Every homogeneous public cyclic chart law, including all41two-cycle splits and every power, already has a naming-invariant exact contradiction; repeated decodes add no coverage.',variant_sensitivity='No completed Eye survivor from the named public-chart families. Caps on older hosts remain UNKNOWN, not survivors or exclusions.',long_job_submitted=False))
if __name__=='__main__':{'prepare':prepare,'actual':actual}[sys.argv[1]]()
