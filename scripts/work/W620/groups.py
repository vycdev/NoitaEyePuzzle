from joint import *
from pillar import *

start=time.monotonic()
rows=json.loads((OUT/'prose.json').read_text())
res={}
for tag,data in rows.items():
    if tag=='seconds':
        continue
    sort=[len(w) if tag[1]=='l' else sum(ord(c)-64 for c in w) for w in WORDS]
    rot=[len(w) if tag[2]=='l' else sum(ord(c)-64 for c in w) for w in WORDS]
    keys=sorted(zip(sort,map(len,WORDS),rot))
    charset=set('ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ abcdefghijklmno')
    if tag[0]=='P':
        charset.update('()!?.,;:-"\'')
    mask=''.join(str(int(c in charset)) for c in A)
    assert mask==alphabet(tag[0]=='P')
    res[tag]=[]
    for k in (data['hi'],data['lo']):
        args=[k,mask]+[x for trip in keys for x in trip]
        args.extend(x for w in load()[2] for x in [len(w),*w])
        r=subprocess.check_output([BULK/'groups'],input=' '.join(map(str,args)),text=True)
        b=list(map(int,r.split()))
        print(tag,k,b,time.monotonic()-start)
        assert b[0]==int(k==data['lo'])
        row=next(x for x in data['rows'] if x[0]==k)
        if tag[1:]!='ls':
            assert row[-1]==b[2:]
        res[tag].append([k,*b])
res['seconds']=time.monotonic()-start
(OUT/'groups.json').write_text(json.dumps(res)+'\n')
