from common import *

if __name__=='__main__':
    exe=TMP/'recheck'
    subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-O3','-DEXHAUST',HERE/'split.cpp','-o',exe],check=True)
    bs=load_books()
    tag,d,s,e,rows=next(z for z in settings(eyes()[0]) if z[0]=='D1.3.1')
    data='FI 29 64 1 20 24\n'+' '.join(map(str,[tag,s,e,*d,*rows[1][:20],*rows[0][:24]]))+'\n'
    checks=[]
    for args in [[exe],[exe,'inverse']]:
        r=subprocess.run(args,input=data,text=True,cwd=TMP,capture_output=True,check=True)
        a=list(map(int,r.stderr.split()))
        assert len(a)==6 and a[:2]==[24,3] and sum(a[3:])==a[2] and a[5]==0
        checks.append(a)
    assert checks[0]==checks[1]
    save('recheck',dict(fields='length edits templates pinned_failure other_failure success'.split(),checks=checks))
    print(checks)
