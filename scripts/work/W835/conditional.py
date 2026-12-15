from common import *
import bounds

if __name__=='__main__':
    exe=build('conditional')
    # W714 helper's TMP is an imported constant. Keep the child in W835.
    bounds.TMP=TMP
    bounds.SEED='W835/fragments'
    tests=bounds.checks(exe)
    print(tests,flush=True)
    b=load_books()
    cfg=list(settings(eyes()[0]))
    data=''.join(' '.join(map(str,[s,e,*d,*w[0][:24],*w[1][:20]]))+'\n' for k,d,s,e,w in cfg)*2
    timing=[]
    prior=None
    for cmd in [[exe],[exe,'positions']]:
        t=time.perf_counter()
        r=subprocess.check_output(cmd,cwd=TMP,text=True,input=data,timeout=480)
        timing.append(time.perf_counter()-t)
        if prior is not None:assert r==prior
        prior=r
    small=json.loads((OUT/'split.json').read_text())['rows']
    out={}
    for line in prior.splitlines():
        kind,*fields=line.split()
        l,j,*a=map(int,fields)
        cell=('FI' if l else 'EN')+'.'+cfg[j][0]
        if kind=='L':
            assert small[cell+'.1.0'][0]==a[0]
            out[cell]=dict(local=a[0],support=a[1],visits=a[2])
        else:
            assert small[cell+'.1.0'][7]==a[0]==sum(a[30:])
            out[cell].update(paths=a[0],pieces=a[1],edits=a[2],longest=a[3],fingerprint=a[4],
                             piece_hist=a[5:30],edit_hist=a[30:])
    print(timing)
    save('conditional',dict(rows=out,seconds=timing,tiny=tests))
