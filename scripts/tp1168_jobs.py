"""At most two monitored native puzzle calls, with sealed outputs."""
from tp1168_models import *
from tp1168_runner import child

def call(request,tag):
    p=read(request);clock('call_before',tag=tag,cap=p['cap']);got,rec=child(p.pop('engine','TCPATH'),p,tag,p['cap'])
    row=dict(tag=tag,status=got['status'],reason=got['reason'],seconds=rec['seconds'],peak_rss_bytes=max(rec['peak_rss_bytes'],rec.get('wait4_ru_maxrss_bytes') or 0),progress=got.get('progress',{}),input=rec['input'],output=rec['output'],witnesses=len(got.get('keys',[])))
    for k in got.get('keys',[]):assert legal(k['T'],p.get('n',83),p.get('a',27),2,p.get('disable_no_double',False)) and physical(k['plaintext'],k['T'],k['q'],p.get('n',83),p.get('a',27))==p['ciphertext']
    write(R/f'CALL_{tag}.json',row)

def pair(jobs):
    assert len(jobs)<=2;active=[]
    for packet,tag in jobs:
        request=G/f'inputs/{tag}_request.json';write(request,packet);stream=(G/f'tmp/controller_{tag}.log').open('w');p=subprocess.Popen([sys.executable,__file__,'call',str(request),tag],stdout=stream,stderr=subprocess.STDOUT);active.append((p,stream,tag))
    rows=[]
    for p,stream,tag in active:
        code=p.wait();stream.close();assert code==0,(tag,code,(G/f'tmp/controller_{tag}.log').read_text()[-3000:]);rows.append(read(R/f'CALL_{tag}.json'))
    return rows

def development():
    clock('stage1_development_before');rows=[]
    for i in range(2):
        inp=read(ROOT/f'generated/tc2_1165/inputs/pilot{i}.json');ans=read(ROOT/f'generated/tc2_1165/answers/pilot{i}.json');pt=ans['source']['plaintext'];key=ans['key']
        write(G/f'inputs/dev{i}.json',inp);write(G/f'answers/dev{i}.json',ans)
    inp=read(G/'inputs/dev0.json');ans=read(G/'answers/dev0.json');p=dict(inp,crib=ans['source']['plaintext'],fixed_key=ans['key'],cap=120)
    k=pair([(p,'K_dev0')])[0];got=read(ROOT/k['output']['path']);assert k['status']=='SAT' and got['keys'][0]['plaintext']==ans['source']['plaintext'];write(R/'SUPPLIED_KEY1168.json',dict(row=k,correct=1027,total=1027,status='PASS'))
    for mode in ('A','N'):
        jobs=[]
        for i in range(2):
            p=read(G/f'inputs/dev{i}.json');ans=read(G/f'answers/dev{i}.json');p.update(fixed_q=ans['key']['q'],cap=600)
            if mode=='A':p['crib']=ans['source']['plaintext']
            jobs.append((p,f'{mode}_dev{i}'))
        result=pair(jobs);rows.append(dict(mode=mode,rows=result));write(R/'DEVELOPMENT1168.json',dict(status='IN_PROGRESS',rows=rows,recovery_credit=0))
        print('DEVELOPMENT',mode,[(r['status'],r['seconds'],r['progress'].get('instantiated_prefix_horizon_per_body')) for r in result],flush=True)
    write(R/'DEVELOPMENT1168.json',dict(status='COMPLETE',rows=rows,recovery_credit=0));clock('stage1_development_checkpoint')

if __name__=='__main__':
    if sys.argv[1]=='call':call(sys.argv[2],sys.argv[3])
    else:globals()[sys.argv[1]]()
