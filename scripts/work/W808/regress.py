"""Re-run the primary drivers and both reused C++ drivers after the final build."""
from shared import TMP,BASE,OUT,seed,dump
from target import samples
import subprocess,time,sys,json

def test(lang):
    start=time.monotonic()
    A=str(27 if lang=='EN' else 30)
    verified=[]
    for phase,n,target in [('reference',5450,4999),('own',600,500),('fixed',600,500)]:
        fixed=str(int(phase=='fixed'))
        packet=(TMP/(phase+lang+'.bin')).read_bytes()
        args=[A,str(n),str(target),fixed,str(seed('transport',phase,lang))]
        old=phase+lang+'.counts'
        assert subprocess.check_output([TMP/'practice',*args],input=packet,stderr=subprocess.PIPE)==(TMP/old).read_bytes()
        verified.append(old)
        args=[A,str(n),str(target),fixed,str(seed('aff',lang,phase,'split')),str(seed('aff',lang,phase,'pi'))]
        old='aff'+phase+lang+'.tsv'
        assert subprocess.check_output([TMP/'affine','sample',*args],input=packet,stderr=subprocess.PIPE)==(TMP/old).read_bytes()
        verified.append(old)
        key='ref' if phase=='reference' else phase
        packet=b''.join(map(bytes,BASE))+(TMP/('ext'+key+lang+'.bin')).read_bytes()
        args=[A,'23000' if key=='ref' else '2800',str(target),fixed,str(seed('class',key,lang))]
        old='ext'+key+lang+'.counts'
        assert subprocess.check_output([TMP/'extended',*args],input=packet,stderr=subprocess.PIPE)==(TMP/old).read_bytes()
        verified.append(old)
        print(lang,phase,len(verified),round(time.monotonic()-start,3),flush=True)
    if lang=='EN':
        wider=json.loads((OUT/'affine.json').read_text())['data']
        for tag,rows,B in samples():
            packet=b''.join(map(bytes,B+rows))
            old=tag+'.nulls'
            assert subprocess.check_output([TMP/'nulls','1999',str(seed('head',tag)),str(seed('body',tag))],
                    input=packet)==(TMP/old).read_bytes()
            verified.append(old)
            n=1999 if tag=='eyes' else 199
            data=subprocess.check_output([TMP/'affine','random',str(n),str(seed('affine',tag,'head')),
                    str(seed('affine',tag,'body'))],input=packet)
            lines=[list(map(int,r.split())) for r in data.splitlines()]
            r=wider[tag]
            assert lines[0]==[r['best'],r['cell'],r['ties']]
            arms=[[s for a,s,*_ in lines[1:] if a==i] for i in [0,1]]
            assert [len(a) for a in arms]==r['draws']
            assert [1+sum(x>=r['best'] for x in a) for a in arms]==r['upper_numerators']
            if tag=='eyes':assert arms==r['arms']
    dump('replay'+lang+'.json',dict(seconds=round(time.monotonic()-start,3),identical=verified))

if __name__=='__main__':test(sys.argv[1])
