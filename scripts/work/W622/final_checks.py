import hashlib
from common import TMP
from verify import read,verify

def pair(prefix,x,y):
    a=read(prefix+x)
    b=read(prefix+y)
    assert a['totals']==b['totals']
    assert a['overall']==b['overall'] and a['overall'][-1]==0
    raw=(TMP/(x+'.bin')).read_bytes()
    assert raw==(TMP/(y+'.bin')).read_bytes()
    assert len(raw)==a['size']==b['size']
    assert hashlib.sha256(raw).hexdigest()==a['sha256']==b['sha256']
    print(prefix,x,a['overall'],a['seconds'],b['seconds'])
    return raw

def main():
    verify()
    p=pair('power_','powers','powercheck')
    units=read('power_powers')['exponents']
    def block(e,k):
        i=(units.index(e)*len(units)+units.index(k))*82*18
        return p[i:i+82*18]
    for rev in range(2):
        s=str(rev)
        raw=pair('chart_','chart'+s,'chartcheck'+s)
        assert len(raw)==(83*83+83+1)*82*18
        # Both menus revisit c h^3+x+b and c h^3+x^3+b. Compare by
        # coefficient where the forward power file is in the same order.
        if not rev:
            assert raw[:82*18]==block(3,1)
            assert raw[84*82*18:85*82*18]==block(3,3)
        assert read('chart_chart'+s)['totals'][0]==read('mixed')['counts'][2+rev][:9]
        q=read('quad'+s)
        buf=(TMP/('quad'+s+'.bin')).read_bytes()
        assert q['overall'][0]==82**2*83**3 and q['overall'][-1]==0
        assert len(buf)==q['size']==82*83*82*18
        assert hashlib.sha256(buf).hexdigest()==q['sha256']
        print('quadratic',rev,q['overall'],q['seconds'])
    print('All checks passed.')

if __name__=='__main__':main()
