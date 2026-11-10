"""Restore only public dependencies, then reproduce ladder hashes without search."""
from sc1255_stage0 import *
from sc1255_model import plant


def main():
    sources=read(R/'SOURCES1255.json');restored=[]
    for book in sources['books']:
        raw=ROOT/book['raw']['path'];body=ROOT/book['body']['path']
        if not raw.exists():
            assert '--fetch-sources' in sys.argv,'Use --fetch-sources for missing public prose'
            fetched,h=fetch(book['url'],raw.name);assert fetched==raw
        assert pin(raw)==book['raw'];h=raw.read_text(encoding='utf-8-sig')
        if book['language']=='FI':
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25]
        else:
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',h);hi=re.search(r'\*\*\* END OF .*?\*\*\*',h)
            ps=[v for v in re.split(r'\n\s*\n',h[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35]
        encoded=(json.dumps(ps,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
        assert sha(encoded)==book['body']['sha256']
        if not body.exists():write(body,ps)
        assert pin(body)==book['body'];restored.append(book['id'])
    for record in read(R/'PINS1255.json')['pins']:
        path=ROOT/record['local']['path']
        b=subprocess.check_output(['git','show',record['commit']+':'+record['original']])
        assert sha(b)==record['local']['sha256']
        if not path.exists():path.write_bytes(b)
        assert pin(path)==record['local']
    checks=[]
    for job in read(R/'INPUTS1255.json')['jobs']:
        p,a=plant(job['language'],job['seed'],2)
        fixed=[None if z in job['unknown'] else row for z,row in enumerate(a['key']['T'])]
        for kind,value in [('input',dict(packet=p,B=a['key']['B'],fixed=fixed)),('answer',a)]:
            b=(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
            assert sha(b)==job[kind]['sha256'] and len(b)==job[kind]['bytes']
        checks.append(dict(tag=job['tag'],k=job['k'],input_hash=True,answer_hash=True))
    result=dict(utc=utc(),sources=restored,checks=checks,search_calls=0,retained_answer_reads=0)
    dump('REPRODUCTION1255',result);print(json.dumps(result))


if __name__=='__main__':main()
