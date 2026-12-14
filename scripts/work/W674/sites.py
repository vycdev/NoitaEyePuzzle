"""Call-site tests using fixed room positions, literals and perk deck inputs."""
from positions import G,R,ref,TARGETS,json,time,run,TEMPLES
from inverse import check
from lua import strip
import re,sys

def lua_defs(name):
    t=strip((G/name).read_text()).split('perk_list =')[1].split('\n}')[0]
    entries=re.split(r'^\t\tid\s*=\s*"',t,flags=re.M)[1:]
    assert len(entries)==len(re.findall(r'^\s*id\s*=\s*"',t,re.M))
    defs=[]
    for e in entries:
        item={'id':e.split('"')[0]}
        for k in ['stackable','stackable_is_rare','not_in_default_perk_pool','max_in_perk_pool']:
            v=re.findall(r'^\s*'+k+r'\s*=\s*(\w+)',e,re.M)
            assert len(v)<=1
            if v:
                assert v[0] in ('STACKABLE_YES','STACKABLE_NO','STACKABLE_DEFAULT','true','1','2','3')
                item[k]=int(v[0]) if k=='max_in_perk_pool' else v[0]!='STACKABLE_NO'
        defs.append(item)
    return defs
def schedule(defs):
    return [(e['id'],e.get('stackable',False),e.get('max_in_perk_pool'),e.get('stackable_is_rare',False))
            for e in defs if not e.get('not_in_default_perk_pool')]
def schedules():
    start=time.monotonic()
    t=(G/'perks.js').read_text().split('export const PERKS = ')[1].split('];')[0]+']'
    js=json.loads(re.sub(r',\s*}', '}', re.sub('//.*','',t)))
    out={}
    for name,defs in [('release',lua_defs('release/scripts/perks/perk_list.lua')),
                      ('later',lua_defs('later_perk_list.lua')),('telescope',js)]:
        sched=schedule(defs)
        assert len(set(e['id'] for e in defs))==len(defs)
        out[name]=dict(entries=len(defs),default=len(sched),stackable=sum(s for _,s,m,r in sched))
        if name!='release':
            calls=sum(2+(m is not None) for _,s,m,r in sched if s)
            out[name].update(calls=calls,extra_bounds=sum(s and m is not None for _,s,m,r in sched),
                             max_length=sum((m or 2) if s and not r else 1 for _,s,m,r in sched))
        print(name,out[name])
    out['same_schedule']=schedule(js)==schedule(lua_defs('later_perk_list.lua'))
    out['seconds']=time.monotonic()-start
    (R/'perk_inputs.json').write_text(json.dumps(out,indent=2)+'\n')
    return out,js
def replay(w,defs):
    r=ref.NativeRng(w,1,2)
    s=r.state
    n=n2=k=0
    for i,stk,m,rare in schedule(defs):
        copies=1
        if stk:
            a=r.draw(1,2)
            if m is not None:a=r.draw(1,m)
            copies=r.draw(1,1 if rare else a)
        n+=copies
    # Second path indexes PM powers directly and uses the Telescope quotient.
    for e in defs:
        if e.get('not_in_default_perk_pool'):continue
        n2+=1
        if e.get('stackable'):
            k+=1+('max_in_perk_pool' in e)
            t=s*pow(16807,k,ref.M)%ref.M
            lim=1+int(e.get('max_in_perk_pool',2)*(t/ref.M))
            k+=1
            t=s*pow(16807,k,ref.M)%ref.M
            if not e.get('stackable_is_rare'):
                n2+=int(lim*(t/ref.M))
    assert n==n2 and r.state==s*pow(16807,k,ref.M)%ref.M
    return n,k,r.state
def main():
    out,js=schedules()
    if 'inspect' in sys.argv:return
    assert out['same_schedule']
    calls=out['later']['calls']
    pairs={tuple(p) for p in json.loads((R/'lua.json').read_text())['pairs']}
    for i,(x,y) in enumerate(TEMPLES):
        for sh in ([-35840,0,35840] if i<6 else [0]):
            pairs.add((x+sh-299,y-15))
            for offset in (10,30,50):
                pairs.add((x+sh+offset,y))
            if i<6:pairs.add((x+sh-46,y-39))
    run('rooms',[(i,x,y,0,2**20) for i,(x,y) in enumerate(sorted(pairs))],TARGETS[:10],'small')
    run('frames',[(0,k,k,0,1024) for k in range(36000)],TARGETS[:10],'small')
    r=check('perk',[(0,1,2,2**24,0,256)],TARGETS[:10],length=1,offset=calls)
    tests=[]
    for _,q,w,x,y,s,d in r['hits']:
        n,k,t=replay(w,js)
        assert k==d==calls and t==TARGETS[q]
        tests.append(dict(q=q,world=w,slots=n,calls=k,state=t))
    (R/'perk_replay.json').write_text(json.dumps(tests,indent=1)+'\n')
if __name__=='__main__':main()
