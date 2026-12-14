from test652 import *
import subprocess

def alt(lang):
    path='english_pg5186' if lang=='EN' else 'finnish_pg7000'
    s=Path('data/reference_texts/kalevala_'+path+'.txt').read_text(encoding='utf-8-sig')
    s=s.split('\nEPILOGUE\n' if lang=='EN' else '\n*** END OF THE PROJECT GUTENBERG')[0]
    expr=r'^RUNE [IVXL]+\. *\n[^\n]*\n' if lang=='EN' else r'^ +\w+ runo *\n'
    blocks=re.split(expr,s,flags=re.M)[1:]
    out=[]
    for b in blocks:
        out.append([''.join(re.findall(r'[^\W\d_]',unicodedata.normalize('NFC',line.upper()))) for line in b.splitlines()])
    assert [[w for w in row if w] for row in out]==[[w for _,w in row] for row in book(lang)]

def packet(lang,xs):
    runs=book(lang)
    alpha=sorted(set(''.join(s for line in runs for _,s in line)))
    trans=str.maketrans(''.join(alpha),''.join(chr(65+i) for i in range(len(alpha))))
    menus=[];lines=[]
    for x in xs:
        n=len(x)-1
        menu={a[1]:s for a,s in choices(runs,n)}
        menus.append(menu)
        lines.append(' '.join(map(str,[n,len(menu),*x])))
        lines.extend(f'{k} {s.translate(trans)}' for k,s in menu.items())
    return '\n'.join(lines)+'\n',menus

def verify(m,t,data,menus,xs):
    vals=list(map(int,subprocess.check_output([str(D/'verify')],input=f'{m} {t}\n'+data,text=True).split()))
    sizes=vals[:9];steps,result=vals[9:11];hit=vals[11:]
    if result==1:
        assert len(hit)==9
        complete(sum((triples(x[:t+1],q[k][:t]) for q,k,x in zip(menus,hit,xs)),[]),m)
    return dict(t=t,sizes=sizes,steps=steps,result=result,hit=hit)

def main():
    start=time.monotonic()
    report={}
    xs=paths()
    for lang in ['EN','FI']:
        alt(lang)
        data,menus=packet(lang,xs)
        for m in (1,0):
            tag=lang+str(m)
            p=json.loads((O/'prefix.json').read_text())
            if tag not in p:continue
            r=p[tag]
            report[tag]=[]
            for t in (r['low'],r['high']):
                if t in (0,136):continue
                probe=verify(m,t,data,menus,xs)
                print(tag,probe,flush=True)
                source=next(v for v in r['tests'] if v['t']==t)
                assert probe['sizes']==source['sizes']
                assert probe['result']==-1 or probe['result']==int(t==r['low'])
                report[tag].append(probe)
    report['seconds']=time.monotonic()-start
    (O/'replay.json').write_text(json.dumps(report)+'\n')
if __name__=='__main__':main()
