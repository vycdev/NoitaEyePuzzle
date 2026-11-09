"""Owned adapter for the pinned 1224 TC joint puzzle decoder."""
from tk1229_model import *
from collections import deque
defs('scripts/rj1224_law.py',{'extract','graph','path_map','partial_cycles','constraints','closure_audit'},globals())
defs('scripts/rj1224_pilot.py',{'make_null'},globals())
def verify(packet,key):
    T=key['T'];q=key['q'];assert legal(T,83,27,2,False)
    pt=decode(packet['ciphertext'],pulls(T),q);assert pt is not None and pt==key['plaintext']
    assert physical(pt,T,q)==packet['ciphertext'] and encode(pt,pulls(T),q)==packet['ciphertext']
    assert all(pt[i][s:s+k]==pt[j][t:t+k] for i,s,j,t,k in packet.get('copies',[]))
    if 'fixed_key' in packet:assert T==packet['fixed_key']['T'] and q==packet['fixed_key']['q']
    return pt
def prepare(packet,ws):
    p=dict(packet);p['copies']=[[w['i'],w['start'],w['j'],w['other_start'],w['length']] for w in ws]
    try:mm=extract(p['ciphertext'],ws)
    except ValueError:return p,dict(status='UNSAT',reason='PROVED_NONBIJECTION',keys=[],seconds=0)
    a=closure_audit(ws,mm)
    if a['status']=='UNSAT':return p,dict(status='UNSAT',reason='PROVED_CHART_CLOSURE',certificate=a['certificate'],keys=[],seconds=0)
    links=[]
    for w,m in zip(ws,mm):
        for t in range(w['length']):links.append(dict(source=[w['i'],w['start']+t],target=[w['j'],w['other_start']+t],map=m))
    for x in constraints(ws,mm)['segments']:
        if x['partial_map']:links.append(dict(source=x['source'],target=x['target'],map=x['partial_map']))
    p['transport_links']=links;return p,None
def call(tag,packet,ws,cap):
    clock('decoder_launch:'+tag,True);p,early=prepare(packet,ws);p['cap']=max(.1,cap-.8);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists();write(ip,p);tick=time.monotonic();code=0;pid=None
    if early:write(op,early)
    else:
        with (G/f'outputs/{tag}.log').open('w') as log:
            proc=subprocess.Popen([str(G/'joint'),str(ip),str(op)],cwd=ROOT,env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);pid=proc.pid;event('CHILDREN1229',dict(action='launch',tag=tag,pid=pid));last=tick
            try:
                while proc.poll() is None:
                    time.sleep(.5);now=time.monotonic()
                    if now-last>=30:clock('decoder_running:'+tag);last=now
                    if now-tick>=cap or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=15):proc.terminate();break
                try:code=proc.wait(timeout=5)
                except subprocess.TimeoutExpired:proc.kill();code=proc.wait()
            finally:
                if proc.poll() is None:proc.kill();proc.wait()
            event('CHILDREN1229',dict(action='reaped',tag=tag,pid=pid,code=code,seconds=time.monotonic()-tick))
        if not op.exists():write(op,dict(status='CAPPED',reason='OWN_WATCHDOG',keys=[],seconds=time.monotonic()-tick))
    out=read(op);write(G/f'outputs/{tag}.seal.json',dict(utc=utc(),input=pin(ip),output=pin(op),answers_not_opened=True))
    for key in out['keys']:verify(p,key)
    row=dict(tag=tag,status=out['status'],reason=out.get('reason'),seconds=out['seconds'],keys=len(out['keys']),input=pin(ip),output=pin(op),progress=out.get('progress',{}),pid=pid,code=code)
    dump('CALL_'+tag,row);print(tag,out['status'],out['seconds'],len(out['keys']),flush=True);return out,row
def build():
    clock('stage3_build',True);inc=G/'include';inc.mkdir(exist_ok=True);header=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/rj1224/include/json.hpp')
    assert sha(header.read_bytes())=='9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6';shutil.copyfile(header,inc/'json.hpp')
    cmd=['clang++','-std=c++17','-O3','-DNDEBUG','-I',str(inc),str(ROOT/'scripts/rj1224_joint.cpp'),'-o',str(G/'joint')]
    tick=time.monotonic();subprocess.run(cmd,check=True,timeout=180)
    dump('BUILD1229',dict(utc=utc(),command=cmd,binary=pin(G/'joint'),source=pin(ROOT/'scripts/rj1224_joint.cpp'),header=pin(inc/'json.hpp'),seconds=time.monotonic()-tick))
def controls(ws):
    rows=[]
    for i,lang in enumerate(['EN','FI']):
        ct,a,_=plant(lang,4123500000+i,0,windows=ws);key=dict(T=a['T'],q=a['q'])
        good,row=call('skel_control_'+lang,dict(ciphertext=ct,fixed_key=key),ws,30);assert good['status']=='SAT';assert good['keys'][0]['plaintext']==a['plaintext'];rows.append(row)
        bad=[r[:] for r in ct];bad[0][40]=(bad[0][40]+1)%83
        out,row=call('skel_fault_'+lang,dict(ciphertext=bad,fixed_key=key),ws,30);assert out['status']=='UNSAT';rows.append(row)
    dump('CONTROLS1229',dict(utc=utc(),status='PASS',rows=rows,full_size_characters=2054,independent_physical_and_pull_replay=True))
if __name__=='__main__':build()
