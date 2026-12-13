"""Cross-check the receipts, K boundaries and result-size budget, without refitting."""
import ast,re,unicodedata
from fold import *

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def audit_k(lang):
    # W372's line-by-line boundary procedure, retaining all alphabetic runs.
    sections=[]
    title=False
    for line in BOOKS[lang].read_text(encoding='utf-8-sig').splitlines():
        if line=='EPILOGUE' or line.startswith('*** END OF THE PROJECT GUTENBERG'):break
        if lang=='EN':
            n=len(sections)+1
            if n<=50:
                roman=['','X','XX','XXX','XL','L'][n//10]+['','I','II','III','IV','V','VI','VII','VIII','IX'][n%10]
                if line.rstrip()==f'RUNE {roman}.':
                    sections.append([])
                    title=True
                    continue
            if title:
                assert line.strip()
                title=False
                continue
        elif len(line)-len(line.lstrip(' ')) in (2,3,4) and line.strip().endswith(' runo') and len(line.split())==2 and line.split()[0].istitle():
            sections.append([])
            continue
        if sections:
            sections[-1].extend(re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',line).upper()))
    assert sections==verse(lang)
    return sum(map(len,sections))

def main():
    for path in Path(__file__).parent.glob('*.py'):
        ast.parse(path.read_text())
    _,yy,pins=eyes()
    p=read('primary')
    assert pins==p['pins']
    for lang in BOOKS:
        assert sha256(BOOKS[lang].read_bytes()).hexdigest()==p['books'][lang]
        print(lang,audit_k(lang),'words')
    assert len(p['paired_plants'])==24 and p['tiny']==13116
    hard=read('hard')['rows']
    assert len(hard)==len(p['rows'])==8
    whole=clipped=0
    for key,r in p['rows'].items():
        assert not r['hits']
        assert len(hard[key]['failures'])==len(hard[key]['cases'])==18
        assert all(t[2] and W[t[0]]//2<=t[7]<W[t[0]] for t in hard[key]['cases'])
        for c,hist in enumerate(r['hist']):
            for k,h in enumerate(hist):
                assert len(h)==W[k]+1 and not h[-1]
                assert max(i for i,v in enumerate(h) if v)==r['best'][c][k][0]
                if c:clipped+=sum(h)
                else:whole+=sum(h)
    assert whole==2513008 and clipped==17384656 and whole+clipped==read('replay')['total']
    trim=read('trim')['rows']
    for t in range(3):
        assert not any(v[t][4] for r in trim.values() for b in r for v in b)
        print('trim',t,[max(b[k][t][0] for r in trim.values() for b in r) for k in range(9)])
    b=read('capacity')['rows']
    assert sum(len(v) for row in b.values() for v in row)==191
    assert sum(not t[-1] for row in b.values() for v in row for t in v)==1
    assert not read('support')['rows'][0]['passed']
    for k in ('variable0','variable1','flex','all'):
        rows=read(k)['rows']
        assert len(rows)==(32 if k=='all' else 4)
        assert all(len(b)==50 and all(t[0]==0 for t in b) for b in rows.values())
    for k in ['all','allcheck']:
        a=read(k)['rows']
        assert len(a)==32 and all(len(v)==50 for v in a.values())
        assert all(x[0]==0 for v in a.values() for x in v)
    comb=read('combine')
    assert sum(x[2] for v in comb['rows'].values() for x in v)==read('combinecheck')['matched']==17103
    assert read('refine')['hist']==dict(FI0local=10721,FI1local=6382)
    assert not any(x[0] for v in comb['rows'].values() for x in v)
    pre,check=read('join')['rows'],read('joincheck')['rows']
    retry=set()
    for key,v in pre.items():
        assert len(v)==len(check[key])==50
        for h,x in enumerate(v,1):
            t=check[key][h-1]
            if x[0]:
                assert t is None
                retry.add(f'{key}-{h}')
            else:
                assert x[2]==t[2]==0 and x[3]==t[3] and t[0]==0
    for k in ['strong','mask']:
        s=read(k)['rows']
        assert set(s)==retry and all(v[0][0]==v[0][2]==0 for v in s.values())
    reset=read('reset')
    assert sum(sum(c[0].values()) for z in reset['rows'].values() for c in z['hist'])==2*(whole+clipped)
    for k,t in enumerate(reset['split']):
        a=reset['lengths'][k]
        assert all(a[j-1]<j-i for i,j in t['edits'])
        assert all(j<=n for (_,j),(n,_) in zip(t['edits'],t['edits'][1:]))
        assert sum(j-i for i,j,*_ in t['parts'])==W[k]
    a,b=read('alias'),read('aliascheck')
    assert a['rows']==b['rows'] and len(a['rows'])==16
    assert all(len(v)==50 and all(r[0]==0 for r in v) for v in a['rows'].values())
    inv=read('inventory')['rows']
    for key in p['rows']:
        for c in range(2):
            assert [v[0] for v in inv[key][c]]==list(map(sum,p['rows'][key]['hist'][c]))
    joint=read('joint')
    assert sum(map(len,joint['starts']))==374
    assert all(v[3]==0 for g in joint['rows'].values() for v in g['pairs'])
    for s,expected in [(0,755),(1,31250)]:
        assert sum(v[2] for v in joint['rows'][f'*-{s}*']['pairs'])==expected
    files=list(OUT.glob('*.json'))
    size=sum(f.stat().st_size for f in files)
    assert max(f.stat().st_size for f in files)<1048576 and size<5242880
    print(len(files),'receipts',size,'bytes. All checks passed.')
if __name__=='__main__':
    main()
