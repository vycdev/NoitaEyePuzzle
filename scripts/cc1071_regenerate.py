"""Replay the sealed synthetic packets only into a new owned directory."""
from cc1071_plants import *
def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
    dest=Path(args.output).resolve();assert dest.is_relative_to(G) and dest!=G and not dest.exists()
    for d in ['inputs','answers']:(dest/d).mkdir(parents=True)
    sources={b['book']:b for b in read(R/'SOURCES1071.json')['books']};cases=read(R/'VALIDATION_PLANTS1071.json')['cases'];parents={};outputs=[]
    for c in cases:
        if c['kind']=='plant':
            b=sources[c['book']];p=Path(b['normalized']['path'])
            if p.exists():
                assert sha(p)==b['normalized']['sha256'];corpus=p.read_text().strip()
            else:
                raw=urllib.request.urlopen(b['url'],timeout=40).read();assert hashlib.sha256(raw).hexdigest()==b['raw']['sha256']
                raw=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
                corpus=unicodedata.normalize('NFKD',raw[lo.end():hi.start()]).encode('ascii','ignore').decode().lower();corpus=' '.join(re.sub('[^a-z]+',' ',corpus).split())
                assert hashlib.sha256((corpus+'\n').encode()).hexdigest()==b['normalized']['sha256']
            text,windows=plaintext(c['source_seed'],corpus);key=make_key(c['family'],c['key_seed']);answer=dict(plaintext=text,key=key,windows=windows,book=b['book']);parents[int(c['id'][5:])]=answer
        else:
            n=int(c['id'][4:]);i=[0,4,8,10][n];parent=parents[i];rng=random.Random(c['source_seed']);text=[]
            for j,body in enumerate(parent['plaintext']):
                cut=max(opening(min(j,k),max(j,k)) for k in range(9) if j!=k)+1;tail=body[cut:];rng.shuffle(tail);text.append(body[:cut]+tail)
            key=parent['key'];answer=dict(plaintext=text,key=key,parent=i)
        ip=dest/'inputs'/f'{c["id"]}.json';p=dest/'answers'/f'{c["id"]}.json';write(ip,dict(ciphertext=emit(key,text)));write(p,answer)
        assert sha(ip)==c['input']['sha256'] and sha(p)==c['answer']['sha256']
        outputs.append(dict(id=c['id'],input=pin(ip),answer=pin(p)))
    write(dest/'REPLAY.json',dict(status='PASS',cases=outputs,eye_content_read=False));print(canon(dict(status='PASS',cases=len(outputs),sealed_files_matched=2*len(outputs),eye_reads=0)))
if __name__=='__main__':main()
